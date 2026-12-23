# Parallel class and PLINQ

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A nightly job creates PDF invoices for 20,000 customers. Each invoice takes about 50 ms of CPU work. In a normal `foreach` loop, the job takes about 17 minutes. The server has 8 CPU cores, but only one core is busy.

`Parallel.ForEach` spreads the loop over all cores. The same job can finish in a few minutes. You change one line of code, but you must also make the loop body safe for many threads.

## The idea in plain words

Think of a wedding kitchen with 2,000 rotis to make. One cook alone takes hours. The head cook splits the dough among 8 cooks at 8 stoves. Each cook makes their share at the same time.

- The 8 cooks are CPU cores, through thread pool threads.
- Splitting the dough is what `Parallel.ForEach` does with your list.
- If all 8 cooks share one plate, they bump into each other. Each cook should use their own plate and combine at the end. That is the rule for shared data.

The **Parallel class** (`System.Threading.Tasks.Parallel`) runs the iterations of a loop at the same time on several threads. **PLINQ** (Parallel LINQ) does the same for a LINQ query, when you add `.AsParallel()`.

This is called **data parallelism**: the same work on many items at once. `Parallel.Invoke` does **task parallelism**: different pieces of work at once.

## How it works

1. You call `Parallel.ForEach(items, item => ...)`.
2. .NET splits the items into chunks. This is called **partitioning**.
3. Thread pool threads pick up chunks and run your code on each item. The calling thread also helps.
4. The call **blocks** until all items are done. It is not async.
5. If some iterations throw, the others are asked to stop. All the errors come back together in one `AggregateException`.

For PLINQ:

1. `.AsParallel()` turns a normal `IEnumerable<T>` into a `ParallelQuery<T>`.
2. The next operators, like `Where` and `Select`, run on many threads.
3. Results come back in **no fixed order**, unless you add `.AsOrdered()`.
4. PLINQ may decide to run some queries on one thread if it thinks parallel will not help.

```mermaid
flowchart LR
    L[List of 20,000 items] --> P[Partitioner splits into chunks]
    P --> T1[Thread 1]
    P --> T2[Thread 2]
    P --> T3[Thread 3]
    P --> T4[Thread 4]
    T1 --> D[All done: call returns]
    T2 --> D
    T3 --> D
    T4 --> D
```

Parallel code helps only for **CPU-bound** work, which is work that keeps the CPU busy. For **I/O-bound** work, like HTTP or SQL calls, use `async`/`await` and `Task.WhenAll` instead.

## Code you would write at work

CPU work on many files, with a limit and cancellation. This works on .NET Framework 4.x and later:

```csharp
var options = new ParallelOptions
{
    MaxDegreeOfParallelism = Math.Max(1, Environment.ProcessorCount - 1), // leave one core free; never 0
    CancellationToken = ct
};

Parallel.ForEach(invoiceIds, options, id =>
{
    var pdf = _pdfBuilder.Build(id);     // CPU work: must not use shared, unsafe objects
    File.WriteAllBytes($@"C:\Invoices\{id}.pdf", pdf);
});
```

Summing in parallel without a lock on every step. Each thread keeps its own total and adds it once at the end:

```csharp
long total = 0;

Parallel.For(0, numbers.Length,
    () => 0L,                                    // each thread starts its own total at 0
    (i, loopState, local) => local + numbers[i], // add to this thread's own total, no lock
    local => Interlocked.Add(ref total, local)); // merge once per thread, safely
```

PLINQ for a CPU-heavy filter on data already in memory:

```csharp
List<int> primes = numbers
    .AsParallel()
    .WithDegreeOfParallelism(4)
    .AsOrdered()                 // keep the input order in the result (costs a little speed)
    .Where(IsPrime)              // IsPrime is pure: no shared state
    .ToList();
```

Many HTTP calls with a limit, in .NET 6 and later. This is async, not CPU-bound:

```csharp
var options = new ParallelOptions { MaxDegreeOfParallelism = 5 }; // at most 5 calls at once

await Parallel.ForEachAsync(customerIds, options, async (id, token) =>
{
    var score = await _creditApi.GetScoreAsync(id, token); // async body is supported here
    _scores[id] = score;                                    // _scores is a ConcurrentDictionary
});
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 3.5 and earlier | No `Parallel` class and no PLINQ. You create threads or use `ThreadPool` by hand. | "Before 4.0 we split work across threads manually." |
| .NET Framework 4.0 to 4.8 | `Parallel.For`, `ForEach`, `Invoke` and PLINQ arrive with the Task Parallel Library. No async version. For async work with a limit, use `SemaphoreSlim` and `Task.WhenAll`. | "On 4.6.1, Parallel.ForEach is for CPU work. For many API calls, we use SemaphoreSlim with WhenAll." |
| .NET Core 1.0 to 5 | Same API. | "Nothing changed for Parallel in early .NET Core." |
| .NET 6 and later | `Parallel.ForEachAsync` takes an async body. Its default limit is the number of CPU cores. | "ForEachAsync is the clean way to run many async calls with a limit." |
| .NET 8 and later | `Parallel.ForAsync` for an async loop over a number range. | "ForAsync is the async version of Parallel.For." |

## Interview questions

### Q1. What is the Parallel class, and when do you use it?

**Say this first:** The Parallel class runs loop iterations at the same time on many threads. I use it for CPU-heavy work on many independent items, like building reports or processing images in a batch job. I do not use it for I/O work like database calls.

<details>
<summary>Deeper answer</summary>

`Parallel.For` loops over a number range. `Parallel.ForEach` loops over a collection. `Parallel.Invoke` runs several different methods at once. All three block until everything finishes. They help only when each item takes real CPU time, and when items do not depend on each other. For tiny bodies, the cost of splitting and syncing can make the parallel loop slower than a normal `foreach`.

</details>

**Follow-ups:**
- What is the difference between data parallelism and task parallelism?
- How do you measure if parallel is faster? (Stopwatch or BenchmarkDotNet on real data)

**Avoid saying:** "Parallel always makes code faster." For small or I/O-bound work, it can be slower.

### Q2. What is PLINQ? Does it keep the order of results?

**Say this first:** PLINQ is Parallel LINQ. You add `.AsParallel()` to a query, and operators like `Where` and `Select` run on many threads. By default, it does not keep the order. Add `.AsOrdered()` if order matters.

<details>
<summary>Deeper answer</summary>

Other useful methods:

- `WithDegreeOfParallelism(n)` limits the threads.
- `WithCancellation(ct)` supports cancelling.
- `ForAll(action)` runs an action on each result in parallel, without merging the results first.
- `AsSequential()` switches back to normal LINQ for the rest of the query.

PLINQ works only on in-memory data. Calling `.AsParallel()` on an EF `IQueryable` loads the rows into memory first. Let SQL Server do the filtering instead.

</details>

**Follow-ups:**
- What is the difference between `ForAll` and `foreach` over a PLINQ result? (`ForAll` stays parallel; `foreach` merges back to one thread.)
- When does PLINQ run on one thread anyway? (when it decides the query will not gain from parallel)

**Avoid saying:** "Add AsParallel to every LINQ query for speed."

### Q3. What is the difference between Parallel.ForEach and Task.WhenAll?

**Say this first:** `Parallel.ForEach` is for CPU work. It uses many threads and blocks until done. `Task.WhenAll` is for async I/O work. It starts many async calls and waits for them without using a thread for each one.

<details>
<summary>Deeper answer</summary>

For 100 HTTP calls, `Task.WhenAll` with async calls uses almost no threads while waiting. `Parallel.ForEach` with blocking HTTP calls would hold many pool threads doing nothing. In .NET 6 and later, `Parallel.ForEachAsync` mixes both: async calls, with a built-in limit on how many run at once.

</details>

**Follow-ups:**
- How do you limit `Task.WhenAll` to 5 calls at a time on .NET Framework? (`SemaphoreSlim`)
- What happens if one task in `WhenAll` fails?

**Avoid saying:** "They are the same thing." One is for CPU work, the other for waiting on I/O.

### Q4. What happens if you pass an async lambda to Parallel.ForEach?

**Say this first:** It is a bug. `Parallel.ForEach` expects an `Action`, so the async lambda becomes `async void`. Each iteration returns at its first `await`. The loop finishes before the work is done, and errors are lost. Use `Parallel.ForEachAsync` or `Task.WhenAll` instead.

<details>
<summary>Deeper answer</summary>

```csharp
// BUG: returns almost at once; saves still running; exceptions can crash the app
Parallel.ForEach(orders, async order => await _repo.SaveAsync(order));

// GOOD on .NET 6+
await Parallel.ForEachAsync(orders, async (order, ct) => await _repo.SaveAsync(order, ct));
```

If those saves share one `DbContext`, they also break, because `DbContext` is not thread-safe.

</details>

**Follow-ups:**
- Why is `async void` dangerous?
- How would you write this on .NET Framework 4.6.1? (`SemaphoreSlim` plus `Task.WhenAll`)

**Avoid saying:** "It works, the async lambda is awaited by ForEach." It is not.

### Q5. How do you control how many threads a Parallel loop uses?

**Say this first:** Pass a `ParallelOptions` object with `MaxDegreeOfParallelism`. For PLINQ, use `WithDegreeOfParallelism`. Without a limit, `Parallel.ForEach` can use as many pool threads as it gets.

<details>
<summary>Deeper answer</summary>

Set a limit when the server runs other work, or when each item calls something with limited capacity, like a database. A common value is the number of cores, `Environment.ProcessorCount`. `ParallelOptions` also takes a `CancellationToken`. When it is cancelled, the loop throws `OperationCanceledException`.

</details>

**Follow-ups:**
- What is the default limit of `Parallel.ForEachAsync`? (the number of CPU cores)
- What is the thread pool, and how does it grow?

**Avoid saying:** "Set MaxDegreeOfParallelism to 100 for 100 times the speed." You only have so many cores.

### Q6. How are exceptions handled in Parallel loops?

**Say this first:** If an iteration throws, the loop stops starting new iterations. When the running ones finish, the loop throws one `AggregateException`. Its `InnerExceptions` list holds every error.

<details>
<summary>Deeper answer</summary>

```csharp
try
{
    Parallel.ForEach(files, ProcessFile);
}
catch (AggregateException ex)
{
    foreach (var inner in ex.InnerExceptions)   // there can be more than one
        _logger.LogError(inner, "File failed");
}
```

If you want all items to run even when some fail, catch errors inside the loop body. Store them in a `ConcurrentBag<Exception>` and report them at the end.

</details>

**Follow-ups:**
- What does `AggregateException.Flatten()` do? (merges nested aggregate exceptions)
- What does `await Parallel.ForEachAsync` throw? (the first exception, like `await` does)

**Avoid saying:** "The first error is thrown and the rest are lost."

### Q7. How do you make shared data safe inside a Parallel loop?

**Say this first:** Best is to share nothing. Each iteration works on its own item and writes its own result. If you must combine results, use thread-local totals, `Interlocked`, a concurrent collection, or a short `lock`.

<details>
<summary>Deeper answer</summary>

Adding to a normal `List<T>` from many threads loses items or throws. Use `ConcurrentBag<T>` or `ConcurrentDictionary<TKey, TValue>`, or have PLINQ return the list with `ToList()`. For sums, use the `Parallel.For` overload with `localInit` and `localFinally`. Each thread keeps its own total and merges once. A `lock` on every iteration makes the loop almost sequential again.

</details>

**Follow-ups:**
- Is `List<T>.Add` thread-safe? (No.)
- What is `ConcurrentBag<T>` good for?

**Avoid saying:** "Parallel loops handle shared data for you."

### Q8. Should you use Parallel.ForEach inside an ASP.NET request?

**Say this first:** Usually no. Each request already runs on a pool thread, and the server is handling many requests at once. A parallel loop inside one request takes more pool threads away from other users. For heavy work, use a background job or a queue.

<details>
<summary>Deeper answer</summary>

Under load, a parallel loop per request can cause thread pool starvation. It is fine for an admin action used rarely, with a small limit. For big batch work in Azure, move it out of the request. Use a WebJob, an Azure Function, or a `BackgroundService` that reads from Azure Service Bus.

</details>

**Follow-ups:**
- What is thread pool starvation?
- Where would you run a nightly batch job in Azure?

**Avoid saying:** "Parallel in a controller makes the API faster for everyone."

### Q9. What is the difference between Break and Stop in a Parallel loop?

**Say this first:** Both come from the `ParallelLoopState` object. `Stop` asks the loop to stop as soon as possible. `Break` makes sure all items before the current index still run, then stops. Use `Break` when order matters, like "find the first match".

<details>
<summary>Deeper answer</summary>

```csharp
var result = Parallel.For(0, 1000, (i, state) =>
{
    if (items[i].IsBad) state.Break();   // indexes below i still run
});
Console.WriteLine(result.LowestBreakIteration); // the lowest index that called Break
```

Running iterations are never killed. They finish, or they can check `state.ShouldExitCurrentIteration` and leave early.

</details>

**Follow-ups:**
- Can you use `break` (the C# keyword) in a Parallel loop? (No, the body is a lambda. Use `loopState.Break()`.)

**Avoid saying:** "Stop and Break are the same." They differ in which items still run.

## Mistakes in real projects

1. **Async lambda in `Parallel.ForEach`.** The loop ends before the work. Fix: `Parallel.ForEachAsync`, or `Task.WhenAll`.
2. **Shared `DbContext` or `List<T>` in the loop.** Random errors and lost items. Fix: one context per item or batch, and concurrent collections.
3. **Parallel for I/O work.** Many threads sit idle waiting. Fix: async calls with `Task.WhenAll` and a limit.
4. **No `MaxDegreeOfParallelism` when calling a database.** The database gets hundreds of connections at once. Fix: set a small limit.
5. **Parallel on tiny work.** Splitting costs more than the work. Fix: measure first; use a normal loop for small lists.

## Compare with

| | `Parallel.ForEach` | PLINQ `AsParallel()` | `Task.WhenAll` | `Parallel.ForEachAsync` |
| --- | --- | --- | --- | --- |
| Kind of work | CPU | CPU, in a query | I/O, async | I/O, async |
| Blocks the caller | Yes | Yes, when you read the results | No, you await it | No, you await it |
| Limit on how many run | `ParallelOptions` | `WithDegreeOfParallelism` | None built in | `ParallelOptions` |
| Available since | .NET Framework 4.0 | .NET Framework 4.0 | .NET Framework 4.5 | .NET 6 |

## Where I used this

- Did you have a batch job, like PDF, Excel or image creation, that was too slow? Did parallel help, and by how much?
- Did you ever see a bug from a shared list or `DbContext` inside a parallel loop?
- Did you limit how many calls went to an external API at once? How?
- Where did you run heavy batch work: inside the API, a Windows service, or Azure?

## Remember this

- Parallel and PLINQ are for CPU work. Async and `WhenAll` are for I/O.
- Never pass an async lambda to `Parallel.ForEach`. Use `ForEachAsync` (.NET 6+).
- Share nothing inside the loop, or use concurrent collections and `Interlocked`.
- PLINQ does not keep order unless you add `AsOrdered()`.
- Errors come back together in one `AggregateException`.
