# Deadlocks in code and in the database

> Type: D · Level: Senior · Asked in: backend, full stack · Checked on: 2026-12-22

A **deadlock** happens when two workers each hold something the other needs. Neither can move. Interviewers ask about both C# and SQL Server.

## Ask first

- Is the app frozen, or do you see error 1205 from SQL Server?
- Does it happen every time, or only under load?
- Which two actions run at the same moment?
- Is it .NET Framework with `.Result` calls?

## The key decision

**Make every worker take resources in the same order.** Then no circle can form. Keep the time you hold them short.

Think of two cars at a narrow bridge from opposite sides. Each waits for the other to reverse.

## Big picture diagram

```mermaid
flowchart LR
    T1[Transaction 1] -->|holds| A[Accounts row]
    T1 -->|waits for| O[Orders row]
    T2[Transaction 2] -->|holds| O
    T2 -->|waits for| A
```

## Choices and trade-offs

| Fix | Where | Trade-off |
|---|---|---|
| Same lock order | C# and SQL | Needs a team rule |
| Short transactions | SQL | May need to split work |
| A better index | SQL | Locks fewer rows; costs some write speed |
| Read committed snapshot | SQL Server | Uses tempdb for row versions |
| Retry the failed transaction | SQL | The code must be safe to repeat |
| `await` all the way | C# | Changes the call chain |

## Deep dive

### Deadlock in SQL Server

SQL Server finds the circle by itself. It picks one transaction as the **victim**, rolls it back and returns error 1205. The other one continues.

```sql
-- Session 1
BEGIN TRAN;
UPDATE Accounts SET Balance = Balance - 100 WHERE Id = 1;
UPDATE Accounts SET Balance = Balance + 100 WHERE Id = 2;  -- waits
COMMIT;

-- Session 2 takes the rows in the opposite order
BEGIN TRAN;
UPDATE Accounts SET Balance = Balance - 50 WHERE Id = 2;
UPDATE Accounts SET Balance = Balance + 50 WHERE Id = 1;   -- circle
COMMIT;
```

The fix is to update the lower `Id` first in both cases.

To investigate, read the **deadlock graph**. The built-in `system_health` Extended Events session records recent ones. See [Locks, blocking and deadlocks](../06-data/locks-blocking-and-deadlocks.md).

### Deadlock with `lock` in C#

```csharp
// Both transfers lock the lower account first, so no circle can form.
var first = from.Id < to.Id ? from : to;
var second = from.Id < to.Id ? to : from;
lock (first.Sync)
lock (second.Sync)
{
    from.Balance -= amount;
    to.Balance += amount;
}
```

SQL Server detects its own deadlocks. The .NET runtime does not. A `lock` deadlock just hangs.

### Deadlock with async code

In classic ASP.NET, WinForms and WPF, calling `.Result` can deadlock. The blocked thread holds the context. The code after `await` needs that same context.

ASP.NET Core has no such context, so this deadlock does not happen there. Blocking is still bad, because it can starve the thread pool. See [Async pitfalls](../01-csharp/async-pitfalls-deadlocks-async-void-configureawait-cancellation.md).

### Reading recent deadlocks on SQL Server

```sql
-- SQL Server or Managed Instance: deadlock reports kept by system_health
SELECT CAST(event_data AS xml) AS deadlock_report
FROM sys.fn_xe_file_target_read_file('system_health*.xel', NULL, NULL, NULL)
WHERE object_name = 'xml_deadlock_report';
```

Azure SQL Database needs a different setup. In the report, look for the two statements, the locked objects and the victim.

### Lock the rows you will update

A common deadlock: two sessions read a row, then both try to update it.

```sql
BEGIN TRAN;
-- UPDLOCK: only one session can hold this "I plan to update" lock.
SELECT Stock FROM dbo.Products WITH (UPDLOCK) WHERE Id = @id;
UPDATE dbo.Products SET Stock = Stock - @qty WHERE Id = @id AND Stock >= @qty;
COMMIT;
```

Often one `UPDATE` with the check in its `WHERE` is enough, with no `SELECT` first.

### Retry the victim

```csharp
public async Task RunWithRetryAsync(Func<Task> work)
{
    for (var attempt = 1; ; attempt++)
    {
        try { await work(); return; }   // work opens its own transaction
        catch (SqlException ex) when (ex.Number == 1205 && attempt < 3)
        {
            await Task.Delay(100 * attempt);
        }
    }
}
```

With EF Core, use a new `DbContext` for each attempt. The old one still tracks the failed changes.

### Read committed snapshot

```sql
ALTER DATABASE Shop SET READ_COMMITTED_SNAPSHOT ON;
```

Readers then see the last committed version and do not block writers. It does not stop two writers from deadlocking. Test before turning it on for an old application. Azure SQL Database has it on by default.

### Locking across `await`

C# does not allow `await` inside `lock`. Use a `SemaphoreSlim`.

```csharp
await _gate.WaitAsync();
try { await _repository.SaveAsync(item); }
finally { _gate.Release(); }
```

`SemaphoreSlim` is not re-entrant. Taking it twice in the same flow hangs.

## What can fail

- Retrying a payment twice because the retry is not safe to repeat.
- Long transactions that call an outside API while holding locks.
- A missing index that makes an update lock many rows.

## Good vs average answer

| Average answer | Good answer |
|---|---|
| "I will add `NOLOCK`." | "I read the deadlock graph to see both queries." |
| "I will restart SQL Server." | "I fix the lock order and shorten the transaction." |
| "I will retry." | "I retry only after making the operation safe to repeat." |

## Interview questions

### Q1. What is a deadlock?

**Say this first:** Two workers each hold what the other needs, so both wait forever.

<details>
<summary>Deeper answer</summary>

Four conditions hold together: exclusive use, hold and wait, no forced release, and a circle. Break any one, usually the circle.

</details>

**Follow-ups:**
- How is it different from blocking?

### Q2. What does SQL Server do with a deadlock?

**Say this first:** It detects the circle, kills one transaction as victim and returns error 1205.

<details>
<summary>Deeper answer</summary>

It usually picks the one cheaper to roll back. `SET DEADLOCK_PRIORITY LOW` offers a session, such as a report, as the victim.

</details>

**Follow-ups:**
- Would you retry it?

### Q3. How do you prevent database deadlocks?

**Say this first:** Touch tables and rows in one order, keep transactions short and index the update filters.

<details>
<summary>Deeper answer</summary>

Do not call outside services or wait for users inside a transaction. A missing index makes an update read and lock many rows.

</details>

**Follow-ups:**
- Why does an index help?

### Q4. Why does `.Result` deadlock in classic ASP.NET?

**Say this first:** The thread blocks while holding the request context. The code after `await` needs that context to finish.

<details>
<summary>Deeper answer</summary>

Use `await` all the way up. In library code, `ConfigureAwait(false)` avoids asking for the context.

</details>

**Follow-ups:**
- Why not in ASP.NET Core?

**Avoid saying:** "Add `Task.Run` and it is fixed." It hides the problem and uses more threads.

### Q5. How do you find a `lock` deadlock in .NET?

**Say this first:** The requests hang with low CPU. I take a dump and look at thread stacks and lock owners.

<details>
<summary>Deeper answer</summary>

In Visual Studio, the Parallel Stacks view shows waiting threads. In `dotnet-dump analyze`, `syncblk` shows which thread owns each monitor lock.

</details>

**Follow-ups:**
- What does `Monitor.TryEnter` with a timeout give you?

### Q6. What should you never lock on?

**Say this first:** `this`, a `Type` or a string. Other code can lock the same object.

<details>
<summary>Deeper answer</summary>

Use a private readonly object. .NET 9 also has a `Lock` type for this.

</details>

**Follow-ups:**
- Can `lock` work across two servers?

### Q7. A deadlock appears only in one stored procedure that reads and then updates. Why?

**Say this first:** Two sessions read with shared locks and both try to upgrade. Neither can.

<details>
<summary>Deeper answer</summary>

This happens under `REPEATABLE READ` or `SERIALIZABLE`, where read locks are held until commit. Take `UPDLOCK` on the first read, or do the check inside one `UPDATE`. .NET's `TransactionScope` uses `Serializable` by default, which surprises many teams.

```csharp
// Set the level on purpose, and let the scope flow across await.
var options = new TransactionOptions { IsolationLevel = IsolationLevel.ReadCommitted };
using (var scope = new TransactionScope(TransactionScopeOption.Required, options,
           TransactionScopeAsyncFlowOption.Enabled))
{
    await repository.TransferAsync(fromId, toId, amount);
    scope.Complete();
}
```

</details>

**Follow-ups:**
- What happens if you do not call `Complete`?

## Common mistakes

- Updating tables in a different order in two stored procedures.
- Holding a transaction open while calling a payment service.
- Using a higher isolation level than the task needs.
- Retrying only the failed statement, not the whole transaction.

## Remember this

- A deadlock is a circle of waiting.
- Same order, short time: that prevents most of them.
- SQL Server kills one victim with error 1205.
- C# `lock` deadlocks hang forever.
- Use `await`, not `.Result`.
