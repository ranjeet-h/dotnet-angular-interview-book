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

See [indexes](../06-data/indexes.md) and [query tuning](../06-data/execution-plans-and-query-tuning.md).
