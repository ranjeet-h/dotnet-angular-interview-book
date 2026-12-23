# Window functions

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

HR wants each employee's salary next to the average salary of their department. With GROUP BY, you lose the employee rows, because GROUP BY makes one row per department. So developers join the table to a grouped copy of itself. It works, but it is long and slow.

Then the product team asks for "the latest order of each customer" and "a running total of sales by day". Before window functions, people wrote cursors or self joins for these. **Window functions** answer all three questions in one simple query, and they keep every row.

## The idea in plain words

Think of a class result sheet. Each student's row stays on the sheet. Next to each row, the teacher writes extra facts, like "rank in this section", "marks of the student just above" and "section average".

To write those facts, the teacher looks at a **window** of rows around each student, like all students in the same section. The teacher does not merge the rows. Every student still has their own line.

A **window function** computes a value for each row from a set of related rows, called the **window**. You define the window with `OVER (...)`. Unlike GROUP BY, the rows are not collapsed.

## How it works

Every window function has the same shape:

```sql
FUNCTION_NAME(...) OVER (
    PARTITION BY col   -- split rows into groups (optional)
    ORDER BY col       -- order inside each group (needed for ranking, LAG, LEAD)
    ROWS BETWEEN ...   -- the frame: which rows around the current row (optional)
)
```

1. **PARTITION BY** splits the rows into groups, like departments. The function restarts for each group. With no PARTITION BY, the whole result is one group.
2. **ORDER BY** inside `OVER` sets the order for ranking and for "previous" and "next". It does not sort the final output. You still need a normal ORDER BY at the end for that.
3. **The frame** says which rows, relative to the current row, the function looks at. It matters for running totals, moving averages and `LAST_VALUE`.
4. Window functions run in the **SELECT** step, after WHERE, GROUP BY and HAVING. So you cannot use them in WHERE. Put the query in a CTE, then filter outside.

### The ranking functions, side by side

IT department salaries, ordered by salary descending. Only `ROW_NUMBER` uses name as a tie-breaker here:

| Name | Salary | ROW_NUMBER | RANK | DENSE_RANK |
| --- | --- | --- | --- | --- |
| Asha | 100 | 1 | 1 | 1 |
| Meena | 90 | 2 | 2 | 2 |
| Ravi | 90 | 3 | 2 | 2 |
| John | 80 | 4 | 4 | 3 |

- **ROW_NUMBER** gives 1, 2, 3, 4. Every row gets a different number, even on ties.
- **RANK** gives ties the same number, then skips. After two 2s comes 4.
- **DENSE_RANK** gives ties the same number, with no gap. After two 2s comes 3.
- **NTILE(n)** splits rows into n nearly equal buckets, like quartiles.

### The other families

| Family | Functions | Use |
| --- | --- | --- |
| Ranking | `ROW_NUMBER`, `RANK`, `DENSE_RANK`, `NTILE` | Top N per group, remove duplicates, paging |
| Offset | `LAG`, `LEAD`, `FIRST_VALUE`, `LAST_VALUE` | Compare with the previous or next row |
| Aggregate | `SUM`, `AVG`, `COUNT`, `MIN`, `MAX` with `OVER` | Group totals on every row, running totals |
| Distribution | `PERCENT_RANK`, `CUME_DIST`, `PERCENTILE_CONT`, `PERCENTILE_DISC` | Percentiles, like median salary |

```mermaid
flowchart LR
    R[Rows after WHERE and GROUP BY] --> P[PARTITION BY: split into groups]
    P --> O[ORDER BY: order inside each group]
    O --> F[Frame: pick nearby rows]
    F --> V[Function computes a value for each row]
    V --> OUT[Every row kept, with the new column]
```

## Code you would write at work

Salary next to the department average, and rank in the department. This works on SQL Server 2005 and later, because the AVG window has no ORDER BY:

```sql
SELECT Name, Dept, Salary,
       AVG(Salary * 1.0) OVER (PARTITION BY Dept)               AS DeptAvg,  -- no GROUP BY needed
       DENSE_RANK() OVER (PARTITION BY Dept ORDER BY Salary DESC) AS SalaryRank
FROM dbo.Employees;
```

Latest order of each customer. This is the classic **top N per group** pattern:

```sql
WITH Ranked AS (
    SELECT o.*,
           ROW_NUMBER() OVER (PARTITION BY o.CustomerId
                              ORDER BY o.OrderDate DESC, o.OrderId DESC) AS rn -- OrderId breaks ties
    FROM dbo.Orders AS o
)
SELECT * FROM Ranked WHERE rn = 1;  -- use rn <= 3 for the latest three
```

Delete duplicate customers, keeping the oldest row for each email:

```sql
WITH Dups AS (
    SELECT ROW_NUMBER() OVER (PARTITION BY Email ORDER BY CustomerId) AS rn
    FROM dbo.Customers
)
DELETE FROM Dups WHERE rn > 1;   -- deleting through the CTE deletes from Customers
```

Running total by day and change from the previous day (SQL Server 2012 and later):

```sql
SELECT SaleDate, Amount,
       SUM(Amount) OVER (ORDER BY SaleDate, SaleId
                         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS RunningTotal,
       Amount - LAG(Amount, 1, 0) OVER (ORDER BY SaleDate, SaleId)         AS ChangeFromPrev,
       AVG(Amount * 1.0) OVER (ORDER BY SaleDate, SaleId
                         ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)         AS Moving7RowAvg
FROM dbo.DailySales;
-- LAG(Amount, 1, 0): one row back, and 0 instead of NULL for the first row.
```

Paging with ROW_NUMBER on SQL Server 2008, and the newer way:

```sql
-- SQL Server 2005 and 2008: page 3, 20 rows per page
WITH P AS (SELECT *, ROW_NUMBER() OVER (ORDER BY OrderId) AS rn FROM dbo.Orders)
SELECT * FROM P WHERE rn BETWEEN 41 AND 60;

-- SQL Server 2012 and later
SELECT * FROM dbo.Orders ORDER BY OrderId OFFSET 40 ROWS FETCH NEXT 20 ROWS ONLY;
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2005 and 2008 | `ROW_NUMBER`, `RANK`, `DENSE_RANK`, `NTILE`. Aggregates with `OVER (PARTITION BY ...)` but **no ORDER BY** inside, so no running totals. | "On 2008 we used ROW_NUMBER for paging and dedup. Running totals needed a self join or a cursor." |
| SQL Server 2012 | Added `LAG`, `LEAD`, `FIRST_VALUE`, `LAST_VALUE`, the distribution functions, `ORDER BY` in aggregate windows, and `ROWS` and `RANGE` frames. Also `OFFSET ... FETCH`. | "Since 2012, a running total is one SUM OVER." |
| SQL Server 2016 and 2019 | The batch mode Window Aggregate operator makes window functions much faster. 2016 needs a columnstore index for it. 2019 adds batch mode on rowstore (Enterprise and Azure SQL). | "On big tables, batch mode makes window queries fast without changing the SQL." |
| SQL Server 2022, 2025 and Azure SQL | Added the `WINDOW` clause, to name a window once and reuse it. Added `IGNORE NULLS` and `RESPECT NULLS` for `FIRST_VALUE` and `LAST_VALUE`. Check the docs for LAG and LEAD support on your version. | "On 2022 the WINDOW clause removes repeated OVER text." |
| EF Core | LINQ has no window functions. EF Core translates common paging to `OFFSET ... FETCH`. For ranking queries, teams use a view, `FromSql`, or Dapper. | "For top N per group, I write the SQL with ROW_NUMBER and map the result." |

## Interview questions

### Q1. What is the difference between ROW_NUMBER, RANK and DENSE_RANK?

**Say this first:** All three number rows in a given order. ROW_NUMBER gives every row a different number, even on ties. RANK gives ties the same number and then skips numbers. DENSE_RANK gives ties the same number with no gaps.

<details>
<summary>Deeper answer</summary>

Salaries 100, 90, 90, 80:

- ROW_NUMBER: 1, 2, 3, 4
- RANK: 1, 2, 2, 4
- DENSE_RANK: 1, 2, 2, 3

On ties, ROW_NUMBER picks an order that can change between runs. So add a tie-breaker to ORDER BY, like the primary key. Use DENSE_RANK for "second highest salary", because ties should share a place.

</details>

**Follow-ups:**
- Find the Nth highest salary with DENSE_RANK.
- What does NTILE(4) do with 10 rows? (Bucket sizes 3, 3, 2, 2. Earlier buckets get the extra rows.)

**Avoid saying:** "RANK and DENSE_RANK are the same." They differ after a tie.

### Q2. What is the difference between GROUP BY and a window function?

**Say this first:** GROUP BY collapses rows into one row per group. A window function keeps every row and adds a computed column. So I use a window function when I need both the detail row and a group value, like salary and department average.

<details>
<summary>Deeper answer</summary>

```sql
-- One row per department
SELECT Dept, AVG(Salary) FROM dbo.Employees GROUP BY Dept;

-- One row per employee, with the department average on each
SELECT Name, Dept, Salary, AVG(Salary) OVER (PARTITION BY Dept) AS DeptAvg
FROM dbo.Employees;
```

You can use both in one query. The window function then works on the grouped rows. For example, `SUM(SUM(Amount)) OVER ()` gives the grand total next to each group total.

</details>

**Follow-ups:**
- How do you show each department's share of the total? (`SUM(x) * 100.0 / SUM(SUM(x)) OVER ()`.)
- Which runs first, GROUP BY or the window function? (GROUP BY.)

**Avoid saying:** "PARTITION BY is the same as GROUP BY." PARTITION BY does not remove rows.

### Q3. How do you get the latest record for each customer?

**Say this first:** I number the rows with ROW_NUMBER, partitioned by customer and ordered by date descending. Then I keep rows where the number is 1. I add the ID to the ORDER BY so ties give a stable result.

<details>
<summary>Deeper answer</summary>

The CTE pattern is in "Code you would write at work". Two other ways:

- `CROSS APPLY (SELECT TOP (1) ... ORDER BY OrderDate DESC)`. Very fast with an index on `(CustomerId, OrderDate)`.
- A join to `MAX(OrderDate)` per customer. It returns two rows when two orders share the latest date.

For speed, the index matters most. An index on `(CustomerId, OrderDate DESC)` lets SQL Server read rows in the right order without a sort.

</details>

**Follow-ups:**
- What if you need the top 3? (`WHERE rn <= 3`.)
- What if you want all ties for the latest date? (Use RANK or DENSE_RANK and keep rank 1.)

**Avoid saying:** "Use GROUP BY CustomerId and MAX(OrderId)." MAX gives one column, not the whole latest row.

### Q4. Why can't you use ROW_NUMBER in a WHERE clause?

**Say this first:** Because window functions run in the SELECT step, after WHERE. When WHERE runs, the row numbers do not exist yet. So I put the query in a CTE or a derived table and filter in the outer query.

<details>
<summary>Deeper answer</summary>

The logical order is FROM, WHERE, GROUP BY, HAVING, then SELECT. So window functions are allowed only in SELECT and ORDER BY.

```sql
-- Error: windowed functions can only appear in the SELECT or ORDER BY clauses
SELECT * FROM dbo.Orders WHERE ROW_NUMBER() OVER (ORDER BY OrderId) <= 10;
```

The CTE adds no extra cost by itself. SQL Server folds it into one plan.

</details>

**Follow-ups:**
- Can you use a window function in HAVING? (No, same reason.)
- Can you use one in ORDER BY? (Yes.)

**Avoid saying:** "Use HAVING instead." HAVING runs before SELECT too.

### Q5. How do you calculate a running total?

**Say this first:** On SQL Server 2012 and later, I use `SUM(Amount) OVER (ORDER BY SaleDate ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)`. I write ROWS on purpose. The default frame is RANGE, which treats rows with the same date as one step and is slower.

<details>
<summary>Deeper answer</summary>

Data: 1 Jan 100, 2 Jan 50, 2 Jan 30, 3 Jan 20.

| Date | Amount | Default (RANGE) | With ROWS |
| --- | --- | --- | --- |
| 1 Jan | 100 | 100 | 100 |
| 2 Jan | 50 | 180 | 150 |
| 2 Jan | 30 | 180 | 180 |
| 3 Jan | 20 | 200 | 200 |

With RANGE, both 2 Jan rows include each other, so both show 180. ROWS goes one row at a time. RANGE also uses an on-disk worktable in row mode, so it is slower.

Before 2012, the choices were a self join with `SUM` over earlier rows, a correlated subquery, or a cursor. All are slow on big tables.

</details>

**Follow-ups:**
- What is the default frame when you write ORDER BY inside OVER? (`RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.)
- How do you reset the running total each month? (Add `PARTITION BY` year and month.)

**Avoid saying:** "ROWS and RANGE always give the same result." They differ when the ORDER BY has ties.

### Q6. What do LAG and LEAD do?

**Say this first:** LAG reads a value from an earlier row, and LEAD reads from a later row, in the order you give. They are great for "change from yesterday" or "time until the next event", without a self join.

<details>
<summary>Deeper answer</summary>

Shape: `LAG(column, offset, default)`. Offset is how many rows back, and it defaults to 1. Default is the value to use when there is no such row, and it defaults to NULL.

```sql
SELECT OrderId, CustomerId, OrderDate,
       DATEDIFF(DAY,
                LAG(OrderDate) OVER (PARTITION BY CustomerId ORDER BY OrderDate),
                OrderDate) AS DaysSinceLastOrder   -- NULL for the first order
FROM dbo.Orders;
```

LAG and LEAD came in SQL Server 2012. On 2008, you needed a self join on `ROW_NUMBER() - 1`.

</details>

**Follow-ups:**
- How do you find gaps in a sequence of IDs? (Compare each ID with `LEAD(Id)`.)
- What is the "gaps and islands" problem? (Finding runs of consecutive values, often with `ROW_NUMBER` differences.)

**Avoid saying:** "LAG needs the rows to be sorted in the table." It uses the ORDER BY inside OVER, not the stored order.

### Q7. Why does LAST_VALUE return the current row's value?

**Say this first:** Because of the default frame. With ORDER BY, the frame ends at the current row. So the "last" row in the frame is the current row. Set the frame to `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`.

<details>
<summary>Deeper answer</summary>

```sql
SELECT Dept, Name, Salary,
       FIRST_VALUE(Name) OVER (PARTITION BY Dept ORDER BY Salary DESC) AS TopEarner, -- works
       LAST_VALUE(Name)  OVER (PARTITION BY Dept ORDER BY Salary DESC
                               ROWS BETWEEN UNBOUNDED PRECEDING
                                    AND UNBOUNDED FOLLOWING)       AS LowestEarner  -- needs the frame
FROM dbo.Employees;
```

An easier trick: use `FIRST_VALUE` with the order reversed. It needs no frame.

</details>

**Follow-ups:**
- What frame options exist? (`UNBOUNDED PRECEDING`, `n PRECEDING`, `CURRENT ROW`, `n FOLLOWING`, `UNBOUNDED FOLLOWING`.)
- Does `ROW_NUMBER` accept a frame? (No. Ranking functions ignore frames.)

**Avoid saying:** "LAST_VALUE is broken in SQL Server." It follows the standard default frame.

### Q8. How do you find the median salary in each department?

**Say this first:** I use `PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY Salary) OVER (PARTITION BY Dept)`. It came in SQL Server 2012. It returns the median on every row, so I add DISTINCT to get one row per department.

<details>
<summary>Deeper answer</summary>

- `PERCENTILE_CONT` gives a continuous value. For an even number of rows, it averages the two middle values.
- `PERCENTILE_DISC` returns a real value from the data. It is the first value whose cumulative share reaches the percentile.

Through SQL Server 2022, these work only as window functions with `OVER`. You cannot use them like a plain aggregate with GROUP BY.

</details>

**Follow-ups:**
- What is the difference between PERCENT_RANK and CUME_DIST?
- How would you get the median before 2012? (Two ROW_NUMBERs, ascending and descending, and pick the middle rows.)

**Avoid saying:** "The median is AVG." The average and the median differ when data is uneven.

## Mistakes in real projects

1. **No tie-breaker in ROW_NUMBER.** The "latest" row changes between runs, and tests fail at random. Fix: add a unique column, like the ID, at the end of ORDER BY.
2. **Using the default RANGE frame for running totals.** Wrong totals on duplicate dates, and slower plans. Fix: write `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.
3. **Expecting OVER (ORDER BY ...) to sort the output.** The rows come back in any order. Fix: add a final ORDER BY.
4. **Cursors or self joins for running totals on 2012 and later.** Slow, and hard to read. Fix: use SUM OVER.
5. **No supporting index.** A window over millions of rows needs a big sort. Fix: an index on the PARTITION BY and ORDER BY columns, with the needed columns included.

## Compare with

| | GROUP BY | Window function |
| --- | --- | --- |
| Rows in the result | One per group | Every row stays |
| Detail columns | Only grouped or aggregated ones | Any column |
| Ranking and previous row | Not possible | ROW_NUMBER, RANK, LAG, LEAD |
| Running totals | Not possible alone | SUM OVER with ORDER BY |
| Where it can appear | GROUP BY, HAVING, SELECT | Only SELECT and ORDER BY |

## Where I used this

- Did you write a "latest record per group" query? Which pattern did you use: ROW_NUMBER, APPLY or MAX?
- Did you clean duplicate rows with ROW_NUMBER in a CTE? How did you choose which row to keep?
- Did you replace a cursor or self join with a window function? How much faster was it?
- Which report shows a running total or a "change from last month" column?

## Remember this

- Window functions keep every row. GROUP BY collapses rows.
- ROW_NUMBER 1, 2, 3, 4. RANK 1, 2, 2, 4. DENSE_RANK 1, 2, 2, 3.
- Top N per group: ROW_NUMBER in a CTE, then `WHERE rn <= N`.
- For running totals, write `ROWS`, not the default `RANGE`.
- Window functions run in SELECT, so filter them in an outer query.
