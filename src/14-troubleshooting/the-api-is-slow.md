# "The API is slow"

> Type: D · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

The interviewer says, "Users say the API is slow. What do you do?" They want a calm method, not a list of fixes.

## Ask first

Ask these before you touch any code.

- Which endpoint is slow? All of them, or only one?
- Slow for everyone, or only for some users or some data?
- When did it start? Was there a release, a config change or more traffic?
- How slow is it? What is the normal time and the time now?
- Is it slow all day, or only at some hours?

## The key decision

**Find where the time goes before you change anything.** A request spends time in the network, in your code, in the database and in other services. You measure each part. Then you fix the biggest part first.

## Big picture diagram

```mermaid
flowchart TD
    A[Users report slowness] --> B[Check metrics: which endpoint, since when]
    B --> C{Where does the time go?}
    C -->|Database| D[Slow query, missing index, N+1, blocking]
    C -->|Other service| E[Slow HTTP call, no timeout]
    C -->|Your code| F[Sync over async, heavy loops, large JSON]
    C -->|Server| G[High CPU, low memory, full thread pool]
    D --> H[Fix, then measure again]
    E --> H
    F --> H
    G --> H
```

## Choices and trade-offs

| Fix | Helps when | Cost or risk |
|---|---|---|
| Add an index | A query reads too many rows | Writes get a bit slower |
| Fix N+1 queries | One request runs many small queries | Needs a code change and tests |
| Cache with Redis | Data is read often and changes rarely | Users may see old data |
| Use async calls | Threads wait on the database or HTTP | The whole call chain must be async |
| Add more servers | CPU is full and the code is fine | More money; does not fix a slow query |
| Add a timeout and retry | Another service is slow | Retries can add more load |

## Deep dive

### Step 1: look at monitoring

In Azure, open **Application Insights**. A tool like this records each request and each call it makes. See [Application Insights and Azure Monitor](../12-cloud-devops/application-insights-and-azure-monitor.md).

- **Performance view:** which operation has the highest duration.
- **Dependencies:** time spent in SQL, Redis and HTTP calls.
- **Percentiles:** P95 means 95% of requests are faster than this value. An average can hide the slow ones.

### Step 2: open one slow request

Open one slow trace. It shows each step and its time. If 4 of 5 seconds are one SQL call, you have your answer.

```csharp
// .NET 6 and later: log how long one step takes, when you have no tracing tool.
var watch = System.Diagnostics.Stopwatch.StartNew();
var orders = await _db.Orders.Where(o => o.CustomerId == id).ToListAsync();
_logger.LogInformation("Load orders took {Ms} ms", watch.ElapsedMilliseconds);
```

### Step 3: fix the common causes

- **Database:** read the execution plan. See [Execution plans and query tuning](../06-data/execution-plans-and-query-tuning.md).
- **N+1:** one query loads a list, then one more query runs for each row. See [Loading data and the N+1 problem](../06-data/loading-data-and-the-n-1-problem.md).
- **No paging:** the API returns 50,000 rows. Return one page at a time.
- **Sync over async:** `.Result` or `.Wait()` blocks a thread. See [Async pitfalls](../01-csharp/async-pitfalls-deadlocks-async-void-configureawait-cancellation.md).
- **Slow outside service:** set a timeout. Do the work in the background when the user does not need it at once.

### Step 4: prove the fix

Compare P95 before and after. Watch it for a day. Add an alert so you hear about it before users do.

### On .NET Framework 4.x

Application Insights also works with .NET Framework apps. You can also use IIS logs, Windows Performance Monitor and SQL Server Query Store. The method stays the same.

### Likely follow-up questions

- **"It is slow only for one customer."** That customer may have far more data. The query plan may be wrong for their values.
- **"It is slow only after a restart."** The first requests compile code and fill caches. This is called a cold start.
- **"There is no monitoring."** Add request timing logs first. Then check IIS logs and Query Store.

## What can fail

- You guess the cause and fix the wrong thing.
- You add a cache and users now see old data.
- You add an index for every query and inserts slow down.
- You test with 100 rows, but production has 10 million.
- You restart the server, it looks fine, and you never find the cause.

## Good vs average answer

| Average answer | Good answer |
|---|---|
| "I will add caching." | "First I find which endpoint is slow and since when." |
| "I will add an index." | "I check the trace to see if time is in SQL at all." |
| "I will add more servers." | "I add servers only if CPU is the limit." |
| Stops after the fix | Measures again and adds an alert |

## Remember this

- Ask which endpoint, since when, and for whom.
- Measure first. Fix the biggest time cost first.
- Look at P95, not only the average.
- Database, outside calls, your code, server: check all four.
- Prove the fix with numbers and add an alert.
