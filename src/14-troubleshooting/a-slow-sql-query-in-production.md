# A slow SQL query in production

> Type: D · Level: Senior · Asked in: backend, full stack · Checked on: 2026-12-22

The interviewer says, "A query that ran in 1 second now takes 30 seconds. What do you do?"

## Ask first

- Was it always slow, or did it change?
- Did the data grow a lot? Was there a release?
- Is it slow in SQL Server Management Studio too, or only from the app?
- Is it slow always, or only for some parameter values?
- Is something blocking it right now?

## The key decision

**Check blocking first, then the execution plan.** A query can be slow because it waits, or because it does too much work. The two need different fixes.

An **execution plan** is the list of steps SQL Server chose to run your query.

## Big picture diagram

```mermaid
flowchart TD
    A[Query is slow] --> B{Is it waiting on a lock?}
    B -->|Yes| C[Find the blocking session]
    B -->|No| D[Get the actual execution plan]
    D --> E{What is wrong?}
    E --> F[Scan instead of seek: index or WHERE problem]
    E --> G[Bad row estimate: old statistics]
    E --> H[Good for one value, bad for another: parameter sniffing]
```

## Choices and trade-offs

| Fix | When | Trade-off |
|---|---|---|
| Add or change an index | Scans and key lookups | Slower writes, more storage |
| Rewrite the `WHERE` clause | A function wraps a column | Needs code change |
| Update statistics | Estimated rows are far from actual | Uses some resources |
| `OPTION (RECOMPILE)` | Values vary a lot | Extra CPU on each run |
| Force an old plan in Query Store | Plan got worse suddenly | A temporary fix; review later |
| Return fewer columns and rows | `SELECT *`, no paging | Small code change |

## Deep dive

### Step 1: is it blocked?

```sql
SELECT session_id, blocking_session_id, wait_type, wait_time, status
FROM sys.dm_exec_requests
WHERE blocking_session_id <> 0;
```

### Step 2: measure

```sql
SET STATISTICS IO, TIME ON;
-- Run the query. Compare "logical reads" before and after your fix.
```

**Logical reads** count the 8 KB pages read. Fewer reads usually means a better query.

### Step 3: make the filter usable

```sql
-- Bad: the function on the column stops an index seek.
SELECT Id, Total FROM Orders WHERE YEAR(CreatedOn) = 2026;

-- Good: a plain range can use an index on CreatedOn.
SELECT Id, Total FROM Orders
WHERE CreatedOn >= '20260101' AND CreatedOn < '20270101';
```

A condition that can use an index this way is called **sargable**.

### Step 4: parameter sniffing

SQL Server builds a plan using the first parameter value it sees. It reuses that plan. A plan for a customer with 10 rows can be terrible for one with 1 million rows. This is **parameter sniffing**.

### Step 5: check the app side

A `.NET` string sends `nvarchar` by default. If the column is `varchar`, SQL Server may convert every row. Set the parameter type correctly.

Query Store keeps past plans and their times. See [Execution plans and query tuning](../06-data/execution-plans-and-query-tuning.md) and [Indexes](../06-data/indexes.md).

### Find the expensive queries

You may not be told which query is slow. Ask the server.

```sql
-- Top statements by CPU since their plan was cached
SELECT TOP (10)
       qs.execution_count,
       qs.total_worker_time / qs.execution_count   AS avg_cpu_microseconds,
       qs.total_logical_reads / qs.execution_count AS avg_reads,
       st.text
FROM sys.dm_exec_query_stats AS qs
CROSS APPLY sys.dm_exec_sql_text(qs.sql_handle) AS st
ORDER BY qs.total_worker_time DESC;
```

### Read the wait type

| Wait type | What it usually means |
|---|---|
| `LCK_M_...` | Waiting for a lock held by someone else |
| `PAGEIOLATCH_...` | Reading pages from disk into memory |
| `WRITELOG` | Waiting for the transaction log to be written |
| `ASYNC_NETWORK_IO` | The app is slow to read the rows |
| `CXPACKET` | Parallel threads waiting on each other |

### A covering index, worked

```sql
-- The slow query
SELECT Id, CreatedOn, Total
FROM dbo.Orders
WHERE CustomerId = @customerId AND Status = 'Paid'
ORDER BY CreatedOn DESC;

-- Equality columns first, then the sort column. INCLUDE holds the other output.
CREATE NONCLUSTERED INDEX IX_Orders_Customer_Status_Created
ON dbo.Orders (CustomerId, Status, CreatedOn DESC)
INCLUDE (Total)
WITH (ONLINE = ON);   -- Enterprise edition or Azure SQL only
```

`Id` needs no place in `INCLUDE` when it is the clustered key. The index already carries it. A **covering index** holds all columns the query needs, so there are no key lookups.

### Fixing parameter sniffing

```sql
-- Choice 1: a fresh plan each time. Good for rare, heavy reports.
SELECT Id, Total FROM dbo.Orders WHERE CustomerId = @customerId
OPTION (RECOMPILE);

-- Choice 2: one plan built for an average value.
SELECT Id, Total FROM dbo.Orders WHERE CustomerId = @customerId
OPTION (OPTIMIZE FOR UNKNOWN);
```

SQL Server 2022 can keep more than one plan for such queries. It needs compatibility level 160. This feature is called Parameter Sensitive Plan optimisation.

### Using Query Store in an emergency

```sql
-- Force the old, good plan. Find both ids in the Query Store reports.
EXEC sys.sp_query_store_force_plan @query_id = 42, @plan_id = 7;
```

The ids here are examples. Write down that you forced a plan. Remove the force after you fix the real cause.

### The type mismatch from .NET

```csharp
// The column Email is varchar(200). Say so, or the value arrives as nvarchar.
command.Parameters.Add("@email", SqlDbType.VarChar, 200).Value = email;

// EF Core: describe the column type in the model.
modelBuilder.Entity<User>().Property(u => u.Email).IsUnicode(false).HasMaxLength(200);
```

### The "catch-all" query

```sql
-- Hard to optimise: one plan must serve every combination of filters.
SELECT Id FROM dbo.Orders
WHERE (@status IS NULL OR Status = @status)
  AND (@customerId IS NULL OR CustomerId = @customerId);
```

Build the query with only the filters that have values. EF does this well when you chain `Where` calls.

## What can fail

- Building a big index in busy hours can block users.
- An index that helps one query slows many inserts.
- `NOLOCK` hides blocking and can return wrong data.
- Testing on a small copy gives a different plan.

- Running `KILL` on a long write can start a long rollback.
- Clearing the whole plan cache slows every other query for a while.

## Good vs average answer

| Average answer | Good answer |
|---|---|
| "I add an index." | "I check blocking, then read the actual plan." |
| "I rewrite the whole query." | "I compare logical reads before and after." |
| "It works on my machine." | "I test with data close to production size." |

## Interview questions

### Q1. A query was fast yesterday and is slow today. Why?

**Say this first:** Something changed: blocking, data size, statistics or the plan. I check blocking first, then compare plans in Query Store.

<details>
<summary>Deeper answer</summary>

A release may have changed the SQL. A big data load can make statistics old. A plan can also be rebuilt with an unusual first parameter.

</details>

**Follow-ups:**
- What are statistics?
- How do you see the old plan?

**Avoid saying:** "The server is old." The server did not change in one day.

### Q2. What is the difference between a seek and a scan?

**Say this first:** A seek jumps to the needed rows through the index tree. A scan reads the whole index or table.

<details>
<summary>Deeper answer</summary>

A scan is fine when the table is small or most rows are needed. A seek that returns millions of rows can still be slow.

</details>

**Follow-ups:**
- What is a key lookup?

### Q3. The query is fast in SSMS but slow from the app. Why?

**Say this first:** The two sessions often use different settings or parameter types, so they get different plans.

<details>
<summary>Deeper answer</summary>

`SET ARITHABORT` differs by default between SSMS and .NET clients, so they cache separate plans. Also check `nvarchar` parameters against `varchar` columns. Test with `sp_executesql` and the same types.

</details>

**Follow-ups:**
- What is an implicit conversion?

### Q4. Can you just add the index SSMS suggests?

**Say this first:** I check it first. Suggestions ignore my existing indexes and the cost on writes.

<details>
<summary>Deeper answer</summary>

I compare it with indexes already on the table. Often I can extend one instead. Then I test reads before and after.

</details>

**Follow-ups:**
- How do you find unused indexes?

### Q5. How do you know your fix worked?

**Say this first:** I compare logical reads, CPU time and duration before and after, on data close to production size.

<details>
<summary>Deeper answer</summary>

Duration alone can mislead, because cached pages make the second run faster. Logical reads are stable. After release I watch Query Store.

</details>

**Follow-ups:**
- What is the difference between logical and physical reads?

### Q6. Would you use `NOLOCK` to speed it up?

**Say this first:** No. It can read uncommitted data, miss rows or read a row twice.

<details>
<summary>Deeper answer</summary>

If readers are blocked by writers, I look at read committed snapshot isolation. It shows the last committed version without waiting.

</details>

**Follow-ups:**
- What does snapshot isolation cost?

### Q7. A report over 50 million rows is slow. What options do you have?

**Say this first:** First I filter and index well. Then I consider a summary table, a columnstore index or a read replica.

<details>
<summary>Deeper answer</summary>

A columnstore index stores data by column and suits large totals. A summary table is filled by a job and may be a few minutes old. Ask the business how fresh the report must be.

</details>

**Follow-ups:**
- Who refreshes the summary table?

### Q8. An Entity Framework query is slow but its SQL looks strange. What do you check?

**Say this first:** I log the generated SQL and check for large joins, filtering in memory and missing paging.

<details>
<summary>Deeper answer</summary>

Calling `ToList` before `Where` pulls the whole table. Several `Include` calls on collections can multiply rows. EF Core 5 and later offers `AsSplitQuery` for that. In EF 6, load the collections in separate queries. Project into a DTO, which is a small class with only the needed fields.

```csharp
// EF Core 5 and later: one SQL query per collection, so rows do not multiply.
var orders = await db.Orders
    .Include(o => o.Lines)
    .Include(o => o.Payments)
    .AsSplitQuery()
    .ToListAsync();
```

</details>

**Follow-ups:**
- What is the risk of split queries when data changes between them?

## Common mistakes

- Wrapping the filtered column in a function or a calculation.
- Using `LIKE '%text%'` and expecting an index seek.
- Selecting all columns through EF when three are needed.
- Testing with a different parameter from the one that is slow.
- Leaving a forced plan in place and forgetting it.

## Remember this

- Waiting and working are different problems.
- Read the actual plan and logical reads.
- Keep functions off the filtered column.
- Parameter sniffing explains "fast for one, slow for another".
- Query Store shows when the plan changed.
