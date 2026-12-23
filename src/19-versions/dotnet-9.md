# .NET 9

> Type: Guide · Checked on: 2026-12-22

## In one line

.NET 9 was an STS release focused on speed, caching and API documents.

## Release facts

| Item | Value |
| --- | --- |
| Released | November 12, 2024 |
| Support type | STS |
| End of support | November 10, 2026 |
| C# version | C# 13 |

STS releases now get two years. Older ones such as .NET 7 got 18 months.

## What changed that matters

- **C# 13:** `params` works with more collection types, a new `Lock` type, partial properties.
- **LINQ:** `CountBy`, `AggregateBy`, `Index`.
- **`Task.WhenEach`** handles tasks in the order they finish.
- **Built-in OpenAPI** document generation. The Web API template no longer includes Swashbuckle.
- **`HybridCache`** combines memory cache and distributed cache.
- **`Guid.CreateVersion7()`** makes IDs that sort by time.
- **`BinaryFormatter`** was removed, because it is unsafe.

```csharp
// .NET 9: act on each result as soon as it arrives
await foreach (var done in Task.WhenEach(first, second, third))
{
    Console.WriteLine(await done);
}
```

### Why the changes matter

**`HybridCache`** removes the get, check, load and set code from each method.

```csharp
// .NET 9 (package Microsoft.Extensions.Caching.Hybrid)
builder.Services.AddHybridCache();

public Task<Product> GetAsync(int id, CancellationToken ct) =>
    cache.GetOrCreateAsync($"product:{id}",
        async token => await repo.FindAsync(id, token),
        cancellationToken: ct).AsTask();
```

**The new `Lock` type** says clearly that an object is only for locking.

```csharp
private readonly Lock _gate = new();   // .NET 9 and C# 13

public void Add(Order o)
{
    lock (_gate) { _orders.Add(o); }
}
```

**`CountBy`** groups and counts in one step.

```csharp
foreach (var (city, count) in customers.CountBy(c => c.City))
{
    Console.WriteLine($"{city}: {count}");
}
```

### Upgrade and breaking-change points

- Using `BinaryFormatter` now throws. Move saved data to JSON or another safe format.
- New Web API templates have no Swagger page. Add a UI package if testers need one.
- EF Core 9 throws by default when the model has changes with no migration.
- `MapStaticAssets` improves static file delivery in new web apps.
- .NET 9 support ended on November 10, 2026.

## What interviewers ask

### Q1. What problem does `HybridCache` solve?

**Say this first:** It gives one API over local memory and a shared cache like Redis. It also stops many callers loading the same missing item together.

<details>
<summary>Deeper answer</summary>

That second problem is called a cache stampede. With plain caches you had to write the locking yourself.

</details>

**Follow-ups:**
- How do you expire old data?

### Q2. Where did Swagger go in new projects?

**Say this first:** ASP.NET Core now creates the OpenAPI document itself. You add a UI package if you want a test page.

<details>
<summary>Deeper answer</summary>

Register with `AddOpenApi()` and map with `MapOpenApi()`. Swashbuckle still works if you add it.

</details>

**Avoid saying:** "Swagger is not supported anymore."

### Q3. Why use version 7 GUIDs?

**Say this first:** They start with a timestamp, so new values are roughly ordered. Random GUIDs spread inserts all over an index.

<details>
<summary>Deeper answer</summary>

SQL Server sorts `uniqueidentifier` values in its own byte order. Test index fragmentation before you rely on this in SQL Server.

</details>

### Q4. Why is `BinaryFormatter` dangerous?

**Say this first:** The data itself can say which types to create. A crafted file can then run code on your server.

<details>
<summary>Deeper answer</summary>

Use `System.Text.Json` with known types. To read old files, convert them once with a controlled tool. See [serialization](../01-csharp/serialization-system-text-json-newtonsoft-json-xml.md).

</details>

**Follow-ups:**
- What was stored with it in your app?

### Q5. What does `Task.WhenEach` change?

**Say this first:** It lets you handle tasks in the order they finish. Before, you looped with `WhenAny` and removed finished tasks.

<details>
<summary>Deeper answer</summary>

It returns an async stream, so you use `await foreach`. `WhenAll` is still right when you need every result first.

</details>

**Follow-ups:**
- What happens if one task fails?

### Q6. What changed in `lock` with C# 13?

**Say this first:** There is a `System.Threading.Lock` type. The `lock` keyword uses its faster path.

<details>
<summary>Deeper answer</summary>

You still cannot use `await` inside `lock`. For async code, use `SemaphoreSlim`. See [threads and locks](../01-csharp/threads-threadpool-lock-race-conditions-and-deadlocks.md).

</details>

**Follow-ups:**
- Why not lock on `this`?

### Q7. How would you move from .NET 9 to .NET 10?

**Say this first:** I change the target, update packages together, fix warnings, and run tests. Then I deploy to staging.

<details>
<summary>Deeper answer</summary>

Read both the runtime and EF Core breaking-change pages. Update the pipeline SDK and container base image at the same time.

</details>

**Follow-ups:**
- How would you roll back?

## Common mistakes

- Using `HybridCache` for data that must never be stale.
- Caching per-user data under a key with no user id.
- Casting a `Lock` to `object`, which loses the faster behaviour.
- Updating the app but not the SDK version in the pipeline.
- Keeping `BinaryFormatter` alive with a compatibility package for long periods.

### Q8. What did LINQ gain in .NET 9?

**Say this first:** `CountBy`, `AggregateBy` and `Index`. They remove common `GroupBy` code.

<details>
<summary>Deeper answer</summary>

```csharp
var totals = orders.AggregateBy(o => o.City, 0m, (sum, o) => sum + o.Total);
foreach (var (i, order) in orders.Index()) { Print(i + 1, order); }
```

These work on objects in memory. Do not assume your database provider translates them.

</details>

**Follow-ups:**
- Where does `GroupBy` run in an EF Core query?

## Remember this

- November 2024, STS, ended November 10, 2026.
- `HybridCache`, built-in OpenAPI, `Task.WhenEach`.
- C# 13 has a new `Lock` type.
- `BinaryFormatter` is gone.
