# Cheat sheet: SQL

> Type: Guide · Checked on: 2026-12-22

All examples use SQL Server.

## Logical query order

`FROM`, `JOIN`, `WHERE`, `GROUP BY`, `HAVING`, `SELECT`, `DISTINCT`, `ORDER BY`, `TOP`.

`WHERE` filters rows. `HAVING` filters groups.

## Joins

| Join | Returns |
| --- | --- |
| Inner | Rows that match on both sides |
| Left | All left rows, `NULL` where no match |
| Right | All right rows |
| Full | All rows from both sides |
| Cross | Every pair |

## Patterns to type from memory

Nth highest salary:

```sql
WITH r AS (
  SELECT Salary, DENSE_RANK() OVER (ORDER BY Salary DESC) AS rn
  FROM Employees
)
SELECT DISTINCT Salary FROM r WHERE rn = @N;
```

Delete duplicate rows and keep one:

```sql
WITH d AS (
  SELECT ROW_NUMBER() OVER (PARTITION BY Email ORDER BY Id) AS rn
  FROM Users
)
DELETE FROM d WHERE rn > 1;
```

`ROW_NUMBER` never ties. `RANK` ties and leaves gaps. `DENSE_RANK` ties with no gaps.

## Indexes

- A table has one clustered index. It sets how rows are stored.
- A non-clustered index is a separate sorted copy of some columns.
- A covering index holds every column the query needs. Use `INCLUDE`.
- A function on a column in `WHERE` often stops an index seek.
- Indexes speed up reads and slow down writes.

## Isolation levels

| Level | Dirty read | Non-repeatable read | Phantom |
| --- | --- | --- | --- |
| Read uncommitted | Yes | Yes | Yes |
| Read committed (default) | No | Yes | Yes |
| Repeatable read | No | No | Yes |
| Serializable | No | No | No |
| Snapshot | No | No | No |

Snapshot uses row versions. An update conflict can still fail your transaction.

## Compare

| Pair | Key difference |
| --- | --- |
| `DELETE` and `TRUNCATE` | `TRUNCATE` removes all rows and resets identity |
| `UNION` and `UNION ALL` | `UNION` removes duplicates, so it does more work |
| Temp table and table variable | Temp tables have column statistics |
| Procedure and function | A function can be used inside a `SELECT` |

## Safety

Always use parameters. Never join user text into SQL.

## NULL rules

- `NULL = NULL` is not true. Use `IS NULL`.
- `COUNT(*)` counts rows. `COUNT(col)` skips `NULL`.
- `NOT IN` with a `NULL` in the list returns no rows. Use `NOT EXISTS`.
- `ISNULL` takes two values. `COALESCE` takes many.

## Window functions

```sql
SELECT EmployeeId, DeptId, Salary,
  SUM(Salary) OVER (PARTITION BY DeptId) AS DeptTotal,
  SUM(Salary) OVER (ORDER BY EmployeeId
       ROWS UNBOUNDED PRECEDING) AS RunningTotal,
  LAG(Salary) OVER (ORDER BY EmployeeId) AS PreviousSalary
FROM Employees;
```

## Search well

| Slow | Better |
| --- | --- |
| `WHERE YEAR(CreatedAt) = 2026` | A date range on `CreatedAt` |
| `WHERE Name LIKE '%an'` | Full-text search, or a prefix search |
| `SELECT *` | Name the columns |
| `OFFSET` on a deep page | Keyset: `WHERE Id > @lastId` |

## Plans and locks

- A seek reads part of an index. A scan reads all of it.
- A key lookup means the index lacks some columns.
- Parameter sniffing: a cached plan may suit one value and not another.
- `NOLOCK` can read uncommitted, missing or repeated rows.
- A deadlock ends one transaction with error 1205. Retry it.

## Handy facts

- `SCOPE_IDENTITY()` returns the last id in your own scope.
- A primary key does not allow `NULL`. A unique constraint allows one in SQL Server.
- `TRUNCATE` cannot be used on a table referenced by a foreign key.
- `MERGE` has known sharp edges. Test it well.

## Transaction shape

```sql
SET XACT_ABORT ON;
BEGIN TRY
  BEGIN TRAN;
  UPDATE Accounts SET Balance -= @amt WHERE Id = @from;
  UPDATE Accounts SET Balance += @amt WHERE Id = @to;
  COMMIT;
END TRY
BEGIN CATCH
  IF @@TRANCOUNT > 0 ROLLBACK;
  THROW;
END CATCH;
```

## Ten-second answers

| Question | Answer |
| --- | --- |
| Primary key or unique key? | Primary allows no `NULL`, and there is one per table. |
| Foreign key? | It keeps a value matched to a row in another table. |
| `WHERE` or `ON`? | `ON` sets the join. `WHERE` filters after it. |
| CTE or temp table? | A CTE lasts one statement. A temp table stays. |
| View? | A saved query. |
| Stored procedure benefit? | Fixed, permission-controlled SQL with parameters. |
| Normalise or not? | Normalise first, then copy data only for a proven need. |
| ACID? | Atomic, consistent, isolated, durable. |
| Deadlock fix? | Same order of access, short transactions, good indexes. |
| Clustered key choice? | Small, stable and always increasing is usually good. |

See [indexes](../06-data/indexes.md) and [query tuning](../06-data/execution-plans-and-query-tuning.md).
