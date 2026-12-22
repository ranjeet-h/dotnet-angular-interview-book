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

### Likely follow-up questions

- **"Fast in SSMS, slow in the app. Why?"** Different session settings or parameter types can give a different plan.
- **"Is a scan always bad?"** No. For a small table, or most of the rows, a scan is fine.
- **"What is a key lookup?"** The index found the row, then SQL Server went to the table for more columns.
- **"Can you add the missing index SSMS suggests?"** Check it first. Suggestions can overlap indexes you already have.

## What can fail

- Building a big index in busy hours can block users.
- An index that helps one query slows many inserts.
- `NOLOCK` hides blocking and can return wrong data.
- Testing on a small copy gives a different plan.

## Good vs average answer

| Average answer | Good answer |
|---|---|
| "I add an index." | "I check blocking, then read the actual plan." |
| "I rewrite the whole query." | "I compare logical reads before and after." |
| "It works on my machine." | "I test with data close to production size." |

## Remember this

- Waiting and working are different problems.
- Read the actual plan and logical reads.
- Keep functions off the filtered column.
- Parameter sniffing explains "fast for one, slow for another".
- Query Store shows when the plan changed.
