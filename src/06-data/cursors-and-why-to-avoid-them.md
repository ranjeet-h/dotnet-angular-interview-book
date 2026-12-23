# Cursors and why to avoid them

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A month-end job must give every employee in the Sales team a 10% raise. A developer writes a cursor. It reads one employee, updates that one row, then reads the next. With 500 rows it takes a second. With 5 lakh rows it runs for an hour and blocks other users.

One `UPDATE` statement does the same work in a few seconds. Interviewers ask about cursors to check one thing. Do you think in rows, one by one, or in sets?

## The idea in plain words

Think of a bank with a token system. A cursor is like the clerk calling token 1, serving that person fully, then calling token 2. Every token has the same overhead: call out, walk up, check papers.

A set-based query is like a bulk instruction: "Credit interest to every savings account today." The bank's system does it in one go.

A **cursor** is a database object that lets you walk through the rows of a query one row at a time. **Set-based** code works on all matching rows in one statement.

## How it works

A T-SQL cursor always has the same six steps.

1. **DECLARE** the cursor with a `SELECT` query.
2. **OPEN** it. SQL Server runs the query and gets ready to give rows.
3. **FETCH NEXT** reads one row into variables.
4. **Loop** while `@@FETCH_STATUS = 0`. This means the last fetch found a row. `-1` means no more rows. `-2` means the row was deleted after the cursor opened.
5. **CLOSE** the cursor. This frees the current result set and its locks.
6. **DEALLOCATE** it. This removes the cursor definition.

Cursors have options that change their cost:

| Option | What it means |
| --- | --- |
| `LOCAL` / `GLOBAL` | `LOCAL` is visible only in this batch or procedure. `GLOBAL` is visible to the whole connection. |
| `FORWARD_ONLY` / `SCROLL` | Move only forward, or move in any direction (`FETCH PRIOR`, `FETCH ABSOLUTE`). |
| `STATIC` | Copies the result into `tempdb`. You do not see later changes. |
| `KEYSET` | Saves only the keys in `tempdb`. You see updates to those rows, but not new rows. |
| `DYNAMIC` | Sees all changes while you loop. The most costly type. |
| `FAST_FORWARD` | Forward-only and read-only, with extra speed tuning. The best choice when you must use a cursor. |

```mermaid
flowchart LR
    D[DECLARE] --> O[OPEN] --> F[FETCH NEXT]
    F --> C{"@@FETCH_STATUS = 0?"}
    C -->|Yes| W[Work on one row] --> F
    C -->|No| CL[CLOSE] --> DE[DEALLOCATE]
```

Why is a cursor slow? Each loop runs a separate statement. Each statement has its own overhead: locks, logging and plan work. A set-based statement pays that overhead once for all rows.

## Code you would write at work

The cursor way (slow). This works on all SQL Server versions:

```sql
DECLARE @EmployeeId INT;

DECLARE raise_cursor CURSOR LOCAL FAST_FORWARD FOR   -- LOCAL FAST_FORWARD: the cheapest cursor type
    SELECT EmployeeId FROM dbo.Employees WHERE Dept = 'Sales';

OPEN raise_cursor;
FETCH NEXT FROM raise_cursor INTO @EmployeeId;

WHILE @@FETCH_STATUS = 0
BEGIN
    UPDATE dbo.Employees SET Salary = Salary * 1.10 WHERE EmployeeId = @EmployeeId; -- one row per loop
    FETCH NEXT FROM raise_cursor INTO @EmployeeId;
END;

CLOSE raise_cursor;
DEALLOCATE raise_cursor;  -- forget this and the name stays taken in a GLOBAL cursor
```

The set-based way (fast). One statement does all rows:

```sql
UPDATE dbo.Employees
SET Salary = Salary * 1.10
WHERE Dept = 'Sales';
```

Many cursors exist because the logic looks "per row". Most of them become a join. Here each employee's bonus depends on their own sales:

```sql
UPDATE e
SET e.Bonus = s.TotalSales * 0.02            -- each row gets its own value from the join
FROM dbo.Employees e
JOIN (SELECT EmployeeId, SUM(Amount) AS TotalSales
      FROM dbo.Sales
      WHERE SaleDate >= '2026-11-01' AND SaleDate < '2026-12-01'
      GROUP BY EmployeeId) s
  ON s.EmployeeId = e.EmployeeId;
```

A loop that is fine: deleting old rows in small batches. Each batch is a set, so it stays fast. Small batches keep locks short and the log small:

```sql
DECLARE @Batch INT = 5000;
WHILE 1 = 1
BEGIN
    DELETE TOP (@Batch) FROM dbo.AuditLog
    WHERE CreatedAt < DATEADD(YEAR, -2, SYSUTCDATETIME());

    IF @@ROWCOUNT < @Batch BREAK;   -- last batch done
END;
```

The same mistake happens in C#. This loop is an "app-side cursor". It sends one `UPDATE` per row:

```csharp
// Slow: loads every row, then one UPDATE per row on SaveChanges
foreach (var e in db.Employees.Where(e => e.Dept == "Sales"))
    e.Salary *= 1.10m;
await db.SaveChangesAsync();

// EF Core 7 and later: one UPDATE statement, no rows loaded
await db.Employees
    .Where(e => e.Dept == "Sales")
    .ExecuteUpdateAsync(s => s.SetProperty(e => e.Salary, e => e.Salary * 1.10m));
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2000 to 2008 R2 | Cursor syntax is the same as today. Running totals had no good set-based option, so some teams used cursors for them. | "In old versions, a cursor was sometimes the fastest way to do running totals." |
| SQL Server 2012 | Window frames arrive: `SUM(...) OVER (ORDER BY ... ROWS UNBOUNDED PRECEDING)`. Running totals no longer need a cursor. `LAG` and `LEAD` arrive too. | "Since 2012 I use window functions for running totals and previous-row logic." |
| SQL Server 2017 | `STRING_AGG` arrives. It joins values into one string, like a comma list. | "I replaced a cursor that built a comma list with `STRING_AGG`." |
| SQL Server 2022 and Azure SQL | Cursors still work the same way. `GENERATE_SERIES` arrives and builds a list of numbers without a loop. | "New features keep removing reasons to loop." |
| EF6 and EF Core 6 and older | No bulk update in the box. `foreach` plus `SaveChanges` sends one statement per row. | "In EF6 we used a stored procedure or raw SQL for bulk updates." |
| EF Core 7 and later | `ExecuteUpdate` and `ExecuteDelete` send one set-based statement. | "Since EF Core 7, I use `ExecuteUpdateAsync` instead of a loop." |

## Interview questions

### Q1. What is a cursor in SQL Server?

**Say this first:** A cursor lets you go through the rows of a query one by one. You declare it, open it, fetch rows in a loop, then close and deallocate it. It is useful for row-by-row logic, but it is usually slow.

<details>
<summary>Deeper answer</summary>

SQL Server is built to work on sets of rows. A cursor forces it to work like a `foreach` loop. Each loop runs separate statements, so the cost grows with the row count. People call this **RBAR**, "row by agonizing row".

The steps are `DECLARE`, `OPEN`, `FETCH NEXT ... INTO`, `WHILE @@FETCH_STATUS = 0`, `CLOSE` and `DEALLOCATE`.

</details>

**Follow-ups:**
- What does `@@FETCH_STATUS` return?
- What is the difference between `CLOSE` and `DEALLOCATE`?

**Avoid saying:** only "a pointer to the current row". That is half the answer. Also say it is a loop over the rows of a query.

### Q2. Why should we avoid cursors?

**Say this first:** Cursors are slow because each row is a separate operation with its own overhead. They hold locks longer and can use `tempdb`. A set-based query does the same work in one statement, so it is usually much faster.

<details>
<summary>Deeper answer</summary>

The problems:

- **Speed.** 1 lakh loops mean 1 lakh small statements. Each one has locking, logging and plan work.
- **Locks.** The job runs longer, so locks stay longer and other users wait.
- **`tempdb` use.** `STATIC` and `KEYSET` cursors copy data or keys into `tempdb`.
- **More code.** More code means more bugs, like a missing `FETCH NEXT` inside the loop. That gives an endless loop.

The SQL Server optimizer is good at sets. It can choose joins, use indexes and run in parallel. A cursor takes all of that away.

</details>

**Follow-ups:**
- How would you rewrite this cursor as a set-based query?
- Is a `WHILE` loop better than a cursor?

**Avoid saying:** "Cursors are deprecated." They are not deprecated. They are only a poor fit for most work.

### Q3. What are the types of cursors?

**Say this first:** The main types are `STATIC`, `KEYSET`, `DYNAMIC` and `FAST_FORWARD`. `STATIC` works on a copy. `DYNAMIC` sees every change. `FAST_FORWARD` is forward-only and read-only, and it is the cheapest.

<details>
<summary>Deeper answer</summary>

- **STATIC:** copies the result into `tempdb`. You do not see changes made after `OPEN`.
- **KEYSET:** saves the keys in `tempdb`. You see updates to those rows. You do not see new rows. A deleted row gives `@@FETCH_STATUS = -2`.
- **DYNAMIC:** sees inserts, updates and deletes while you loop. Most costly.
- **FAST_FORWARD:** forward-only and read-only, with speed tuning.

Other options: `LOCAL` or `GLOBAL` for scope, `FORWARD_ONLY` or `SCROLL` for direction, and `READ_ONLY`, `SCROLL_LOCKS` or `OPTIMISTIC` for updates.

My default when a cursor is needed: `CURSOR LOCAL FAST_FORWARD`.

</details>

**Follow-ups:**
- What is the default scope, `LOCAL` or `GLOBAL`? (`GLOBAL`, unless the database option says otherwise)
- What does `SCROLL` allow? (`FETCH PRIOR`, `FIRST`, `LAST`, `ABSOLUTE`, `RELATIVE`)

**Avoid saying:** "All cursors see live data." Only `DYNAMIC` sees new rows.

### Q4. How would you replace a cursor?

**Say this first:** First I ask what the loop really does. Most loops are an `UPDATE` or `INSERT` with a join. Running totals and previous-row logic become window functions. Building a comma list becomes `STRING_AGG`.

<details>
<summary>Deeper answer</summary>

Common patterns:

| Cursor does this | Set-based version |
| --- | --- |
| Update each row from another table | `UPDATE ... FROM ... JOIN` |
| Insert rows that do not exist yet | `INSERT ... SELECT ... WHERE NOT EXISTS`, or `MERGE` |
| Running total | `SUM(x) OVER (ORDER BY d ROWS UNBOUNDED PRECEDING)` |
| Compare with the previous row | `LAG(x) OVER (ORDER BY d)` |
| Build "A, B, C" | `STRING_AGG(Name, ', ')` (2017 and later) |
| Rank inside a group | `ROW_NUMBER() OVER (PARTITION BY g ORDER BY x)` |
| Call a function per row | `CROSS APPLY` with an inline table-valued function |

</details>

**Follow-ups:**
- How did you build comma lists before `STRING_AGG`? (`FOR XML PATH('')` with `STUFF`)
- Is `MERGE` safe to use? (it works, but test it and watch for known bugs and race conditions)

**Avoid saying:** "Replace it with a WHILE loop." A `WHILE` loop that touches one row each time is still row-by-row.

### Q5. Is a WHILE loop better than a cursor?

**Say this first:** Not if it still handles one row at a time. Then it has the same problem. A `WHILE` loop is good when each pass handles a big batch, like deleting 5000 old rows at a time.

<details>
<summary>Deeper answer</summary>

A `WHILE` loop that picks the next ID with `SELECT TOP 1 ... WHERE Id > @LastId` is a cursor written by hand. It can even be slower than a `FAST_FORWARD` cursor, because each pass runs a new query.

Batching is the good use. A single `DELETE` of 1 crore rows holds locks for a long time and fills the transaction log. A loop of `DELETE TOP (5000)` keeps each transaction small. Other users can work between batches.

</details>

**Follow-ups:**
- Why does a huge single `DELETE` cause problems? (long locks, lock escalation, log growth)
- How do you stop the loop? (`IF @@ROWCOUNT < @Batch BREAK`)

**Avoid saying:** "WHILE loops are always fine because they are not cursors."

### Q6. When is a cursor the right choice?

**Say this first:** When each row needs an action that has no set-based form. Examples are calling a stored procedure for each row, sending one email per row with `sp_send_dbmail`, or running a maintenance command on each database. Admin scripts with small row counts are also fine.

<details>
<summary>Deeper answer</summary>

Good cases:

- Looping through databases or tables to run `DBCC` or index maintenance.
- Calling an existing stored procedure that accepts one row and that you cannot change.
- Strict step-by-step logic, where each row depends on the result of the row before. Even then, check window functions first.

In these cases, use `CURSOR LOCAL FAST_FORWARD`. Keep the work inside the loop small. Always `CLOSE` and `DEALLOCATE`.

</details>

**Follow-ups:**
- Could the per-row procedure take a table-valued parameter instead?
- Where would you move this work? (often to a .NET background job or an Azure Function)

**Avoid saying:** "Never use a cursor." Good engineers know the few places where it is fine.

### Q7. What is the C# version of this mistake?

**Say this first:** Loading rows with EF and updating them in a `foreach` loop. On `SaveChanges`, EF sends one `UPDATE` per changed row. For bulk changes, I use `ExecuteUpdateAsync` in EF Core 7 and later, or a stored procedure in EF6.

<details>
<summary>Deeper answer</summary>

Another version is calling the database inside a loop, for example one query per order to get its customer. This is the **N+1 problem**: one query for the list, then one query for each item. The fix is the same idea as in SQL. Get all the data in one query, with `Include` or a join.

For big inserts from .NET, use `SqlBulkCopy` or a table-valued parameter. Do not run one `INSERT` per row.

</details>

**Follow-ups:**
- What is `SqlBulkCopy`?
- Does `ExecuteUpdate` run change tracking? (No. Tracked entities in memory are not updated.)

**Avoid saying:** "EF batches everything, so loops are fine." EF Core batches statements into fewer round trips, but it is still one statement per row.

## Mistakes in real projects

1. **Missing `FETCH NEXT` inside the loop.** `@@FETCH_STATUS` stays 0 and the loop never ends. Fix: put `FETCH NEXT` as the last line inside the loop, and test with a small table.
2. **No `DEALLOCATE`.** The next run of a `GLOBAL` cursor fails with "A cursor with the name ... already exists". Fix: use `LOCAL` and always `CLOSE` and `DEALLOCATE`.
3. **Default cursor options.** A plain `DECLARE c CURSOR FOR` can be heavier than you need. Fix: write `CURSOR LOCAL FAST_FORWARD` when you only read forward.
4. **A cursor in a trigger or a hot procedure.** It runs for every insert, so the whole app slows down. Fix: rewrite the logic with the `inserted` table as a set.
5. **One huge `DELETE` instead of batches.** It blocks users and grows the log. Fix: delete in batches inside a `WHILE` loop.

## Compare with

| | Cursor | Set-based query |
| --- | --- | --- |
| Works on | One row at a time | All matching rows at once |
| Speed on many rows | Slow, grows with row count | Fast, the optimizer picks the plan |
| Locks | Held for the whole loop | Held for one statement |
| Code size | Long: declare, open, fetch, close, deallocate | Short: one statement |
| Good for | Per-row procedure calls, admin scripts | Almost all data changes and reports |

## Where I used this

- Did you ever find a slow job with a cursor inside? How long did it take before and after your rewrite?
- Which pattern did you use: `UPDATE` with a join, a window function, or `STRING_AGG`?
- Did you delete or archive big tables in batches? What batch size did you choose and why?
- In your .NET code, did you replace a `foreach` with `SaveChanges` by a bulk update?

## Remember this

- A cursor walks through rows one by one: DECLARE, OPEN, FETCH, loop, CLOSE, DEALLOCATE.
- Cursors are slow because each row pays its own overhead. Think in sets.
- If you must use one, write `CURSOR LOCAL FAST_FORWARD`.
- Replace with `UPDATE ... JOIN`, window functions, `STRING_AGG` or `CROSS APPLY`.
- A `WHILE` loop is fine for batches, not for single rows.
