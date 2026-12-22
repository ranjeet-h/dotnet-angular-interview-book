# Temp tables vs table variables

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A stored procedure builds a month-end report in steps. It saves 2 lakh rows in a table variable, then joins it to three tables. On the test server with 50 rows it ran in one second. In production it takes four minutes.

The plan showed SQL Server expected 1 row in the table variable, not 2 lakh. So it picked a plan made for tiny data. The developer changed `@Report` to `#Report`, a temp table, and the procedure ran in five seconds. Knowing when to use each one is a common interview question, and a common production fix.

## The idea in plain words

Think of two ways to keep notes while doing a big calculation at a bank counter.

- A **temp table** is a proper register from the store room. It has page numbers and an index at the back. The clerk can see how many pages are filled, so they can plan the work well. It takes a moment to get it.
- A **table variable** is a sticky note on the desk. It is quick to grab. But it has no index, and nobody counts how much is written on it. It is fine for a few lines, and bad for 500 lines.

A **temp table** (`#Name`) is a real table in tempdb that lasts for your session or procedure. A **table variable** (`@Name`) is a variable of table type. It lasts for one batch or procedure, and it has no statistics.

## How it works

Both live in **tempdb**, the shared system database that SQL Server uses for temporary work. A table variable is **not** "only in memory". Small ones stay in memory pages, like small temp tables do.

1. **Create.** `CREATE TABLE #Orders (...)` or `SELECT ... INTO #Orders`. For a variable: `DECLARE @Orders TABLE (...)`.
2. **Scope.** A `#temp` table is seen by your session and by procedures that it calls. A table variable is seen only in the batch, procedure or function that declared it.
3. **Statistics.** SQL Server builds **statistics** on temp table columns. Statistics are a summary of the values, so the optimizer can guess how many rows match. Table variables have no column statistics.
4. **Row count guess.** Before SQL Server 2019, the optimizer guessed 1 row for a table variable. SQL Server 2019 added **table variable deferred compilation**. Now it uses the real row count at first compile, at compatibility level 150 and higher.
5. **Clean up.** A temp table made in a procedure is dropped when the procedure ends. Otherwise it is dropped when the session ends. A table variable goes away at the end of its batch.

```mermaid
flowchart TD
    Q{How much data, and how will you use it?}
    Q -->|A few rows, simple use| V[Table variable]
    Q -->|Many rows, joins, filters| T[Temp table]
    Q -->|Must survive ROLLBACK, like an error log| V
    Q -->|Needs an index added later| T
    Q -->|Inside a user-defined function| V
    Q -->|Pass a list from C# to a procedure| P[Table-valued parameter]
```

### The full comparison

| Point | Temp table `#t` | Table variable `@t` |
| --- | --- | --- |
| Stored in | tempdb | tempdb |
| Scope | Session, and called procedures | One batch, procedure or function |
| Column statistics | Yes | No |
| Row estimate | From statistics | 1 row before 2019. Real count at first compile from 2019 |
| Indexes | Any, any time, with `CREATE INDEX` | Only inline in `DECLARE`: PRIMARY KEY, UNIQUE, and `INDEX` from 2014 |
| `ALTER TABLE`, `TRUNCATE`, `SELECT INTO` | Allowed | Not allowed |
| Affected by `ROLLBACK` | Yes, changes undo | No, rows stay |
| Usable in a function | No | Yes |
| Causes recompiles | Yes, when its data changes a lot | Fewer recompiles |
| Parallel plans | Yes | Inserting into it forces a serial plan |

## Code you would write at work

A temp table for a multi-step report. It suits big data that you join and filter (SQL Server 2016 and later, because of `DROP TABLE IF EXISTS`):

```sql
DROP TABLE IF EXISTS #MonthSales;   -- older versions: IF OBJECT_ID('tempdb..#MonthSales') IS NOT NULL DROP TABLE ...

SELECT o.CustomerId, SUM(o.Amount) AS Total
INTO #MonthSales                    -- creates the table and fills it in one step
FROM dbo.Orders AS o
WHERE o.OrderDate >= @From AND o.OrderDate < @To
GROUP BY o.CustomerId;

CREATE CLUSTERED INDEX IX_MonthSales ON #MonthSales (CustomerId); -- helps the join below

SELECT c.Name, m.Total
FROM #MonthSales AS m
JOIN dbo.Customers AS c ON c.CustomerId = m.CustomerId
WHERE m.Total > 100000;
```

A table variable for a small list, with an inline index (SQL Server 2014 and later for the `INDEX` line):

```sql
DECLARE @Statuses TABLE (
    Status VARCHAR(20) NOT NULL PRIMARY KEY,      -- inline constraint
    SortOrder INT NOT NULL,
    INDEX IX_Sort (SortOrder)                      -- inline index, 2014 and later
);
INSERT @Statuses VALUES ('New', 1), ('Paid', 2), ('Shipped', 3);
```

A table variable survives ROLLBACK. This makes it useful for keeping error details:

```sql
DECLARE @Log TABLE (Msg NVARCHAR(400));
BEGIN TRY
    BEGIN TRAN;
    INSERT @Log VALUES (N'Started import');
    -- ... work that fails ...
    COMMIT;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK;
    INSERT @Log VALUES (ERROR_MESSAGE());
    INSERT dbo.ImportErrors (Msg) SELECT Msg FROM @Log; -- both rows are still there
END CATCH;
```

Passing a list from C# to a stored procedure with a **table-valued parameter** (SQL Server 2008 and later). This works with `System.Data.SqlClient` on .NET Framework 4.x and with `Microsoft.Data.SqlClient` on modern .NET:

```sql
CREATE TYPE dbo.OrderLineType AS TABLE (ProductId INT NOT NULL, Quantity INT NOT NULL);
GO
CREATE PROCEDURE dbo.SaveOrderLines @OrderId INT, @Lines dbo.OrderLineType READONLY -- READONLY is required
AS
INSERT dbo.OrderLines (OrderId, ProductId, Quantity)
SELECT @OrderId, ProductId, Quantity FROM @Lines;
```

```csharp
var lines = new DataTable();
lines.Columns.Add("ProductId", typeof(int));
lines.Columns.Add("Quantity", typeof(int));
lines.Rows.Add(101, 2);
lines.Rows.Add(205, 1);

using (var cmd = new SqlCommand("dbo.SaveOrderLines", connection))
{
    cmd.CommandType = CommandType.StoredProcedure;
    cmd.Parameters.AddWithValue("@OrderId", orderId);
    var p = cmd.Parameters.AddWithValue("@Lines", lines);
    p.SqlDbType = SqlDbType.Structured;       // tells ADO.NET this is a TVP
    p.TypeName = "dbo.OrderLineType";
    cmd.ExecuteNonQuery();                    // one round trip for all lines
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2005 and 2008 | Both exist. Table variables guess 1 row. 2008 added user-defined table types and table-valued parameters. | "On old versions, table variables guess one row, so we used them only for small sets." |
| SQL Server 2014 | Inline `INDEX` syntax for table variables. **Memory-optimized** table types (In-Memory OLTP), which skip tempdb fully. | "From 2014 a table variable can have a non-unique index, declared inline." |
| SQL Server 2016 | `DROP TABLE IF EXISTS`. Better tempdb setup by default, with several data files at install time. | "We use DROP TABLE IF EXISTS at the start of scripts." |
| SQL Server 2019 | **Table variable deferred compilation** at compatibility level 150: the plan uses the real row count. Memory-optimized tempdb metadata, as an option. | "On 2019 the one-row guess is gone, but there are still no column statistics." |
| SQL Server 2022, 2025 and Azure SQL | Same rules. Azure SQL Database also supports global `##` temp tables, scoped to the database. | "On Azure SQL the same advice holds. We watch tempdb use in the portal." |
| .NET Framework and modern .NET | TVPs work with `SqlDbType.Structured` in both `System.Data.SqlClient` and `Microsoft.Data.SqlClient`. EF Core can pass a TVP with `FromSql` and a `SqlParameter`. | "For bulk lists from C#, I use a TVP or SqlBulkCopy, not a loop of inserts." |

## Interview questions

### Q1. What is the difference between a temp table and a table variable?

**Say this first:** Both live in tempdb. A temp table has statistics, can have any index, and lasts for the session or procedure. A table variable has no statistics, lasts for one batch, and keeps its rows after a ROLLBACK. I use temp tables for big data and table variables for small lists.

<details>
<summary>Deeper answer</summary>

Key points to say:

- **Statistics:** temp tables have them, table variables do not. So joins on big table variables get bad plans.
- **Scope:** `#t` is seen by called procedures. `@t` is not.
- **Transactions:** `ROLLBACK` undoes changes to `#t`, but not to `@t`.
- **Indexes:** `#t` can get indexes any time. `@t` only inline, when declared.
- **Functions:** only `@t` works inside a user-defined function.

</details>

**Follow-ups:**
- Is a table variable stored in memory? (No, in tempdb, like a temp table.)
- What changed in SQL Server 2019?

**Avoid saying:** "Table variables are in memory, so they are always faster." Both use tempdb, and big table variables are often slower.

### Q2. Why did my query get slow when the table variable got bigger?

**Say this first:** Because SQL Server had no statistics for it. Before 2019, it guessed 1 row, so it chose a plan for tiny data, like nested loops. With many rows, that plan is very slow. A temp table gives real statistics and a better plan.

<details>
<summary>Deeper answer</summary>

Look at the actual execution plan. Compare **estimated rows** with **actual rows** on the table variable scan. A guess of 1 against an actual 200,000 confirms it.

Fixes:

- Change it to a temp table.
- Add `OPTION (RECOMPILE)` to the statement. Then SQL Server sees the real row count, on any version.
- On SQL Server 2019 and later, at compatibility level 150, deferred compilation helps. It uses the real row count at first compile, but it still has no column statistics.

</details>

**Follow-ups:**
- What does OPTION (RECOMPILE) cost? (A compile on every run, which uses CPU.)
- What are statistics? (A summary of the data that the optimizer uses to guess row counts.)

**Avoid saying:** "Add more indexes to the table variable." Indexes do not give it column statistics.

### Q3. What happens to a temp table and a table variable on ROLLBACK?

**Say this first:** Changes to a temp table are undone, like any normal table. Changes to a table variable are not undone. The rows stay. That is why table variables are useful for logging inside a transaction that may fail.

<details>
<summary>Deeper answer</summary>

```sql
DECLARE @t TABLE (Id INT);
CREATE TABLE #t (Id INT);
BEGIN TRAN;
    INSERT @t VALUES (1);
    INSERT #t VALUES (1);
ROLLBACK;
SELECT COUNT(*) FROM @t; -- 1
SELECT COUNT(*) FROM #t; -- 0
```

Table variables are outside the user transaction. This also means SQL Server does less locking and logging for them.

</details>

**Follow-ups:**
- How would you save error details when a transaction fails? (Write them to a table variable, roll back, then insert into a log table.)
- Does a table variable take locks? (Very few, because only its own batch can see it.)

**Avoid saying:** "Both are rolled back because both are in tempdb." Where data lives does not decide this.

### Q4. What is the difference between #temp and ##temp tables?

**Say this first:** A `#local` temp table is seen only by the session that created it, and by procedures it calls. A `##global` temp table is seen by every session. It is dropped when the creating session ends and no other session is still using it.

<details>
<summary>Deeper answer</summary>

Use global temp tables rarely. Two users running the same code would share one `##` table and overwrite each other's data.

SQL Server adds a hidden suffix to each `#local` table name. That is why two sessions can each have their own `#Orders`. On Azure SQL Database, global temp tables are scoped to one database, not to the whole server.

</details>

**Follow-ups:**
- Can a stored procedure see a temp table made by its caller? (Yes. A called procedure sees the caller's `#temp`.)
- Can the caller see a temp table made inside a called procedure? (No. It is dropped when that procedure ends.)

**Avoid saying:** "Global temp tables are permanent." They go away when no session uses them.

### Q5. Can you create an index on a table variable?

**Say this first:** Only inline, in the DECLARE statement. You can declare a PRIMARY KEY and UNIQUE constraints. From SQL Server 2014, you can also declare a normal index inline. You cannot run `CREATE INDEX` on a table variable later.

<details>
<summary>Deeper answer</summary>

```sql
DECLARE @t TABLE (
    Id   INT PRIMARY KEY,           -- clustered by default
    Code VARCHAR(10) UNIQUE,
    City NVARCHAR(50),
    INDEX IX_City (City)            -- SQL Server 2014 and later
);
```

An index helps lookups, but it does not create statistics that the optimizer can use for row estimates. So the size problem stays.

</details>

**Follow-ups:**
- Can you add an index to a temp table after it is filled? (Yes, with CREATE INDEX.)
- Should you create the index before or after loading a temp table? (Usually after a big load, so the load is faster.)

**Avoid saying:** "Table variables cannot have any index." They can, inline.

### Q6. What is a table-valued parameter?

**Say this first:** A table-valued parameter, or TVP, lets you pass many rows to a stored procedure in one call. You first create a user-defined table type. In C#, you pass a DataTable with `SqlDbType.Structured`. Inside the procedure, the parameter acts like a read-only table variable.

<details>
<summary>Deeper answer</summary>

TVPs came in SQL Server 2008. They must be declared `READONLY` in the procedure. They are much faster than calling the procedure once per row, because there is one round trip.

For very big loads, like a million rows, `SqlBulkCopy` is usually faster still. TVPs also share the table variable estimate issue, so for big lists copy the TVP into a temp table first.

Before TVPs, teams sent comma-separated strings or XML and split them in SQL.

</details>

**Follow-ups:**
- TVP or SqlBulkCopy: when do you use each?
- Can you pass a TVP from EF Core? (Yes, through a raw SQL call with a `SqlParameter` of type Structured.)

**Avoid saying:** "You can change the rows of a TVP inside the procedure." It is READONLY.

### Q7. Which would you use inside a user-defined function, and why?

**Say this first:** A table variable. Temp tables are not allowed inside user-defined functions. A multi-statement table-valued function also returns its result as a table variable.

<details>
<summary>Deeper answer</summary>

This is one reason multi-statement table-valued functions are often slow. Their result has no statistics. Before SQL Server 2017, the optimizer guessed a fixed small row count for them. SQL Server 2017 added **interleaved execution**, which uses the real row count for many of these functions.

A better design is often an **inline** table-valued function, which is one SELECT. The optimizer expands it like a view and sees the real tables.

</details>

**Follow-ups:**
- What is the difference between inline and multi-statement table-valued functions?
- Can a function change data in a table? (No. Functions cannot change data in real tables, but they can change their own table variables.)

**Avoid saying:** "Functions can use temp tables like procedures." They cannot.

## Mistakes in real projects

1. **Big data in a table variable.** Plans built for 1 row on 2 lakh rows. Fix: use a temp table, or `OPTION (RECOMPILE)`.
2. **Named constraints on temp tables in a procedure.** Constraint names must be unique in tempdb, so two users running the procedure together get an error. Fix: leave constraints on temp tables unnamed, or create indexes with CREATE INDEX instead.
3. **`SELECT * INTO #t` from a huge table with no filter.** It fills tempdb and slows the whole server. Fix: select only the needed columns and rows.
4. **Expecting a table variable to roll back.** Old rows stay after a failed transaction, and later logic uses them. Fix: clear it with DELETE, or use a temp table.
5. **Loops of single-row inserts from C#.** Thousands of round trips. Fix: a TVP or `SqlBulkCopy`.

## Compare with

| | Temp table | Table variable | CTE |
| --- | --- | --- | --- |
| Stores rows | Yes, tempdb | Yes, tempdb | No |
| Statistics | Yes | No | Uses the base tables' statistics |
| Lives for | Session or procedure | Batch | One statement |
| ROLLBACK undoes it | Yes | No | Not applicable |
| Best for | Big middle results, many steps | Small lists, logs, functions | Readable single queries |

## Where I used this

- Which stored procedure in your project uses a temp table? Why did the team choose it over a table variable?
- Did you ever fix a slow query by changing a table variable to a temp table? What did the plan show?
- Did you pass a list from C# to SQL Server? Did you use a TVP, a string list or SqlBulkCopy?
- Did tempdb ever fill up on your server? What caused it?

## Remember this

- Both live in tempdb. Table variables are not "memory only".
- Temp tables have statistics. Table variables do not, and guessed 1 row before 2019.
- Table variable rows survive ROLLBACK. Temp table changes do not.
- Big data or joins: temp table. Small list, function, or log: table variable.
- Pass many rows from C# with a TVP (`SqlDbType.Structured`) or SqlBulkCopy.
