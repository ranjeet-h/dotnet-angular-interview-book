# Locks, blocking and deadlocks

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Every month-end, the finance team runs a big report. At the same time, the order screen freezes for all users. Nothing is broken, and CPU is low. The orders are waiting for the report to let go of its locks.

On another day, the logs show error 1205: "Transaction was deadlocked". Some orders fail at random. You need to know how locks work to explain and fix both problems.

## The idea in plain words

Think of a single-lane bridge on a ghat road.

- A car on the bridge holds a **lock** on it. Others must wait at the end.
- A line of cars waiting behind one slow truck is **blocking**. It clears when the truck crosses.
- Now picture two trucks that enter a narrow road from opposite ends. Each waits for the other to back out. Neither can move, ever. That is a **deadlock**.
- A traffic police officer comes, picks one truck and makes it reverse. SQL Server does the same. It picks a **deadlock victim** and cancels its transaction.

A **lock** is a mark SQL Server puts on a row, a page or a table. It stops two transactions from changing the same data in a wrong way.

**Blocking** means one session waits because another session holds a lock it needs.

A **deadlock** is a circle of waiting: A waits for B, and B waits for A. Nobody can finish, so SQL Server must stop one.

## How it works

1. **Every read and write asks for a lock.** Under the default READ COMMITTED level, a read takes a short shared lock. A write takes an exclusive lock and keeps it until the transaction ends.
2. **Locks have modes.** The mode decides who else can hold a lock on the same thing at the same time:

| Mode | Short name | Taken for | Works together with |
| --- | --- | --- | --- |
| Shared | S | Reading | Other S and U locks |
| Update | U | Reading a row you plan to change | S locks, but not another U |
| Exclusive | X | Insert, update, delete | Nothing |
| Intent (IS, IX, SIX) | I | A sign on the page and table that a row below is locked | Lets SQL Server check table locks quickly |
| Schema stability | Sch-S | Compiling and running queries | Everything except Sch-M |
| Schema modification | Sch-M | `ALTER TABLE`, index rebuild offline, `TRUNCATE` | Nothing |

3. **Locks have sizes.** SQL Server can lock a row, a page or the whole table. A row lock is called a KEY lock in an index, or a RID lock in a heap. A table lock is called an OBJECT lock.
4. **Lock escalation.** Holding many small locks uses memory. When one statement holds about 5,000 locks on one table, SQL Server tries to swap them for one table lock. This saves memory, but blocks everyone else on that table.
5. **Blocking.** If a lock is not free, the session waits. By default it waits forever. `SET LOCK_TIMEOUT 5000` makes it give up after 5 seconds with error 1222.
6. **Deadlock detection.** A background task called the **lock monitor** checks for circles of waiting, about every 5 seconds. When it finds one, it picks the victim that is cheapest to roll back. The victim gets error 1205. The other transaction carries on.

```mermaid
sequenceDiagram
    participant T1 as Transaction 1
    participant A as Accounts row 1
    participant B as Accounts row 2
    participant T2 as Transaction 2
    T1->>A: UPDATE row 1 (X lock taken)
    T2->>B: UPDATE row 2 (X lock taken)
    T1->>B: UPDATE row 2: waits for T2
    T2->>A: UPDATE row 1: waits for T1
    Note over T1,T2: Circle of waiting = deadlock
    Note over T2: Lock monitor picks T2 as victim, error 1205, rolled back
    T1->>B: lock granted, T1 commits
```

## Code you would write at work

Find who is blocking whom, right now. This works on SQL Server 2012 and later and on Azure SQL Database:

```sql
SELECT r.session_id, r.blocking_session_id, r.wait_type,
       r.wait_time AS wait_ms, t.text AS running_sql
FROM sys.dm_exec_requests AS r
CROSS APPLY sys.dm_exec_sql_text(r.sql_handle) AS t
WHERE r.blocking_session_id <> 0;   -- only sessions that are waiting on someone

-- The head blocker may be idle with an open transaction, so it is not in dm_exec_requests
SELECT session_id, login_name, host_name, program_name, open_transaction_count
FROM sys.dm_exec_sessions
WHERE open_transaction_count > 0;
```

Read recent deadlock graphs from the built-in `system_health` session. It runs by default on SQL Server 2012 and later. On Azure SQL Database, use the portal's monitoring or your own Extended Events session.

```sql
SELECT CAST(event_data AS XML) AS deadlock_graph   -- open the XML in SSMS to see the picture
FROM sys.fn_xe_file_target_read_file('system_health*.xel', NULL, NULL, NULL)
WHERE object_name = 'xml_deadlock_report';
```

Avoid the deadlock above by always touching rows in the same order:

```sql
-- Lock the lower AccountId first, whichever is "from" and whichever is "to"
UPDATE dbo.Accounts
SET Balance = Balance + CASE WHEN AccountId = @From THEN -@Amount ELSE @Amount END
WHERE AccountId IN (@From, @To);   -- one statement; it walks the index in key order
```

A safe "take the next job" query for a queue table. Several workers can run it at once:

```sql
WITH NextJob AS (
    SELECT TOP (1) JobId, Status
    FROM dbo.Jobs WITH (UPDLOCK, READPAST, ROWLOCK)  -- skip rows other workers have locked
    WHERE Status = 'Pending'
    ORDER BY JobId
)
UPDATE NextJob SET Status = 'Running'
OUTPUT inserted.JobId;
```

Retry a deadlock victim in C#. This works on .NET Framework 4.5 and later, and on modern .NET:

```csharp
for (int attempt = 1; ; attempt++)
{
    try
    {
        await _orderService.PlaceOrderAsync(order);  // runs its own transaction
        break;
    }
    catch (SqlException ex) when (ex.Number == 1205 && attempt < 3) // 1205 = deadlock victim
    {
        await Task.Delay(100 * attempt);  // short wait, then try the whole unit again
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2005 | RCSI and SNAPSHOT added, so readers can avoid shared locks. `READPAST`, `UPDLOCK` and other hints exist from earlier versions. | "Row versioning removes most reader-writer blocking." |
| SQL Server 2008 to 2012 | `ALTER TABLE ... SET (LOCK_ESCALATION = AUTO, TABLE or DISABLE)` added in 2008. Extended Events added in 2008. From 2012 the `system_health` session saves deadlock graphs to files by default. | "I read deadlock graphs from system_health. No extra trace is needed." |
| SQL Server 2014 to 2022 | Same locking model. Online index operations reduce Sch-M blocking, and 2014 added `WAIT_AT_LOW_PRIORITY` for them. Many teams turn on RCSI. | "On big tables we rebuild online so users are not blocked." |
| Azure SQL Database | RCSI on by default. **Optimized locking** is available: it holds fewer row locks for less time, and needs Accelerated Database Recovery. | "On Azure SQL Database, RCSI and optimized locking reduce blocking a lot." |
| SQL Server 2025 | Optimized locking also comes to SQL Server, with ADR turned on. Check the docs for your version and settings. | "Newer versions lock less, but deadlock-safe code is still our job." |
| .NET (all versions) | `SqlException.Number` 1205 for a deadlock victim, 1222 for a lock timeout. `SqlCommand.CommandTimeout` is 30 seconds by default. EF Core `EnableRetryOnFailure` retries transient errors. | "The app catches 1205 and retries the whole transaction." |

## Interview questions

### Q1. What is the difference between blocking and a deadlock?

**Say this first:** Blocking is one session waiting for another to release a lock. It ends by itself when the first one finishes. A deadlock is two or more sessions waiting for each other in a circle. It never ends by itself, so SQL Server kills one of them with error 1205.

<details>
<summary>Deeper answer</summary>

Blocking is normal for a few milliseconds. It becomes a problem when the blocker is slow, like a long report, or holds a transaction open while it waits for the app. A deadlock is detected by the lock monitor, which runs about every 5 seconds. It picks the victim with the lowest `DEADLOCK_PRIORITY`. If priorities are equal, it picks the one cheapest to roll back.

</details>

**Follow-ups:**
- Can you choose which session becomes the victim? (Yes, with `SET DEADLOCK_PRIORITY LOW`.)
- Can a single session deadlock? (Yes, with parallel threads inside one query, called an intra-query deadlock. It is rare.)

**Avoid saying:** "A deadlock is a long blocking." They are different. Blocking ends. A deadlock is a cycle.

### Q2. How do you find and fix a deadlock?

**Say this first:** I get the deadlock graph from the `system_health` Extended Events session. It shows both queries, the locks each one held and the locks each one wanted. Then I fix the cause: access order, a missing index, a long transaction or the isolation level.

<details>
<summary>Deeper answer</summary>

Common causes and fixes:

| Cause | Fix |
| --- | --- |
| Two procedures update tables in opposite order | Always update in the same order |
| A missing index makes an UPDATE scan and lock many rows | Add an index on the `WHERE` columns |
| Read-then-update under REPEATABLE READ or `HOLDLOCK` (a conversion deadlock) | Read with `UPDLOCK`, or use one atomic `UPDATE` |
| Long transactions | Keep transactions short; no API calls inside |
| Readers and writers deadlock | Turn on RCSI |

Then add a retry for error 1205 in the app. Retry is a safety net, not the fix.

</details>

**Follow-ups:**
- What is a conversion deadlock?
- How do you read a deadlock graph? (Ovals are processes, rectangles are resources. The X marks the victim.)

**Avoid saying:** "Add `NOLOCK` to stop deadlocks." It can stop some reader deadlocks, but it returns wrong data.

### Q3. What is the update (U) lock for?

**Say this first:** An update lock means "I am reading this row and I will change it soon". Only one session can hold a U lock on a row. So two sessions cannot both read with the plan to update, and the classic conversion deadlock is avoided.

<details>
<summary>Deeper answer</summary>

Without U locks: session A and session B both read a row with S locks and keep them. Both then want to change it to X. Each waits for the other's S lock to go away. Deadlock.

With `UPDLOCK`: A takes a U lock. B asks for a U lock and waits. A converts to X, updates, commits. Then B goes ahead. SQL Server takes U locks by itself while an `UPDATE` statement searches for rows. You add `WITH (UPDLOCK)` when you do a separate `SELECT` before an `UPDATE` in the same transaction.

</details>

**Follow-ups:**
- When would you add `HOLDLOCK` too? (To also stop new rows in the range, like SERIALIZABLE.)

**Avoid saying:** "U lock is the same as X lock." Readers with S locks can still read a row that has a U lock.

### Q4. What is lock escalation?

**Say this first:** Sometimes one statement holds many row or page locks on one table, about 5,000. Then SQL Server tries to replace them with one table lock. It saves memory. The downside is that the whole table becomes locked, so other users wait.

<details>
<summary>Deeper answer</summary>

Escalation also happens under memory pressure. A big `DELETE` or `UPDATE` of 100,000 rows will usually escalate and block the table. Fixes:

- Do the work in batches smaller than 5,000 rows:

```sql
WHILE 1 = 1
BEGIN
    DELETE TOP (4000) FROM dbo.Logs WHERE CreatedAt < '2026-01-01';
    IF @@ROWCOUNT = 0 BREAK;   -- stop when no rows are left
END;
```

- Add an index so the statement locks only the rows it needs.
- As a last step, `ALTER TABLE dbo.Logs SET (LOCK_ESCALATION = DISABLE);`. This uses more memory, so use it with care.

SQL Server escalates from rows or pages straight to the table (or to a partition when set to AUTO on a partitioned table). It never escalates rows to pages.

</details>

**Follow-ups:**
- How do you see current locks? (`sys.dm_tran_locks`.)

**Avoid saying:** "SQL Server escalates row locks to page locks." It escalates to the table, or the partition.

### Q5. What are the risks of NOLOCK?

**Say this first:** `NOLOCK` is the same as READ UNCOMMITTED. It reads data that may be rolled back later. It can also skip rows or read the same row twice while pages move. So totals in reports can be wrong.

<details>
<summary>Deeper answer</summary>

Problems:
- **Dirty reads:** you read an order that is rolled back a second later.
- **Missing or double rows:** a scan with `NOLOCK` can follow pages in their storage order. If a page splits during the scan, rows can move ahead of or behind the scan.
- **Error 601:** "Could not continue scan with NOLOCK due to data movement."
- It still takes a schema stability lock. So it still waits for an `ALTER TABLE`.

Better: turn on RCSI. Readers then do not wait for writers and still see only committed data.

</details>

**Follow-ups:**
- When is `NOLOCK` acceptable? (Rough counts on monitoring screens where small errors do not matter.)

**Avoid saying:** "NOLOCK means the query takes no locks at all." It still takes Sch-S.

### Q6. How do you troubleshoot a blocking problem in production?

**Say this first:** I query `sys.dm_exec_requests` to see who waits and the `blocking_session_id`. I follow the chain to the head blocker and see its SQL and whether it has an open transaction. Then I find why it holds locks so long.

<details>
<summary>Deeper answer</summary>

Steps:

1. Run the blocking query from the code section. Many DBAs use the free `sp_WhoIsActive` procedure.
2. Find the **head blocker**: the session that blocks others but is not blocked itself.
3. Check if it is "sleeping" with `open_transaction_count > 0`. That often means the app forgot to commit, or a timeout left the transaction open without `XACT_ABORT ON`.
4. Short term: ask the owner, or `KILL <session_id>` if the business agrees. The kill rolls back its work, which can take time.
5. Long term: shorter transactions, better indexes, RCSI, batching, and moving reports to a read replica.

For history, look at the blocked process report in Extended Events. It is off until you set the `blocked process threshold` option. Azure SQL Database also shows blocking in its monitoring tools.

</details>

**Follow-ups:**
- What wait type do you see for lock waits? (Types starting with `LCK_M_`, like `LCK_M_X`.)
- Would you move reports to a readable secondary? (Yes, with Always On or Azure SQL read replicas.)

**Avoid saying:** "I restart SQL Server." It drops every user and does not fix the cause.

### Q7. How should the application handle deadlocks?

**Say this first:** The app should catch error 1205 and retry the whole transaction a few times with a short wait. The retry must repeat all the steps, not just the last statement, because the victim's transaction was fully rolled back.

<details>
<summary>Deeper answer</summary>

Key points:
- The unit of retry is the whole business operation.
- The operation must be safe to repeat. For example, do not send an email before the retry point.
- Log each deadlock, so you can find and fix the cause.
- In EF Core, `EnableRetryOnFailure` sets up a retrying execution strategy. With an explicit transaction, wrap the whole unit in `CreateExecutionStrategy().ExecuteAsync(...)`.
- With Polly, you can write the same retry as a policy and reuse it.

</details>

**Follow-ups:**
- What does "idempotent" mean? (Running it twice has the same effect as running it once.)

**Avoid saying:** "Deadlocks are a database problem, the app does not care." The app must retry or show a clean error.

## Mistakes in real projects

1. **Opposite update order in two code paths.** One path updates `Orders` then `Stock`, another updates `Stock` then `Orders`. Fix: agree on one order for all code.
2. **Big `UPDATE` or `DELETE` in one statement during business hours.** Lock escalation blocks the table. Fix: batches of a few thousand rows, or run at night.
3. **Transactions open while calling an external API.** Locks are held for seconds. Fix: call the API before or after the transaction.
4. **`NOLOCK` added to every query.** Deadlocks drop, but reports are wrong. Fix: turn on RCSI and remove the hints.
5. **No index on a foreign key column.** A `DELETE` on the parent scans and locks the child table. Fix: index foreign key columns.

## Compare with

| | Database deadlock | C# thread deadlock |
| --- | --- | --- |
| What waits | Transactions waiting for row, page or table locks | Threads waiting for `lock` objects or `.Result` |
| Who detects it | SQL Server's lock monitor, about every 5 seconds | Nobody. The threads hang forever |
| What happens | One victim gets error 1205 and is rolled back | The app freezes |
| Fix | Same access order, short transactions, indexes, retry | Same lock order, `async` all the way, no `.Result` |

For thread deadlocks in C#, see [Threads, ThreadPool, lock, race conditions and deadlocks](../01-csharp/threads-threadpool-lock-race-conditions-and-deadlocks.md). For isolation levels, see [Transactions, ACID and isolation levels](transactions-acid-and-isolation-levels.md).

## Where I used this

- Did your team ever see error 1205 in the logs? Which tables were involved, and what was the fix?
- What happens in your app at month-end or during a big batch job? Do users see slow screens?
- Is RCSI on in your database? If not, what would it change?
- How does your app retry failed database calls today?

## Remember this

- Blocking ends by itself. A deadlock is a circle, and SQL Server kills a victim with error 1205.
- Lock modes: S for read, U for "read now, update soon", X for write. Intent locks mark the levels above.
- About 5,000 locks on one table can escalate to a table lock. Work in batches.
- Find deadlocks in `system_health`. Fix the order, indexes and transaction length. Then retry 1205 in the app.
- `NOLOCK` can return wrong data. Prefer RCSI.
