# SQL coding 1: Nth highest salary and duplicates

> Type: B · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

These are the most common SQL questions in Indian .NET interviews. The interviewer often asks for more than one way to solve each. They also want to see if you handle ties and empty results. All code is T-SQL for SQL Server.

The same questions in C# are on the [LINQ coding questions](../01-csharp/linq-coding-questions.md) page.

Sample data for problems 1 and 2. Run it in SSMS to try each query:

```sql
CREATE TABLE dbo.Employees
(
    EmployeeId INT PRIMARY KEY,
    Name       NVARCHAR(50)  NOT NULL,
    Dept       VARCHAR(20)   NOT NULL,
    Salary     DECIMAL(10,2) NULL
);

INSERT INTO dbo.Employees (EmployeeId, Name, Dept, Salary) VALUES
(1, N'Asha',  'IT',    50000),
(2, N'Ravi',  'IT',    70000),
(3, N'Meena', 'HR',    40000),
(4, N'Kiran', 'Sales', 70000),   -- same salary as Ravi: a tie at the top
(5, N'Neha',  'IT',    60000),
(6, N'Amit',  'Sales', 55000);
```

The distinct salaries from high to low are 70000, 60000, 55000, 50000 and 40000.

## Problem 1: Second highest salary

Write a query that returns the second highest salary.

## What the interviewer is checking

- Do you see the tie? Ravi and Kiran both earn 70000. So the second highest salary is 60000, not 70000.
- Can you give more than one solution, and say which works on old versions?
- What do you return when there is no second salary?

## Think before you code

1. Find the highest salary.
2. Among salaries lower than that, find the highest. That is the second highest.
3. Other ways: rank the distinct salaries and pick rank 2, or sort distinct salaries and skip one.
4. If every employee has the same salary, there is no second highest. Return `NULL`, not an error.

## Solution

Way 1: `MAX` with a subquery. Works on every SQL Server version:

```sql
SELECT MAX(Salary) AS SecondHighest
FROM dbo.Employees
WHERE Salary < (SELECT MAX(Salary) FROM dbo.Employees);   -- everything below the top salary
```

Way 2: `DENSE_RANK` (SQL Server 2005 and later). This is the best answer, because it extends to any N:

```sql
WITH Ranked AS
(
    SELECT Salary,
           DENSE_RANK() OVER (ORDER BY Salary DESC) AS Rnk   -- ties share a rank, no gaps
    FROM dbo.Employees
    WHERE Salary IS NOT NULL
)
SELECT DISTINCT Salary AS SecondHighest
FROM Ranked
WHERE Rnk = 2;
```

Way 3: `OFFSET ... FETCH` (SQL Server 2012 and later):

```sql
SELECT DISTINCT Salary
FROM dbo.Employees
WHERE Salary IS NOT NULL
ORDER BY Salary DESC
OFFSET 1 ROWS FETCH NEXT 1 ROWS ONLY;   -- skip the top one, take the next
```

To show who earns the second highest salary, filter by it:

```sql
SELECT Name, Dept, Salary
FROM dbo.Employees
WHERE Salary = (SELECT MAX(Salary) FROM dbo.Employees
                WHERE Salary < (SELECT MAX(Salary) FROM dbo.Employees));
```

Cost: way 1 reads the table twice, so O(n). Ways 2 and 3 sort, so O(n log n). With an index on `Salary`, all three read the data in order and get fast. Extra space is O(n) for the sort, or about nothing with an index.

## Dry run

Way 1 on the sample data:

| Step | Result |
| --- | --- |
| Inner `MAX(Salary)` | 70000 |
| Rows with `Salary < 70000` | 50000, 40000, 60000, 55000 |
| Outer `MAX` | 60000 |

Way 2 on the sample data:

| Name | Salary | `DENSE_RANK` |
| --- | --- | --- |
| Ravi | 70000 | 1 |
| Kiran | 70000 | 1 |
| Neha | 60000 | 2 |
| Amit | 55000 | 3 |
| Asha | 50000 | 4 |
| Meena | 40000 | 5 |

Rank 2 is 60000. Output: `60000.00`.

## Edge cases

- **Ties at the top.** `ORDER BY Salary DESC` with `OFFSET 1` and no `DISTINCT` returns 70000. That is wrong. Always remove duplicates first.
- **Only one distinct salary.** Way 1 returns one row with `NULL`. Ways 2 and 3 return no rows. Say which one the app expects.
- **NULL salaries.** `MAX` ignores `NULL`. In SQL Server, `NULL` sorts last in `DESC` order, so it does not break ways 2 and 3. Still filter it out to be clear.
- **Empty table.** Way 1 returns `NULL`. Ways 2 and 3 return no rows.
- **The `TOP` trick.** `SELECT TOP 1 Salary FROM (SELECT DISTINCT TOP 2 Salary ... ORDER BY Salary DESC) t ORDER BY Salary` works. But with only one distinct salary it returns the highest one. That is a wrong answer, not "none".

## Follow-up versions

- **Second highest per department.** Add `PARTITION BY Dept` to the `DENSE_RANK`. This is the top N per group pattern.
- **Why `DENSE_RANK` and not `RANK`?** With `RANK`, the ranks are 1, 1, 3. No row has rank 2, so you get nothing. `DENSE_RANK` gives 1, 1, 2.
- **Why not `ROW_NUMBER`?** It gives 1, 2, 3 even for ties. Rank 2 would be Kiran with 70000. That is wrong.
- **Lowest salary instead.** Change `DESC` to `ASC`.

## Remember this

- Remove duplicate salaries first, or ties give a wrong answer.
- `MAX` below `MAX` works everywhere. `DENSE_RANK` is the best general answer.
- `DENSE_RANK`: 1, 1, 2. `RANK`: 1, 1, 3. `ROW_NUMBER`: 1, 2, 3.
- Say what you return when there is no answer: `NULL` or no rows.

## Problem 2: Nth highest salary

Write a query, or a function, that returns the Nth highest salary for any N.

## What the interviewer is checking

- Can you turn the second-highest answer into a general one with a variable?
- Do you know the old way that works without window functions?
- Can you wrap it in a function and return `NULL` when N is too big?

## Think before you code

1. Rank the distinct salaries from high to low with `DENSE_RANK`.
2. Return the salary whose rank equals `@N`.
3. Old way, without window functions: a salary is the Nth highest when exactly N minus 1 distinct salaries are higher than it.
4. Check that N is 1 or more.

## Solution

`DENSE_RANK` with a variable:

```sql
DECLARE @N INT = 3;

WITH Ranked AS
(
    SELECT Salary, DENSE_RANK() OVER (ORDER BY Salary DESC) AS Rnk
    FROM dbo.Employees
    WHERE Salary IS NOT NULL
)
SELECT DISTINCT Salary FROM Ranked WHERE Rnk = @N;
```

`OFFSET` with a variable (SQL Server 2012 and later). `OFFSET` accepts an expression like `@N - 1`:

```sql
SELECT DISTINCT Salary
FROM dbo.Employees
WHERE Salary IS NOT NULL
ORDER BY Salary DESC
OFFSET @N - 1 ROWS FETCH NEXT 1 ROWS ONLY;
```

The old way with a correlated subquery. A **correlated subquery** runs once for each outer row and uses its values:

```sql
SELECT DISTINCT e1.Salary
FROM dbo.Employees e1
WHERE @N - 1 = (SELECT COUNT(DISTINCT e2.Salary)
                FROM dbo.Employees e2
                WHERE e2.Salary > e1.Salary);   -- how many distinct salaries beat this one
```

As a function that returns `NULL` when there is no Nth salary. `CREATE OR ALTER` needs SQL Server 2016 SP1 or later:

```sql
CREATE OR ALTER FUNCTION dbo.NthHighestSalary (@N INT)
RETURNS DECIMAL(10,2)
AS
BEGIN
    RETURN
    (
        SELECT DISTINCT Salary        -- DISTINCT makes sure the subquery returns one value
        FROM (SELECT Salary, DENSE_RANK() OVER (ORDER BY Salary DESC) AS Rnk
              FROM dbo.Employees WHERE Salary IS NOT NULL) r
        WHERE Rnk = @N                -- no match gives NULL
    );
END;
GO
SELECT dbo.NthHighestSalary(3) AS ThirdHighest;   -- 55000.00
```

Cost: `DENSE_RANK` and `OFFSET` sort once, O(n log n). The correlated subquery runs a count for every row, so it is O(n²). Use it only when asked for the old way.

## Dry run

With `@N = 3`, the correlated subquery checks each salary:

| e1.Salary | Distinct salaries higher | Count | Equals N - 1 = 2? |
| --- | --- | --- | --- |
| 50000 | 70000, 60000, 55000 | 3 | No |
| 70000 | none | 0 | No |
| 40000 | 70000, 60000, 55000, 50000 | 4 | No |
| 70000 | none | 0 | No |
| 60000 | 70000 | 1 | No |
| 55000 | 70000, 60000 | 2 | Yes |

Output: `55000.00`. The `DENSE_RANK` version gives the same, because 55000 has rank 3.

## Edge cases

- **N bigger than the number of distinct salaries.** The query returns no rows. The function returns `NULL`.
- **N is 0 or negative.** `OFFSET -1 ROWS` gives an error. Check `@N >= 1` before you run it.
- **Ties.** `DISTINCT` and `DENSE_RANK` handle them. `ROW_NUMBER` does not.
- **Scalar function speed.** Older versions run scalar functions row by row when you call them inside a big query. SQL Server 2019 and later can inline many of them. For heavy use, an inline table-valued function is safer.

## Follow-up versions

- **Employees with the Nth highest salary.** Select `Name, Salary` from the ranked CTE with `WHERE Rnk = @N`, without `DISTINCT`.
- **Nth highest per department.** `DENSE_RANK() OVER (PARTITION BY Dept ORDER BY Salary DESC)`.
- **As a stored procedure for a .NET app.** Take `@N` as a parameter and call it with `SqlCommand` and `ExecuteScalar`.
- **Same in EF Core.** `db.Employees.Select(e => e.Salary).Distinct().OrderByDescending(s => s).Skip(n - 1).FirstOrDefaultAsync()`. EF Core turns this into `OFFSET ... FETCH`.

## Remember this

- `DENSE_RANK ... WHERE Rnk = @N` is the answer to give first.
- `OFFSET @N - 1 ROWS FETCH NEXT 1 ROWS ONLY` works from SQL Server 2012.
- The correlated subquery is the old way. It is O(n²).
- Check that N is at least 1, and say what you return when it is too big.

## Problem 3: Find duplicate rows

A `Customers` table has duplicate emails. Find them. Then show every duplicate row.

```sql
CREATE TABLE dbo.Customers
(
    CustomerId INT PRIMARY KEY,
    Name       NVARCHAR(50)  NOT NULL,
    Email      NVARCHAR(256) NOT NULL
);

INSERT INTO dbo.Customers (CustomerId, Name, Email) VALUES
(1, N'Asha',   N'asha@mail.com'),
(2, N'Ravi',   N'ravi@mail.com'),
(3, N'Asha K', N'asha@mail.com'),
(4, N'Meena',  N'meena@mail.com'),
(5, N'Ravi',   N'RAVI@mail.com'),    -- same email in capital letters
(6, N'Asha',   N'asha@mail.com');
```

## What the interviewer is checking

- Do you know `GROUP BY` with `HAVING COUNT(*) > 1`?
- Can you show the full rows, not just the duplicate values?
- Do you know that collation decides if `ravi@` and `RAVI@` are the same?

## Think before you code

1. Group rows by the column that should be unique, here `Email`.
2. Keep only groups with more than one row. `HAVING` filters groups after `GROUP BY`. `WHERE` filters rows before it.
3. To show full rows, count each email with a window function. Then keep rows whose count is more than 1.

## Solution

The duplicate values and how many times each appears:

```sql
SELECT Email, COUNT(*) AS Copies
FROM dbo.Customers
GROUP BY Email
HAVING COUNT(*) > 1;          -- HAVING filters groups, WHERE cannot use COUNT
```

Every duplicate row, with its full details:

```sql
WITH Counted AS
(
    SELECT CustomerId, Name, Email,
           COUNT(*) OVER (PARTITION BY Email) AS Copies   -- count per email, rows stay separate
    FROM dbo.Customers
)
SELECT CustomerId, Name, Email, Copies
FROM Counted
WHERE Copies > 1
ORDER BY Email, CustomerId;
```

A version that works without window functions, using a join to the grouped result:

```sql
SELECT c.CustomerId, c.Name, c.Email
FROM dbo.Customers c
JOIN (SELECT Email FROM dbo.Customers GROUP BY Email HAVING COUNT(*) > 1) d
  ON d.Email = c.Email;
```

Cost: grouping is about O(n) with a hash, or O(n log n) with a sort. With an index on `Email`, SQL Server reads the rows in order and groups them in one pass.

## Dry run

The database uses the common case-insensitive collation (`CI`). So `ravi@mail.com` and `RAVI@mail.com` fall in one group.

| Email group | Rows | Count | Kept by `HAVING`? |
| --- | --- | --- | --- |
| asha@mail.com | 1, 3, 6 | 3 | Yes |
| ravi@mail.com | 2, 5 | 2 | Yes |
| meena@mail.com | 4 | 1 | No |

Output of the first query: `asha@mail.com 3` and `ravi@mail.com 2`. In a CI group, SQL Server may show either spelling, `ravi@` or `RAVI@`.

The window query returns rows 1, 3, 6, 2 and 5.

## Edge cases

- **Case-sensitive collation.** With a `CS` collation, `ravi@` and `RAVI@` are different. Only the asha group is a duplicate. To match regardless of collation, group by `LOWER(Email)`.
- **Spaces.** `'asha@mail.com '` with a trailing space counts as equal in SQL Server comparisons, but a leading space does not. Clean with `TRIM` (SQL Server 2017 and later) or `LTRIM(RTRIM(...))`.
- **NULL values.** `GROUP BY` puts all `NULL` emails into one group. Decide if those count as duplicates.
- **Duplicates on more than one column.** Group by both: `GROUP BY Name, Email`.

## Follow-up versions

- **Duplicates on two columns.** `GROUP BY Name, Email HAVING COUNT(*) > 1`. Here that gives (Asha, asha@mail.com) with rows 1 and 6, and (Ravi, ravi@mail.com) with rows 2 and 5.
- **Find duplicates in C#.** `customers.GroupBy(c => c.Email.ToLower()).Where(g => g.Count() > 1)`.
- **Stop new duplicates.** After cleaning, add a unique index on `Email`.

## Remember this

- `GROUP BY col HAVING COUNT(*) > 1` finds duplicate values.
- `COUNT(*) OVER (PARTITION BY col)` shows the full duplicate rows.
- `WHERE` filters rows before grouping. `HAVING` filters groups after.
- Collation decides whether different case counts as a duplicate.

## Problem 4: Delete duplicates and keep one row

Remove the duplicate customers. For each email, keep the row with the lowest `CustomerId`.

## What the interviewer is checking

- Do you know the `ROW_NUMBER` in a CTE, then `DELETE` from the CTE pattern?
- Do you know a way that works without window functions?
- Do you think about safety: a backup, a transaction, foreign keys, and stopping it from happening again?

## Think before you code

1. Number the rows inside each email group with `ROW_NUMBER`, ordered by `CustomerId`.
2. Row number 1 is the one to keep. Rows numbered 2 and up are duplicates.
3. Delete through the CTE. SQL Server deletes the matching rows in the base table.
4. Run it as a `SELECT` first to see what will be deleted.

## Solution

The standard answer (SQL Server 2005 and later):

```sql
BEGIN TRAN;

WITH Numbered AS
(
    SELECT CustomerId,
           ROW_NUMBER() OVER (PARTITION BY Email ORDER BY CustomerId) AS Rn  -- 1 = the row to keep
    FROM dbo.Customers
)
DELETE FROM Numbered
WHERE Rn > 1;            -- deletes from dbo.Customers through the CTE

SELECT * FROM dbo.Customers;   -- check the result, then COMMIT or ROLLBACK
-- COMMIT;
```

The old way, without window functions. Delete a row when a row with the same email and a smaller ID exists:

```sql
DELETE c
FROM dbo.Customers c
WHERE EXISTS (SELECT 1
              FROM dbo.Customers k
              WHERE k.Email = c.Email
                AND k.CustomerId < c.CustomerId);   -- an older copy exists, so this one goes
```

A table with no key at all, where whole rows are copies. Order by `(SELECT NULL)` because any copy can stay:

```sql
WITH Numbered AS
(
    SELECT ROW_NUMBER() OVER (PARTITION BY Name, Email ORDER BY (SELECT NULL)) AS Rn
    FROM dbo.CustomersImport
)
DELETE FROM Numbered WHERE Rn > 1;
```

Stop it from happening again:

```sql
CREATE UNIQUE INDEX UX_Customers_Email ON dbo.Customers (Email);
```

Cost: one sort per partition, O(n log n), then the delete. With an index on `(Email, CustomerId)`, the numbering needs no sort.

## Dry run

| CustomerId | Email | `Rn` | Action |
| --- | --- | --- | --- |
| 1 | asha@mail.com | 1 | keep |
| 3 | asha@mail.com | 2 | delete |
| 6 | asha@mail.com | 3 | delete |
| 4 | meena@mail.com | 1 | keep |
| 2 | ravi@mail.com | 1 | keep |
| 5 | RAVI@mail.com | 2 | delete |

Rows left: 1, 2 and 4. The result says `(3 rows affected)`.

## Edge cases

- **Foreign keys.** Orders may point to customer 3 or 6. The delete then fails, or a cascade deletes those orders. Fix: first move the orders to the kept customer with an `UPDATE`, then delete.
- **Which row to keep.** "Lowest ID" is one rule. The business may want the newest row, or the one with the most data. Change the `ORDER BY` inside `ROW_NUMBER`.
- **Very big tables.** One huge delete holds locks and grows the log. Delete in batches with `DELETE TOP (5000)` in a loop.
- **No backup.** Copy the rows first with `SELECT ... INTO dbo.Customers_Dupes_Backup`. Then you can bring them back.

## Follow-up versions

- **Keep the latest row.** Use `ORDER BY CustomerId DESC` or `ORDER BY CreatedAt DESC`.
- **Merge data before deleting.** For example, keep the phone number from a duplicate when the kept row has none. Do an `UPDATE` with a join first.
- **Do it from .NET.** Run the SQL with `ExecuteSqlRawAsync` in EF Core, or call a stored procedure. Loading rows into C# and deleting one by one is slow.

## Remember this

- `ROW_NUMBER() OVER (PARTITION BY dup_cols ORDER BY keep_rule)`, then `DELETE ... WHERE Rn > 1`.
- You can delete through a CTE in SQL Server.
- Old way: `DELETE ... WHERE EXISTS` a copy with a smaller ID.
- Be safe: `SELECT` first, use a transaction, take a backup, fix foreign keys, then add a unique index.

## Problem 5: Swap values with one UPDATE

A `Staff` table stored `M` and `F` the wrong way round. Swap them with one statement and no temporary value.

```sql
CREATE TABLE dbo.Staff (StaffId INT PRIMARY KEY, Name NVARCHAR(50) NOT NULL, Gender CHAR(1) NULL);
INSERT INTO dbo.Staff VALUES (1, N'Asha', 'F'), (2, N'Ravi', 'M'), (3, N'Meena', 'F'), (4, N'Kiran', NULL);
```

## What the interviewer is checking

- Do you know `CASE` inside `UPDATE`?
- Do you know why one statement is safe, and two statements are not?
- Do you protect rows that hold `NULL` or another value?

## Think before you code

1. Two separate updates fail. First `M` becomes `F`, then every `F` becomes `M`, including the new ones.
2. One `UPDATE` reads the old value of each row and writes the new one.
3. A `CASE` decides the new value for each row.
4. The `ELSE` keeps `NULL` and any other value as it is.

## Solution

```sql
UPDATE dbo.Staff
SET Gender = CASE Gender
                 WHEN 'M' THEN 'F'
                 WHEN 'F' THEN 'M'
                 ELSE Gender          -- without ELSE, other rows would become NULL
             END;
```

Cost: one pass over the table, O(n).

## Dry run

| StaffId | Old value | `CASE` result |
| --- | --- | --- |
| 1 | F | M |
| 2 | M | F |
| 3 | F | M |
| 4 | NULL | NULL |

The message says four rows were affected, because there is no `WHERE`.

## Edge cases

- **Missing `ELSE`.** Every value that is not `M` or `F` becomes `NULL`.
- **Only real changes.** Add `WHERE Gender IN ('M', 'F')` to skip other rows.
- **Big tables.** One update holds many locks. Run it in a quiet window, or in batches by key range.

## Follow-up versions

- **Swap two columns.** `UPDATE t SET A = B, B = A` works in SQL Server, because the right side uses old values.
- **Same in MySQL.** MySQL applies assignments from left to right, so the column swap gives a different result.

## Remember this

- `UPDATE` with `CASE` swaps values in one step.
- Keep an `ELSE`, or other values turn into `NULL`.
- The right side of `SET` sees the old row values in SQL Server.

## Problem 6: Turn rows into columns (pivot)

Show one row per region, with one column of sales for each month.

```sql
CREATE TABLE dbo.Sales (Region VARCHAR(10) NOT NULL, SaleMonth CHAR(3) NOT NULL, Amount DECIMAL(10,2) NOT NULL);
INSERT INTO dbo.Sales VALUES
('North','Jan',100), ('North','Feb',150), ('North','Jan',20),
('South','Jan',200), ('South','Feb',50),  ('South','Mar',70);
```

## What the interviewer is checking

- Can you do it with `SUM` and `CASE`, which works in every database?
- Do you know the `PIVOT` operator and its trap?
- What do you do when the month list is not known in advance?

## Think before you code

1. The result has one row per region, so group by `Region`.
2. Each month column sums only the rows of that month.
3. A `CASE` inside `SUM` picks those rows.

## Solution

Conditional aggregation, the most portable way:

```sql
SELECT Region,
       SUM(CASE WHEN SaleMonth = 'Jan' THEN Amount ELSE 0 END) AS Jan,
       SUM(CASE WHEN SaleMonth = 'Feb' THEN Amount ELSE 0 END) AS Feb,
       SUM(CASE WHEN SaleMonth = 'Mar' THEN Amount ELSE 0 END) AS Mar
FROM dbo.Sales
GROUP BY Region;
```

With the `PIVOT` operator (SQL Server 2005 and later):

```sql
SELECT Region, [Jan], [Feb], [Mar]
FROM (SELECT Region, SaleMonth, Amount FROM dbo.Sales) AS src   -- only these three columns
PIVOT (SUM(Amount) FOR SaleMonth IN ([Jan], [Feb], [Mar])) AS p;
```

Cost: one scan and one group, about O(n).

## Dry run

| Region | Jan | Feb | Mar |
| --- | --- | --- | --- |
| North | 120 | 150 | 0 |
| South | 200 | 50 | 70 |

With `PIVOT`, North shows `NULL` for March instead of 0. Wrap the column in `ISNULL` to show 0.

## Edge cases

- **Extra columns in the source.** `PIVOT` groups by every column you do not name. A stray `Id` column gives one row per sale.
- **A month with no rows.** It still appears as a column, with `NULL` or 0.
- **Unknown month list.** Column names must be fixed text, so you need dynamic SQL.

## Follow-up versions

- **Dynamic columns (SQL Server 2017 and later).** Build the column list with `STRING_AGG` and `QUOTENAME`, then run it with `sp_executesql`:

```sql
DECLARE @cols NVARCHAR(MAX) =
    (SELECT STRING_AGG(CAST(QUOTENAME(SaleMonth) AS NVARCHAR(MAX)), ',')
     FROM (SELECT DISTINCT SaleMonth FROM dbo.Sales) AS m);

DECLARE @sql NVARCHAR(MAX) = N'SELECT Region, ' + @cols + N'
    FROM (SELECT Region, SaleMonth, Amount FROM dbo.Sales) AS src
    PIVOT (SUM(Amount) FOR SaleMonth IN (' + @cols + N')) AS p;';
EXEC sys.sp_executesql @sql;
```

- **The other direction.** `UNPIVOT`, or `CROSS APPLY (VALUES ...)`, turns columns back into rows.

## Remember this

- `SUM(CASE WHEN ... THEN Amount END)` with `GROUP BY` is the safe pivot.
- `PIVOT` groups by every column you do not mention.
- Unknown column lists need dynamic SQL with `QUOTENAME`.
