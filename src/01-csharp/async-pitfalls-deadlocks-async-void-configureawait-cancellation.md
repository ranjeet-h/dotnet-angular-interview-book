# Async pitfalls: deadlocks, async void, ConfigureAwait, cancellation

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A developer adds a new async method to an old MVC 5 app. The controller is not async, so they call `GetReportAsync().Result`. On their machine, the page never loads. There is no error, no log, and the CPU is at 0%. The request just hangs forever.

In another app, a background save is written as `async void`. One day the database is down. The whole web process crashes and restarts. Every user is logged out.

Async code is easy to write and easy to get wrong. Senior interviews test whether you know these traps and their fixes.

## The idea in plain words

Think of a single-key office cabin. Only the person holding the key can work inside.

1. You are inside the cabin, holding the only key. You send a peon to fetch a file. You stand still and wait for it, and you keep the key.
2. The peon comes back. The office rule says the peon must enter the cabin to hand over the file. To enter, the peon needs the key.
3. You will not give up the key until you get the file. The peon cannot give you the file without getting in. Nobody moves. That is a **deadlock**.

In code, the cabin is the **SynchronizationContext**. It is an object that says where code after `await` must run. Classic ASP.NET and desktop apps (WinForms, WPF) have one that lets only one thread in at a time. `.Result` is you standing still with the key.

An **async pitfall** is a common way that async code hangs, crashes, loses errors or wastes threads.

## How it works

How the classic deadlock happens, step by step:

1. A controller in MVC 5 calls `GetReportAsync().Result`. The request thread blocks and waits. It still owns the request context.
2. Inside `GetReportAsync`, an `await` starts a database call. By default, `await` remembers the current context. This is called **capturing the context**.
3. The database call finishes. The rest of `GetReportAsync` must now run on the captured context.
4. The context is busy. The request thread holds it while it waits on `.Result`.
5. The request thread waits for the method. The method waits for the request thread. Neither can go on.

```mermaid
flowchart LR
    A[Request thread blocks on .Result] -->|waits for| B[Rest of GetReportAsync]
    B -->|needs the request context, held by| A
```

Three ways to stop this:

- **Async all the way.** Make the controller `async` and use `await`. Nothing blocks, so nothing deadlocks. This is the real fix.
- **`ConfigureAwait(false)` in library code.** It tells `await` not to come back to the captured context. The rest runs on any thread pool thread.
- **No context at all.** ASP.NET Core has no `SynchronizationContext`. So this exact deadlock cannot happen there. But blocking still wastes threads.

## Code you would write at work

The deadlock, and the fix, in classic ASP.NET MVC 5 (.NET Framework 4.x):

```csharp
// BAD: hangs forever in MVC 5, WinForms or WPF
public ActionResult Report()
{
    var data = _reportService.GetReportAsync().Result; // blocks while holding the context
    return View(data);
}

// GOOD: async all the way up to the action
public async Task<ActionResult> Report()
{
    var data = await _reportService.GetReportAsync();   // thread is free while waiting
    return View(data);
}
```

`ConfigureAwait(false)` in a shared library that many apps use:

```csharp
// In a NuGet library or shared data project. It does not need HttpContext or the UI.
public async Task<Report> GetReportAsync(CancellationToken ct)
{
    var rows = await _db.Rows.ToListAsync(ct).ConfigureAwait(false); // do not resume on the caller's context
    return Build(rows);
}
```

Cancellation with a timeout, in ASP.NET Core. The action's token fires when the client disconnects:

```csharp
[HttpGet("export")]
public async Task<IActionResult> Export(CancellationToken requestAborted)
{
    // Stop after 30 seconds, or when the user closes the page, whichever comes first.
    using var cts = CancellationTokenSource.CreateLinkedTokenSource(requestAborted);
    cts.CancelAfter(TimeSpan.FromSeconds(30));

    try
    {
        var file = await _exportService.BuildAsync(cts.Token);
        return File(file, "text/csv", "orders.csv");
    }
    catch (OperationCanceledException) when (!requestAborted.IsCancellationRequested)
    {
        return StatusCode(504, "Export took too long"); // our timeout, not a user cancel
    }
}
```

Checking the token inside your own long loop:

```csharp
foreach (var batch in batches)
{
    ct.ThrowIfCancellationRequested();   // stop between batches, not in the middle of one
    await SaveBatchAsync(batch, ct);
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.5 to 4.8: ASP.NET MVC 5, Web API 2, WebForms | Has `AspNetSynchronizationContext`. Blocking with `.Result` or `.Wait()` can deadlock. After `ConfigureAwait(false)`, `HttpContext.Current` is null. Web API 2 actions can take a `CancellationToken` parameter. | "On our 4.6.1 app, .Result can deadlock, so we go async all the way. Our libraries use ConfigureAwait(false)." |
| .NET Framework 4.5 and later: web.config | The modern async behaviour needs `<httpRuntime targetFramework="4.5" />` or higher in web.config. Without it, ASP.NET uses an older context. | "If async acts strangely on an old site, check the httpRuntime targetFramework in web.config." |
| .NET Framework 4.x: WinForms, WPF | UI context, one UI thread. Same deadlock with `.Result`. | "In desktop apps, never block the UI thread on a task." |
| ASP.NET Core, all versions | No `SynchronizationContext`. No classic deadlock. `ConfigureAwait(false)` changes nothing in app code. Blocking still causes **thread pool starvation**. | "Core does not deadlock on .Result, but under load it starves the thread pool. So we still never block." |
| .NET 6 and later | `Task.WaitAsync(timeout or token)` adds a timeout to any task. | "WaitAsync stops waiting. It does not stop the work, so pass a token too." |
| .NET 8 and later | `ConfigureAwaitOptions`, such as `ConfigureAwait(ConfigureAwaitOptions.SuppressThrowing)`. `CancellationTokenSource.CancelAsync()`. | "New options exist, but the rules are the same." |

## Interview questions

### Q1. Why does calling .Result on a task cause a deadlock?

**Say this first:** In classic ASP.NET and UI apps, `await` tries to come back to the original context. `.Result` blocks the thread that owns that context. So the method waits for the thread, and the thread waits for the method.

<details>
<summary>Deeper answer</summary>

The `SynchronizationContext` in MVC 5 or WPF allows one thread at a time. The blocked thread holds it. When the awaited task finishes, the continuation is queued to that context, which never becomes free. The fix is to `await` all the way up. `ConfigureAwait(false)` on every `await` in the call chain also avoids it. But one missed `ConfigureAwait` brings the deadlock back, so it is not a reliable fix.

</details>

**Follow-ups:**
- Does this happen in ASP.NET Core? (No, it has no context.)
- Does it happen in a console app? (No, a console app has no context by default.)

**Avoid saying:** "It deadlocks because the task never starts." The task starts and finishes. Only the continuation cannot run.

### Q2. ASP.NET Core has no deadlock. So is .Result fine there?

**Say this first:** No. It does not deadlock, but it blocks a thread pool thread for the whole wait. Under load, all pool threads end up blocked. New requests wait for a thread, and the app slows down or times out. This is called **thread pool starvation**.

<details>
<summary>Deeper answer</summary>

The thread pool adds new threads slowly when it is out of threads. So a sudden traffic spike plus blocking code gives long delays while the CPU stays low. Signs: high request time, low CPU, and a rising thread count in `dotnet-counters`. The fix is the same: async all the way. Wrapping a blocking call in `Task.Run` does not help, because it blocks a different pool thread.

</details>

**Follow-ups:**
- How would you find thread pool starvation in production? (`dotnet-counters`, a memory dump, Application Insights)
- How do you call async code from a constructor? (You cannot await there. Use a factory method or an async init step.)

**Avoid saying:** "In Core, .Result and await are the same." They behave very differently under load.

### Q3. What does ConfigureAwait(false) do, and when do you use it?

**Say this first:** It tells `await` not to resume on the captured context. The rest of the method runs on any thread pool thread. Use it in library code. In ASP.NET Core app code it is not needed, because there is no context.

<details>
<summary>Deeper answer</summary>

Library code does not know who calls it. A WPF app or an MVC 5 app might call it and block. `ConfigureAwait(false)` makes the library safe for them, and a little faster. Do not use it where the code after `await` needs the context. Examples: updating UI controls in WPF, or reading `HttpContext.Current` in MVC 5. After `ConfigureAwait(false)` those are not available.

</details>

**Follow-ups:**
- Should you use `ConfigureAwait(false)` in ASP.NET Core controllers? (Not needed.)
- What happens to `HttpContext.Current` after it in MVC 5? (It is null.)

**Avoid saying:** "ConfigureAwait(false) makes the code run in parallel." It only changes where the rest of the method runs.

### Q4. Why is async void dangerous? When is it allowed?

**Say this first:** An `async void` method returns nothing, so the caller cannot await it or catch its errors. An exception inside it goes straight to the context or the thread pool, and that can crash the process. Use `async void` only for event handlers, like a button click.

<details>
<summary>Deeper answer</summary>

With `async Task`, the error is stored in the task and thrown at `await`. With `async void`, there is no task. In ASP.NET Core, an unhandled exception in `async void` code crashes the whole app. Unit tests also cannot wait for it to finish.

A hidden case is an async lambda passed where an `Action` is expected:

```csharp
orders.ForEach(async o => await SaveAsync(o)); // this lambda is async void: no waiting, errors lost
```

Use a normal `foreach` with `await` instead, or `Task.WhenAll`.

</details>

**Follow-ups:**
- How do you test an async method? (Make the test `async Task` and await it.)
- How do you handle errors in an `async void` event handler? (try/catch inside it.)

**Avoid saying:** "async void and async Task are the same, void just returns nothing."

### Q5. How does cancellation work in .NET?

**Say this first:** You create a `CancellationTokenSource` and pass its `Token` down to every async call. When you call `Cancel`, or a timeout set with `CancelAfter` passes, the token is marked cancelled. Methods that check the token stop and throw `OperationCanceledException`.

<details>
<summary>Deeper answer</summary>

Cancellation is **cooperative**. It means the work must check the token. Nothing is killed by force. EF Core, `HttpClient` and SQL client methods check it for you. In your own loops, call `ct.ThrowIfCancellationRequested()`.

In ASP.NET Core, a `CancellationToken` action parameter is bound to `HttpContext.RequestAborted`. It fires when the client disconnects. Use `CreateLinkedTokenSource` to combine it with your own timeout. Dispose the source with `using`, because `CancelAfter` uses a timer. `TaskCanceledException` derives from `OperationCanceledException`, so catch the base type.

</details>

**Follow-ups:**
- Should cancelling a request also roll back a database write? (Use a transaction; a cancel in the middle can leave partial work.)
- How does `HttpClient` report a timeout? (It throws `TaskCanceledException`.)

**Avoid saying:** "Cancel stops the thread right away." It only sets a flag that code must check.

### Q6. You must call an async method from sync code. What do you do?

**Say this first:** First, try to make the caller async. If you really cannot, for example in a console `Main` on an old C# version, use `GetAwaiter().GetResult()`. It throws the real exception instead of an `AggregateException`. But it still blocks, so in MVC 5 or WPF it can still deadlock.

<details>
<summary>Deeper answer</summary>

Since C# 7.1, `Main` can be `async Task Main`, so this case is rare. In old MVC 5 code, some teams use `Task.Run(() => DoAsync()).GetAwaiter().GetResult()`. The inner method then runs on a pool thread without the request context, so it does not deadlock. But it blocks two threads and loses `HttpContext.Current`. Call it a temporary workaround while you move the code to async.

</details>

**Follow-ups:**
- What is the difference between `.Result` and `GetAwaiter().GetResult()`? (The kind of exception you get.)
- How would you move a large sync code base to async? (From the bottom up: data layer first, then services, then controllers.)

**Avoid saying:** "Use .Result, it is fine." It is the classic deadlock.

### Q7. What is wrong with fire-and-forget in a web app?

**Say this first:** If you start a task and do not await it, errors are lost. The request may end first, so a scoped `DbContext` is disposed while the task still uses it. And if the app restarts, the work is lost. Use a proper background queue instead.

<details>
<summary>Deeper answer</summary>

In ASP.NET Core, use a `BackgroundService` that reads from a queue. The queue can be in memory, like `System.Threading.Channels`, or durable, like Azure Service Bus. Tools like Hangfire also work. In .NET Framework 4.5.2 and later, `HostingEnvironment.QueueBackgroundWorkItem` tells IIS about the work. But it still does not survive an app pool recycle. For work that must not be lost, use a durable queue, like Azure Service Bus with an Azure Function.

</details>

**Follow-ups:**
- How does a `BackgroundService` get a scoped `DbContext`? (It creates a scope with `IServiceScopeFactory`.)
- How would you send an email after an order without slowing the response?

**Avoid saying:** "Just use `_ = SendEmailAsync();` and it is fine."

### Q8. Is it safe to await in a loop?

**Say this first:** It is safe, but each call waits for the one before it. If the calls are independent, start them all and use `Task.WhenAll`. If there are many, limit how many run at once.

<details>
<summary>Deeper answer</summary>

For 1,000 HTTP calls, `WhenAll` on all of them at once can overload the other server. Limit them with `SemaphoreSlim`, or use `Parallel.ForEachAsync` with `MaxDegreeOfParallelism` in .NET 6 and later. Never run parallel queries on one `DbContext`. It is not thread-safe and throws "A second operation was started on this context". Use one context per parallel task.

</details>

**Follow-ups:**
- How does `SemaphoreSlim.WaitAsync` limit parallel calls?
- Why is `DbContext` not thread-safe?

**Avoid saying:** "Put every call in `WhenAll`, the more the faster."

## Mistakes in real projects

1. **`.Result` in an MVC 5 controller.** The page hangs. Fix: make the action `async Task<ActionResult>` and await.
2. **`async void` for a helper method.** One error crashes the app. Fix: return `Task` and await it.
3. **`list.ForEach(async x => ...)`.** Calls are not awaited, and errors are lost. Fix: `foreach` with `await`, or `Task.WhenAll`.
4. **Not passing the `CancellationToken`.** A big export keeps running after the user leaves. Fix: accept the token in the action and pass it to every call.
5. **`ConfigureAwait(false)` before code that needs `HttpContext.Current`.** You get a `NullReferenceException` in MVC 5. Fix: read what you need from the context before the `await`.

## Compare with

| | `.Result` / `.Wait()` | `GetAwaiter().GetResult()` | `await` |
| --- | --- | --- | --- |
| Blocks the thread | Yes | Yes | No |
| Exception type | `AggregateException` | The original exception | The original exception |
| Can deadlock in MVC 5 or WPF | Yes | Yes | No |
| When to use | Avoid | Only where you cannot be async | Everywhere you can |

## Where I used this

- Did you ever see a page hang with no error in an MVC 5 or Web API 2 app? Was `.Result` the cause?
- Did your team add `ConfigureAwait(false)` in shared libraries? Why?
- Did you add cancellation to a long report or export? What happened when the user closed the tab?
- Did you move fire-and-forget work, like emails, to a queue or background job?

## Remember this

- `.Result` on a context (MVC 5, WPF) deadlocks. Core starves the thread pool instead.
- Async all the way up is the only real fix.
- `ConfigureAwait(false)` in libraries. Not needed in ASP.NET Core app code.
- `async void` only for event handlers.
- Cancellation is cooperative: pass the token down, and check it in your loops.
