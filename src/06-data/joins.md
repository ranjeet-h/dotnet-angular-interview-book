# Joins

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

The sales team wants a list of all customers and their orders. The developer writes an INNER JOIN. The report looks fine, but 300 customers are missing. They never ordered, so the INNER JOIN dropped them.

Next week, a second report shows each order twice. The join matched each order to two address rows. Both bugs come from not knowing exactly which rows a join keeps. Interviewers test this all the time, often with a small table on a whiteboard.

## The idea in plain words

Think of a school with two lists. List A has students. List B has library cards. The clerk matches them by roll number.

- **INNER JOIN:** only students who have a card.
- **LEFT JOIN:** all students. If a student has no card, the card columns are blank (NULL).
- **RIGHT JOIN:** all cards. If a card has no student, the student columns are NULL.
- **FULL JOIN:** everyone from both lists, matched where possible.
- **CROSS JOIN:** every student paired with every card. Useful only for special cases.
- **SELF JOIN:** the list matched with itself, like a student and their class monitor from the same list.

A **join** combines rows from two tables into one result. The `ON` condition decides which rows match.

## How it works

Take two small tables. We will count rows, because interviewers ask exactly this.

| Table | Values in column `id` | Row count |
| --- | --- | --- |
| A | 1, 1, 2, NULL | 4 |
| B | 1, 1, 1, 3, NULL | 5 |

We join on `A.id = B.id`.

1. **INNER JOIN.** Each `1` in A matches three `1`s in B. That gives 2 × 3 = **6 rows**. The `2` and `3` find no match. NULL never equals anything, not even another NULL.
2. **LEFT JOIN.** The 6 matched rows, plus the A rows with no match: `2` and `NULL`. That is **8 rows**.
3. **RIGHT JOIN.** The 6 matched rows, plus the B rows with no match: `3` and `NULL`. That is **8 rows**.
4. **FULL JOIN.** The 6 matched rows, plus 2 from A and 2 from B. That is **10 rows**.
5. **CROSS JOIN.** No `ON`. Every row of A with every row of B: 4 × 5 = **20 rows**. This is called a **Cartesian product**.

We ran these counts in a database to confirm them.

```mermaid
flowchart LR
    Q{Which rows do you need?}
    Q -->|Only matches| I[INNER JOIN]
    Q -->|All from the left table| L[LEFT JOIN]
    Q -->|All from both tables| F[FULL JOIN]
    Q -->|Every pair| C[CROSS JOIN]
    Q -->|Left rows that have a match, no duplicates| E[EXISTS]
    Q -->|Left rows with no match| N[NOT EXISTS]
```

### How SQL Server runs a join

You write a **logical** join, like INNER or LEFT. SQL Server picks a **physical** join to run it. You see these in the execution plan:

- **Nested loops:** for each row on one side, look up matches on the other side. Fast when one side is small and the other has an index.
- **Merge join:** both sides are sorted on the join key. SQL Server walks down both lists together. Fast for big sorted inputs.
- **Hash match:** builds a hash table from the smaller side, then probes it with the bigger side. Good for big inputs with no useful index.

## Code you would write at work

All customers, with their order count, including customers with no orders (SQL Server 2008 and later, Azure SQL):

```sql
SELECT c.CustomerId, c.Name, COUNT(o.OrderId) AS OrderCount -- COUNT(col) skips NULLs, so no-order customers get 0
FROM dbo.Customers AS c
LEFT JOIN dbo.Orders AS o
       ON o.CustomerId = c.CustomerId
GROUP BY c.CustomerId, c.Name;
```

The filter trap with LEFT JOIN. Put filters on the right-hand table in `ON`, not in `WHERE`:

```sql
-- Keeps every customer. Shows only their Paid orders.
SELECT c.Name, o.OrderId
FROM dbo.Customers AS c
LEFT JOIN dbo.Orders AS o
       ON o.CustomerId = c.CustomerId
      AND o.Status = 'Paid';

-- Drops customers with no Paid order. The WHERE removes the NULL rows,
-- so this LEFT JOIN now acts like an INNER JOIN.
SELECT c.Name, o.OrderId
FROM dbo.Customers AS c
LEFT JOIN dbo.Orders AS o ON o.CustomerId = c.CustomerId
WHERE o.Status = 'Paid';
```

Self join: each employee with their manager's name. `ManagerId` points to another row in the same table:

```sql
SELECT e.Name AS Employee, m.Name AS Manager
FROM dbo.Employees AS e
LEFT JOIN dbo.Employees AS m        -- LEFT, so the CEO (no manager) still shows
       ON m.EmployeeId = e.ManagerId;
```

Customers with no orders. `NOT EXISTS` is the safe choice:

```sql
SELECT c.CustomerId, c.Name
FROM dbo.Customers AS c
WHERE NOT EXISTS (SELECT 1 FROM dbo.Orders AS o WHERE o.CustomerId = c.CustomerId);
```

Latest 3 orders per customer with `CROSS APPLY` (SQL Server 2005 and later). APPLY runs the inner query once for each outer row:

```sql
SELECT c.Name, x.OrderId, x.OrderDate
FROM dbo.Customers AS c
CROSS APPLY (SELECT TOP (3) o.OrderId, o.OrderDate
             FROM dbo.Orders AS o
             WHERE o.CustomerId = c.CustomerId
             ORDER BY o.OrderDate DESC) AS x; -- use OUTER APPLY to keep customers with no orders
```

The same LEFT JOIN from C# with LINQ (EF6 and EF Core). LINQ has no `LEFT JOIN` keyword, so you use `GroupJoin` and `DefaultIfEmpty`:

```csharp
var rows = from c in db.Customers
           join o in db.Orders on c.CustomerId equals o.CustomerId into orders
           from o in orders.DefaultIfEmpty()   // turns the join into LEFT JOIN
           select new { c.Name, OrderId = (int?)o.OrderId };
// .NET 10 adds LeftJoin and RightJoin LINQ methods. Check the docs for your EF Core version.
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2000 and older | Old outer join syntax `*=` and `=*` in the WHERE clause. | "We never use the old `*=` syntax. It is removed in modern versions." |
| SQL Server 2005 | Added `CROSS APPLY` and `OUTER APPLY`. The `*=` syntax works only in old compatibility levels. | "APPLY is great for top N per group and for calling table-valued functions." |
| SQL Server 2008 to 2016 | Join types unchanged. The optimizer keeps improving. | "The join types have been the same for years." |
| SQL Server 2017 and later | Added **adaptive joins**. In batch mode, SQL Server picks hash or nested loops at run time, based on the real row count. | "Since 2017, SQL Server can switch the physical join at run time." |
| SQL Server 2019, 2022, 2025 and Azure SQL | Batch mode works on normal rowstore tables (2019, Enterprise and Azure SQL). Join syntax unchanged. | "On Azure SQL we get the newest optimizer features first." |
| EF6, EF Core and LINQ | `Include` and navigation properties create joins for you. Before .NET 10, LINQ needs `GroupJoin` plus `DefaultIfEmpty` for a left join. | "I check the SQL that EF creates, to catch duplicate rows or missing joins." |

## Interview questions

### Q1. What is the difference between INNER JOIN and LEFT JOIN?

**Say this first:** INNER JOIN returns only rows that match in both tables. LEFT JOIN returns all rows from the left table, plus matches from the right. When the right side has no match, its columns are NULL.

<details>
<summary>Deeper answer</summary>

Example: customers and orders. INNER JOIN shows only customers who ordered. LEFT JOIN shows all customers. Customers with no order show NULL in the order columns.

A LEFT JOIN can also return **more** rows than the left table has. That happens when one left row matches many right rows.

`LEFT JOIN` and `LEFT OUTER JOIN` are the same. The word `OUTER` is optional.

</details>

**Follow-ups:**
- Can a LEFT JOIN return more rows than the left table? (Yes, when there are many matches.)
- How do you find left rows that have no match?

**Avoid saying:** "LEFT JOIN returns the same number of rows as the left table." Only when each left row matches at most one right row.

### Q2. Table A has 1, 1, 2, NULL. Table B has 1, 1, 1, 3, NULL. How many rows does each join return?

**Say this first:** INNER returns 6, because two 1s match three 1s. LEFT returns 8 and RIGHT returns 8. FULL returns 10, and CROSS returns 20. NULL never matches NULL in a join.

<details>
<summary>Deeper answer</summary>

Say the steps out loud:

- Matches: 2 × 3 = 6.
- LEFT adds A rows with no match: `2` and `NULL`. 6 + 2 = 8.
- RIGHT adds B rows with no match: `3` and `NULL`. 6 + 2 = 8.
- FULL adds both sides: 6 + 2 + 2 = 10.
- CROSS: 4 × 5 = 20.

The NULLs come back in LEFT, RIGHT and FULL as unmatched rows. They never match each other, because `NULL = NULL` is UNKNOWN, not TRUE.

</details>

**Follow-ups:**
- What if the join was `ON A.id <> B.id`?
- How would you make NULL match NULL? (`ON A.id = B.id OR (A.id IS NULL AND B.id IS NULL)`, or `IS NOT DISTINCT FROM` in SQL Server 2022.)

**Avoid saying:** "INNER returns 2, one for each 1." Duplicates multiply.

### Q3. Why does my LEFT JOIN act like an INNER JOIN?

**Say this first:** Because the WHERE clause filters a column from the right table. For unmatched rows that column is NULL, so the WHERE removes them. Move the filter into the ON clause to keep all left rows.

<details>
<summary>Deeper answer</summary>

The logical order is: FROM and JOIN first, then WHERE. The LEFT JOIN adds rows with NULLs. Then `WHERE o.Status = 'Paid'` checks `NULL = 'Paid'`, which is UNKNOWN, so the row goes.

- Filter in `ON`: "join only Paid orders, keep every customer".
- Filter in `WHERE`: "keep only rows where the order is Paid".

For an INNER JOIN, the two places give the same result.

</details>

**Follow-ups:**
- Does it matter for INNER JOIN where you put the filter? (No, the result is the same.)
- What if you write `WHERE o.OrderId IS NULL`? (That finds customers with no orders. It is an anti join.)

**Avoid saying:** "ON and WHERE are always the same." Only for inner joins.

### Q4. What is a self join? Give a real example.

**Say this first:** A self join joins a table to itself, using two aliases. The common example is employees and managers, where `ManagerId` points to another row in the same `Employees` table.

<details>
<summary>Deeper answer</summary>

Use a LEFT self join so the top person, who has no manager, still appears. Other examples:

- Find pairs of products with the same price.
- Compare a row with the previous day's row. Today, `LAG` is often cleaner for this. See [Window functions](window-functions.md).

For a whole hierarchy with many levels, like a full org chart, use a **recursive CTE**. See [Subqueries and CTEs](subqueries-and-ctes.md). A self join only goes one level up.

</details>

**Follow-ups:**
- How do you find all reports under one manager, at every level? (Recursive CTE.)
- Is a self join a separate join type? (No. It is any join where both sides are the same table.)

**Avoid saying:** "SQL Server has a SELF JOIN keyword." There is none.

### Q5. What is a CROSS JOIN, and when is it useful?

**Say this first:** A CROSS JOIN pairs every row of one table with every row of the other. Two tables of 100 rows give 10,000 rows. It is useful for making all combinations, like every store with every day of the month.

<details>
<summary>Deeper answer</summary>

Real uses:

- A sales report that must show zero for days with no sales. Cross join stores with a calendar table, then LEFT JOIN the sales.
- Making test data, like all sizes with all colours.

An INNER JOIN with a wrong or missing condition can act like a CROSS JOIN by accident. That is a common cause of huge, slow results.

</details>

**Follow-ups:**
- What is the difference between CROSS JOIN and CROSS APPLY?
- What happens if you forget the ON condition? (In SQL Server, an INNER JOIN without ON is a syntax error. The old comma style, `FROM A, B` with no WHERE, gives a Cartesian product.)

**Avoid saying:** "CROSS JOIN is the same as FULL JOIN." FULL JOIN matches rows. CROSS JOIN does not match at all.

### Q6. What is the difference between JOIN and APPLY?

**Say this first:** A join matches two independent row sets. APPLY runs the right-side query once for every left row, and that query can use the left row's columns. CROSS APPLY is like INNER, and OUTER APPLY is like LEFT.

<details>
<summary>Deeper answer</summary>

APPLY is the best tool when the right side depends on the left row. Examples:

- Top 3 orders for each customer, with `TOP` and `ORDER BY` inside.
- Calling a **table-valued function** for each row: `CROSS APPLY dbo.GetLines(o.OrderId)`.
- Splitting a column: `CROSS APPLY STRING_SPLIT(p.Tags, ',')`.

A normal derived table in a JOIN cannot refer to columns of the other table. APPLY can.

</details>

**Follow-ups:**
- How else can you get top N per group? (`ROW_NUMBER()` in a CTE.)
- Is APPLY slow? (Not by itself. With an index on the inner table it is often very fast.)

**Avoid saying:** "APPLY is a cursor." It is a set-based operator, and the optimizer can rewrite it.

### Q7. NOT IN or NOT EXISTS: which do you use to find rows with no match?

**Say this first:** I use NOT EXISTS. If the subquery for NOT IN returns even one NULL, NOT IN returns no rows at all. NOT EXISTS handles NULLs correctly, and it usually gets an equally good plan.

<details>
<summary>Deeper answer</summary>

`x NOT IN (1, 2, NULL)` means `x <> 1 AND x <> 2 AND x <> NULL`. The last part is UNKNOWN. So the whole condition is never TRUE, and no row comes back.

```sql
-- Returns nothing if any Orders.CustomerId is NULL.
SELECT * FROM dbo.Customers WHERE CustomerId NOT IN (SELECT CustomerId FROM dbo.Orders);

-- Always correct.
SELECT * FROM dbo.Customers AS c
WHERE NOT EXISTS (SELECT 1 FROM dbo.Orders AS o WHERE o.CustomerId = c.CustomerId);
```

A third way is `LEFT JOIN ... WHERE o.OrderId IS NULL`. It is correct too, but can be slower, because it joins first and filters later.

</details>

**Follow-ups:**
- What is a semi join and an anti join? (EXISTS is a semi join. NOT EXISTS is an anti join.)
- Does `SELECT 1` or `SELECT *` inside EXISTS matter? (No. SQL Server only checks whether a row exists.)

**Avoid saying:** "NOT IN and NOT EXISTS are always the same." They differ when NULLs exist.

### Q8. What are nested loops, merge and hash joins?

**Say this first:** These are the physical ways SQL Server runs a join. Nested loops is good when one side is small and the other has an index. Merge join is good when both sides are sorted on the key. Hash match is good for big inputs with no useful index.

<details>
<summary>Deeper answer</summary>

You see them in the execution plan. If you expect a few rows but see a big hash match, the **row estimates** may be wrong. That often means old statistics or a type mismatch in the join.

Since SQL Server 2017, an **adaptive join** in batch mode can choose hash or nested loops at run time. You can force a type with a hint, like `INNER HASH JOIN` or `OPTION (LOOP JOIN)`. Do that only as a last resort, because the data may change later.

</details>

**Follow-ups:**
- Which join type needs a memory grant? (Hash match, and sorts before a merge join.)
- How do you see which join SQL Server chose? (The actual execution plan in SSMS.)

**Avoid saying:** "INNER JOIN always uses nested loops." Logical and physical joins are different things.

## Mistakes in real projects

1. **Filtering the right table in WHERE after a LEFT JOIN.** The LEFT JOIN turns into an INNER JOIN, and rows go missing. Fix: move the filter into `ON`.
2. **Duplicate rows from a one-to-many join.** Totals double when you join orders to lines and then SUM the order amount. Fix: aggregate in a subquery or CTE first, then join.
3. **Using DISTINCT to hide duplicates.** It hides a wrong join and costs a sort. Fix: find out which join multiplies rows, and fix the condition.
4. **NOT IN with a nullable column.** The query suddenly returns zero rows when one NULL appears. Fix: use NOT EXISTS.
5. **Joining columns of different types.** A VARCHAR code joined to an NVARCHAR or INT column causes an implicit conversion and a scan. Fix: use the same type on both sides.

## Compare with

| | INNER JOIN | LEFT JOIN | EXISTS | CROSS APPLY |
| --- | --- | --- | --- | --- |
| Rows kept | Only matches | All left rows | Left rows that have a match | Left rows where the inner query returns rows |
| Can multiply left rows | Yes | Yes | No | Yes |
| Right columns in the result | Yes | Yes, NULL if no match | No | Yes |
| Typical use | Orders with customers | All customers with orders | Customers who ordered | Top N per customer |

## Where I used this

- Which report in your project needed a LEFT JOIN because some rows had no match?
- Did you ever see doubled totals from a join? How did you find and fix it?
- Did you use CROSS APPLY or a table-valued function in a stored procedure? What did it do?
- Have you checked the SQL that EF created for an `Include`? Did it surprise you?

## Remember this

- INNER keeps matches. LEFT keeps all left rows. FULL keeps all rows. CROSS makes every pair.
- Duplicates multiply: two 1s joined to three 1s give six rows.
- NULL never matches NULL in a join.
- A WHERE on the right table can turn a LEFT JOIN into an INNER JOIN.
- Use NOT EXISTS, not NOT IN, when the column can be NULL.
