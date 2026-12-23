# Execution plans and query tuning

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A report page in your app is fast in the morning. After lunch, the same page takes 40 seconds. Nobody changed the code. The DBA says, "Send me the plan."

Guessing does not fix slow queries. Adding random indexes can make things worse. An execution plan shows exactly how SQL Server ran the query and where the time went. Senior interviews almost always ask how you found and fixed a slow query.

## The idea in plain words

Think of Google Maps before a trip from Pune to Bengaluru.

- You say where you want to go. That is your SQL query. You say **what** you want, not **how** to get it.
- Maps looks at roads and traffic, and picks a route. That is the **query optimizer**.
- The route on the screen, with every turn, is the **execution plan**.
- If Maps has old traffic data, it picks a bad route. Old traffic data is like **stale statistics**.
- The route it picked yesterday may be wrong for today's traffic. That is **parameter sniffing**.

An **execution plan** is the step-by-step method SQL Server uses to run a query. It shows which indexes it reads, how it joins tables and how it sorts.

**Query tuning** is the work of finding the slow step in the plan and fixing its cause.

## How it works

1. **Parse.** SQL Server checks the syntax.
2. **Bind.** It checks that the tables and columns exist.
3. **Optimize.** The optimizer builds many candidate plans. It estimates the cost of each one using statistics and picks a cheap one. It does not try every plan. It stops at one that is good enough.
4. **Cache.** It stores the plan in the **plan cache**, so the next call with the same query text skips steps 1 to 3.
5. **Execute.** The engine runs the plan and returns rows.

There are two kinds of plans to look at:

- **Estimated plan:** made without running the query. In SSMS, press Ctrl+L.
- **Actual plan:** made by running the query. It adds the real row counts. In SSMS, press Ctrl+M, then run the query.

How to read a plan:

1. Read from **right to left**. Data flows from the right side to the left side.
2. Look at **thick arrows**. A thick arrow means many rows.
3. Compare **estimated rows** with **actual rows** on each operator. A big gap means the optimizer had wrong information.
4. Look for **warnings**: a yellow triangle or a red X on an operator.
5. Treat **cost percentages** as guesses. They are based on estimates, even in an actual plan.

```mermaid
flowchart TD
    S[Slow query reported] --> M[Measure: STATISTICS IO and TIME, actual plan]
    M --> E{Estimated rows far from actual?}
    E -->|Yes| ST[Fix statistics or parameter sniffing]
    E -->|No| O{Big scan, key lookups, sort or spill?}
    O -->|Scan on a filter| SA[Make it SARGable or add an index]
    O -->|Many key lookups| CV[Cover the query with INCLUDE]
    O -->|Sort or hash spill| MG[Index for the ORDER BY, fix estimates]
    ST --> R[Measure again]
    SA --> R
    CV --> R
    MG --> R
```

Common operators you must know:

| Operator | What it means | Good or bad |
| --- | --- | --- |
| Index Seek | Went down the index to the needed rows | Usually good |
| Index Scan / Clustered Index Scan | Read the whole index | Bad on a big table for a small result |
| Table Scan | Read a whole heap (table with no clustered index) | Bad on a big table |
| Key Lookup / RID Lookup | Went back to the table for missing columns, once per row | Bad when there are thousands |
| Nested Loops | For each row on top, search the bottom input | Good when the top input is small |
| Merge Join | Walks two sorted inputs together | Good when both are already sorted |
| Hash Match | Builds a hash table from one input, probes with the other | Good for big unsorted inputs; uses memory |
| Sort | Sorts rows | Costly; can spill to tempdb |
| Parallelism | Splits work across CPU cores | Fine for big queries; a warning sign for small ones |

## Code you would write at work

Step 1: measure. Turn on reads and time, then run the query with the actual plan on (Ctrl+M).

```sql
SET STATISTICS IO, TIME ON;   -- shows logical reads per table and CPU/elapsed time

SELECT o.OrderId, o.Amount, c.Name
FROM dbo.Orders AS o
JOIN dbo.Customers AS c ON c.CustomerId = o.CustomerId
WHERE o.OrderDate >= '2026-12-01' AND o.OrderDate < '2026-12-02';

SET STATISTICS IO, TIME OFF;
-- Look at "logical reads" in the Messages tab. Fewer reads = less work.
```

Step 2: find the worst queries on the server, not just one. This DMV query works from SQL Server 2008 onward:

```sql
SELECT TOP (10)
    qs.total_worker_time / qs.execution_count AS avg_cpu_microseconds,
    qs.execution_count,
    SUBSTRING(st.text, (qs.statement_start_offset / 2) + 1,
        ((CASE qs.statement_end_offset WHEN -1 THEN DATALENGTH(st.text)
          ELSE qs.statement_end_offset END - qs.statement_start_offset) / 2) + 1) AS query_text,
    qp.query_plan                                 -- click it in SSMS to open the plan
FROM sys.dm_exec_query_stats AS qs
CROSS APPLY sys.dm_exec_sql_text(qs.sql_handle) AS st
CROSS APPLY sys.dm_exec_query_plan(qs.plan_handle) AS qp
ORDER BY qs.total_worker_time DESC;               -- total CPU: heavy and frequent queries
```

Step 3: fix the cause. Here, a non-SARGable filter and a parameter-sniffing fix:

```sql
-- Before: a function on the column blocks an index seek
WHERE YEAR(o.OrderDate) = @Year
-- After: a range on the raw column can seek (DATEFROMPARTS needs SQL Server 2012+)
WHERE o.OrderDate >= DATEFROMPARTS(@Year, 1, 1)
  AND o.OrderDate <  DATEFROMPARTS(@Year + 1, 1, 1)

-- When one cached plan cannot suit all parameter values:
SELECT ... FROM dbo.Orders WHERE City = @City
OPTION (RECOMPILE);   -- fresh plan each call; costs CPU, so use on rare, heavy queries
```

From .NET, send parameters with the right type and size, so the plan is reused and no conversion happens:

```csharp
// .NET Framework 4.x and modern .NET (System.Data.SqlClient or Microsoft.Data.SqlClient)
cmd.Parameters.Add("@Code", SqlDbType.VarChar, 20).Value = code; // matches a varchar(20) column
// Avoid: cmd.Parameters.AddWithValue("@Code", code); sends nvarchar with a size that varies with the value
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2005 to 2012 | Plans in SSMS, plan cache DMVs, SQL Profiler for tracing. Extended Events added in 2008. | "Earlier I used Profiler. Now I use Extended Events, which is lighter." |
| SQL Server 2014 | New **cardinality estimator** (CE). The CE is the part of the optimizer that guesses row counts. It applies at compatibility level 120 and above. | "After an upgrade, some queries got slower because of the new CE. We tested with the compatibility level." |
| SQL Server 2016 and 2017 | **Query Store** keeps the history of queries, plans and run times inside the database. You can force a good plan. Live Query Statistics added. 2017 added adaptive joins and memory grant feedback. | "With Query Store I can see when a plan changed and force the old good plan." |
| SQL Server 2019 | More "intelligent query processing": scalar UDF inlining, table variable deferred compilation, batch mode on rowstore. Last actual plan through `sys.dm_exec_query_plan_stats` (needs the `LAST_QUERY_PLAN_STATS` setting). | "On 2019 I can get the last actual plan of a query without re-running it." |
| SQL Server 2022 and later, Azure SQL Database | Query Store on by default for new databases. **Parameter Sensitive Plan (PSP) optimization** keeps several plans for one query (compatibility level 160). Query Store hints. Azure SQL Database also has automatic tuning, which can force plans by itself. | "On 2022 PSP optimization reduces parameter sniffing pain. On Azure SQL we enable automatic plan correction." |
| EF6 and EF Core | EF6: log SQL with `Database.Log`. EF Core: `LogTo` (EF Core 5 and later) or `ToQueryString()` to see the SQL. Then tune that SQL like any other. | "I first get the SQL that EF sends, then read its plan in SSMS." |

## Interview questions

### Q1. How do you find and fix a slow query?

**Say this first:** First I find which query is slow, using Query Store, DMVs or logs. Then I run it with `SET STATISTICS IO, TIME ON` and the actual plan. I look for the costly step, fix its cause, and measure again with the same numbers.

<details>
<summary>Deeper answer</summary>

My checklist:

1. **Reproduce** with the same parameters as production.
2. **Measure:** logical reads, CPU time, elapsed time.
3. **Read the actual plan:** big scans, key lookups, sorts, spills, warnings.
4. **Compare estimated and actual rows.** A big gap points to stale statistics, parameter sniffing or a non-SARGable filter.
5. **Fix one thing at a time:** rewrite the filter, add or change an index, update statistics, or use a query hint.
6. **Measure again** and compare. Also check that inserts did not get slower.
7. **Watch it in production** with Query Store or Azure monitoring.

A good story has numbers: "Logical reads went from 1.2 million to 300, and time from 8 seconds to 40 ms."

</details>

**Follow-ups:**
- What if the query is fast in SSMS but slow from the app?
- What if the plan looks fine but the query still waits? (Check blocking and wait stats.)

**Avoid saying:** "I add an index." Without measuring, you do not know if the index is the problem.

### Q2. What is the difference between an estimated and an actual execution plan?

**Say this first:** An estimated plan is the plan SQL Server would use, made without running the query. An actual plan is made by running the query, and it adds real row counts and warnings. For tuning I prefer the actual plan.

<details>
<summary>Deeper answer</summary>

Usually the plan shape is the same. The actual plan adds actual rows, actual executions, memory grant used, and runtime warnings like a spill to tempdb. Use the estimated plan when the query is too slow or too risky to run, like a big `DELETE` on production.

The cost percentages are estimates in both plans. A step with "5%" can still be the slowest step if the estimate was wrong.

</details>

**Follow-ups:**
- What does a big gap between estimated and actual rows tell you?

**Avoid saying:** "The operator with the highest cost percentage is always the slow one."

### Q3. What is the difference between an index seek and an index scan?

**Say this first:** A seek goes down the B-tree straight to the needed rows. A scan reads all the leaf pages of the index. For a small result from a big table, a seek is much cheaper.

<details>
<summary>Deeper answer</summary>

A scan is not always bad. If the query needs 60% of the table, a scan is cheaper than millions of seeks and lookups. The optimizer makes this choice using statistics. A scan is a problem when the query returns few rows but still scans. That usually means:

- No index has the filter column as its leading column.
- The filter is non-SARGable, like `WHERE YEAR(OrderDate) = 2026`.
- An implicit conversion, like a `varchar` column compared with `nvarchar`.
- Statistics are stale, so the optimizer thinks many rows match.

</details>

**Follow-ups:**
- Can a seek be slow? (Yes, a "seek" that reads a huge range is a scan in disguise.)

**Avoid saying:** "Scans are always bad and seeks are always good."

### Q4. What are statistics, and what happens when they are stale?

**Say this first:** Statistics are summaries of how values are spread in a column, including a histogram of up to 200 steps. The optimizer uses them to guess row counts. If they are stale, the guesses are wrong, and SQL Server can pick a bad plan.

<details>
<summary>Deeper answer</summary>

SQL Server creates statistics for each index, and for columns used in filters when `AUTO_CREATE_STATISTICS` is on. With `AUTO_UPDATE_STATISTICS` on, it updates them after enough rows change. On big tables that threshold can be too high, so plans go bad before the automatic update. Since compatibility level 130 (SQL Server 2016), the threshold is lower for large tables.

```sql
UPDATE STATISTICS dbo.Orders WITH FULLSCAN;        -- one table, read every row
EXEC sp_updatestats;                               -- whole database, sampled
DBCC SHOW_STATISTICS ('dbo.Orders', 'IX_Orders_CustomerId_OrderDate'); -- see the histogram
```

A common real case: a daily load adds rows for "today". Statistics do not know about today's dates yet. So the optimizer guesses 1 row and picks nested loops for 200,000 rows.

</details>

**Follow-ups:**
- How often do you update statistics?
- Does an index rebuild update statistics? (Yes, for that index, with a full scan.)

**Avoid saying:** "Statistics are the same as indexes."

### Q5. A query is fast in SSMS but slow from the application. Why?

**Say this first:** Usually the two get different cached plans. The app and SSMS use different `SET` options, mainly `ARITHABORT`. So SQL Server keeps separate plans. The app's plan may be built for unusual parameter values, which is parameter sniffing.

<details>
<summary>Deeper answer</summary>

SSMS sets `ARITHABORT ON` by default. ADO.NET connections use `ARITHABORT OFF`. Different `SET` options mean different cache entries. When you test in SSMS, you get a fresh plan for your test value, so it is fast. The app keeps reusing an old plan built for a different value.

How to confirm: get the app's plan from the plan cache or Query Store, and look at the "Parameter Compiled Value" in its properties.

Fixes: update statistics, `OPTION (RECOMPILE)`, `OPTIMIZE FOR`, force a good plan in Query Store, or PSP optimization on SQL Server 2022 and later.

</details>

**Follow-ups:**
- Should you set `ARITHABORT ON` in the app to fix it? (It only hides the problem. The real issue is the plan choice.)

**Avoid saying:** "The network is slow from the app." Check the plan first.

### Q6. What is Query Store, and how do you use it?

**Say this first:** Query Store is a feature from SQL Server 2016 that records queries, their plans and their run times inside the database. It survives restarts. I use it to find regressed queries and to force a known good plan.

<details>
<summary>Deeper answer</summary>

A **regressed query** is one that got slower because its plan changed. In SSMS, open the database, then Query Store, then "Regressed Queries" or "Top Resource Consuming Queries". You can see each plan the query used, and click "Force Plan" on the good one.

```sql
ALTER DATABASE SalesDb SET QUERY_STORE = ON;  -- on by default for new databases in 2022+
EXEC sp_query_store_force_plan @query_id = 42, @plan_id = 7;
```

Forcing a plan is a quick fix. Later, find the root cause, like stale statistics or a missing index.

</details>

**Follow-ups:**
- How is Query Store different from the plan cache? (The plan cache is in memory and lost on restart. Query Store keeps history.)

**Avoid saying:** "Query Store tunes queries by itself." It records and lets you force plans. Azure SQL automatic tuning can force plans for you.

### Q7. Explain Nested Loops, Merge Join and Hash Match.

**Say this first:** Nested Loops searches the inner input once for each outer row, so it is best when the outer input is small. Merge Join walks two sorted inputs together. Hash Match builds a hash table in memory and suits big unsorted inputs.

<details>
<summary>Deeper answer</summary>

| Join | Best when | Watch out for |
| --- | --- | --- |
| Nested Loops | Few outer rows and an index on the inner join column | Wrong estimate: 1 row guessed, 1 million real |
| Merge Join | Both inputs sorted on the join key | An extra Sort step to get sorted input |
| Hash Match | Large inputs, no useful order | Needs a memory grant; spills to tempdb if too small |

The optimizer picks based on estimated rows. So a wrong join type is often a sign of a wrong estimate, not a reason to add a join hint.

</details>

**Follow-ups:**
- What is a spill to tempdb? (Not enough memory was granted, so data was written to tempdb. It is slow.)
- When would you use a join hint? (Very rarely, as a last step.)

**Avoid saying:** "Hash Match is always bad."

### Q8. How do you tune a slow query that EF generates?

**Say this first:** First I see the exact SQL that EF sends, with `ToQueryString()` or logging. Then I tune it like any other query. Common fixes are selecting fewer columns, avoiding N+1 calls, using `AsNoTracking` for reads, and adding the right index.

<details>
<summary>Deeper answer</summary>

```csharp
// EF Core 5 and later
var query = db.Orders.Where(o => o.CustomerId == id).Select(o => new { o.OrderId, o.Amount });
Console.WriteLine(query.ToQueryString());   // the SQL, with parameters
```

Checks:
- **N+1:** a loop runs one query per row. Fix with `Include` or a projection with `Select`.
- **Too many columns:** use `Select` to fetch only what the screen needs, so a covering index can help.
- **Cartesian explosion:** many `Include` calls on collections multiply rows. Use `AsSplitQuery()` (EF Core 5 and later).
- **Client-side evaluation:** EF Core 1.x and 2.x could quietly filter in memory after loading many rows. EF Core 3.0 and later throw an error instead. EF6 also throws for LINQ it cannot translate.
- **String columns:** map `varchar` columns as non-Unicode (`IsUnicode(false)`), to avoid conversions.

</details>

**Follow-ups:**
- What is the N+1 problem?
- When would you switch a query to Dapper or a stored procedure?

**Avoid saying:** "EF is slow, so we wrote everything in stored procedures." Most EF slowness comes from how the query is written.

### Q9. How do you page through millions of rows?

**Say this first:** `OFFSET` gets slower on later pages, because SQL Server reads and throws away the skipped rows. For large tables I use keyset paging. I ask for rows after the last row I showed, using an index.

<details>
<summary>Deeper answer</summary>

```sql
-- Next page: rows older than the last one on the current page
SELECT TOP (20) OrderId, OrderDate, Amount
FROM dbo.Orders
WHERE OrderDate < @LastDate
   OR (OrderDate = @LastDate AND OrderId < @LastId)  -- OrderId breaks ties
ORDER BY OrderDate DESC, OrderId DESC;

-- The index that makes each page equally fast
CREATE INDEX IX_Orders_Date_Id ON dbo.Orders (OrderDate DESC, OrderId DESC) INCLUDE (Amount);
```

The trade-off: users cannot jump straight to page 500. It suits "load more" and infinite scroll. `OFFSET` is fine for small tables with page numbers.

</details>

**Follow-ups:**
- Why must the sort be unique? (Ties could repeat or skip rows between pages.)
- How do you show the total count cheaply? (Cache it, or show "more" instead of an exact number.)

## Mistakes in real projects

1. **Testing with a different parameter than production.** The query is fast in SSMS, slow in the app. Fix: test with the real parameter values and look at the app's cached plan.
2. **Trusting cost percentages.** The team tunes a "70%" step that was never slow. Fix: look at actual rows, reads and time.
3. **Clearing the whole plan cache on production** with `DBCC FREEPROCCACHE` to "fix" one query. Every query recompiles and CPU jumps. Fix: remove one plan by its handle, or force a plan in Query Store.
4. **`AddWithValue` for string parameters.** It causes implicit conversions and many cached plans for different lengths. Fix: give the type and size.
5. **Adding `NOLOCK` to make a query "fast".** It hides blocking and can return wrong data. Fix: find the real cause, such as a missing index or blocking.

## Compare with

| | Plan cache | Query Store | Extended Events |
| --- | --- | --- | --- |
| Where it lives | Memory | Inside the database | Event files or memory |
| Survives restart | No | Yes | Yes, if written to file |
| Shows | Current plans and totals | History of plans and run times | Any event you choose: waits, deadlocks, slow statements |
| Best for | A quick look right now | Finding plan regressions and forcing plans | Tracing exact events as they happen |

## Where I used this

- Think of one slow query you fixed. What did the plan show? What did you change? What were the numbers before and after?
- Did you ever see a query get slow after an upgrade or a deployment? How did you find out why?
- Does your team use Query Store, or Azure SQL Database performance tools?
- How do you see the SQL your EF6 code sends today?

## Remember this

- Read plans right to left. Compare estimated rows with actual rows.
- Measure with `SET STATISTICS IO, TIME ON`. Fewer logical reads means less work.
- Common causes: non-SARGable filters, missing or non-covering indexes, stale statistics, parameter sniffing.
- Fast in SSMS but slow in the app: different `SET` options, so a different cached plan.
- Query Store (2016+) shows plan history and can force a good plan.
