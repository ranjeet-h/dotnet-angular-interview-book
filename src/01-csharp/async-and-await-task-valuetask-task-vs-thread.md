# async and await, Task, ValueTask, Task vs Thread

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A Web API action calls SQL Server, and the query takes 2 seconds. In old synchronous code, the request thread sits and waits for those 2 seconds. It does nothing, but no other request can use it.

Now 500 users call the API at the same time. The server runs out of free threads. New requests wait in a queue, and users see timeouts. The CPU is almost idle, yet the app is slow.

`async` and `await` fix this. While the database works, the thread goes back to serve other requests. When the result is ready, a thread picks up the work again.

## The idea in plain words

Think of ordering at a busy restaurant with a token system. You order, you get a token number, and you sit down. The cashier does not stand still until your food is ready. The cashier takes the next order. When your food is ready, your number is called and someone hands it to you.

- The cashier is a **thread**.
- The token is a **Task**. It is a promise that a result will come later.
- `await` is "sit down and wait for my number, but let the cashier serve others".
- Calling the number is the **continuation**: the rest of your method runs when the result is ready.

**async and await** let you write code that waits for slow work, like a database or HTTP call, without blocking a thread. A **Task** is an object that represents work that will finish in the future, with a result or an error.

## How it works

1. You mark a method with `async`. This lets you use `await` inside it. It does not make the method run on a new thread.
2. The method runs normally, on the calling thread, until the first `await` on a task that is not finished yet.
3. At that `await`, the method saves where it stopped. It returns an unfinished `Task` to its caller. The thread is now free.
4. The slow work (a network call, a disk read) runs in the operating system. No thread waits for it.
5. When the work finishes, the rest of the method is scheduled to run. This rest is called the **continuation**.
6. When the method reaches its end, its `Task` is marked complete, with the return value.

The compiler does this for you. It rewrites your `async` method into a **state machine**, a small class that remembers which `await` it reached.

```mermaid
sequenceDiagram
    participant T as Request thread
    participant M as GetOrderAsync
    participant DB as SQL Server
    T->>M: call method
    M->>DB: send query (await)
    M-->>T: return unfinished Task
    Note over T: thread is free to serve other requests
    DB-->>M: result ready
    M->>M: continuation runs on a thread pool thread
    M-->>T: Task completes with the order
```

There are two kinds of slow work. The difference matters in interviews:

| Kind | Example | What to use |
| --- | --- | --- |
| I/O-bound (waits for something outside) | SQL query, HTTP call, file read | `await` the async API, like `ToListAsync()`. No extra thread. |
| CPU-bound (busy calculating) | Resizing an image, a big loop | `Task.Run` to move it off the UI thread. In a web app, often just run it. |

## Code you would write at work

A typical async Web API action and service (ASP.NET Core with EF Core):

```csharp
[HttpGet("{id}")]
public async Task<ActionResult<OrderDto>> Get(int id, CancellationToken ct)
{
    var order = await _orderService.GetAsync(id, ct); // thread is free while SQL Server works
    if (order == null) return NotFound();
    return order;
}

public async Task<OrderDto?> GetAsync(int id, CancellationToken ct)
{
    return await _db.Orders
        .Where(o => o.Id == id)
        .Select(o => new OrderDto(o.Id, o.Total))
        .FirstOrDefaultAsync(ct);   // async EF Core call; pass the token down
}
```

Run independent calls at the same time with `Task.WhenAll`:

```csharp
// Both calls start now. Total time is the slower one, not the sum.
Task<Customer> customerTask = _customerApi.GetAsync(id);
Task<List<Order>> ordersTask = _orderRepo.GetByCustomerAsync(id);

await Task.WhenAll(customerTask, ordersTask);

var page = new CustomerPage(customerTask.Result, ordersTask.Result); // safe: both are finished
```

The same action on .NET Framework 4.6.1 with Web API 2 and EF6. The idea is the same:

```csharp
// ASP.NET Web API 2, EF6 (System.Data.Entity)
public async Task<IHttpActionResult> Get(int id)
{
    var order = await _db.Orders.FirstOrDefaultAsync(o => o.Id == id); // EF6 also has async methods
    if (order == null) return NotFound();
    return Ok(order);
}
```

Use `ValueTask` only for hot paths that often finish without waiting, like a cache hit:

```csharp
public ValueTask<Product> GetProductAsync(int id)
{
    if (_cache.TryGetValue(id, out Product p))
        return new ValueTask<Product>(p);            // no Task object created on a cache hit
    return new ValueTask<Product>(LoadAndCacheAsync(id)); // slow path wraps a normal Task
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.0 | `Task` and the Task Parallel Library (TPL) arrive. No `async`/`await` yet. You chain work with `ContinueWith`. | "Before C# 5 we used ContinueWith callbacks, which were hard to read." |
| .NET Framework 4.5 to 4.8 (C# 5 to 7.3) | `async`/`await` arrive in C# 5. EF6, `HttpClient`, MVC 5 and Web API 2 have async methods. Classic ASP.NET has a `SynchronizationContext`, so blocking on a task can deadlock. | "On our 4.6.1 app we use async actions and async EF6 calls. We never call .Result." |
| C# 7 and 7.1 | Async methods can return `ValueTask<T>` (C# 7). `async Task Main` is allowed (C# 7.1). On .NET Framework, `ValueTask` comes from the System.Threading.Tasks.Extensions NuGet package. | "ValueTask exists, but we use it only on hot paths." |
| .NET Core 2.1 to 3.0 (C# 8) | Non-generic `ValueTask` is added. C# 8 adds async streams (`IAsyncEnumerable<T>`, `await foreach`) and `await using`. Note: ASP.NET Core, in every version, has no `SynchronizationContext`. | "In Core, continuations run on any thread pool thread. There is no request context to deadlock on." |
| .NET 6 to 10 and later | Same model. New helpers: `Parallel.ForEachAsync` and `Task.WaitAsync` (.NET 6), `Task.WhenEach` (.NET 9). | "The async model has not changed since C# 5. Newer versions add helpers and make it faster." |

## Interview questions

### Q1. What do async and await do?

**Say this first:** `async` lets a method use `await`. `await` waits for a task without blocking the thread. While the task runs, the thread goes back to do other work, and the rest of the method runs when the task finishes.

<details>
<summary>Deeper answer</summary>

The compiler turns an async method into a state machine. At each `await` on an unfinished task, the method returns to its caller and registers a continuation. In a web app, this means one thread can serve many requests while they wait for the database. The main gain is **scalability**: more requests with the same threads. A single request does not get faster.

</details>

**Follow-ups:**
- What does the compiler generate for an async method?
- What happens if an async method has no `await` inside? (It runs synchronously, and the compiler gives warning CS1998.)

**Avoid saying:** "async makes the method run on a new thread." It does not. It runs on the calling thread until the first real wait.

### Q2. Does async/await create a new thread?

**Say this first:** No. For I/O work like a database call, no thread waits at all. The operating system tells .NET when the result is ready. Then a thread pool thread runs the rest of the method.

<details>
<summary>Deeper answer</summary>

Only `Task.Run` (or similar) puts work on a thread pool thread on purpose. A plain `await _db.SaveChangesAsync()` sends the command and frees the thread. When SQL Server replies, an I/O completion runs the continuation on a pool thread. The thread before and after `await` may be different. In ASP.NET Core this is normal and safe.

</details>

**Follow-ups:**
- Which thread runs the code after `await`?
- What is the thread pool?

**Avoid saying:** "Each await uses one background thread." That would remove the whole benefit.

### Q3. What is the difference between a Task and a Thread?

**Say this first:** A Thread is a real operating system thread that you create and manage. A Task is a higher-level object that represents work that will finish later. A Task usually runs on the thread pool, or needs no thread at all for I/O.

<details>
<summary>Deeper answer</summary>

| | Thread | Task |
| --- | --- | --- |
| What it is | An OS thread, about 1 MB of stack memory by default | An object that represents future work |
| Return value | None built in | `Task<T>` has `Result` |
| Errors | Unhandled exception crashes the process | Stored in the task, thrown at `await` |
| Waiting | `Join()` | `await`, `WhenAll`, `WhenAny` |
| Cancellation | No clean way | `CancellationToken` |
| Cost | Expensive to create | Cheap, reuses pool threads |

Use a dedicated `Thread` only for a long-running loop that must have its own thread. Even then, `Task.Factory.StartNew(..., TaskCreationOptions.LongRunning)` is an option.

</details>

**Follow-ups:**
- What is the thread pool, and why is it faster?
- When would you still create a Thread?

**Avoid saying:** "Task and Thread are the same thing." A Task can complete without any thread.

### Q4. What is the difference between Task.Run and an async method?

**Say this first:** `Task.Run` takes some code and runs it on a thread pool thread. An async method runs on the current thread and frees it at each `await`. Use `Task.Run` for CPU-bound work, and async methods for I/O-bound work.

<details>
<summary>Deeper answer</summary>

In a desktop app, `Task.Run` keeps the UI responsive during a heavy calculation. In ASP.NET, the request is already on a pool thread. Wrapping code in `Task.Run` and awaiting it only moves the work to another pool thread, with extra cost. So avoid `await Task.Run(...)` inside web actions. Never wrap a synchronous database call in `Task.Run` and call it "async". Use the real async API instead.

</details>

**Follow-ups:**
- Is `Task.Run` the same as `Task.Factory.StartNew`? (`Task.Run` is the simpler, safer default.)
- How would you run a CPU-heavy report in a web app? (a background job or queue)

**Avoid saying:** "To make a method async, wrap it in Task.Run." That is fake async.

### Q5. What is ValueTask, and when should you use it?

**Say this first:** `ValueTask<T>` is a struct that can hold either a result directly or a `Task<T>`. It saves a memory allocation when a method often finishes without waiting, like a cache hit. For normal code, `Task` is still the right default.

<details>
<summary>Deeper answer</summary>

Every `Task<T>` is an object on the heap. In a method called millions of times that usually returns from cache, those objects add garbage collection work. `ValueTask<T>` avoids the object in the fast path.

It has strict rules. Await it only once. Do not await it from two places at the same time. Do not call `.Result` before it completes. If you need any of these, call `.AsTask()` first. Measure before you switch, because the gain is small in most apps.

</details>

**Follow-ups:**
- Why is `ValueTask` a struct?
- Where does .NET itself use `ValueTask`? (stream reads, `IAsyncDisposable.DisposeAsync`, `IAsyncEnumerator.MoveNextAsync`)

**Avoid saying:** "ValueTask is always faster, so use it everywhere." Misuse causes bugs, and the gain is often zero.

### Q6. What is the difference between Task.WhenAll and Task.WaitAll?

**Say this first:** `WhenAll` returns a task that you `await`, so the thread is free while you wait. `WaitAll` blocks the current thread until all tasks finish. In async code, always use `WhenAll`.

<details>
<summary>Deeper answer</summary>

`WaitAll` can cause deadlocks in classic ASP.NET and UI apps, and it wastes a thread. On errors, `await Task.WhenAll(...)` throws the first exception. All exceptions are still in the returned task's `Exception` property, as an `AggregateException`. `WhenAny` finishes when the first task finishes. It is useful for timeouts.

</details>

**Follow-ups:**
- How do you get all errors from `WhenAll`?
- How do you add a timeout to a task? (`WaitAsync(TimeSpan)` in .NET 6+, or `WhenAny` with `Task.Delay`)

**Avoid saying:** "They are the same, WaitAll is just older."

### Q7. What happens to an exception inside an async method?

**Say this first:** The exception is caught and stored in the returned Task. It is thrown again when you `await` the task. So a normal try/catch around the `await` works.

<details>
<summary>Deeper answer</summary>

If nobody awaits the task, the exception is never seen. This is a common bug with "fire and forget" calls. `.Result` and `.Wait()` wrap the error in an `AggregateException`. `await` and `GetAwaiter().GetResult()` throw the original exception. An `async void` method has no task to store the error in, so the error can crash the process.

</details>

**Follow-ups:**
- Why is `async void` dangerous?
- What is an `AggregateException`?

**Avoid saying:** "try/catch does not work with async code." It works when you await inside the try.

### Q8. Should you return the Task directly or use async/await?

**Say this first:** If the method only calls one other async method and returns its result, you can return the task directly. It saves a small state machine. But if there is a `using`, a try/catch or more logic, keep `async` and `await`.

<details>
<summary>Deeper answer</summary>

```csharp
// Fine: a one-line pass-through
public Task<User> GetUserAsync(int id) => _repo.GetUserAsync(id);

// Bug: the context is disposed before the query finishes
public Task<User> GetUserBadAsync(int id)
{
    using var db = new AppDbContext();
    return db.Users.FindAsync(id).AsTask(); // method returns, then db is disposed
}
```

Removing `async` like this is called **eliding**. It also changes where exceptions appear in the stack trace. When in doubt, keep `async`/`await`.

</details>

**Follow-ups:**
- What does `ConfigureAwait(false)` do?
- What is `Task.FromResult` for? (returning a finished task from a non-async method)

**Avoid saying:** "Always remove async when you can, for speed." The saving is tiny and the bugs are real.

### Q9. What is `IAsyncEnumerable<T>` and `await foreach`?

**Say this first:** It is an async sequence, added in C# 8. You read items one at a time with `await foreach`, as they arrive. It is useful for large results, so you do not load everything into memory first.

<details>
<summary>Deeper answer</summary>

```csharp
// C# 8 and later
public async IAsyncEnumerable<OrderDto> ReadOrdersAsync(
    [EnumeratorCancellation] CancellationToken ct = default)
{
    await foreach (var order in _db.Orders.AsNoTracking().AsAsyncEnumerable().WithCancellation(ct))
    {
        yield return new OrderDto(order.Id, order.Total);   // one item at a time
    }
}

await foreach (var dto in ReadOrdersAsync(ct))
{
    Console.WriteLine(dto.Id);
}
```

A `Task<List<T>>` gives all items at once, after the last one is ready. `IAsyncEnumerable<T>` gives each item as soon as it is ready. The database connection stays open while you read. So do not do slow work inside the loop.

</details>

**Follow-ups:**
- How does it differ from `Task<IEnumerable<T>>`? (The task gives one finished collection. The async stream gives items over time.)
- Which namespace holds `EnumeratorCancellation`? (`System.Runtime.CompilerServices`.)

**Avoid saying:** "It runs the loop in parallel." The items arrive one after another.

## Mistakes in real projects

1. **Calling `.Result` or `.Wait()` on a task.** It blocks a thread and can deadlock in classic ASP.NET. Fix: `await` all the way up to the controller.
2. **Fake async with `Task.Run`.** A sync database call wrapped in `Task.Run` still blocks a pool thread. Fix: use the real async method, like `ToListAsync`.
3. **Awaiting in a loop when calls do not depend on each other.** Ten calls of 200 ms take 2 seconds. Fix: start them all, then `await Task.WhenAll`. Limit how many run at once if the target server is small.
4. **Forgetting `await`.** The call starts, but errors are lost and the code after it runs too early. Fix: turn on warning CS4014 as an error.
5. **Not passing `CancellationToken`.** The query keeps running after the user leaves. Fix: accept a token in the action and pass it down.

## Compare with

| | async/await | Task.Run | new Thread |
| --- | --- | --- | --- |
| Best for | I/O: database, HTTP, files | CPU work off the UI thread | Rare long-running dedicated work |
| Uses a thread while waiting | No | Yes, one pool thread | Yes, its own thread |
| Returns a result | Yes, `Task<T>` | Yes, `Task<T>` | No |
| Use in ASP.NET actions | Yes, always for I/O | Rarely | No |

## Where I used this

- Which API in your .NET Framework 4.6.1 project did you make async? Did it use EF6 async methods?
- Did you ever find `.Result` or `.Wait()` in old code? What happened, and how did you fix it?
- Did you speed up a page by running two calls with `Task.WhenAll`? How much faster did it get?
- Did you ever see thread pool starvation or timeouts under load?

## Remember this

- `await` frees the thread while waiting. It does not create a thread.
- Task = future result. Thread = real OS thread. Prefer Task.
- I/O-bound: await the async API. CPU-bound: `Task.Run` (mostly in desktop apps).
- Never `.Result` or `.Wait()`. Use `await` all the way up.
- `ValueTask` only for hot paths that often finish without waiting. Await it once.
