# Databases at scale: replication and sharding

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

One database server has limits. Reports and searches can slow down normal users. If that server fails, the app stops. A very large table may not fit well on one machine.

## The idea in plain words

**Replication** is like keeping photocopies of one register in several offices. Anyone can read a copy, but changes are written in the main book. It means the same data on several servers.

**Sharding** is like splitting voter lists by booth. Each booth holds only its own names. It means different rows on different servers.

## How it works

```mermaid
flowchart TB
    W[Writes] --> P[(Primary)]
    P -->|copy changes| S1[(Secondary 1)]
    P -->|copy changes| S2[(Secondary 2)]
    R[Read-only queries] --> S1
```

Replication:

1. The **primary** server takes all writes.
2. It sends its changes to **secondary** servers.
3. Read-only work can use a secondary.
4. If the primary fails, a secondary takes over. This is **failover**.

With **synchronous** copying, the primary waits until a secondary has saved the change. Writes are slower, but data is safer. With **asynchronous** copying, it does not wait. Writes are fast, but the last changes can be lost.

Sharding:

1. Pick a **shard key**, a column that decides where a row lives.
2. A rule maps each key to a shard.
3. The app sends each query to the right shard.

```mermaid
flowchart LR
    A[App] --> M{Shard map by TenantId}
    M -->|1 to 100| D1[(Shard A)]
    M -->|101 to 200| D2[(Shard B)]
```

A good shard key spreads data evenly and appears in most queries.

Try simpler steps first: indexes, better queries, a bigger server, caching, read replicas, then partitioning. **Partitioning** splits one table into parts inside the same database. Sharding splits data across databases.

## Code you would write at work

Sending read-only queries to a secondary in SQL Server or Azure SQL:

```csharp
// Read scale-out needs a tier or setup that offers a readable secondary.
var readOnly = "Server=tcp:myserver.database.windows.net;Database=shop;" +
               "Authentication=Active Directory Default;" +
               "ApplicationIntent=ReadOnly;";

builder.Services.AddDbContext<ReportDbContext>(o => o.UseSqlServer(readOnly));
```

A small shard router. Real systems keep the map in a table, so tenants can move.

```csharp
public sealed class ShardMap
{
    private readonly IReadOnlyDictionary<int, string> _tenantToConnection;

    public ShardMap(IReadOnlyDictionary<int, string> map) => _tenantToConnection = map;

    public string ConnectionFor(int tenantId) =>
        _tenantToConnection.TryGetValue(tenantId, out var cs)
            ? cs
            : throw new InvalidOperationException($"No shard for tenant {tenantId}");
}
```

## Version notes

| Version | How it works there | What to say in the interview |
|---|---|---|
| SQL Server 2012 and later | Always On availability groups | Primary plus secondaries, sync or async |
| Azure SQL Database | Built-in copies; failover groups across regions | The platform handles most of it |
| Azure SQL Hyperscale | Large storage with read replicas | Try this before sharding |

## Interview questions

### Q1. What is the difference between replication and sharding?

**Say this first:** Replication copies the same data to more servers. Sharding splits different data across servers. Replication helps reads and safety. Sharding helps writes and size.

<details>
<summary>Deeper answer</summary>

Many large systems use both. Each shard has its own replicas. So one failed server does not lose a shard.

</details>

**Follow-ups:**
- Which would you do first?
- Does replication help write load?

**Avoid saying:** "Replication makes writes faster." All copies still apply every write.

### Q2. What is replication lag?

**Say this first:** It is the delay before a secondary has the latest write. A user may save and then not see the change.

<details>
<summary>Deeper answer</summary>

Fix it by reading from the primary right after a user's own write. Or read from the primary for screens that must be exact. Watch the lag as a metric.

</details>

**Follow-ups:**
- What is read-your-own-writes?
- Which reports can accept lag?

**Avoid saying:** "Lag cannot happen in the cloud." It can.

### Q3. Synchronous or asynchronous replication?

**Say this first:** Synchronous loses no committed data but adds delay to writes. Asynchronous is faster but can lose recent changes. I use synchronous nearby and asynchronous across regions.

<details>
<summary>Deeper answer</summary>

Two words help here. **RPO** is how much data you can afford to lose. **RTO** is how long you can afford to be down. The business chooses both, and they drive the design.

</details>

**Follow-ups:**
- What RPO did your system need?
- Who decides a manual failover?

**Avoid saying:** "We have backups, so no data can be lost." Data after the last backup can be lost.

### Q4. How do you choose a shard key?

**Say this first:** It should spread data and load evenly. Most queries should include it. It should rarely change.

<details>
<summary>Deeper answer</summary>

For a multi-company product, the tenant id is common. A date key is risky, because all new writes hit one shard. That busy shard is called a **hot shard**.

</details>

**Follow-ups:**
- What if one tenant is huge?
- How do you add a shard later?

**Avoid saying:** "Use any unique id." Then related rows land everywhere.

### Q5. What gets harder after sharding?

**Say this first:** Joins across shards, transactions across shards, global unique ids, and moving data. Reports need a separate store.

<details>
<summary>Deeper answer</summary>

Identity columns on each shard can give the same number twice. Use GUIDs, separate ranges or a central sequence. Avoid cross-shard transactions by keeping related data together.

</details>

**Follow-ups:**
- How would you build a report over all shards?
- What is resharding?

**Avoid saying:** "The database handles it all." Much of it moves into your app.

### Q6. Your database CPU is high. Do you shard?

**Say this first:** Not first. I find the costly queries and fix indexes. Then I cache, move reads to a replica or scale up.

<details>
<summary>Deeper answer</summary>

Sharding is hard to undo. Use Query Store to find the queries that use most CPU. Often a single missing index is the cause.

</details>

**Follow-ups:**
- How does Query Store help?
- When is sharding truly needed?

**Avoid saying:** "Move to NoSQL." That is not a fix for a bad query.

## Mistakes in real projects

- **Reading from a replica right after a write:** users think the save failed. Fix: read from the primary there.
- **Never testing failover:** it fails on the real day. Fix: run failover drills.
- **Connection code with no retry:** a failover causes errors. Fix: enable retry on transient errors.
- **Sharding too early:** high cost and no gain. Fix: measure first.
- **Treating replicas as backups:** a bad delete copies to all. Fix: keep real backups.

## Compare with

| | Replication | Sharding | Partitioning |
|---|---|---|---|
| Data per server | Full copy | Part | One server holds all parts |
| Helps | Reads, safety | Writes, size | Maintenance, some queries |

## Where I used this

- Did your app use a readable secondary? For which screens?
- What would you lose if the database failed now?
- Which table is largest, and how do you manage it?
- Have you done or watched a failover?

## Remember this

- Replication copies. Sharding splits.
- Async copies can lag.
- Fix queries before adding servers.
- Choose the shard key with great care.
- A replica is not a backup.
