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

### Likely follow-up questions

- **"Why not set minimum threads very high?"** More threads use more memory and switch more often. Fix the blocking.
- **"Does async make a single request faster?"** Usually not. It lets the server handle more requests at once.
- **"How do you know a `lock` is the problem?"** Many threads in the dump wait to enter the same lock.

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

## Remember this

- High CPU: find the hot method with a trace.
- Low CPU and slow: suspect waiting threads.
- Do not use `.Result` or `.Wait()` on async code.
- Raising minimum threads is a plaster, not a fix.
- Take evidence before you restart.
