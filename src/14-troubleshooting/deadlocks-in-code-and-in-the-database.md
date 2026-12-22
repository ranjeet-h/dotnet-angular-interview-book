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

### Likely follow-up questions

- **"Blocking or deadlock?"** Blocking ends when the first transaction finishes. A deadlock never ends by itself.
- **"Can `NOLOCK` fix it?"** It can read data that is not committed. Do not use it as a fix.
- **"Which transaction becomes the victim?"** Usually the one that costs less to roll back.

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

## Remember this

- A deadlock is a circle of waiting.
- Same order, short time: that prevents most of them.
- SQL Server kills one victim with error 1205.
- C# `lock` deadlocks hang forever.
- Use `await`, not `.Result`.
