# Transactions, ACID and isolation levels

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A customer sends ₹5,000 from a savings account to a current account. The app takes ₹5,000 out of savings. Then the server crashes before it adds ₹5,000 to current. The money is gone from both places.

In another case, two users book the last seat on a bus at the same moment. Both see "1 seat left", and both get a ticket. A transaction and the right isolation level stop both problems.

## The idea in plain words

Think of a bank locker room.

- You and the bank officer both turn your keys. Either the locker opens fully, or it stays shut. There is no half-open locker. That is a **transaction**: all or nothing.
- While you are inside, the room is closed to others. How strictly the room is closed, and for how long, is the **isolation level**.
- A strict bank makes everyone else wait outside. That is safe, but the queue grows. A relaxed bank lets others in, but they might see your half-counted cash.

A **transaction** is a group of database steps that succeed together or fail together.

An **isolation level** decides how much one transaction can see of other transactions that are still running. Stricter levels are safer, but they cause more waiting.

## How it works

Every good transaction follows the four **ACID** rules:

| Letter | Meaning | In plain words | How SQL Server does it |
| --- | --- | --- | --- |
| A | Atomicity | All steps happen, or none do | It rolls back using the transaction log |
| C | Consistency | Data moves from one valid state to another | Constraints, foreign keys and triggers are checked |
| I | Isolation | Running transactions do not mess each other up | Locks or row versions |
| D | Durability | Once committed, the change survives a crash | **Write-ahead logging**: the log record reaches disk before the commit returns |

The steps in T-SQL:

1. `BEGIN TRANSACTION` starts it. `@@TRANCOUNT` becomes 1.
2. You run your `INSERT`, `UPDATE` and `DELETE` statements.
3. `COMMIT TRANSACTION` makes the changes permanent. Or `ROLLBACK TRANSACTION` undoes them all.
4. Without `BEGIN TRANSACTION`, each statement is its own transaction. This default is called **autocommit mode**.

Three problems can happen when transactions run at the same time:

- **Dirty read:** you read a change that another transaction has not committed yet. It may roll back later, so you read data that never existed.
- **Non-repeatable read:** you read a row twice in one transaction and get different values, because someone updated it in between.
- **Phantom read:** you run the same `WHERE` twice and get new rows the second time, because someone inserted them.

The isolation levels in SQL Server, from loose to strict:

| Isolation level | Dirty read | Non-repeatable read | Phantom read | How it works |
| --- | --- | --- | --- | --- |
| READ UNCOMMITTED (same as `NOLOCK`) | Possible | Possible | Possible | Reads take no shared locks |
| READ COMMITTED (the default) | No | Possible | Possible | Shared locks are released after each read |
| READ COMMITTED SNAPSHOT (RCSI) | No | Possible | Possible | Reads see the last committed version, as of the start of each statement |
| REPEATABLE READ | No | No | Possible | Shared locks are held until the transaction ends |
| SNAPSHOT | No | No | No | Reads see the data as of the start of the transaction |
| SERIALIZABLE | No | No | No | Range locks stop inserts into the range you read |

RCSI and SNAPSHOT use **row versioning**. SQL Server keeps old versions of changed rows, so readers do not wait for writers. The old versions live in tempdb, in an area called the **version store**.

```mermaid
sequenceDiagram
    participant A as Transaction A
    participant DB as Orders row (Status = New)
    participant B as Transaction B
    A->>DB: BEGIN TRAN, UPDATE Status = Paid (not committed)
    B->>DB: SELECT Status
    Note over B,DB: READ COMMITTED: B waits for A's lock
    Note over B,DB: RCSI or SNAPSHOT: B reads "New" at once, no wait
    Note over B,DB: READ UNCOMMITTED: B reads "Paid" (dirty)
    A->>DB: ROLLBACK
```

## Code you would write at work

A money transfer in T-SQL. It works on SQL Server 2012 and later because of `THROW`.

```sql
CREATE OR ALTER PROCEDURE dbo.TransferMoney
    @FromAccount INT, @ToAccount INT, @Amount DECIMAL(12,2)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;   -- any error, or a client timeout, rolls back everything

    BEGIN TRY
        BEGIN TRANSACTION;
        UPDATE dbo.Accounts SET Balance = Balance - @Amount
        WHERE AccountId = @FromAccount AND Balance >= @Amount;  -- check and change in one step

        IF @@ROWCOUNT = 0
            THROW 50001, 'Not enough balance.', 1;

        UPDATE dbo.Accounts SET Balance = Balance + @Amount
        WHERE AccountId = @ToAccount;
        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF XACT_STATE() <> 0 ROLLBACK TRANSACTION;  -- roll back only if a transaction is open
        THROW;
    END CATCH
END;
```

The same with ADO.NET. This works on .NET Framework 4.x and modern .NET:

```csharp
using (var conn = new SqlConnection(connectionString))
{
    conn.Open();
    using (var tx = conn.BeginTransaction(IsolationLevel.ReadCommitted))
    {
        try
        {
            // Every command must be given the transaction, or it throws.
            // Parameters are left out here to keep the example short.
            new SqlCommand("UPDATE ... WHERE AccountId = @from", conn, tx).ExecuteNonQuery();
            new SqlCommand("UPDATE ... WHERE AccountId = @to", conn, tx).ExecuteNonQuery();
            tx.Commit();
        }
        catch
        {
            tx.Rollback();
            throw;
        }
    }
}
```

With EF Core, one `SaveChanges` is already one transaction. Use an explicit transaction only when you need several `SaveChanges` calls or raw SQL in one unit:

```csharp
// EF Core 3.0 and later
await using var tx = await db.Database.BeginTransactionAsync();
db.Orders.Add(order);
await db.SaveChangesAsync();                 // the order gets its Id here
db.Payments.Add(new Payment { OrderId = order.Id, Amount = order.Total });
await db.SaveChangesAsync();
await tx.CommitAsync();                      // if this line is never reached, disposal rolls back
```

`TransactionScope` with async code on .NET Framework 4.5.1 and later:

```csharp
var options = new TransactionOptions { IsolationLevel = IsolationLevel.ReadCommitted }; // default is Serializable
using (var scope = new TransactionScope(TransactionScopeOption.Required, options,
                                        TransactionScopeAsyncFlowOption.Enabled)) // needed with await
{
    await _orderRepository.AddAsync(order);
    await _stockRepository.ReduceAsync(order.ProductId, order.Quantity);
    scope.Complete();   // no Complete() = rollback when the scope is disposed
}
```

Turning on row versioning for a database:

```sql
-- RCSI: readers stop waiting for writers under the default level (needs no other open sessions)
ALTER DATABASE SalesDb SET READ_COMMITTED_SNAPSHOT ON WITH ROLLBACK IMMEDIATE;
-- Allow SNAPSHOT for sessions that ask for it with SET TRANSACTION ISOLATION LEVEL SNAPSHOT
ALTER DATABASE SalesDb SET ALLOW_SNAPSHOT_ISOLATION ON;
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2000 | Four locking isolation levels. `@@ERROR` checks after each statement. | "Old code checks @@ERROR after every statement. New code uses TRY...CATCH." |
| SQL Server 2005 to 2008 R2 | `TRY...CATCH`, `XACT_STATE()`, SNAPSHOT and RCSI added in 2005. | "Row versioning has been there since 2005." |
| SQL Server 2012 to 2017 | `THROW` (2012). Delayed durability (2014) lets a commit return before the log reaches disk, for speed, if you accept some data loss on a crash. | "I would use delayed durability only for data we can lose, like some logs." |
| SQL Server 2019 and later | **Accelerated Database Recovery (ADR)** makes rollback and crash recovery fast, even for very long transactions. With ADR on, row versions are kept in the user database. | "ADR makes a big rollback almost instant instead of taking hours." |
| Azure SQL Database | RCSI is on by default for new databases. ADR is always on. | "On Azure SQL Database, readers do not block writers by default, because RCSI is on." |
| .NET Framework 4.x | `SqlTransaction`, `TransactionScope` (default isolation Serializable, default timeout 1 minute). Async flow needs 4.5.1+. Two open connections in one scope can promote to a distributed transaction with MSDTC. EF6 added `Database.BeginTransaction`. | "We set ReadCommitted on TransactionScope, because the default Serializable caused blocking." |
| .NET Core and .NET 5 to 10 | Same `SqlTransaction` and `TransactionScope`. Distributed transactions came back in .NET 7, on Windows only. Check the docs for your version. EF Core: each `SaveChanges` is a transaction. | "In EF Core I rarely need an explicit transaction. SaveChanges already wraps one." |

## Interview questions

### Q1. What is a transaction, and what does ACID mean?

**Say this first:** A transaction is a group of steps that all succeed or all fail. ACID means Atomicity, Consistency, Isolation and Durability. Together they make sure data stays correct, even with many users and crashes.

<details>
<summary>Deeper answer</summary>

- **Atomicity:** the transfer takes money from one account and adds it to the other, or does nothing.
- **Consistency:** a foreign key or a `CHECK (Balance >= 0)` is never broken after commit.
- **Isolation:** another user does not see the half-done transfer.
- **Durability:** after `COMMIT` returns, a power cut does not lose the change. SQL Server writes the log record to disk first. On restart, it replays committed work from the log and undoes uncommitted work.

</details>

**Follow-ups:**
- Which part of SQL Server gives durability? (The transaction log.)
- What is autocommit mode?

**Avoid saying:** "Consistency means all servers have the same data." That is consistency in distributed systems. In ACID, it means the data follows its rules.

### Q2. What are the isolation levels in SQL Server, and which is the default?

**Say this first:** READ UNCOMMITTED, READ COMMITTED, REPEATABLE READ, SERIALIZABLE and SNAPSHOT. There is also READ COMMITTED SNAPSHOT, a database setting. The default is READ COMMITTED. On Azure SQL Database, RCSI is on by default.

<details>
<summary>Deeper answer</summary>

Pick by what you must prevent:

- Reports where small errors are fine: READ UNCOMMITTED, but RCSI is safer.
- Normal OLTP work: READ COMMITTED, ideally with RCSI.
- You must read the same row twice and get the same value: REPEATABLE READ.
- No new rows may appear in a range you read, like a booking check: SERIALIZABLE.
- A consistent view of many tables for a long report, without blocking writers: SNAPSHOT.

```sql
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;  -- for this session, from now on
BEGIN TRAN;
-- ...
COMMIT;
```

</details>

**Follow-ups:**
- What is the difference between non-repeatable read and phantom read?
- What is the difference between SNAPSHOT and RCSI?

**Avoid saying:** "The default is SERIALIZABLE." That is the default of `TransactionScope` in .NET, not of SQL Server.

### Q3. What is the difference between RCSI and SNAPSHOT isolation?

**Say this first:** Both read old committed versions of rows instead of waiting for locks. RCSI gives each statement a fresh view, from when that statement started. SNAPSHOT gives the whole transaction one view, from when the transaction started.

<details>
<summary>Deeper answer</summary>

| | RCSI | SNAPSHOT |
| --- | --- | --- |
| Turn on | `READ_COMMITTED_SNAPSHOT ON`. It changes how the default level works for all sessions. | `ALLOW_SNAPSHOT_ISOLATION ON`. Each session must ask for it. |
| View of data | As of the start of each statement | As of the start of the transaction |
| Non-repeatable reads | Possible | Prevented |
| Update conflicts | No, writers still use locks | Yes. If another transaction changed the row after your snapshot started, your update fails with error 3960 |
| Code changes needed | Usually none | Yes, handle error 3960 and retry |

Both use tempdb (or the user database, with ADR) for the version store. Watch tempdb size when you turn them on.

</details>

**Follow-ups:**
- Do writers still block writers under RCSI? (Yes.)
- What is error 3960?

**Avoid saying:** "RCSI means no locks at all." Writers still take exclusive locks.

### Q4. What happens with nested transactions in SQL Server?

**Say this first:** SQL Server does not really nest transactions. An inner `BEGIN TRAN` only adds 1 to `@@TRANCOUNT`. An inner `COMMIT` only subtracts 1. A `ROLLBACK` anywhere rolls back everything to the outermost `BEGIN TRAN`.

<details>
<summary>Deeper answer</summary>

```sql
BEGIN TRAN;                -- @@TRANCOUNT = 1
INSERT INTO dbo.Logs VALUES ('outer');
    BEGIN TRAN;            -- @@TRANCOUNT = 2
    INSERT INTO dbo.Logs VALUES ('inner');
    COMMIT;                -- @@TRANCOUNT = 1, nothing is saved yet
ROLLBACK;                  -- @@TRANCOUNT = 0, BOTH inserts are undone
```

To undo only part of the work, use a **savepoint**:

```sql
BEGIN TRAN;
INSERT INTO dbo.Logs VALUES ('keep me');
SAVE TRANSACTION BeforeRisky;
INSERT INTO dbo.Logs VALUES ('undo me');
ROLLBACK TRANSACTION BeforeRisky;   -- undoes only the second insert
COMMIT;                             -- 'keep me' is saved
```

</details>

**Follow-ups:**
- What does `@@TRANCOUNT` show?
- What happens if a procedure ends with a different `@@TRANCOUNT` than it started with? (Error 266.)

**Avoid saying:** "The inner COMMIT saves the inner work." Only the outermost COMMIT saves.

### Q5. Why do we use SET XACT_ABORT ON?

**Say this first:** Without it, some errors stop only the failing statement, and the transaction stays open. Then a later `COMMIT` can save half the work. With `XACT_ABORT ON`, any run-time error rolls back the whole transaction.

<details>
<summary>Deeper answer</summary>

Example without `XACT_ABORT`: the first insert works, the second breaks a foreign key, and the third runs anyway. `COMMIT` then saves the first and third inserts. With `XACT_ABORT ON`, the foreign key error rolls back all of it.

It also helps with **client timeouts**. When ADO.NET hits `CommandTimeout`, it asks SQL Server to stop the batch. Without `XACT_ABORT`, the transaction can stay open on the connection and hold locks. With it, SQL Server rolls the transaction back.

Best practice in every procedure that writes: `SET XACT_ABORT ON` plus `TRY...CATCH` with `IF XACT_STATE() <> 0 ROLLBACK`.

</details>

**Follow-ups:**
- What does `XACT_STATE()` return? (1 = open and can commit, -1 = open but must roll back, 0 = none.)

**Avoid saying:** "TRY...CATCH alone is enough." It catches the error, but you still must roll back.

### Q6. What is a lost update, and how do you prevent it?

**Say this first:** Two users read the same row, both change it, and the second save overwrites the first. READ COMMITTED does not stop this. I prevent it with optimistic concurrency using a `rowversion` column, or by doing the read and update in one statement.

<details>
<summary>Deeper answer</summary>

Three fixes:

1. **One atomic statement:** `UPDATE Seats SET Booked = 1 WHERE SeatId = @id AND Booked = 0;` then check `@@ROWCOUNT`. Only one user can win.
2. **Optimistic concurrency:** add a `rowversion` column. The update has `WHERE Id = @id AND RowVer = @oldRowVer`. If 0 rows change, someone else saved first. EF6 and EF Core support this with `[Timestamp]` and throw a concurrency exception.
3. **Pessimistic lock:** `SELECT ... WITH (UPDLOCK, HOLDLOCK)` inside a transaction. Others wait. Use for short work only.

</details>

**Follow-ups:**
- What exception does EF Core throw? (`DbUpdateConcurrencyException`.)
- When would you pick pessimistic locking?

**Avoid saying:** "Use SERIALIZABLE everywhere." It works but causes heavy blocking and deadlocks.

### Q7. What should you know about TransactionScope?

**Say this first:** `TransactionScope` makes a block of .NET code transactional, and connections opened inside it join the transaction. Its default isolation level is Serializable, which can cause blocking. With async code I must pass `TransactionScopeAsyncFlowOption.Enabled`.

<details>
<summary>Deeper answer</summary>

Points to know:
- Call `scope.Complete()` at the end. If you do not, disposing the scope rolls back.
- Default timeout is 1 minute.
- If two connections are open at the same time inside one scope, the transaction can be promoted to a **distributed transaction**. That needs MSDTC, the Windows service that coordinates transactions across resources.
- Modern .NET supports distributed transactions only on Windows, from .NET 7.
- For a single database, a plain `SqlTransaction` or EF's `BeginTransaction` is simpler.

</details>

**Follow-ups:**
- What is MSDTC?
- What happens if an exception is thrown inside the scope? (`Complete` is never called, so it rolls back.)

**Avoid saying:** "TransactionScope uses READ COMMITTED by default." It uses Serializable.

### Q8. Does EF save changes in a transaction?

**Say this first:** Yes. Both EF6 and EF Core wrap each `SaveChanges` call in a transaction, if no transaction is already open. So all inserts, updates and deletes in one `SaveChanges` succeed or fail together.

<details>
<summary>Deeper answer</summary>

You need an explicit transaction in two cases. One unit of work has several `SaveChanges` calls. Or it mixes EF with raw SQL or Dapper on the same connection. In EF Core, if you use a retrying execution strategy (`EnableRetryOnFailure`), wrap the transaction in `db.Database.CreateExecutionStrategy().ExecuteAsync(...)`. That way the whole unit is retried, not one part of it.

</details>

**Follow-ups:**
- How do you share one transaction between EF Core and Dapper? (Use the same `DbConnection`, and pass `GetDbTransaction()` to Dapper.)

**Avoid saying:** "EF commits after each entity." It commits once per `SaveChanges`.

### Q9. What is MERGE, and is it safe for upserts?

**Say this first:** `MERGE` compares a source with a target table. In one statement it can insert, update and delete. Under load, two sessions can still both insert, so I add `HOLDLOCK`.

<details>
<summary>Deeper answer</summary>

```sql
MERGE dbo.Customers WITH (HOLDLOCK) AS t          -- locks the key range until commit
USING (SELECT @Email AS Email, @Name AS Name) AS s
    ON t.Email = s.Email
WHEN MATCHED THEN
    UPDATE SET t.Name = s.Name
WHEN NOT MATCHED THEN
    INSERT (Email, Name) VALUES (s.Email, s.Name);  -- MERGE must end with a semicolon
```

Two things to know:

- If two source rows match one target row, `MERGE` raises an error. Remove duplicates from the source first.
- `MERGE` has had several reported bugs over the years. Many teams write a separate `UPDATE` and `INSERT` inside a transaction instead.

</details>

**Follow-ups:**
- How else can you upsert? (`UPDATE` with `UPDLOCK, SERIALIZABLE`, then `INSERT` if `@@ROWCOUNT = 0`.)

**Avoid saying:** "MERGE is atomic, so it needs no locking hint." One statement still allows a race between sessions.

## Mistakes in real projects

1. **No `XACT_ABORT ON`.** A timeout leaves a transaction open, and locks stay until the connection closes. Fix: `SET XACT_ABORT ON` in every procedure that writes.
2. **Long transactions.** The code calls an external API or waits for a user inside a transaction. Other users are blocked. Fix: do slow work before or after the transaction, keep it short.
3. **`NOLOCK` everywhere "for speed".** Reports show missing or doubled rows. Fix: turn on RCSI, and remove the hints.
4. **`TransactionScope` with its default Serializable.** Deadlocks appear under load. Fix: set `IsolationLevel.ReadCommitted` in `TransactionOptions`.
5. **Check-then-update in two statements.** Two users both pass the check. Fix: one atomic `UPDATE ... WHERE` with `@@ROWCOUNT`, or optimistic concurrency.

## Compare with

| | Pessimistic concurrency | Optimistic concurrency |
| --- | --- | --- |
| Idea | Lock the row first, so others wait | Do not lock, check for changes when saving |
| Tools | Locks, `UPDLOCK`, REPEATABLE READ, SERIALIZABLE | `rowversion` column, `[Timestamp]` in EF |
| Good when | Conflicts are frequent and work is short | Conflicts are rare, like most web forms |
| Cost | Blocking and deadlocks | Users sometimes must retry |

## Where I used this

- Where in your project do you use explicit transactions? Why not just `SaveChanges`?
- Did you ever see half-saved data after an error? What was missing?
- Which isolation level does your database use? Is RCSI on?
- How does your app handle two users editing the same record?

## Remember this

- ACID: all or nothing, valid data, no interference, survives crashes.
- Default level: READ COMMITTED. Azure SQL Database turns on RCSI by default.
- Inner `COMMIT` only lowers `@@TRANCOUNT`. Any `ROLLBACK` undoes everything. Use savepoints for partial undo.
- Always `SET XACT_ABORT ON` with `TRY...CATCH` in procedures that write.
- `TransactionScope` defaults to Serializable. With `await`, pass `TransactionScopeAsyncFlowOption.Enabled`.
