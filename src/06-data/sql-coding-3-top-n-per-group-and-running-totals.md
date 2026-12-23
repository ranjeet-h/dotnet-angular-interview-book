# SQL coding 3: top N per group and running totals

> Type: B · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

These problems test **window functions**. A window function calculates a value for each row by looking at a group of related rows, called the **window**. Unlike `GROUP BY`, it does not merge the rows into one. Every row stays in the result. All code is T-SQL for SQL Server 2012 or later, unless a note says otherwise.

The key parts of a window function:

- `PARTITION BY` splits the rows into groups, like one group per department. Each group is counted on its own.
- `ORDER BY` inside `OVER` sets the order within each group.
- The **frame**, like `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`, says which rows around the current row to use.

## Problem 1: Top 2 earners in each department

Show the two highest-paid employees in every department.

```sql
CREATE TABLE dbo.Employees
(
    EmployeeId INT PRIMARY KEY,
    Name       NVARCHAR(50)  NOT NULL,
    Dept       VARCHAR(20)   NOT NULL,
    Salary     DECIMAL(10,2) NOT NULL
);

INSERT INTO dbo.Employees (EmployeeId, Name, Dept, Salary) VALUES
(1, N'Asha',  'IT',    50000),
(2, N'Ravi',  'IT',    70000),
(3, N'Meena', 'HR',    40000),
(4, N'Kiran', 'Sales', 45000),
(5, N'Neha',  'IT',    70000),   -- ties with Ravi
(6, N'Amit',  'Sales', 55000),
(7, N'Pooja', 'HR',    48000),
(8, N'Rohit', 'IT',    60000);
```

## What the interviewer is checking

- Do you know `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)`?
- Do you ask what to do with ties, and know how `ROW_NUMBER`, `RANK` and `DENSE_RANK` differ?
- Do you know that you cannot use a window function directly in `WHERE`?

## Think before you code

1. Number the employees inside each department, highest salary first.
2. Keep rows with number 1 or 2.
3. A window function cannot go in `WHERE`, because `WHERE` runs before the window is calculated. So put it in a CTE and filter outside.
4. Ask about ties. Ravi and Neha both earn 70000 in IT. Does "top 2" mean exactly two people, or two salary levels?

## Solution

```sql
WITH Ranked AS
(
    SELECT EmployeeId, Name, Dept, Salary,
           ROW_NUMBER() OVER (PARTITION BY Dept
                              ORDER BY Salary DESC, EmployeeId) AS Rn  -- EmployeeId breaks ties the same way every run
    FROM dbo.Employees
)
SELECT Dept, Name, Salary, Rn
FROM Ranked
WHERE Rn <= 2
ORDER BY Dept, Rn;
```

How the three ranking functions treat the tie. For `RANK` and `DENSE_RANK`, order by salary only:

| Function | IT department numbers | Rows with number 2 or less |
| --- | --- | --- |
| `ROW_NUMBER` | Ravi 1, Neha 2, Rohit 3, Asha 4 | Ravi, Neha |
| `RANK` | Ravi 1, Neha 1, Rohit 3, Asha 4 | Ravi, Neha |
| `DENSE_RANK` | Ravi 1, Neha 1, Rohit 2, Asha 3 | Ravi, Neha, Rohit |

Another way with `CROSS APPLY`. It runs the inner query once per department. With a good index, this is fast when there are few departments and many employees:

```sql
SELECT d.Dept, t.Name, t.Salary
FROM (SELECT DISTINCT Dept FROM dbo.Employees) d   -- usually a real Departments table
CROSS APPLY
(
    SELECT TOP (2) e.Name, e.Salary
    FROM dbo.Employees e
    WHERE e.Dept = d.Dept
    ORDER BY e.Salary DESC, e.EmployeeId
) t;

-- The index that makes both versions fast:
CREATE INDEX IX_Employees_Dept_Salary ON dbo.Employees (Dept, Salary DESC) INCLUDE (Name);
```

Cost: the window version sorts by `Dept` and `Salary`, O(n log n). With the index, it reads rows already in order, O(n).

## Dry run

| Dept | Name | Salary | Rn | Kept? |
| --- | --- | --- | --- | --- |
| HR | Pooja | 48000 | 1 | Yes |
| HR | Meena | 40000 | 2 | Yes |
| IT | Ravi | 70000 | 1 | Yes |
| IT | Neha | 70000 | 2 | Yes |
| IT | Rohit | 60000 | 3 | No |
| IT | Asha | 50000 | 4 | No |
| Sales | Amit | 55000 | 1 | Yes |
| Sales | Kiran | 45000 | 2 | Yes |

Output: six rows, two per department.

## Edge cases

- **Ties.** Pick the function on purpose. `ROW_NUMBER` gives exactly N people. `DENSE_RANK` gives everyone in the top N salary levels.
- **No tie-breaker.** Without `EmployeeId` in the `ORDER BY`, tied rows can swap between runs. Paging and tests then fail at random.
- **A department with one person.** It returns one row. No error.
- **Window function in `WHERE`.** `WHERE ROW_NUMBER() OVER (...) <= 2` gives an error. Window functions are allowed only in `SELECT` and `ORDER BY`.

## Follow-up versions

- **Highest salary per department with the name.** Same query with `Rn = 1`. Plain `GROUP BY Dept` with `MAX(Salary)` cannot give you the name.
- **Top 3 products by sales in each category.** The same pattern, with `SUM` in an inner query first.
- **Same in EF Core.** `db.Employees.GroupBy(e => e.Dept).Select(g => g.OrderByDescending(e => e.Salary).Take(2))` can fail to translate in older EF Core versions. Newer versions handle more cases. When it fails, write the SQL yourself with `FromSql` (`FromSqlRaw` before EF Core 7).

## Remember this

- Top N per group = `ROW_NUMBER() OVER (PARTITION BY group ORDER BY value DESC)`, then `Rn <= N` in an outer query.
- Window functions cannot go in `WHERE`. Use a CTE.
- Ask about ties. Choose `ROW_NUMBER`, `RANK` or `DENSE_RANK` on purpose.
- `CROSS APPLY` with `TOP` is the other good answer.

## Problem 2: Latest order for each customer

Show each customer's most recent order.

```sql
CREATE TABLE dbo.Orders
(
    OrderId    INT PRIMARY KEY,
    CustomerId INT           NOT NULL,
    OrderDate  DATE          NOT NULL,
    Amount     DECIMAL(10,2) NOT NULL
);

INSERT INTO dbo.Orders (OrderId, CustomerId, OrderDate, Amount) VALUES
(101, 1, '2026-01-05', 500),
(102, 2, '2026-01-06', 300),
(103, 1, '2026-01-10', 700),
(104, 3, '2026-01-11', 200),
(105, 2, '2026-01-15', 900),
(106, 1, '2026-01-20', 400);
```

## What the interviewer is checking

- Can you see that this is top N per group with N = 1?
- Do you know the older `GROUP BY` plus join way, and its tie problem?
- Do you think about the index?

## Think before you code

1. Group by customer and order by date, newest first.
2. Keep row number 1 in each group.
3. Old way: find `MAX(OrderDate)` per customer, then join back to get the rest of the row.

## Solution

```sql
WITH Latest AS
(
    SELECT OrderId, CustomerId, OrderDate, Amount,
           ROW_NUMBER() OVER (PARTITION BY CustomerId
                              ORDER BY OrderDate DESC, OrderId DESC) AS Rn
    FROM dbo.Orders
)
SELECT CustomerId, OrderId, OrderDate, Amount
FROM Latest
WHERE Rn = 1
ORDER BY CustomerId;
```

The old way, which works on every version:

```sql
SELECT o.CustomerId, o.OrderId, o.OrderDate, o.Amount
FROM dbo.Orders o
JOIN (SELECT CustomerId, MAX(OrderDate) AS LastDate
      FROM dbo.Orders
      GROUP BY CustomerId) x
  ON x.CustomerId = o.CustomerId
 AND x.LastDate   = o.OrderDate;        -- two orders on the last date give two rows
```

The index that helps every version:

```sql
CREATE INDEX IX_Orders_Customer_Date ON dbo.Orders (CustomerId, OrderDate DESC) INCLUDE (Amount);
```

Cost: O(n log n) to sort, or O(n) with the index.

## Dry run

| CustomerId | OrderId | OrderDate | Rn |
| --- | --- | --- | --- |
| 1 | 106 | 2026-01-20 | 1 |
| 1 | 103 | 2026-01-10 | 2 |
| 1 | 101 | 2026-01-05 | 3 |
| 2 | 105 | 2026-01-15 | 1 |
| 2 | 102 | 2026-01-06 | 2 |
| 3 | 104 | 2026-01-11 | 1 |

Output: 106 for customer 1, 105 for customer 2, 104 for customer 3.

## Edge cases

- **Two orders on the same day.** `ROW_NUMBER` still picks one, using `OrderId DESC` as the tie-breaker. The `MAX` join returns both.
- **Customers with no orders.** They do not appear. To show them, start from a `Customers` table and use `OUTER APPLY` with `TOP (1)`.
- **Date without time.** `DATE` loses the time of day. Use `DATETIME2` if many orders come on the same day and order matters.

## Follow-up versions

- **Customers with no order in the last 90 days.** Use the latest order date and `WHERE LastDate < DATEADD(DAY, -90, CAST(GETDATE() AS DATE))`.
- **First order per customer.** Change `DESC` to `ASC`.
- **Second latest order.** `WHERE Rn = 2`.

## Remember this

- "Latest per group" is top N per group with N = 1.
- Add a tie-breaker column to the `ORDER BY`.
- `OUTER APPLY` keeps customers with no orders.

## Problem 3: Running total of daily sales

Show each day's sales and the running total up to that day.

```sql
CREATE TABLE dbo.DailySales
(
    SaleDate DATE          PRIMARY KEY,
    Amount   DECIMAL(10,2) NOT NULL
);

INSERT INTO dbo.DailySales (SaleDate, Amount) VALUES
('2026-01-01', 1000),
('2026-01-02', 1500),
('2026-01-03',  500),
('2026-01-04', 2000),
('2026-01-05', 1000);
```

## What the interviewer is checking

- Do you know `SUM() OVER (ORDER BY ...)`?
- Do you know the difference between `ROWS` and `RANGE` frames?
- Do you know the old way, and why it is slow?

## Think before you code

1. For each row, add up the amounts of all rows from the first day to this day.
2. `SUM(Amount) OVER (ORDER BY SaleDate ...)` does this in one pass.
3. Write the frame yourself: `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. If you leave it out, SQL Server uses `RANGE`. That is slower and treats equal dates differently.

## Solution

```sql
SELECT SaleDate,
       Amount,
       SUM(Amount) OVER (ORDER BY SaleDate
                         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS RunningTotal
FROM dbo.DailySales
ORDER BY SaleDate;
```

`ROWS UNBOUNDED PRECEDING` is a short form of the same frame.

The old way, before SQL Server 2012. It is called a **triangular join**, because each row reads all the rows before it:

```sql
SELECT d1.SaleDate,
       d1.Amount,
       (SELECT SUM(d2.Amount)
        FROM dbo.DailySales d2
        WHERE d2.SaleDate <= d1.SaleDate) AS RunningTotal   -- re-adds from the start every row
FROM dbo.DailySales d1
ORDER BY d1.SaleDate;
```

**`ROWS` vs `RANGE`.** They differ only when two rows have the same `ORDER BY` value. Take three payments, two on the same day:

| PaymentId | PayDate | Amount | `RANGE` (the default) | `ROWS`, ordered by `PayDate, PaymentId` |
| --- | --- | --- | --- | --- |
| 1 | 2026-01-01 | 100 | 300 | 100 |
| 2 | 2026-01-01 | 200 | 300 | 300 |
| 3 | 2026-01-02 | 50 | 350 | 350 |

`RANGE` treats all rows with the same date as one step. So both rows on 1 January show 300. `ROWS` moves one row at a time.

Cost: the window version reads the rows once in order, O(n). With the primary key on `SaleDate`, no sort is needed. The triangular join is O(n²).

## Dry run

| SaleDate | Amount | Running total |
| --- | --- | --- |
| 2026-01-01 | 1000 | 1000 |
| 2026-01-02 | 1500 | 1000 + 1500 = 2500 |
| 2026-01-03 | 500 | 2500 + 500 = 3000 |
| 2026-01-04 | 2000 | 3000 + 2000 = 5000 |
| 2026-01-05 | 1000 | 5000 + 1000 = 6000 |

## Edge cases

- **Duplicate order values.** With the default `RANGE`, tied rows show the same total. Add a unique tie-breaker and use `ROWS`.
- **`NULL` amounts.** `SUM` skips them, so the total stays the same for that row.
- **Version.** `SUM() OVER (ORDER BY ...)` needs SQL Server 2012 or later. On 2008, `SUM() OVER (PARTITION BY ...)` works, but not with `ORDER BY`.
- **Speed.** `RANGE` uses an on-disk worktable. `ROWS` can use a faster in-memory one. On big tables, the difference is large.

## Follow-up versions

- **Running total that restarts each month.** Add `PARTITION BY YEAR(SaleDate), MONTH(SaleDate)`.
- **Running count.** `COUNT(*) OVER (ORDER BY SaleDate ROWS UNBOUNDED PRECEDING)`.
- **Grand total on every row.** `SUM(Amount) OVER ()` with an empty `OVER`. Use it for "percent of total".

## Remember this

- Running total = `SUM(x) OVER (ORDER BY d ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)`.
- Always write `ROWS`. The default is `RANGE`, which is slower and groups ties.
- The correlated subquery way is O(n²). Mention it only as the pre-2012 answer.

## Problem 4: Running total per customer, and a 3-day moving average

Show a running total of each customer's orders. Then show a 3-day moving average of daily sales. Use the `Orders` and `DailySales` tables from problems 2 and 3.

## What the interviewer is checking

- Can you add `PARTITION BY` so the total restarts for each customer?
- Can you write a sliding frame, like `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`?
- Do you see that `ROWS` counts rows, not days?

## Think before you code

1. Same as problem 3, plus `PARTITION BY CustomerId`. The sum restarts at each new customer.
2. A **moving average** is the average of the last few rows. The frame "2 rows before plus this row" gives a 3-day window.
3. The first two days have fewer than 3 rows in the window. The average uses only the rows that exist.

## Solution

```sql
SELECT CustomerId, OrderId, OrderDate, Amount,
       SUM(Amount) OVER (PARTITION BY CustomerId             -- restart per customer
                         ORDER BY OrderDate, OrderId
                         ROWS UNBOUNDED PRECEDING) AS CustomerRunningTotal
FROM dbo.Orders
ORDER BY CustomerId, OrderDate;

SELECT SaleDate, Amount,
       CAST(AVG(Amount) OVER (ORDER BY SaleDate
                              ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)
            AS DECIMAL(10,2)) AS MovingAvg3Day                -- CAST keeps 2 decimal places
FROM dbo.DailySales
ORDER BY SaleDate;
```

Cost: one sort per query, O(n log n), or O(n) with an index that matches the `PARTITION BY` and `ORDER BY`.

## Dry run

Running total per customer:

| CustomerId | OrderId | Amount | Running total |
| --- | --- | --- | --- |
| 1 | 101 | 500 | 500 |
| 1 | 103 | 700 | 1200 |
| 1 | 106 | 400 | 1600 |
| 2 | 102 | 300 | 300 |
| 2 | 105 | 900 | 1200 |
| 3 | 104 | 200 | 200 |

Moving average:

| SaleDate | Rows in the window | Average |
| --- | --- | --- |
| 01 Jan | 1000 | 1000.00 |
| 02 Jan | 1000, 1500 | 1250.00 |
| 03 Jan | 1000, 1500, 500 | 1000.00 |
| 04 Jan | 1500, 500, 2000 | 1333.33 |
| 05 Jan | 500, 2000, 1000 | 1166.67 |

## Edge cases

- **Missing days.** If 3 January has no row, the window "2 rows back" reaches 31 December. Fill the gaps first with a calendar table, then `LEFT JOIN` the sales.
- **Integer columns.** `AVG` of an `INT` column returns an `INT`. So 4000 / 3 becomes 1333. Cast to `DECIMAL` first: `AVG(CAST(Amount AS DECIMAL(10,2)))`.
- **Too few rows at the start.** The first rows average fewer values. If the business wants `NULL` until 3 days exist, check `COUNT(*) OVER (same frame) = 3`.

## Follow-up versions

- **Each order as a percent of the customer's total.** `Amount * 100.0 / SUM(Amount) OVER (PARTITION BY CustomerId)`.
- **7-day moving sum.** `SUM(Amount) OVER (ORDER BY SaleDate ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)`.
- **Same in C#.** Loop once and keep a running variable. Do not re-sum the whole list for every row.

## Remember this

- `PARTITION BY` restarts the calculation for each group.
- `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` is a 3-row sliding window.
- `ROWS` counts rows, not days. Fill missing days with a calendar table.
- `AVG` of an `INT` gives an `INT`. Cast first.

## Problem 5: Compare each month with the previous month

Show monthly sales, the change from the previous month, and the change as a percent.

```sql
CREATE TABLE dbo.MonthlySales
(
    SalesMonth DATE          PRIMARY KEY,   -- first day of the month
    Total      DECIMAL(12,2) NOT NULL
);

INSERT INTO dbo.MonthlySales (SalesMonth, Total) VALUES
('2026-01-01', 10000),
('2026-02-01', 12000),
('2026-03-01',  9000),
('2026-04-01', 15000);
```

## What the interviewer is checking

- Do you know `LAG` and `LEAD` (SQL Server 2012 and later)?
- Do you avoid dividing by zero?
- Do you avoid integer division when you calculate a percent?

## Think before you code

1. `LAG(Total) OVER (ORDER BY SalesMonth)` gives the previous row's total. The first month has no previous row, so it gets `NULL`.
2. Change = this month minus the previous month.
3. Percent = change × 100.0 / previous month. Use `100.0`, not `100`, so the math is decimal.
4. Wrap the divisor in `NULLIF(x, 0)`. Dividing by `NULL` gives `NULL` instead of an error.

## Solution

```sql
WITH WithPrev AS
(
    SELECT SalesMonth, Total,
           LAG(Total) OVER (ORDER BY SalesMonth) AS PrevTotal    -- NULL for the first month
    FROM dbo.MonthlySales
)
SELECT SalesMonth,
       Total,
       PrevTotal,
       Total - PrevTotal AS Change,
       CAST((Total - PrevTotal) * 100.0 / NULLIF(PrevTotal, 0) AS DECIMAL(6,2)) AS ChangePct
FROM WithPrev
ORDER BY SalesMonth;
```

To build monthly totals from the `Orders` table first:

```sql
SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS SalesMonth,  -- SQL Server 2012 and later
       SUM(Amount) AS Total
FROM dbo.Orders
GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1);
```

Cost: one ordered pass, O(n), because the primary key is on `SalesMonth`.

## Dry run

| SalesMonth | Total | PrevTotal | Change | ChangePct |
| --- | --- | --- | --- | --- |
| 2026-01-01 | 10000 | NULL | NULL | NULL |
| 2026-02-01 | 12000 | 10000 | 2000 | 2000 × 100 / 10000 = 20.00 |
| 2026-03-01 | 9000 | 12000 | -3000 | -3000 × 100 / 12000 = -25.00 |
| 2026-04-01 | 15000 | 9000 | 6000 | 6000 × 100 / 9000 = 66.67 |

## Edge cases

- **The first month.** `LAG` returns `NULL`. To get 0 instead, use `LAG(Total, 1, 0)`. But then the percent divides by 0, which is why `NULLIF` is there.
- **A missing month.** If March has no row, April is compared with February. Fill missing months with a calendar table first.
- **Integer division.** With `INT` columns, `3000 * 100 / 12000` in integer math gives 25, but `1 * 100 / 3` gives 33, not 33.33. Multiply by `100.0` to stay in decimal math.

## Follow-up versions

- **Compare with the same month last year.** `LAG(Total, 12) OVER (ORDER BY SalesMonth)`.
- **Next month's value.** `LEAD(Total) OVER (ORDER BY SalesMonth)`.
- **Per product.** Add `PARTITION BY ProductId`.
- **Before SQL Server 2012.** Join the table to itself on the previous month: `ON p.SalesMonth = DATEADD(MONTH, -1, c.SalesMonth)`.

## Remember this

- `LAG` looks back, `LEAD` looks forward. Both arrived in SQL Server 2012.
- `NULLIF(divisor, 0)` stops divide-by-zero errors.
- Use `100.0`, not `100`, for percents.
- `LAG(x, 12)` compares with the same month last year.

## Problem 6: Longest run of consecutive login days

For each user, find the longest run of days with a login, with no day missed. This is called **gaps and islands**.

```sql
CREATE TABLE dbo.Logins (UserId INT NOT NULL, LoginDate DATE NOT NULL);
INSERT INTO dbo.Logins VALUES
(1,'2026-01-01'), (1,'2026-01-02'), (1,'2026-01-02'), (1,'2026-01-03'),
(1,'2026-01-05'), (1,'2026-01-06'), (2,'2026-01-10');
```

## What the interviewer is checking

- Can you group rows that are next to each other in time?
- Do you remove two logins on the same day first?
- Do you know the "date minus row number" idea?

## Think before you code

1. Keep one row per user per day.
2. Number each user's days in date order.
3. Subtract the row number, as days, from the date.
4. Days in one run get the same result, because both grow by one. A gap changes the result.
5. Group by that value and count.

## Solution

```sql
WITH LoginDays AS (
    SELECT DISTINCT UserId, LoginDate FROM dbo.Logins        -- two logins in one day count once
),
Grouped AS (
    SELECT UserId, LoginDate,
           DATEADD(DAY,
                   -CAST(ROW_NUMBER() OVER (PARTITION BY UserId ORDER BY LoginDate) AS INT),
                   LoginDate) AS IslandKey                   -- same value inside one run
    FROM LoginDays
),
Streaks AS (
    SELECT UserId, MIN(LoginDate) AS StartDate, MAX(LoginDate) AS EndDate, COUNT(*) AS DayCount
    FROM Grouped
    GROUP BY UserId, IslandKey
)
SELECT TOP (1) WITH TIES UserId, StartDate, EndDate, DayCount
FROM Streaks
ORDER BY ROW_NUMBER() OVER (PARTITION BY UserId ORDER BY DayCount DESC, StartDate);
```

`TOP (1) WITH TIES` keeps every row that ties on the order value. Here that is row number 1 for each user. `DATEADD` needs an `INT`, so the `BIGINT` row number is cast.

Cost: one sort per user, O(n log n).

## Dry run

| UserId | Day | Row number | Day minus row number |
| --- | --- | --- | --- |
| 1 | 01 Jan | 1 | 31 Dec |
| 1 | 02 Jan | 2 | 31 Dec |
| 1 | 03 Jan | 3 | 31 Dec |
| 1 | 05 Jan | 4 | 01 Jan |
| 1 | 06 Jan | 5 | 01 Jan |
| 2 | 10 Jan | 1 | 09 Jan |

User 1 has runs of 3 days and 2 days. The answer is 01 to 03 January with 3 days. User 2 has 1 day.

## Edge cases

- **Two logins on one day.** Without `DISTINCT`, the row numbers drift and the runs break.
- **Two runs of equal length.** The extra `StartDate` sort picks the earlier one.
- **Date and time column.** Cast to `DATE` first, or each time looks like a new day.

## Follow-up versions

- **Users with at least 3 days in a row.** Filter `Streaks` with `WHERE DayCount >= 3`.
- **Find missing IDs or dates.** Use `LEAD` and keep rows where the next value is more than one step away.

## Remember this

- Date minus row number stays the same inside a run.
- Remove duplicate days first.
- `LEAD` finds gaps. Row number grouping finds islands.
