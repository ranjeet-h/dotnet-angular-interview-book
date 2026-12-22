# GROUP BY, HAVING vs WHERE, aggregate and scalar functions

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

The manager wants to know which cities sold more than 1 lakh rupees last month. You need to add up sales per city, then keep only the big cities. A developer writes `WHERE SUM(Amount) > 100000`, and SQL Server throws an error.

Another report shows an average price of 99 when the real average is 99.67. The column was INT, so the average was cut down to a whole number. Grouping and functions look easy, but small rules like these cause wrong numbers in real reports.

## The idea in plain words

Think of a dabbawala sorting station. First, the team throws out boxes with no address. Then they put the boxes into piles by area. Then they count each pile. Finally, they send only the piles with more than 50 boxes on the big van.

- Throwing out bad boxes before sorting is **WHERE**. It works on single rows.
- Making piles by area is **GROUP BY**.
- Counting each pile is an **aggregate function**, like `COUNT` or `SUM`.
- Keeping only the big piles is **HAVING**. It works on whole groups.

An **aggregate function** turns many rows into one value. A **scalar function** works on one value and returns one value, like `UPPER(Name)` or `YEAR(OrderDate)`.

## How it works

SQL Server does not read your query from top to bottom. It follows a **logical processing order**:

1. `FROM` and `JOIN`: get the rows.
2. `WHERE`: remove rows. No aggregates allowed here, because groups do not exist yet.
3. `GROUP BY`: put the remaining rows into groups.
4. `HAVING`: remove whole groups. Aggregates are allowed here.
5. `SELECT`: work out the output columns and aliases.
6. `DISTINCT`: remove duplicate output rows.
7. `ORDER BY`: sort. You can use SELECT aliases here.
8. `TOP` or `OFFSET ... FETCH`: keep only some rows.

```mermaid
flowchart LR
    F[FROM / JOIN] --> W[WHERE] --> G[GROUP BY] --> H[HAVING] --> S[SELECT] --> D[DISTINCT] --> O[ORDER BY] --> T[TOP]
```

This order explains three rules:

- You cannot use a SELECT alias in WHERE, GROUP BY or HAVING, because SELECT runs later.
- You can use a SELECT alias in ORDER BY, because ORDER BY runs after SELECT.
- Every column in SELECT must be in GROUP BY, or inside an aggregate. Otherwise SQL Server does not know which row's value to show.

### Aggregate functions

| Function | What it returns | NULL handling |
| --- | --- | --- |
| `COUNT(*)` | Number of rows | Counts every row, NULL or not |
| `COUNT(col)` | Number of non-NULL values | Skips NULLs |
| `COUNT(DISTINCT col)` | Number of different non-NULL values | Skips NULLs |
| `SUM(col)`, `AVG(col)` | Total, average | Skip NULLs. `AVG` divides by non-NULL count only |
| `MIN(col)`, `MAX(col)` | Smallest, largest | Skip NULLs. Work on dates and text too |
| `STRING_AGG(col, ',')` | Values joined into one string | Skips NULLs. SQL Server 2017 and later |
| `COUNT_BIG(*)` | Same as COUNT, as BIGINT | Needed in indexed views |

### Common scalar functions

| Group | Functions | Watch out for |
| --- | --- | --- |
| Text | `LEN`, `DATALENGTH`, `SUBSTRING`, `CHARINDEX`, `REPLACE`, `UPPER`, `LTRIM`, `RTRIM`, `TRIM`, `CONCAT`, `CONCAT_WS` | `LEN` ignores trailing spaces. `CONCAT` treats NULL as empty text |
| Date | `GETDATE`, `SYSDATETIME`, `SYSUTCDATETIME`, `DATEADD`, `DATEDIFF`, `EOMONTH`, `DATEFROMPARTS`, `YEAR`, `MONTH` | `DATEDIFF` counts boundaries crossed, not full periods |
| Convert | `CAST`, `CONVERT`, `TRY_CAST`, `TRY_CONVERT`, `PARSE` | `TRY_` versions return NULL instead of an error |
| NULL | `ISNULL`, `COALESCE`, `NULLIF` | `ISNULL` uses the type of its first argument |
| Logic | `CASE`, `IIF`, `CHOOSE`, `GREATEST`, `LEAST` | `GREATEST` and `LEAST` need SQL Server 2022 |
| Number | `ROUND`, `CEILING`, `FLOOR`, `ABS` | `ROUND(2.5, 0)` gives 3 for DECIMAL |

## Code you would write at work

Cities with sales above 1 lakh last month (SQL Server 2012 and later, because of `EOMONTH`):

```sql
SELECT c.City,
       COUNT(*)      AS OrderCount,
       SUM(o.Amount) AS TotalSales
FROM dbo.Orders AS o
JOIN dbo.Customers AS c ON c.CustomerId = o.CustomerId
WHERE o.OrderDate >  EOMONTH(GETDATE(), -2)   -- after the end of the month before last
  AND o.OrderDate <= EOMONTH(GETDATE(), -1)   -- up to the end of last month
  AND o.Status <> 'Cancelled'                 -- row filter: WHERE
GROUP BY c.City
HAVING SUM(o.Amount) > 100000                 -- group filter: HAVING
ORDER BY TotalSales DESC;                     -- alias allowed in ORDER BY
```

This works only if `OrderDate` is a `DATE` column. For `DATETIME2`, use a half-open range like `>= first day` and `< first day of next month`. That form never misses the last day's afternoon.

Subtotals and a grand total in one query with `ROLLUP` (SQL Server 2008 and later):

```sql
SELECT c.State, c.City, SUM(o.Amount) AS TotalSales,
       GROUPING(c.City) AS IsTotalRow      -- 1 on state subtotal and grand total rows
FROM dbo.Orders AS o
JOIN dbo.Customers AS c ON c.CustomerId = o.CustomerId
GROUP BY ROLLUP (c.State, c.City);         -- rows per city, per state, and one grand total
```

One row per order with its product names in one column (SQL Server 2017 and later):

```sql
SELECT ol.OrderId,
       STRING_AGG(p.Name, ', ') WITHIN GROUP (ORDER BY p.Name) AS Products
FROM dbo.OrderLines AS ol
JOIN dbo.Products AS p ON p.ProductId = ol.ProductId
GROUP BY ol.OrderId;
-- Before 2017, teams used FOR XML PATH('') with STUFF to do the same thing.
```

The INT average trap and its fix:

```sql
SELECT AVG(Price)           AS WrongAvg,  -- INT column: 99.67 becomes 99
       AVG(Price * 1.0)     AS RightAvg,  -- forces a decimal result
       AVG(CAST(Price AS DECIMAL(10,2))) AS AlsoRight
FROM dbo.Products;
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2005 | `GROUP BY ... WITH ROLLUP` and `WITH CUBE` (old syntax). String joining with `FOR XML PATH`. | "On old servers we used FOR XML PATH and STUFF to join strings." |
| SQL Server 2008 | ISO syntax `GROUP BY ROLLUP (...)`, `CUBE (...)` and `GROUPING SETS (...)`. | "GROUPING SETS gives many groupings in one query." |
| SQL Server 2012 | Added `IIF`, `CHOOSE`, `CONCAT`, `FORMAT`, `TRY_CAST`, `TRY_CONVERT`, `PARSE`, `EOMONTH`, `DATEFROMPARTS`. | "TRY_CONVERT is safer for bad input. FORMAT is slow on big sets." |
| SQL Server 2016 and 2017 | 2016 added `STRING_SPLIT`. 2017 added `STRING_AGG`, `CONCAT_WS`, `TRIM`, `TRANSLATE`. | "Since 2017, STRING_AGG replaces the FOR XML trick." |
| SQL Server 2019 | Added `APPROX_COUNT_DISTINCT`. **Scalar UDF inlining** makes many user scalar functions fast. Needs compatibility level 150. | "On 2019 and later, many scalar UDFs get inlined, but we still check the plan." |
| SQL Server 2022, 2025 and Azure SQL | 2022 added `GREATEST`, `LEAST`, `DATETRUNC`, `DATE_BUCKET`, `GENERATE_SERIES`, and `IS [NOT] DISTINCT FROM`. | "GREATEST and LEAST replace long CASE expressions on 2022 and Azure SQL." |
| EF6 and EF Core | LINQ `GroupBy` becomes SQL GROUP BY. EF Core 3.0 to 5 failed on many GroupBy shapes. EF Core 6 and later translate many more. | "I keep GroupBy simple in LINQ, or use a view or raw SQL for complex reports." |

## Interview questions

### Q1. What is the difference between WHERE and HAVING?

**Say this first:** WHERE filters single rows before grouping. HAVING filters whole groups after grouping. So aggregates like `SUM` can go in HAVING, but not in WHERE.

<details>
<summary>Deeper answer</summary>

Put a filter in WHERE when you can. Fewer rows then reach the GROUP BY, so the query does less work.

```sql
SELECT City, SUM(Amount) AS Total
FROM dbo.Sales
WHERE Status = 'Paid'          -- row filter, runs first
GROUP BY City
HAVING SUM(Amount) > 100000;   -- group filter, runs after GROUP BY
```

HAVING can be used without GROUP BY. Then the whole table is one group. HAVING can also use plain columns that are in the GROUP BY. But those filters belong in WHERE, where they are cheaper.

</details>

**Follow-ups:**
- Can you use HAVING without GROUP BY? (Yes. The whole table is one group.)
- Can you use a column alias in HAVING? (No. SELECT runs after HAVING.)

**Avoid saying:** "HAVING is just a WHERE for GROUP BY queries." It works on groups, not rows, so it runs at a different step.

### Q2. What is the logical order in which SQL Server processes a query?

**Say this first:** FROM and JOIN, then WHERE, then GROUP BY, then HAVING. Then SELECT, DISTINCT, ORDER BY, and finally TOP. That is why a SELECT alias works in ORDER BY but not in WHERE.

<details>
<summary>Deeper answer</summary>

This is the **logical** order. It decides what each clause can see. The optimizer may run things in a different **physical** order, as long as the result is the same.

Window functions, like `ROW_NUMBER()`, run in the SELECT step. That is why you cannot use them in WHERE. To filter on one, put the query in a CTE or subquery first.

</details>

**Follow-ups:**
- Why can you not use `ROW_NUMBER()` in WHERE?
- Where does `TOP` run compared to `ORDER BY`? (After it.)

**Avoid saying:** "SQL runs from SELECT downward." SELECT runs fifth.

### Q3. What is the difference between COUNT(*), COUNT(column) and COUNT(DISTINCT column)?

**Say this first:** `COUNT(*)` counts all rows. `COUNT(column)` counts rows where that column is not NULL. `COUNT(DISTINCT column)` counts different non-NULL values.

<details>
<summary>Deeper answer</summary>

Values in `Phone`: '111', '111', NULL, '222'.

- `COUNT(*)` = 4
- `COUNT(Phone)` = 3
- `COUNT(DISTINCT Phone)` = 2

`COUNT(1)` is the same as `COUNT(*)`. Both count rows, and both get the same plan. All other aggregates skip NULLs too. So `AVG` divides by the count of non-NULL values, not by all rows.

</details>

**Follow-ups:**
- Is `COUNT(1)` faster than `COUNT(*)`? (No. They are the same in SQL Server.)
- What does `AVG` do with NULLs? (Skips them.)

**Avoid saying:** "COUNT(*) reads every column, so it is slower." It reads no column values. It counts rows.

### Q4. Can you use a column in SELECT that is not in GROUP BY?

**Say this first:** No. Every column in SELECT must be in the GROUP BY, or inside an aggregate function. Otherwise one group has many values for that column, and SQL Server cannot pick one.

<details>
<summary>Deeper answer</summary>

SQL Server stops with an error. The message says the column "is invalid in the select list". It must be in an aggregate or the GROUP BY.

Fixes:

- Add the column to GROUP BY, if it belongs to the group.
- Wrap it in `MIN` or `MAX`, if all values in the group are the same.
- Group in a CTE first, then join back to get more columns.
- Use a window function, like `SUM(Amount) OVER (PARTITION BY City)`, to keep every row.

</details>

**Follow-ups:**
- How do you show each order with its city total? (A window function.)
- Does MySQL behave the same? (Older MySQL versions allowed it and picked any value. SQL Server never does.)

**Avoid saying:** "SQL Server picks the first value." It throws an error.

### Q5. What is the difference between ISNULL and COALESCE?

**Say this first:** ISNULL takes two arguments and is SQL Server only. COALESCE is ANSI standard and takes many arguments. It returns the first non-NULL one. ISNULL uses the data type of its first argument, which can cut text short.

<details>
<summary>Deeper answer</summary>

```sql
DECLARE @Code VARCHAR(3) = NULL;
SELECT ISNULL(@Code, 'UNKNOWN');   -- 'UNK'. Uses VARCHAR(3), the type of @Code
SELECT COALESCE(@Code, 'UNKNOWN'); -- 'UNKNOWN'. Uses the higher-precedence type
```

Other differences:

- COALESCE becomes a CASE expression inside. So a subquery inside it can run twice.
- `ISNULL(col, 0)` in a computed column gives a NOT NULL column. COALESCE does not.

`NULLIF(a, b)` is the opposite idea. It returns NULL when `a = b`. A common use is `x / NULLIF(y, 0)`, to avoid a divide-by-zero error.

</details>

**Follow-ups:**
- How do you avoid divide by zero? (`NULLIF` on the divisor.)
- Which one would you use in EF Core LINQ? (`??` in C#, which EF turns into COALESCE.)

**Avoid saying:** "They are exactly the same." Type and argument count differ.

### Q6. What are ROLLUP, CUBE and GROUPING SETS?

**Say this first:** They give many levels of totals in one query. ROLLUP gives subtotals along a hierarchy, like city, then state, then grand total. CUBE gives every combination. GROUPING SETS lets you list exactly the groupings you want.

<details>
<summary>Deeper answer</summary>

- `GROUP BY ROLLUP (State, City)` gives (State, City), (State) and () rows.
- `GROUP BY CUBE (State, Product)` gives (State, Product), (State), (Product) and ().
- `GROUP BY GROUPING SETS ((State), (Product))` gives only those two.

On total rows, the rolled-up column is NULL. To tell a real NULL from a total row, use `GROUPING(col)`. It returns 1 on total rows. `GROUPING_ID` returns one number for many columns.

</details>

**Follow-ups:**
- How do you label the grand total row? (`CASE WHEN GROUPING(City) = 1 THEN 'Total' ...`)
- How would you do this before SQL Server 2008? (`WITH ROLLUP`, or several queries with UNION ALL.)

**Avoid saying:** "ROLLUP and CUBE are the same." CUBE makes many more combinations.

### Q7. Why is a scalar user-defined function in a WHERE clause slow?

**Say this first:** Before SQL Server 2019, a scalar UDF runs once for every row, like a loop. It also blocks parallel plans, and the optimizer cannot see inside it. Wrapping a column in a function also stops an index seek on that column.

<details>
<summary>Deeper answer</summary>

Two separate problems:

1. **The UDF itself.** SQL Server 2019 added **scalar UDF inlining** at compatibility level 150. Many simple UDFs now become part of the main query. Some UDFs cannot be inlined, so check the plan.
2. **A function on the column.** `WHERE YEAR(OrderDate) = 2026` must compute `YEAR` for every row, so it scans. This makes the condition **non-SARGable**, which means it cannot use an index seek. Rewrite it as a range:

```sql
WHERE OrderDate >= '2026-01-01' AND OrderDate < '2027-01-01'  -- can seek
```

An inline table-valued function is often a better choice than a scalar UDF. The optimizer can expand it like a view.

</details>

**Follow-ups:**
- What does SARGable mean? (Search ARGument-able: the condition can use an index seek.)
- How do you check if a UDF was inlined? (`sys.sql_modules.is_inlineable`, and the plan.)

**Avoid saying:** "Functions are always slow, never use them." Built-in functions on constants or parameters are fine.

### Q8. What does DATEDIFF(YEAR, '2025-12-31', '2026-01-01') return?

**Say this first:** It returns 1, not 0. DATEDIFF counts how many year boundaries are crossed, not how many full years passed. So it is wrong for calculating age.

<details>
<summary>Deeper answer</summary>

To get a correct age, subtract one when the birthday has not come yet this year:

```sql
DECLARE @Dob DATE = '1995-08-20', @Today DATE = '2026-03-01';
SELECT DATEDIFF(YEAR, @Dob, @Today)
     - CASE WHEN DATEADD(YEAR, DATEDIFF(YEAR, @Dob, @Today), @Dob) > @Today
            THEN 1 ELSE 0 END AS Age;   -- 30, not 31
```

The same boundary rule applies to every date part. From 23:59 tonight to 00:01 tomorrow, `DATEDIFF(DAY, ...)` returns 1.

</details>

**Follow-ups:**
- What is the difference between GETDATE and SYSDATETIME? (DATETIME vs DATETIME2 precision.)
- Should you store UTC or local time? (UTC, and convert in the app.)

**Avoid saying:** "It returns 0 because only one day passed." It counts boundaries.

## Mistakes in real projects

1. **Putting row filters in HAVING.** `HAVING City = 'Pune'` works, but it groups every city first. Fix: move row filters to WHERE.
2. **AVG on an INT column.** The result is cut to a whole number. Fix: `AVG(col * 1.0)` or cast to DECIMAL.
3. **Functions on indexed columns in WHERE.** `WHERE CONVERT(DATE, CreatedAt) = @Day` or `WHERE UPPER(Email) = @Email` can cause scans. Fix: use ranges, or a persisted computed column with an index.
4. **`BETWEEN` with DATETIME.** `BETWEEN '2026-01-01' AND '2026-01-31'` misses everything after midnight on the 31st. Fix: `>= start AND < next day`.
5. **Using `FORMAT` on large result sets.** It calls .NET code per row and is slow. Fix: use `CONVERT` with a style, or format in C# or Angular.

## Compare with

| | WHERE | HAVING |
| --- | --- | --- |
| Filters | Single rows | Whole groups |
| Runs | Before GROUP BY | After GROUP BY |
| Aggregates allowed | No | Yes |
| Works without GROUP BY | Yes | Yes, the whole table is one group |
| Performance tip | Put most filters here | Only for aggregate conditions |

## Where I used this

- Which report in your project uses GROUP BY with HAVING? What business rule did HAVING apply?
- Did you ever find a wrong total or average? Was it NULLs, INT division or a join?
- Did you replace `FOR XML PATH` with `STRING_AGG` after an upgrade?
- Did you rewrite a slow query that used a function on a column in WHERE? What was the gain?

## Remember this

- WHERE filters rows before grouping. HAVING filters groups after.
- Logical order: FROM, WHERE, GROUP BY, HAVING, SELECT, DISTINCT, ORDER BY, TOP.
- `COUNT(*)` counts rows. `COUNT(col)` skips NULLs. All other aggregates skip NULLs too.
- `AVG` on INT returns INT. Multiply by 1.0 first.
- Keep functions off indexed columns in WHERE, so the index can seek.
