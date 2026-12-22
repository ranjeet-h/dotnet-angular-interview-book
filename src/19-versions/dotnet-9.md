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

## Remember this

- November 2024, STS, ended November 10, 2026.
- `HybridCache`, built-in OpenAPI, `Task.WhenEach`.
- C# 13 has a new `Lock` type.
- `BinaryFormatter` is gone.
