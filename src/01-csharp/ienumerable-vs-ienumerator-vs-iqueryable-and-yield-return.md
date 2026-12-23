# IEnumerable vs IEnumerator vs IQueryable, and yield return

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A report page is slow. The code reads `IEnumerable<Order> orders = db.Orders;` and then filters with `Where`. SQL Server Profiler shows the app loading all two lakh orders, then filtering in C#. The fix is one word: keep it as `IQueryable<Order>`, so the filter runs in SQL.

Another developer must read a 2 GB log file line by line. Loading it into a `List<string>` runs out of memory. With `yield return`, the method gives one line at a time, and memory stays small.

Both problems come from not knowing how these interfaces work. Interviewers ask about them in almost every .NET round.

## The idea in plain words

Think of a **dabbawala** and a **tiffin route**.

- The **route list** is `IEnumerable<T>`. It says "these are the tiffins I can deliver". It does not deliver anything by itself.
- The **dabbawala walking the route** is `IEnumerator<T>`. He knows which tiffin he is holding now (`Current`). He knows how to go to the next one (`MoveNext`). Two dabbawalas can walk the same route list at the same time, each at his own place.
- **`IQueryable<T>`** is like phoning the central office with your order. You say "only veg tiffins, only from Dadar". The office picks them at the source. You do not carry every tiffin home and sort them yourself.
- **`yield return`** is a cook who makes one roti at a time, only when you ask for the next one. He does not make all fifty first.

`IEnumerable<T>` means "a sequence you can loop over". `IEnumerator<T>` is the object that does the looping. `IQueryable<T>` is a sequence whose query is sent to a data source, like SQL Server, to run there.

## How it works

1. **`IEnumerable<T>`** has one method: `GetEnumerator()`. Lists, arrays, sets and LINQ results all implement it.
2. **`IEnumerator<T>`** has `Current` (the item now), `MoveNext()` (go to the next item, return `false` at the end) and `Dispose()`. It also has `Reset()`, but most enumerators do not support it.
3. A `foreach` loop is compiled into code that calls `GetEnumerator()` and then `MoveNext()` and `Current` in a loop. At the end, it calls `Dispose()` in a `finally` block.
4. **`yield return`** makes the compiler write an enumerator class for you. That class is a **state machine**: an object that remembers where your method stopped. Each `MoveNext()` runs your code until the next `yield return`, then pauses.
5. `yield break` ends the sequence early.
6. **`IQueryable<T>`** extends `IEnumerable<T>`. It adds an `Expression` (the query as a data tree) and a `Provider` (the part that runs the query, like Entity Framework).
7. LINQ methods on `IQueryable<T>` take `Expression<Func<...>>`, not `Func<...>`. So each `Where` or `OrderBy` adds to the tree. Nothing runs yet.
8. When you call `ToList()`, `First()` or start a `foreach`, the provider turns the tree into SQL and sends it to the database.

```mermaid
flowchart LR
    A["db.Orders (IQueryable)"] --> B[".Where(o => o.Status == 'Paid')"]
    B --> C[".OrderBy(o => o.Date)"]
    C --> D[".Take(50)"]
    D --> E["ToList()"]
    E --> F["EF builds one SQL query: SELECT TOP(50) ... WHERE ... ORDER BY ..."]
    F --> G[(SQL Server)]
```

The type hierarchy you should know:

| Interface | Adds | Implemented by |
| --- | --- | --- |
| `IEnumerable<T>` | `GetEnumerator()`: loop over items | Everything below, plus LINQ results and `yield` methods |
| `ICollection<T>` | `Count`, `Add`, `Remove`, `Contains`, `Clear` | `List<T>`, `HashSet<T>`, `Dictionary` (as pairs) |
| `IList<T>` | Index access: `this[int]`, `Insert`, `IndexOf` | `List<T>`, arrays |
| `IReadOnlyCollection<T>` | `Count` only, no changes | `List<T>`, arrays, `Dictionary` (as pairs) |
| `IReadOnlyList<T>` | Read-only index access | `List<T>`, arrays |
| `IQueryable<T>` | `Expression`, `Provider`: query runs at the source | `DbSet<T>` and EF query results |

## Code you would write at work

**How foreach works under the hood.** The compiler turns the first loop into the second:

```csharp
foreach (var order in orders)
{
    Process(order);
}

// is roughly the same as:
using (IEnumerator<Order> e = orders.GetEnumerator())
{
    while (e.MoveNext())          // false when there are no more items
    {
        var order = e.Current;
        Process(order);
    }
}                                 // Dispose runs even if Process throws
```

**yield return to stream a big file.** Works on .NET Framework 2.0 and later:

```csharp
public static IEnumerable<string> ReadErrorLines(string path)
{
    using (var reader = new StreamReader(path))
    {
        string line;
        while ((line = reader.ReadLine()) != null)
        {
            if (line.Contains("ERROR"))
                yield return line;   // hand back one line; resume here on the next MoveNext
        }
    }                                // the file closes when the loop ends or the caller stops early
}

// Only one line is in memory at a time. First() stops reading after the first match.
string firstError = ReadErrorLines(@"D:\logs\app.log").FirstOrDefault();
```

**IQueryable keeps the filter in SQL Server.** EF6 on .NET Framework and EF Core both work this way:

```csharp
// Good: still IQueryable, so EF sends one SQL query with WHERE, ORDER BY and TOP.
IQueryable<Order> query = db.Orders.Where(o => o.Status == "Paid");
if (minTotal.HasValue)
    query = query.Where(o => o.Total >= minTotal.Value);   // add filters step by step
var page = await query.OrderBy(o => o.Id).Take(50).ToListAsync();

// Bad: typed as IEnumerable, so Where becomes Enumerable.Where.
IEnumerable<Order> all = db.Orders;
var paid = all.Where(o => o.Status == "Paid").ToList();   // loads every order, then filters in C#
```

**Validate arguments before the iterator starts.** Code in an iterator runs only on the first `MoveNext`. A local function (C# 7) fixes this:

```csharp
public static IEnumerable<int> Range(int start, int count)
{
    if (count < 0) throw new ArgumentOutOfRangeException(nameof(count)); // runs at once
    return Iterate();

    IEnumerable<int> Iterate()        // the iterator is a local function
    {
        for (int i = 0; i < count; i++)
            yield return start + i;
    }
}
```

**IAsyncEnumerable to stream rows from SQL Server** (C# 8, .NET Core 3.0 and later):

```csharp
// ASP.NET Core 6 and later streams this to the client as JSON, item by item.
[HttpGet("export")]
public async IAsyncEnumerable<OrderDto> Export([EnumeratorCancellation] CancellationToken ct)
{
    await foreach (var o in _db.Orders.AsNoTracking().AsAsyncEnumerable().WithCancellation(ct))
    {
        yield return new OrderDto(o.Id, o.Total);   // one row at a time, not all in memory
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 1.0 and 1.1 | Only non-generic `IEnumerable` and `IEnumerator`. `Current` returns `object`. You wrote enumerator classes by hand. | "Before 2.0 there was no `yield`." |
| .NET Framework 2.0 (C# 2) | Generic `IEnumerable<T>` and `IEnumerator<T>`. `yield return` and `yield break`. | "Iterators with `yield` came in C# 2." |
| .NET Framework 3.5 (C# 3) | LINQ and `IQueryable<T>`. LINQ to SQL, then Entity Framework, use it. | "`IQueryable` came with LINQ, so query providers can turn C# into SQL." |
| .NET Framework 4.5 | `IReadOnlyCollection<T>` and `IReadOnlyList<T>`. EF6 adds `ToListAsync` and other async methods. | "On .NET Framework I return `IReadOnlyList<T>` from services." |
| .NET Core 3.0 (C# 8) | `IAsyncEnumerable<T>` and `await foreach`. EF Core 3.0 adds `AsAsyncEnumerable`. | "For streaming async data I use `IAsyncEnumerable` with `await foreach`." |
| .NET 6 and later | ASP.NET Core streams an `IAsyncEnumerable<T>` action result as JSON instead of buffering it all. | "We can stream a large export without loading it all into memory." |
| .NET 10 | LINQ methods for `IAsyncEnumerable<T>` are built in. Before, teams used the `System.Linq.Async` NuGet package. Check the release notes for details. | "Async LINQ no longer needs an extra package in .NET 10." |

## Interview questions

### Q1. What is the difference between IEnumerable and IEnumerator?

**Say this first:** `IEnumerable<T>` is a sequence you can loop over. It has one method, `GetEnumerator()`. `IEnumerator<T>` is the object that does the looping. It has `Current` and `MoveNext()`, and it remembers the position.

<details>
<summary>Deeper answer</summary>

One `IEnumerable<T>` can give many enumerators. Each enumerator has its own position. So two `foreach` loops over the same list, even nested ones, do not disturb each other.

`Reset()` exists on `IEnumerator`, but iterators made with `yield` throw `NotSupportedException` if you call it. To start again, call `GetEnumerator()` again.

</details>

**Follow-ups:**
- How does `foreach` use these interfaces?
- Does a type need to implement `IEnumerable` for `foreach` to work? (no, a public `GetEnumerator()` method with the right shape is enough)

**Avoid saying:** "IEnumerator is just the non-generic version of IEnumerable." They are two different roles.

### Q2. What is the difference between IEnumerable and IQueryable?

**Say this first:** `IEnumerable<T>` runs LINQ in memory, in C#. `IQueryable<T>` builds an expression tree that a provider, like Entity Framework, turns into SQL. So with `IQueryable`, filtering and paging happen in SQL Server, and only the needed rows come back.

<details>
<summary>Deeper answer</summary>

| | `IEnumerable<T>` | `IQueryable<T>` |
| --- | --- | --- |
| Namespace | `System.Collections.Generic` | `System.Linq` |
| LINQ methods take | `Func<T, bool>` (compiled code) | `Expression<Func<T, bool>>` (a data tree) |
| Where the query runs | In memory | At the source, like SQL Server |
| Best for | Lists, arrays, data already loaded | Database queries through EF |

The catch: if you type a variable as `IEnumerable<T>`, later `Where` calls use `Enumerable.Where`. That pulls all rows first. Also, not every C# method can become SQL. A call to your own C# method inside a `Where` fails in EF Core 3.0 and later with a "could not be translated" error. EF6 also throws, with "LINQ to Entities does not recognize the method". EF Core 1.x and 2.x ran it in memory with only a warning.

</details>

**Follow-ups:**
- What does `AsEnumerable()` do on a query? (everything after it runs in memory)
- Should a repository return `IQueryable<T>`? (it is flexible but leaks EF details; many teams return lists)

**Avoid saying:** "IQueryable is faster than IEnumerable." It is about where the work runs, not raw speed.

### Q3. What does yield return do?

**Say this first:** `yield return` gives back one item and pauses the method. When the caller asks for the next item, the method continues from that point. The compiler builds an enumerator class for you, so the sequence is produced lazily, one item at a time.

<details>
<summary>Deeper answer</summary>

"Lazily" means the work happens only when someone asks for an item. If the caller takes only the first three items, the rest of your code never runs.

Rules for iterator methods:

- Return type must be `IEnumerable<T>` or `IEnumerator<T>`, or the non-generic `IEnumerable` or `IEnumerator`.
- Async iterators return `IAsyncEnumerable<T>` or `IAsyncEnumerator<T>` (C# 8).
- No `ref`, `out` or `in` parameters.
- You cannot `yield return` inside a `try` block that has a `catch`. A `try` with only `finally` is fine.
- You cannot `yield` inside a lambda.

</details>

**Follow-ups:**
- What does `yield break` do? (ends the sequence)
- What is a state machine? (an object that stores where the method paused and its local variables)

**Avoid saying:** "yield return makes a list and returns it at the end." It returns items one by one.

### Q4. When does the code inside an iterator method run? What does this print?

**Say this first:** It runs only when someone loops over the result. Calling the method only creates the enumerator object. Each `MoveNext()` runs the code up to the next `yield return`.

<details>
<summary>Deeper answer</summary>

```csharp
static IEnumerable<int> GetNumbers()
{
    Console.WriteLine("Start");
    yield return 1;
    Console.WriteLine("After 1");
    yield return 2;
    Console.WriteLine("End");
}

var numbers = GetNumbers();          // prints nothing
Console.WriteLine("Before loop");
foreach (var n in numbers) Console.WriteLine($"Got {n}");
```

Output:

```text
Before loop
Start
Got 1
After 1
Got 2
End
```

This also means an argument check at the top of an iterator does not throw when you call the method. It throws later, at the first loop. The fix is to check in a normal method, then call a local iterator function.

</details>

**Follow-ups:**
- If you loop over `numbers` twice, how many times is "Start" printed? (twice; each loop runs the method again)
- How do you make argument checks run at once?

**Avoid saying:** "Start prints when GetNumbers() is called." Nothing runs until the first `MoveNext`.

### Q5. What is the "multiple enumeration" problem?

**Say this first:** An `IEnumerable<T>` can be lazy. Each loop over it runs the work again. If it is an EF query, each loop is a new SQL query. If it is a `yield` method, the method runs again. Call `ToList()` once if you need the data more than once.

<details>
<summary>Deeper answer</summary>

```csharp
IEnumerable<Order> pending = db.Orders.Where(o => o.Status == "Pending");

if (pending.Any())                  // SQL query 1
{
    foreach (var o in pending)      // SQL query 2: the data may even be different now
        Notify(o);
}

var list = pending.ToList();        // fix: one query, then use the list
```

Code analysis tools and IDEs warn about this as "possible multiple enumeration".

</details>

**Follow-ups:**
- Is `ToList()` always the right fix? (not for huge data; then stream it once)

**Avoid saying:** "IEnumerable caches its results." It does not, unless it is already a list.

### Q6. Which return type should a method use: IEnumerable, List, or IReadOnlyList?

**Say this first:** For data that is already loaded, I return `IReadOnlyList<T>` or `IReadOnlyCollection<T>`. The caller gets `Count` and index access, and the data is clearly loaded. I return `IEnumerable<T>` when the result is truly lazy, like a `yield` stream.

<details>
<summary>Deeper answer</summary>

Returning `IEnumerable<T>` hides whether the data is loaded. Callers may call `ToList()` "to be safe", which copies it again. Or they may loop twice over a lazy query. Returning `List<T>` lets callers add and remove items, which is often not what you want.

For method parameters, it is the opposite. Accept the most general type you need, often `IEnumerable<T>`. Then callers can pass a list, an array or a set.

</details>

**Follow-ups:**
- What is the difference between `ICollection<T>` and `IList<T>`? (`IList<T>` adds index access)
- Why is `IReadOnlyList<T>` covariant but `IList<T>` is not?

**Avoid saying:** "Always return IEnumerable because it is the most flexible." It hides important facts from the caller.

### Q7. What is IAsyncEnumerable?

**Say this first:** `IAsyncEnumerable<T>` is an async version of `IEnumerable<T>`, from C# 8 and .NET Core 3.0. You loop over it with `await foreach`. Each next item can be awaited, so you can stream rows from a database without blocking a thread.

<details>
<summary>Deeper answer</summary>

You write one with `async IAsyncEnumerable<T>` and `yield return`. EF Core gives one with `AsAsyncEnumerable()`. In ASP.NET Core 6 and later, an action that returns `IAsyncEnumerable<T>` is streamed as JSON, not buffered.

Compare: `Task<List<T>>` waits for all rows, then returns them together. `IAsyncEnumerable<T>` gives rows as they arrive. Use it for big exports and streams. For a normal page of 50 rows, `Task<List<T>>` is simpler.

It is not built into .NET Framework 4.x.

</details>

**Follow-ups:**
- How do you pass a cancellation token? (`WithCancellation(ct)`, and `[EnumeratorCancellation]` on the parameter)

**Avoid saying:** "IAsyncEnumerable runs all items in parallel." Items come one after another.

### Q8. How can foreach work on a type that does not implement IEnumerable?

**Say this first:** `foreach` is pattern-based. The type only needs a public `GetEnumerator()` method. That method must return something with `MoveNext()` and `Current`. `List<T>` uses this to return a struct enumerator, which avoids a heap allocation.

<details>
<summary>Deeper answer</summary>

This is why `foreach` over a `List<T>` is cheap. It uses `List<T>.Enumerator`, a struct. If you loop over the same list through an `IEnumerable<T>` variable, the struct gets boxed into an object. That costs a small allocation.

C# 9 also allows `GetEnumerator` as an extension method, so you can make other types work with `foreach`.

</details>

**Follow-ups:**
- What does `foreach` do if the enumerator is `IDisposable`? (it calls `Dispose` in a `finally`)

**Avoid saying:** "foreach only works with IEnumerable." The pattern is enough.

### Q9. What is the difference between IEnumerable, ICollection and IList?

**Say this first:** `IEnumerable<T>` only lets you loop over items. `ICollection<T>` adds `Count`, `Add`, `Remove` and `Contains`. `IList<T>` adds access by index, such as `list[0]`, plus `Insert` and `RemoveAt`. I ask for the smallest one that does the job.

<details>
<summary>Deeper answer</summary>

| Interface | What you can do |
| --- | --- |
| `IEnumerable<T>` | Loop with `foreach`, use LINQ |
| `ICollection<T>` | The above, plus `Count`, `Add`, `Remove`, `Clear`, `Contains` |
| `IList<T>` | The above, plus indexer, `IndexOf`, `Insert`, `RemoveAt` |
| `IReadOnlyCollection<T>` | Loop and `Count`, with no change methods |
| `IReadOnlyList<T>` | Loop, `Count` and read by index |

Each row builds on `IEnumerable<T>`. `List<T>` and arrays implement all of them. An array throws `NotSupportedException` if you call `Add` through `IList<T>`, because its size is fixed.

In EF Core models, a navigation property is often `ICollection<T>`, so you can add related items.

</details>

**Follow-ups:**
- Does `HashSet<T>` implement `IList<T>`? (No. It has no index.)
- Why return `IReadOnlyList<T>` from a method? (The caller gets `Count` and an index, and cannot change the list through it.)

**Avoid saying:** "A read-only interface makes the list immutable." The object behind it can still change.

## Mistakes in real projects

1. **Typing an EF query as `IEnumerable<T>` too early.** Every row is loaded, then filtered in memory. Fix: keep it `IQueryable<T>` until you call `ToList()` or `ToListAsync()`.
2. **Looping twice over a lazy query.** Two SQL queries, and maybe different data. Fix: call `ToList()` once.
3. **Argument checks inside an iterator.** Errors show up far from the call. Fix: check first, then call a local iterator function.
4. **Returning a lazy query from a method after the `DbContext` is disposed.** The caller's loop throws "Cannot access a disposed object". Fix: call `ToList()` inside the method.
5. **Loading a huge file or table into a `List<T>`.** Out of memory. Fix: stream with `yield return` or `IAsyncEnumerable<T>`.

## Compare with

| | `IEnumerable<T>` | `IEnumerator<T>` | `IQueryable<T>` | `IAsyncEnumerable<T>` |
| --- | --- | --- | --- | --- |
| Role | A sequence you can loop over | The cursor that loops | A query that runs at the source | An async sequence |
| Key members | `GetEnumerator()` | `Current`, `MoveNext()` | `Expression`, `Provider` | `GetAsyncEnumerator()` |
| Loop with | `foreach` | `while (e.MoveNext())` | `foreach` or `ToList()` | `await foreach` |
| Runs where | In memory | In memory | SQL Server (through EF) | In memory, with awaits |
| Since | .NET Framework 2.0 | .NET Framework 2.0 | .NET Framework 3.5 | .NET Core 3.0 |

## Where I used this

- Did you ever fix a slow query by keeping it as `IQueryable` instead of `IEnumerable`? What did SQL Profiler or the EF logs show?
- Did you write a `yield return` method, for example to read a big file or to page through an API?
- Did you hit "Cannot access a disposed object" because a query ran after the `DbContext` was gone?
- Did you stream a large export with `IAsyncEnumerable` in .NET Core?

## Remember this

- `IEnumerable<T>` = a sequence. `IEnumerator<T>` = the cursor with `Current` and `MoveNext()`.
- `IQueryable<T>` = expression tree, runs in SQL Server. `IEnumerable<T>` = runs in memory.
- `yield return` = lazy, one item at a time; code runs only when you loop.
- Every loop over a lazy sequence runs it again. Call `ToList()` once if you need it twice.
- `IAsyncEnumerable<T>` + `await foreach` = async streaming (.NET Core 3.0 and later).
