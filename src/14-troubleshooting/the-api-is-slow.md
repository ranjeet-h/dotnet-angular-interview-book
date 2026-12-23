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

### A worked example with numbers

These are example numbers. A list of orders takes 4,200 ms at P95. One trace shows where the time goes.

| Step | Time | Note |
|---|---|---|
| SQL: load orders | 150 ms | One query |
| SQL: load customer for each order | 3,400 ms | 200 queries of about 17 ms |
| HTTP: currency service | 500 ms | Called for every request |
| Build JSON and send | 150 ms | 200 rows |

The order of work is now clear. Fix the 200 queries first. Then cache the currency rate. The JSON is not worth your time yet.

```csharp
// Before: one query for orders, then one more for each order (N+1).
var orders = await _db.Orders.Where(o => o.Status == status).ToListAsync();
foreach (var order in orders)
{
    order.Customer = await _db.Customers.FindAsync(order.CustomerId);
}

// After: one query, only the columns the screen needs, one page at a time.
var page = await _db.Orders
    .AsNoTracking()                       // read only, so no change tracking cost
    .Where(o => o.Status == status)
    .OrderByDescending(o => o.CreatedOn)
    .Select(o => new OrderRow(o.Id, o.CreatedOn, o.Total, o.Customer.Name))
    .Skip((pageNumber - 1) * 50)
    .Take(50)
    .ToListAsync(ct);
```

The same idea works in Entity Framework 6 with `Include` or a `Select` projection.

### Find the slow operations with KQL

```text
requests
| where timestamp > ago(24h)
| summarize count(), p50 = percentile(duration, 50), p95 = percentile(duration, 95) by name
| order by p95 desc
```

Sort by total time too, not only by P95. A 300 ms call made 2 million times matters more than one slow report.

```text
dependencies
| where timestamp > ago(1h)
| summarize calls = count(), avg(duration) by type, target, name
| order by calls desc
```

A huge `calls` number next to a small request count is a sign of N+1.

### Protect yourself from a slow outside service

```csharp
// .NET 8 and later, package Microsoft.Extensions.Http.Resilience.
builder.Services.AddHttpClient<CurrencyClient>(c =>
{
    c.BaseAddress = new Uri(builder.Configuration["Currency:Url"]!);
})
.AddStandardResilienceHandler();   // timeouts, retry and circuit breaker with defaults
// It also retries POST calls. Turn that off when a repeat could do harm.
```

`HttpClient` waits 100 seconds by default. That is far too long for a user. Set a short timeout. A **circuit breaker** stops calling a service for a while after many failures.

On .NET Framework 4.6.1, reuse one `HttpClient` and set its `Timeout`. The Polly library adds retry and circuit breaking.

### When the client is part of the problem

Open the browser network tab. A page may call the API 20 times in a row, one after another. Run independent calls together with `forkJoin`, or add one endpoint that returns what the screen needs.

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

## Interview questions

### Q1. Users say the API is slow. What is your first step?

**Say this first:** I find which endpoint is slow, since when and for whom. Then I open one slow trace and see where the time goes.

<details>
<summary>Deeper answer</summary>

I compare the current P95 with the normal value. I check what changed at that time: a release, data growth, traffic or a config change. I do not change code until I know the slowest part.

</details>

**Follow-ups:**
- What if there is no tracing tool?
- What if only one customer complains?

**Avoid saying:** "I restart the server." It may hide the cause for a few hours.

### Q2. It is slow only for one customer. Why?

**Say this first:** That customer often has far more data than others. A query or a loop that is fine for 100 rows fails for 1 million.

<details>
<summary>Deeper answer</summary>

I run the same request with their ID on a copy of the data. I check for missing paging, a plan built for a small customer, and per-row work in code.

</details>

**Follow-ups:**
- What is parameter sniffing?
- How would you page a very large list?

### Q3. It is slow only after a deployment or restart. Why?

**Say this first:** The first requests pay start-up costs. Code is compiled, caches are empty and connections are new. This is a cold start.

<details>
<summary>Deeper answer</summary>

On Azure App Service, I deploy to a slot, warm it up and then swap. I can also call key endpoints after start. In .NET, ReadyToRun publishing reduces compile time at start.

</details>

**Follow-ups:**
- What is a deployment slot?

### Q4. Why is P95 better than the average?

**Say this first:** An average hides slow requests. P95 tells me the time that 95 out of 100 requests stay under.

<details>
<summary>Deeper answer</summary>

Example: 99 requests take 100 ms and one takes 10 seconds. The average is about 200 ms and looks fine. P99 and the maximum show the bad case.

</details>

**Follow-ups:**
- Which percentile would you alert on?

### Q5. Will making the code async make this request faster?

**Say this first:** Usually not for one request. Async frees the thread while it waits, so the server can handle more requests.

<details>
<summary>Deeper answer</summary>

One request still waits for the database. It can be faster only if I run independent waits together with `Task.WhenAll`. One `DbContext` cannot run two queries at the same time.

</details>

**Follow-ups:**
- When is `Task.WhenAll` unsafe with EF?

**Avoid saying:** "Async runs the query on many threads." It does not.

### Q6. Would you add more servers?

**Say this first:** Only if the app servers are the limit, for example high CPU. More servers do not fix a slow query.

<details>
<summary>Deeper answer</summary>

More servers also open more database connections. If the database is already busy, scaling the API makes things worse.

</details>

**Follow-ups:**
- What would you check on the database side?

### Q7. How do you stop this from happening again?

**Say this first:** I add an alert on duration and errors, and a test with real data sizes. I also write down the cause.

<details>
<summary>Deeper answer</summary>

A simple load test in the pipeline can fail the build when P95 grows. Code review can look for queries in loops and for lists without paging.

</details>

**Follow-ups:**
- How would you load test it?

### Q8. The API is slow and you have only the old .NET Framework 4.6.1 app with no tracing. What do you do?

**Say this first:** I turn on time-taken in IIS logs, check Query Store, and add timing logs around the database and outside calls.

<details>
<summary>Deeper answer</summary>

IIS logs show slow URLs and hours. In Entity Framework 6, `context.Database.Log` can write the SQL for one test run. Performance Monitor shows CPU, memory and request queues. Then I suggest adding Application Insights, which supports .NET Framework.

```csharp
// EF 6: see every SQL statement one screen runs. Use in test, not in production.
context.Database.Log = sql => System.Diagnostics.Trace.WriteLine(sql);
```

</details>

**Follow-ups:**
- What does a long list of near-identical SQL statements tell you?

### Q9. You see "timeout expired prior to obtaining a connection from the pool". What does it mean?

**Say this first:** All connections in the pool are in use, so new requests wait and then fail. I look for connections that are not disposed and for slow queries that hold them.

<details>
<summary>Deeper answer</summary>

ADO.NET keeps a pool of open connections for each connection string. `Max Pool Size` is 100 by default. A connection goes back to the pool only when you close or dispose it.

```csharp
// Dispose returns the connection to the pool, even when the query throws.
using (var connection = new SqlConnection(connectionString))
using (var command = new SqlCommand("SELECT COUNT(*) FROM dbo.Orders", connection))
{
    await connection.OpenAsync();
    var count = (int)await command.ExecuteScalarAsync();
}
```

Raising the pool size only delays the failure when there is a leak.

</details>

**Follow-ups:**
- How can one slow query exhaust the pool?
- How does `async` code change the number of connections you need?

**Avoid saying:** "I increase `Max Pool Size`." First find why connections are not coming back.

## Common mistakes

- Fixing what you guess, not what the trace shows.
- Loading whole entities when the screen needs four columns.
- Calling `ToList` early, then filtering in memory.
- Setting no timeout on calls to other services.
- Adding retries to a service that is already overloaded.
- Calling the fix done without comparing before and after.

## Remember this

- Ask which endpoint, since when, and for whom.
- Measure first. Fix the biggest time cost first.
- Look at P95, not only the average.
- Database, outside calls, your code, server: check all four.
- Prove the fix with numbers and add an alert.
