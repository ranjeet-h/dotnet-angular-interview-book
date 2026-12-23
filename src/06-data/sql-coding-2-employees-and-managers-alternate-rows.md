# SQL coding 2: employees and managers, alternate rows

> Type: B · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

Interviewers love the employee and manager table. One table points to itself, so it tests self joins, outer joins, `NULL` handling and recursive CTEs. The last problem on this page, alternate rows, tests whether you know that a table has no built-in row order. All code is T-SQL for SQL Server.

Sample data for every problem on this page:

```sql
CREATE TABLE dbo.Employees
(
    EmployeeId INT PRIMARY KEY,
    Name       NVARCHAR(50)  NOT NULL,
    Salary     DECIMAL(10,2) NOT NULL,
    ManagerId  INT NULL REFERENCES dbo.Employees (EmployeeId)   -- points to the same table
);

INSERT INTO dbo.Employees (EmployeeId, Name, Salary, ManagerId) VALUES
(1, N'Sunita', 150000, NULL),   -- the CEO has no manager
(2, N'Rahul',   90000, 1),
(3, N'Priya',   95000, 1),
(4, N'Arjun',   60000, 2),
(5, N'Kavya',   95000, 2),      -- earns more than the manager, Rahul
(6, N'Vikram',  50000, 3),
(7, N'Sneha',   55000, 4);
```

The tree looks like this:

```mermaid
flowchart TD
    S[1 Sunita] --> R[2 Rahul]
    S --> P[3 Priya]
    R --> A[4 Arjun]
    R --> K[5 Kavya]
    P --> V[6 Vikram]
    A --> N[7 Sneha]
```

## Problem 1: Show each employee with their manager's name

List every employee and the name of their manager. The CEO must appear too.

## What the interviewer is checking

- Do you know a **self join**? That means joining a table to itself with two aliases.
- Do you use a `LEFT JOIN`, so the CEO with no manager is not lost?
- Can you show a clear value instead of `NULL`?

## Think before you code

1. Use the table twice. Alias `e` is the employee. Alias `m` is the manager.
2. Join on `m.EmployeeId = e.ManagerId`. The employee's `ManagerId` is the manager's `EmployeeId`.
3. An `INNER JOIN` drops Sunita, because her `ManagerId` is `NULL`. Use `LEFT JOIN` to keep her.
4. Show "No manager" with `ISNULL` or `COALESCE`.

## Solution

```sql
SELECT e.EmployeeId,
       e.Name                          AS Employee,
       ISNULL(m.Name, N'No manager')   AS Manager
FROM dbo.Employees e
LEFT JOIN dbo.Employees m              -- LEFT keeps the CEO
       ON m.EmployeeId = e.ManagerId
ORDER BY e.EmployeeId;
```

Cost: one pass over the employees, and one primary key lookup per row for the manager. That is O(n log n) with seeks, or O(n) with a hash join. Space is O(n) for the result.

## Dry run

| Employee | ManagerId | Matching manager row | Manager shown |
| --- | --- | --- | --- |
| Sunita | NULL | none | No manager |
| Rahul | 1 | Sunita | Sunita |
| Priya | 1 | Sunita | Sunita |
| Arjun | 2 | Rahul | Rahul |
| Kavya | 2 | Rahul | Rahul |
| Vikram | 3 | Priya | Priya |
| Sneha | 4 | Arjun | Arjun |

Seven rows. With an `INNER JOIN` you would get six, without Sunita.

## Edge cases

- **The CEO.** `ManagerId` is `NULL`. Only an outer join keeps the row.
- **A manager ID that does not exist.** Without the foreign key, bad data can point to ID 99. The `LEFT JOIN` shows "No manager" for it too. Keep the foreign key to stop this.
- **Two managers with the same name.** Show the manager's ID as well, so the result is clear.

## Follow-up versions

- **Show the manager's manager too.** Add a second `LEFT JOIN dbo.Employees mm ON mm.EmployeeId = m.ManagerId`.
- **Only employees without a manager.** `WHERE ManagerId IS NULL`. Never write `= NULL`, because it is never true.
- **Same thing in EF Core.** Add a `Manager` navigation property and select `e.Manager.Name`. EF Core writes a `LEFT JOIN` for an optional relationship.

## Remember this

- A self join uses the same table twice, with two aliases.
- `LEFT JOIN` keeps rows with no match, like the CEO.
- Join on `m.EmployeeId = e.ManagerId`. Say it slowly; people mix up the sides.

## Problem 2: Employees who earn more than their manager

List each employee whose salary is higher than their manager's salary.

## What the interviewer is checking

- Can you compare two columns from two copies of the same table?
- Do you choose the right join? Here an `INNER JOIN` is correct.

## Think before you code

1. Self join employee `e` to manager `m`, like problem 1.
2. Keep rows where `e.Salary > m.Salary`.
3. The CEO has no manager, so there is nothing to compare. An `INNER JOIN` drops that row, which is what we want.

## Solution

```sql
SELECT e.Name   AS Employee,
       e.Salary AS EmployeeSalary,
       m.Name   AS Manager,
       m.Salary AS ManagerSalary
FROM dbo.Employees e
JOIN dbo.Employees m ON m.EmployeeId = e.ManagerId   -- INNER: no manager, no comparison
WHERE e.Salary > m.Salary;
```

Cost: the same as problem 1, O(n log n) or O(n).

## Dry run

| Employee | Salary | Manager | Manager salary | Employee earns more? |
| --- | --- | --- | --- | --- |
| Rahul | 90000 | Sunita | 150000 | No |
| Priya | 95000 | Sunita | 150000 | No |
| Arjun | 60000 | Rahul | 90000 | No |
| Kavya | 95000 | Rahul | 90000 | Yes |
| Vikram | 50000 | Priya | 95000 | No |
| Sneha | 55000 | Arjun | 60000 | No |

Output: one row, `Kavya 95000 Rahul 90000`.

## Edge cases

- **Equal salaries.** `>` leaves them out. Ask if "more than" should include "equal to".
- **`NULL` salary.** A comparison with `NULL` is unknown, so the row is left out. Our column is `NOT NULL`, so this cannot happen here.

## Follow-up versions

- **Employees who earn more than the average in their team.** Use `AVG(Salary) OVER (PARTITION BY ManagerId)` in a CTE, then compare.
- **Highest paid person under each manager.** Use `ROW_NUMBER() OVER (PARTITION BY ManagerId ORDER BY Salary DESC)` and keep row 1.

## Remember this

- Compare columns from two aliases of the same table.
- Pick the join type by asking: "Do I need rows with no match?" Here, no.

## Problem 3: Count direct reports, and find employees who manage nobody

Show each employee with the number of people who report directly to them. Then list the employees who manage nobody.

## What the interviewer is checking

- Do you count from the manager side with a `LEFT JOIN`, so people with zero reports appear?
- Do you use `COUNT(column)` and not `COUNT(*)`?
- Do you know the `NOT IN` with `NULL` trap?

## Think before you code

1. Start from every employee as a possible manager `m`.
2. `LEFT JOIN` the employees `e` who report to them: `e.ManagerId = m.EmployeeId`.
3. Group by the manager and count `e.EmployeeId`. `COUNT(column)` skips `NULL`, so a person with no reports gets 0. `COUNT(*)` would give 1.
4. For "manages nobody", use `NOT EXISTS`.

## Solution

```sql
SELECT m.EmployeeId,
       m.Name,
       COUNT(e.EmployeeId) AS DirectReports      -- counts only real matches
FROM dbo.Employees m
LEFT JOIN dbo.Employees e ON e.ManagerId = m.EmployeeId
GROUP BY m.EmployeeId, m.Name
ORDER BY DirectReports DESC, m.EmployeeId;
```

Employees who manage nobody, the safe way:

```sql
SELECT m.EmployeeId, m.Name
FROM dbo.Employees m
WHERE NOT EXISTS (SELECT 1 FROM dbo.Employees e
                  WHERE e.ManagerId = m.EmployeeId);
```

The trap. This query looks right, but it returns **no rows**:

```sql
SELECT Name
FROM dbo.Employees
WHERE EmployeeId NOT IN (SELECT ManagerId FROM dbo.Employees);  -- the list has a NULL (Sunita's)
```

`NOT IN` means "not equal to every value in the list". Comparing with `NULL` gives "unknown", never true. So no row passes. Fix it with `NOT EXISTS`, or add `WHERE ManagerId IS NOT NULL` inside the subquery.

Cost: one join and one group, about O(n log n). `NOT EXISTS` becomes an anti semi join, which is fast with an index on `ManagerId`.

## Dry run

| Manager | Reports found by the `LEFT JOIN` | `COUNT(e.EmployeeId)` |
| --- | --- | --- |
| Sunita | Rahul, Priya | 2 |
| Rahul | Arjun, Kavya | 2 |
| Priya | Vikram | 1 |
| Arjun | Sneha | 1 |
| Kavya | none (one row with `NULL`) | 0 |
| Vikram | none | 0 |
| Sneha | none | 0 |

The `NOT EXISTS` query returns Kavya, Vikram and Sneha.

The `NOT IN` list is `NULL, 1, 1, 2, 2, 3, 4`. For Kavya (5), the check is `5 <> NULL AND 5 <> 1 AND ...`. The first part is unknown, so the whole check is not true. The row is dropped.

## Edge cases

- **`COUNT(*)` instead of `COUNT(e.EmployeeId)`.** People with no reports show 1, because the `LEFT JOIN` still makes one row for them.
- **`NULL` in a `NOT IN` list.** Always use `NOT EXISTS` when the column can be `NULL`.
- **Index.** Add an index on `ManagerId`. SQL Server does not index foreign keys for you.

## Follow-up versions

- **Managers with more than one direct report.** Add `HAVING COUNT(e.EmployeeId) > 1`. Result: Sunita and Rahul.
- **Only people who are managers.** Use an `INNER JOIN`, or `WHERE EXISTS`.
- **Total reports, not only direct ones.** Count the rows from the recursive CTE in problem 4, minus the manager.

## Remember this

- Count from the manager side with a `LEFT JOIN` and `COUNT(column)`.
- `NOT IN` with a `NULL` in the list returns nothing. Use `NOT EXISTS`.
- Index the `ManagerId` column.

## Problem 4: Everyone under a manager, at every level

Show all people under Rahul, at any depth, with their level and the path from Rahul.

## What the interviewer is checking

- Do you know a **recursive CTE**? It is a CTE that refers to itself to walk a tree.
- Do you know the two parts: the anchor and the recursive member?
- Do you know `MAXRECURSION` and what happens with bad data?

## Think before you code

1. **Anchor query:** the starting row, Rahul. Level 0.
2. **Recursive query:** join `Employees` to the rows found so far, where `e.ManagerId = c.EmployeeId`. Level goes up by 1.
3. SQL Server repeats step 2 with only the new rows. It stops when a round finds no new rows.
4. Build a path string so the output can be sorted like a tree.
5. The anchor and recursive parts must have the same column types. So cast the path to the same `NVARCHAR` size in both.

## Solution

```sql
DECLARE @ManagerId INT = 2;   -- Rahul

WITH Team AS
(
    -- Anchor: where the walk starts
    SELECT EmployeeId, Name, ManagerId, 0 AS Level,
           CAST(Name AS NVARCHAR(400)) AS Path
    FROM dbo.Employees
    WHERE EmployeeId = @ManagerId

    UNION ALL

    -- Recursive part: people whose manager is a row we already found
    SELECT e.EmployeeId, e.Name, e.ManagerId, t.Level + 1,
           CAST(t.Path + N' > ' + e.Name AS NVARCHAR(400))
    FROM dbo.Employees e
    JOIN Team t ON e.ManagerId = t.EmployeeId
)
SELECT REPLICATE(N'    ', Level) + Name AS OrgChart, Level, Path
FROM Team
ORDER BY Path
OPTION (MAXRECURSION 100);    -- 100 is the default; 0 means no limit
```

Cost: each employee under Rahul is visited once, so O(n) rows. Each round joins to `Employees`, so an index on `ManagerId` matters.

## Dry run

| Round | Rows found | Level | Path |
| --- | --- | --- | --- |
| Anchor | Rahul | 0 | Rahul |
| 1 | Arjun, Kavya (manager 2) | 1 | Rahul > Arjun, Rahul > Kavya |
| 2 | Sneha (manager 4) | 2 | Rahul > Arjun > Sneha |
| 3 | nobody has manager 7 | | stop |

Output, sorted by path:

```text
OrgChart              Level  Path
Rahul                 0      Rahul
    Arjun             1      Rahul > Arjun
        Sneha         2      Rahul > Arjun > Sneha
    Kavya             1      Rahul > Kavya
```

## Edge cases

- **Type mismatch.** Without the `CAST`, you get an error like "Types don't match between the anchor and the recursive part". Cast both sides to the same type and size.
- **A loop in the data.** If A manages B and B manages A, the CTE never ends by itself. It stops at the recursion limit with an error: "The maximum recursion 100 has been exhausted". Fix the data, and add a check that skips IDs already in the path.
- **Very deep trees.** Raise the limit with `OPTION (MAXRECURSION 1000)`, or use `0` for no limit if you trust the data.
- **Sorting by path.** Names sort as text. Two managers with the same name can mix. Use a path of zero-padded IDs if that matters.

## Follow-up versions

- **Walk upward: the chain from Sneha to the CEO.** Start the anchor at Sneha. In the recursive part, join `m.EmployeeId = t.ManagerId`. Result: Sneha, Arjun, Rahul, Sunita.
- **Whole company from the top.** Anchor on `WHERE ManagerId IS NULL`.
- **Other ways to store a tree.** SQL Server 2008 and later has the `hierarchyid` data type. Some teams also store a path column, like `/1/2/4/`.
- **Same in C#.** Load all employees once into a dictionary by `ManagerId`, then walk it. Do not call the database once per level.

## Remember this

- Recursive CTE = anchor `UNION ALL` recursive part that joins back to the CTE.
- It stops when a round finds no new rows.
- Default limit is 100 levels. `OPTION (MAXRECURSION n)` changes it; `0` means no limit.
- Cast text columns to the same type in both parts.

## Problem 5: Alternate rows (odd and even rows)

Return every other row: the 1st, 3rd, 5th and so on. Then the even rows.

## What the interviewer is checking

- Do you know that a table has **no built-in order**? "Row 3" only means something after an `ORDER BY`.
- Do you use `ROW_NUMBER`, not the ID column?
- Can you do "every Nth row"?

## Think before you code

1. Ask: "Odd rows in which order?" Here, by `EmployeeId`.
2. Number the rows with `ROW_NUMBER() OVER (ORDER BY EmployeeId)`.
3. Keep rows where the number is odd: `Rn % 2 = 1`. The `%` operator gives the remainder after division.
4. Do not use `EmployeeId % 2`. IDs have gaps after deletes, so odd IDs are not odd rows.

## Solution

```sql
WITH Numbered AS
(
    SELECT EmployeeId, Name,
           ROW_NUMBER() OVER (ORDER BY EmployeeId) AS Rn   -- 1, 2, 3 ... with no gaps
    FROM dbo.Employees
)
SELECT EmployeeId, Name
FROM Numbered
WHERE Rn % 2 = 1          -- odd rows; use = 0 for even rows
ORDER BY Rn;
```

The old way, without window functions. Count how many rows come before each row:

```sql
SELECT e1.EmployeeId, e1.Name
FROM dbo.Employees e1
WHERE (SELECT COUNT(*) FROM dbo.Employees e2
       WHERE e2.EmployeeId <= e1.EmployeeId) % 2 = 1;   -- this count is the row number
```

Cost: `ROW_NUMBER` needs the rows in order. With the primary key on `EmployeeId`, that is one ordered scan, O(n). The old way is O(n²).

## Dry run

| EmployeeId | Name | Rn | Rn % 2 | Odd row? |
| --- | --- | --- | --- | --- |
| 1 | Sunita | 1 | 1 | Yes |
| 2 | Rahul | 2 | 0 | No |
| 3 | Priya | 3 | 1 | Yes |
| 4 | Arjun | 4 | 0 | No |
| 5 | Kavya | 5 | 1 | Yes |
| 6 | Vikram | 6 | 0 | No |
| 7 | Sneha | 7 | 1 | Yes |

Odd rows: Sunita, Priya, Kavya, Sneha. Even rows: Rahul, Arjun, Vikram.

Why the ID trick fails. Suppose ID 3 is missing, for example after a delete. The IDs left are 1, 2, 4, 5, 6, 7.

- `ROW_NUMBER` gives 1 to 6. Odd rows are IDs 1, 4 and 6.
- `EmployeeId % 2 = 1` gives IDs 1, 5 and 7. That is wrong.

## Edge cases

- **No `ORDER BY` in `OVER`.** `ROW_NUMBER()` needs one. The order you choose decides which rows are "odd".
- **Ties in the order column.** If you order by `Salary`, Priya and Kavya both have 95000. Their numbers can swap between runs. Add a tie-breaker: `ORDER BY Salary, EmployeeId`.
- **Empty table.** No rows, no error.

## Follow-up versions

- **Every 3rd row.** `WHERE Rn % 3 = 0`.
- **Rows 11 to 20 (paging).** `ORDER BY EmployeeId OFFSET 10 ROWS FETCH NEXT 10 ROWS ONLY` on SQL Server 2012 and later. Before that, `WHERE Rn BETWEEN 11 AND 20`.
- **The 4th row only.** `WHERE Rn = 4`, or `OFFSET 3 ROWS FETCH NEXT 1 ROWS ONLY`.

## Remember this

- A table has no row order. Always say which `ORDER BY` defines "odd" and "even".
- `ROW_NUMBER() OVER (ORDER BY ...)` then `Rn % 2 = 1` for odd, `= 0` for even.
- Never use the ID for this. IDs have gaps.
