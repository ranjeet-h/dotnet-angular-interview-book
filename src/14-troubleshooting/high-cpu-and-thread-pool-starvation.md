# High CPU and thread pool starvation

> Type: D · Level: Senior · Asked in: backend, lead · Checked on: 2026-12-22

These are two different problems that both make an app slow. Say which one you are looking at.

## Ask first

- Is the CPU high, or is it low while requests still wait?
- Did the problem start after a release or a traffic jump?
- Is it one server or all servers?
- Does a restart help, and for how long?

## The key decision

**Look at CPU first.** High CPU means threads are busy doing work. Low CPU with slow requests often means threads are waiting.

**Thread pool starvation** means all the worker threads are blocked. New requests wait in a queue. The pool adds threads slowly, so the queue grows.

Think of a bank with five counters. High CPU is five clerks working nonstop. Starvation is five clerks waiting on hold on the phone.

## Big picture diagram

```mermaid
flowchart TD
    A[Requests are slow] --> B{CPU high?}
    B -->|Yes| C[Take a CPU trace or dump]
    C --> D[Find the hot method]
    B -->|No| E[Check thread count and queue length]
    E --> F{Queue growing?}
    F -->|Yes| G[Find blocking calls: .Result, .Wait, sync I/O]
    F -->|No| H[Look at the database and outside services]
```

## Choices and trade-offs

| Action | Helps with | Trade-off |
|---|---|---|
| Fix the hot code | High CPU | Needs a trace to find it |
| Make I/O async | Starvation | Changes many methods |
| Raise minimum threads | Starvation, for a short time | Hides the real bug |
| Add more servers | Both, for a short time | Costs money |
| Move heavy work to a queue | Both | Result comes later |

## Deep dive

### Finding high CPU

```text
dotnet-counters monitor -p 1234 System.Runtime
dotnet-trace collect -p 1234 --duration 00:00:30
```

Open the trace in Visual Studio or PerfView. Look for the methods with the most samples. Common causes are these.

- A loop that never ends, or a loop inside a loop on big data.
- A `Regex` that backtracks badly on some input.
- Too many garbage collections from many short-lived objects.
- Heavy JSON work on very large payloads.

### Finding starvation

Watch the thread pool **queue length** and **thread count**. A rising queue with low CPU is the sign. A thread dump shows many threads stuck on the same wait.

```csharp
// Bad: blocks a pool thread while the database works.
public IActionResult Get(int id) => Ok(_service.GetOrderAsync(id).Result);

// Good: the thread goes back to the pool while it waits.
public async Task<IActionResult> Get(int id) => Ok(await _service.GetOrderAsync(id));
```

### Also watch out for

`Task.Run` does not make database calls async. It only moves the blocking to another pool thread.

See [Threads, ThreadPool and lock](../01-csharp/threads-threadpool-lock-race-conditions-and-deadlocks.md) and [Async pitfalls](../01-csharp/async-pitfalls-deadlocks-async-void-configureawait-cancellation.md).

### On .NET Framework 4.x

The same starvation happens on IIS. Blocking on async code in classic ASP.NET can also deadlock. Use PerfView or a ProcDump dump to inspect threads.

### Numbers that show starvation

These are example numbers. A server has 8 cores. CPU is at 15%. Each request blocks a thread for 2 seconds on a slow database call. Requests arrive at 100 a second.

That needs about 200 threads blocked at once. The pool starts with about one per core and grows slowly. So requests queue, although the CPU is idle. With `await`, the same waits hold no threads.

### Watch it from inside the app

```csharp
// .NET Core 3.0 and later
_logger.LogInformation("Threads {Count}, queued {Queued}",
    ThreadPool.ThreadCount, ThreadPool.PendingWorkItemCount);
```

### Read the stacks

```text
dotnet-dump collect -p 1234
dotnet-dump analyze core_dump
> threadpool          # thread pool state
> clrstack -all       # stacks of all managed threads
> syncblk             # who owns which monitor lock
```

Many stacks with the same method and a `Wait` frame point to the blocking line.

### A hot regex and its guard

```csharp
// Nested repeats can take seconds on a long, almost matching input.
var pattern = @"^(\w+\s?)*$";

// A timeout stops one bad input from holding a core.
var regex = new Regex(pattern, RegexOptions.None, TimeSpan.FromMilliseconds(200));
```

.NET 7 and later also offers `RegexOptions.NonBacktracking`.

### A hot loop and its fix

```csharp
// Slow: for 20,000 orders and 20,000 customers, up to 400 million checks.
foreach (var order in orders)
    order.Name = customers.First(c => c.Id == order.CustomerId).Name;

// Fast: build a dictionary once, then each lookup is direct.
var names = customers.ToDictionary(c => c.Id, c => c.Name);
foreach (var order in orders)
    order.Name = names[order.CustomerId];
```

### When the CPU is in the database

If SQL Server CPU is high, profiling the API will not help. Look at Query Store for the top CPU queries.

## What can fail

- You add `async` in one method but still call `.Result` above it.
- You test with one user, where starvation never appears.
- A CPU trace in production adds some load. Keep it short.

## Good vs average answer

| Average answer | Good answer |
|---|---|
| "I will scale up the server." | "I check CPU and thread pool queue first." |
| "Async will make it fast." | "Async frees threads while we wait on I/O." |
| "I will restart." | "I take a dump before restarting, so we keep evidence." |

## Interview questions

### Q1. CPU is at 100%. What do you do?

**Say this first:** I check which process and whether it is all servers. Then I take a short trace and find the hot method.

<details>
<summary>Deeper answer</summary>

To protect users, I may scale out or remove one bad instance. I also check for a recent release or a new kind of input.

</details>

**Follow-ups:**
- What can cause CPU spikes without your code changing?

### Q2. What is thread pool starvation?

**Say this first:** All pool threads are busy waiting, so new work sits in a queue.

<details>
<summary>Deeper answer</summary>

The usual cause is blocking on async code or synchronous I/O. The signs are low CPU, rising response time and a growing thread count.

</details>

**Follow-ups:**
- Why does a restart help for a while?

### Q3. Why is `.Result` bad on a server?

**Say this first:** It holds a thread while doing nothing. Under load, the pool runs out.

<details>
<summary>Deeper answer</summary>

It also wraps errors in `AggregateException`. In classic ASP.NET it can deadlock. Use `await` through the whole chain.

</details>

**Follow-ups:**
- What about a constructor that needs async data?

### Q4. Does `Task.Run` help in an API?

**Say this first:** Usually not. It moves work to another thread from the same pool.

<details>
<summary>Deeper answer</summary>

It does not make I/O async. Long background work belongs in a queue with a hosted service or a separate worker.

</details>

**Follow-ups:**
- What happens to `Task.Run` work when the app recycles?

**Avoid saying:** "`Task.Run` makes the call non-blocking."

### Q5. Would you raise the minimum thread count?

**Say this first:** Only as a short-term relief, with a plan to remove the blocking.

<details>
<summary>Deeper answer</summary>

`ThreadPool.SetMinThreads` lets the pool grow faster. More threads use memory and switching time. It does not fix the cause.

</details>

**Follow-ups:**
- How would you prove the blocking is gone?

### Q6. Can garbage collection cause high CPU?

**Say this first:** Yes, when the app creates many objects very fast or holds a large heap.

<details>
<summary>Deeper answer</summary>

Check GC counters for time in collection and generation 2 counts. Reduce allocations with paging, streaming and fewer copies of large strings.

</details>

**Follow-ups:**
- What is server GC?

### Q7. A .NET Framework 4.6.1 app hangs under load, but CPU is low. What do you suspect?

**Say this first:** Blocked threads: sync over async, slow database calls, or the connection limit for outgoing HTTP.

<details>
<summary>Deeper answer</summary>

On classic ASP.NET, outgoing calls to one host are limited by `ServicePointManager.DefaultConnectionLimit` or the config setting. A dump shows where threads wait. A full SQL connection pool looks similar: requests wait, then time out.

</details>

**Follow-ups:**
- What is the default size of the SQL connection pool?

<details>
<summary>Answer</summary>

`Max Pool Size` is 100 by default. Leaked connections fill it.

</details>

## Common mistakes

- Calling a sync library method inside an async request path.
- Using `Parallel.ForEach` inside a web request, which takes many pool threads.
- Load testing with too few users to see the queue.
- Reading CPU for the whole machine and not for your process.

## Remember this

- High CPU: find the hot method with a trace.
- Low CPU and slow: suspect waiting threads.
- Do not use `.Result` or `.Wait()` on async code.
- Raising minimum threads is a plaster, not a fix.
- Take evidence before you restart.
