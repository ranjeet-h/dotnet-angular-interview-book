# Databases at scale: CAP and consistency

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

When data lives on several servers, copies can disagree for a while. Network links between servers can also break. Then the system must either wait or answer with what it has. You need words to explain that choice.

## The idea in plain words

Two bank branches keep one account book each. The phone line between them breaks. A branch can refuse withdrawals until the line returns. Or it can pay out and fix mistakes later.

**CAP** says this about a system whose data is on several servers. When the network splits, you must choose between consistency and availability.

## How it works

The three letters:

- **Consistency:** every read sees the latest write.
- **Availability:** every request to a working server gets an answer.
- **Partition tolerance:** the system keeps working when servers cannot talk.

```mermaid
flowchart LR
    C1[Client] --> A[(Node A)]
    C2[Client] --> B[(Node B)]
    A -. network broken .- B
```

1. A network split is not optional. It happens sometimes.
2. During the split, node B cannot learn about writes on node A.
3. A **CP** choice: node B refuses or waits.
4. An **AP** choice: node B answers with older data.
5. After the network heals, the copies must be made equal again.

Without a split, you still trade speed against consistency. This idea is called **PACELC**. Waiting for other copies takes time.

**Strong consistency** means reads show the latest write. **Eventual consistency** means copies agree after some time, if writes stop.

Azure Cosmos DB offers five levels, from strongest to weakest:

| Level | Plain meaning |
|---|---|
| Strong | Always the latest write |
| Bounded staleness | Behind by at most a set amount |
| Session | You see your own writes |
| Consistent prefix | Writes appear in order |
| Eventual | Order and timing are not promised |

## Code you would write at work

Two users edit the same row. SQL Server's `rowversion` catches it. This is **optimistic concurrency**: allow both to read, and check at save time.

```csharp
public class Product
{
    public int Id { get; set; }
    public int Stock { get; set; }

    [Timestamp] // maps to a SQL Server rowversion column
    public byte[] RowVersion { get; set; } = default!;
}

try
{
    await db.SaveChangesAsync();
}
catch (DbUpdateConcurrencyException)
{
    // Someone else changed the row first. Reload and ask the user.
    return Conflict("The product changed. Please reload.");
}
```

The `catch` part belongs inside a controller action. In the database, one statement can also be safe.

```sql
-- Takes stock only if enough is left. Check that 1 row changed.
UPDATE Products
SET Stock = Stock - @qty
WHERE Id = @id AND Stock >= @qty;
```

## Version notes

| Version | How it works there | What to say in the interview |
|---|---|---|
| SQL Server, one server | ACID transactions and isolation levels | CAP is about distributed copies |
| Azure SQL with replicas | Primary is strong; readable replicas can lag | Say where you read from |
| Azure Cosmos DB | You pick one of five levels | Choose per need, and name the cost |

## Interview questions

### Q1. Explain the CAP theorem.

**Say this first:** In a distributed data system, a network split can happen. During a split you choose consistency or availability. You cannot fully have both then.

<details>
<summary>Deeper answer</summary>

"Pick two of three" is a common but loose summary. Partitions are not something you choose to have. The real choice is what to do while one lasts.

</details>

**Follow-ups:**
- Give a CP example and an AP example.
- What happens after the split ends?

**Avoid saying:** "SQL Server is CA." A single server is not the case CAP talks about.

### Q2. What is eventual consistency?

**Say this first:** Copies may differ for a short time, but they become the same later. A like count can work this way. A bank balance check usually should not.

<details>
<summary>Deeper answer</summary>

The delay is often small but has no fixed promise unless the system states one. Design the screen for it, for example "Your order is being processed".

</details>

**Follow-ups:**
- Where did your system accept old data?
- How do you resolve two conflicting writes?

**Avoid saying:** "It means data may be lost." Delay is not loss.

### Q3. CP or AP for seat booking?

**Say this first:** CP for the seat itself. Selling one seat twice is worse than a short error. The seat search page can be AP.

<details>
<summary>Deeper answer</summary>

Different parts of one product can choose differently. State the business harm of each failure, then choose.

</details>

**Follow-ups:**
- How do you stop double booking?
- What does the user see during a fault?

**Avoid saying:** "The whole system must be one type." Choose per feature.

### Q4. ACID consistency and CAP consistency: same thing?

**Say this first:** No. ACID consistency means a transaction keeps the database rules. CAP consistency means all copies show the latest write.

<details>
<summary>Deeper answer</summary>

ACID is atomicity, consistency, isolation and durability. Rules include keys and check constraints.

</details>

**Follow-ups:**
- What are the isolation levels?
- What is a dirty read?

**Avoid saying:** "They are the same word, so they are the same idea."

### Q5. How do you keep data right across two services?

**Say this first:** I avoid one big transaction across them. Each service saves its own data and sends a message. If a later step fails, I run a step that undoes the earlier one.

<details>
<summary>Deeper answer</summary>

This is the **saga** pattern. An **outbox table** saves the message in the same transaction as the data. A background job then sends it. Handlers must be idempotent.

</details>

**Follow-ups:**
- Why not two-phase commit?
- What does the user see in between?

**Avoid saying:** "A distributed transaction solves everything." It is slow and often not supported.

### Q6. Optimistic or pessimistic concurrency?

**Say this first:** Optimistic when clashes are rare, which is most web screens. Pessimistic when clashes are common and a retry is costly.

<details>
<summary>Deeper answer</summary>

Pessimistic means you lock the row, for example with `UPDLOCK` inside a short transaction. Never hold a lock while a user is thinking.

</details>

**Follow-ups:**
- How would an API return a clash?
- What is a deadlock?

**Avoid saying:** "Lock the table." It blocks everyone.

## Mistakes in real projects

- **Check then write as two steps:** two users pass the check. Fix: one conditional update.
- **Reading a lagging replica for a decision:** wrong answers. Fix: read the primary.
- **Sending a message and saving separately:** one can fail. Fix: use an outbox.
- **No plan for a clash:** the last save wins silently. Fix: use `rowversion`.

## Compare with

| Term | Question it answers |
|---|---|
| CAP | What do we do during a network split? |
| ACID | Is one transaction safe and complete? |
| Isolation level | What can parallel transactions see? |

## Where I used this

- Which screen in your app showed slightly old data?
- How did you stop two users overwriting each other?
- Where did you use a message between systems?
- What did you do when a step failed halfway?

## Remember this

- CAP is about behaviour during a network split.
- Choose per feature, using business harm.
- Eventual means "later the same", not "lost".
- Use `rowversion` or a conditional update for clashes.
