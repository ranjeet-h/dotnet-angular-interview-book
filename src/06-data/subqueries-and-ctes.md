# Subqueries and CTEs

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A report needs "customers who spent more than the average customer". You first need the average, then the customers above it. One flat query cannot do both steps. So you put one query inside another. That inner query is a **subquery**.

Later, the query grows to four nested levels. Nobody can read it. Then HR asks for the full reporting chain under one manager, at any depth. A plain join cannot do that. **CTEs** make long queries readable, and **recursive CTEs** walk trees like org charts and category menus.

## The idea in plain words

Think of cooking from a recipe. "Make the gravy" is a small task inside the bigger task "make paneer butter masala". You finish the small task first, then use its result.

- A **subquery** is the small task written right inside the big task, in brackets.
- A **CTE** is the small task written at the top of the recipe with a name, like "Step A: gravy". The main recipe then says "add Step A". It is easier to read.
- A **recursive CTE** is a step that repeats on its own result. "Fold the dough, then fold the folded dough again", until a stop rule is met.

A **CTE** (common table expression) is a named, temporary result set that you define with `WITH` and use in the very next statement.

## How it works

### Kinds of subqueries

1. **Scalar subquery:** returns one value. You can use it like a column or a constant: `WHERE Amount > (SELECT AVG(Amount) FROM dbo.Orders)`.
2. **Multi-row subquery:** returns a list. Use it with `IN`, `NOT IN`, `ANY` or `ALL`.
3. **Correlated subquery:** uses a column from the outer query. Logically, it runs once for each outer row. Example: each order's amount compared with the average of the same customer.
4. **Derived table:** a subquery in the FROM clause, with an alias: `FROM (SELECT ...) AS t`.
5. **EXISTS subquery:** returns TRUE if at least one row exists. SQL Server stops at the first match.

If a scalar subquery returns more than one row, SQL Server stops with error 512, "Subquery returned more than 1 value".

### How a CTE works

1. You write `WITH Name AS (query)` before the main statement.
2. The main statement uses `Name` like a table.
3. You can define several CTEs, separated by commas. A later CTE can use an earlier one.
4. The CTE lives only for that one statement. The next statement cannot see it.
5. SQL Server does **not** save the CTE result. It expands the CTE into the main query, like a view. If you use the CTE twice, SQL Server may run it twice.

### How a recursive CTE works

```mermaid
flowchart TD
    A[Anchor part: the starting rows, like the CEO] --> U[UNION ALL]
    U --> R[Recursive part: join the table to the rows found last time]
    R -->|new rows found| R
    R -->|no new rows| S[Stop and return all rows]
```

1. The **anchor member** runs once. It gives the starting rows.
2. The **recursive member** joins the table to the rows from the last round. It finds the next level.
3. Step 2 repeats until a round returns no rows.
4. All rounds join together with `UNION ALL`.
5. SQL Server stops after 100 rounds by default, as a safety net. Change it with `OPTION (MAXRECURSION n)`. The highest value is 32767, and 0 means no limit.

## Code you would write at work

Scalar and correlated subqueries (all versions of SQL Server, and Azure SQL):

```sql
-- Orders above the overall average: scalar subquery
SELECT OrderId, Amount
FROM dbo.Orders
WHERE Amount > (SELECT AVG(Amount) FROM dbo.Orders);

-- Orders above that customer's own average: correlated subquery
SELECT o.OrderId, o.CustomerId, o.Amount
FROM dbo.Orders AS o
WHERE o.Amount > (SELECT AVG(i.Amount)
                  FROM dbo.Orders AS i
                  WHERE i.CustomerId = o.CustomerId);  -- uses the outer row
```

The same report as a CTE chain. Each step has a name, so it reads from top to bottom (SQL Server 2005 and later):

```sql
WITH CustomerSpend AS (
    SELECT CustomerId, SUM(Amount) AS Total
    FROM dbo.Orders
    GROUP BY CustomerId
),
AverageSpend AS (
    SELECT AVG(Total) AS AvgTotal FROM CustomerSpend   -- uses the first CTE
)
SELECT c.Name, cs.Total
FROM CustomerSpend AS cs
JOIN dbo.Customers AS c ON c.CustomerId = cs.CustomerId
CROSS JOIN AverageSpend AS a
WHERE cs.Total > a.AvgTotal;
```

Recursive CTE: the whole org chart with levels and a path:

```sql
WITH Org AS (
    SELECT EmployeeId, Name, ManagerId, 0 AS Lvl,
           CAST(Name AS NVARCHAR(4000)) AS Path      -- same type in both parts, or it fails
    FROM dbo.Employees
    WHERE ManagerId IS NULL                          -- anchor: the CEO
    UNION ALL
    SELECT e.EmployeeId, e.Name, e.ManagerId, o.Lvl + 1,
           CAST(o.Path + N' > ' + e.Name AS NVARCHAR(4000))
    FROM dbo.Employees AS e
    JOIN Org AS o ON e.ManagerId = o.EmployeeId      -- recursive: the next level down
)
SELECT Lvl, Name, Path FROM Org
ORDER BY Path
OPTION (MAXRECURSION 50);                            -- stop runaway loops in bad data
```

With this data: Asha (CEO), Ravi and Meena under Asha, John under Ravi, Kiran under John. The result is:

| Lvl | Name | Path |
| --- | --- | --- |
| 0 | Asha | Asha |
| 1 | Meena | Asha > Meena |
| 1 | Ravi | Asha > Ravi |
| 2 | John | Asha > Ravi > John |
| 3 | Kiran | Asha > Ravi > John > Kiran |

Walking up instead of down: the chain of managers above Kiran. Join on `e.EmployeeId = c.ManagerId`, the reverse direction:

```sql
WITH Chain AS (
    SELECT EmployeeId, Name, ManagerId FROM dbo.Employees WHERE EmployeeId = 5  -- Kiran
    UNION ALL
    SELECT e.EmployeeId, e.Name, e.ManagerId
    FROM dbo.Employees AS e
    JOIN Chain AS c ON e.EmployeeId = c.ManagerId    -- go up one level
)
SELECT Name FROM Chain;   -- Kiran, John, Ravi, Asha
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2000 | Subqueries and derived tables only. No CTEs. Trees needed loops or temp tables. | "Before 2005, hierarchies needed WHILE loops." |
| SQL Server 2005 to 2008 R2 | CTEs and recursive CTEs arrived in 2005. 2008 added the `hierarchyid` type for trees. | "Recursive CTEs have been there since 2005, so every version we support has them." |
| SQL Server 2012 to 2019 | No change to CTE syntax. The optimizer still inlines CTEs and does not cache their results. | "A CTE is not a temp table. Use a temp table if you need to reuse a big result." |
| SQL Server 2022, 2025 and Azure SQL | `GENERATE_SERIES` (2022) makes number and date lists without a recursive CTE. CTE rules unchanged. | "For a list of dates on 2022, I use GENERATE_SERIES, not a recursive CTE." |
| EF6 and EF Core | LINQ subqueries become SQL subqueries. LINQ has no recursive query. | "For a recursive tree, we call a view or use `FromSql` with a CTE." |

## Interview questions

### Q1. What is a CTE, and why use it instead of a subquery?

**Say this first:** A CTE is a named, temporary result defined with `WITH` and used by the next statement. It makes long queries readable, because each step has a name and reads top to bottom. It can also be used more than once in the query, and it can be recursive.

<details>
<summary>Deeper answer</summary>

For SQL Server, a normal CTE and the same derived table usually get the **same plan**. A CTE is about readability, not speed.

Rules:

- It lives for one statement only: SELECT, INSERT, UPDATE, DELETE or MERGE.
- The statement before `WITH` must end with a semicolon. That is why people write `;WITH`.
- You cannot use ORDER BY inside a CTE unless you also use TOP, OFFSET or FOR XML.

</details>

**Follow-ups:**
- Is a CTE faster than a subquery? (Usually the same plan.)
- Can you use a CTE in a view? (Yes.)

**Avoid saying:** "A CTE stores data in tempdb like a temp table." It does not store anything.

### Q2. What is a correlated subquery?

**Say this first:** A correlated subquery uses a column from the outer query. So logically it runs once for each outer row. An example is comparing each order with the average of the same customer.

<details>
<summary>Deeper answer</summary>

"Runs once per row" is the logical meaning. The optimizer often rewrites it as a join, so it can be fast. But a correlated scalar subquery in the SELECT list, on a big table, with no index, can become slow.

Ways to rewrite:

- Group once in a CTE, then join to it.
- Use a window function: `AVG(Amount) OVER (PARTITION BY CustomerId)`.
- Use `CROSS APPLY` when you need more than one column.

</details>

**Follow-ups:**
- How would you rewrite it with a window function?
- What is the difference between a correlated subquery and a join?

**Avoid saying:** "Correlated subqueries are always slow." Check the plan. SQL Server often turns them into joins.

### Q3. How does a recursive CTE work?

**Say this first:** It has two parts joined with UNION ALL. The anchor part gives the starting rows, like the CEO. The recursive part joins the table to the rows found in the last round. It repeats until no new rows come back.

<details>
<summary>Deeper answer</summary>

Things that go wrong:

- **Endless loop:** bad data, like an employee who is their own manager, makes a cycle. SQL Server stops after 100 rounds with error 530. Use `OPTION (MAXRECURSION n)`, and clean the data.
- **Type mismatch:** the anchor and recursive parts must return the same types. A string path grows each round, so cast both parts to the same type, like `NVARCHAR(4000)`.
- **Missing UNION ALL:** the anchor and recursive parts must join with `UNION ALL`. Plain `UNION` is not allowed between them.

Common uses: org charts, category trees, bill of materials and folder paths.

</details>

**Follow-ups:**
- What is the default MAXRECURSION? (100. The highest is 32767. 0 means no limit.)
- How do you stop cycles? (Keep a path and check that the new ID is not already in it.)

**Avoid saying:** "Recursive CTEs run until the server runs out of memory." The default limit stops them at 100 rounds.

### Q4. What is the difference between a CTE, a temp table and a derived table?

**Say this first:** A derived table and a CTE are both inline. SQL Server expands them into the main query and stores nothing. A temp table stores real rows in tempdb, has statistics and can have indexes. I use a temp table when I need a big result many times.

<details>
<summary>Deeper answer</summary>

| | Derived table | CTE | Temp table |
| --- | --- | --- | --- |
| Stores data | No | No | Yes, in tempdb |
| Lives for | One query | One statement | The session or procedure |
| Can be used twice | No, write it again | Yes, but may run twice | Yes, read from storage |
| Recursive | No | Yes | No |
| Indexes and statistics | No | No | Yes |

A big CTE used three times in one query can run three times. Saving it in a temp table first can be much faster.

</details>

**Follow-ups:**
- When is a temp table better than a CTE? (Reused, big, or needs an index.)
- What about a table variable? (See [Temp tables vs table variables](temp-tables-vs-table-variables.md).)

**Avoid saying:** "A CTE runs once and caches the result." SQL Server does not cache it.

### Q5. Can you update or delete through a CTE?

**Say this first:** Yes, if the CTE reads from one base table in a simple way. The change goes to that table. The common use is deleting duplicates with ROW_NUMBER inside a CTE.

<details>
<summary>Deeper answer</summary>

```sql
WITH Dups AS (
    SELECT ROW_NUMBER() OVER (PARTITION BY Email ORDER BY CustomerId) AS rn
    FROM dbo.Customers
)
DELETE FROM Dups WHERE rn > 1;   -- removes extra rows from dbo.Customers
```

The same rules apply as for updatable views. The change must affect only one base table. You cannot change a column that comes from an aggregate or DISTINCT.

</details>

**Follow-ups:**
- How else can you remove duplicates? (Copy distinct rows to a new table, or `DELETE` with a join on `MIN(Id)`.)
- Can you update a CTE that joins two tables? (Only if the update changes columns of one table.)

**Avoid saying:** "CTEs are read-only." They are not.

### Q6. What do ANY, ALL and IN mean with a subquery?

**Say this first:** `IN` checks if a value equals any value in the list. `> ANY` means greater than at least one value, so greater than the smallest. `> ALL` means greater than every value, so greater than the largest.

<details>
<summary>Deeper answer</summary>

`= ANY` is the same as `IN`. `<> ALL` is the same as `NOT IN`, so it has the same NULL problem. If the list has a NULL, `<> ALL` returns no rows.

Most teams write `MAX` or `MIN` instead, because it is clearer:

```sql
WHERE Salary > ALL (SELECT Salary FROM dbo.Employees WHERE Dept = 'HR')
-- same result as long as HR has salaries:
WHERE Salary > (SELECT MAX(Salary) FROM dbo.Employees WHERE Dept = 'HR')
```

There is one edge case. If the subquery returns no rows, `> ALL` is TRUE for every row. `> MAX(...)` compares with NULL, so it returns no rows.

</details>

**Follow-ups:**
- What does `SOME` mean? (The same as `ANY`.)
- Why is `NOT IN` risky with NULLs?

**Avoid saying:** "ANY and ALL are the same." They mean the smallest and the largest.

### Q7. How do you generate a list of dates between two dates?

**Say this first:** On SQL Server 2022 and Azure SQL, I use `GENERATE_SERIES` with `DATEADD`. On older versions, I use a recursive CTE or a permanent calendar table. For reports, a calendar table is best, because you can store holidays and financial years in it.

<details>
<summary>Deeper answer</summary>

```sql
-- Any version since 2005
DECLARE @From DATE = '2026-01-01', @To DATE = '2026-12-31';
WITH Days AS (
    SELECT @From AS D
    UNION ALL
    SELECT DATEADD(DAY, 1, D) FROM Days WHERE D < @To
)
SELECT D FROM Days OPTION (MAXRECURSION 0);   -- 365 rows is more than the default 100

-- SQL Server 2022 and later
SELECT DATEADD(DAY, value, @From) AS D
FROM GENERATE_SERIES(0, DATEDIFF(DAY, @From, @To));
```

The recursive CTE works row by row, so it is slow for long ranges. Use it for small ranges only.

</details>

**Follow-ups:**
- Why do you need MAXRECURSION here? (A year has more than 100 days.)
- How do you show zero sales for days with no sales? (LEFT JOIN the date list to the sales.)

**Avoid saying:** "Use a WHILE loop with INSERT." It works, but it is the slowest way.

## Mistakes in real projects

1. **Scalar subquery that sometimes returns two rows.** It works in testing and fails in production with error 512. Fix: make sure the subquery is unique, or use `TOP (1)` with ORDER BY on purpose.
2. **Using a CTE three times and expecting one run.** The heavy CTE runs three times. Fix: save the result in a temp table first.
3. **Forgetting the semicolon before WITH.** The batch fails with a syntax error. Fix: end the previous statement with `;`.
4. **No MAXRECURSION thought.** A date list fails after 100 days, or bad data causes a loop. Fix: set MAXRECURSION to the real need, and clean cycles in the data.
5. **Deep nesting of subqueries.** Nobody can read or debug the query. Fix: turn each level into a named CTE.

## Compare with

| | Subquery | CTE | View |
| --- | --- | --- | --- |
| Name | No | Yes, for one statement | Yes, saved in the database |
| Reuse | Only where written | Inside one statement | In any query |
| Recursive | No | Yes | Yes, a view can hold a recursive CTE |
| Stores data | No | No | No, unless it is an indexed view |
| Best for | A small, one-off value or list | Readable multi-step queries and trees | Shared logic and security |

## Where I used this

- Which query in your project has a recursive CTE? Was it an org chart, menu, category tree or something else?
- Did you ever hit error 512 or the MAXRECURSION error in production? What was the cause?
- Did you turn a deeply nested query into CTEs? Did the plan change?
- Did you move a heavy CTE into a temp table for speed? How much faster was it?

## Remember this

- A subquery is a query inside a query. A correlated one uses the outer row.
- A CTE is a named step for one statement. It stores nothing.
- A recursive CTE is an anchor, UNION ALL, and a recursive part. Default limit: 100 rounds.
- Cast both parts of a recursive CTE to the same type.
- Reuse a big result? Use a temp table, not a CTE.
