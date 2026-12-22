# .NET 6

> Type: Guide · Checked on: 2026-12-22

## In one line

.NET 6 was the first big LTS release after the merge, and it brought minimal APIs.

## Release facts

| Item | Value |
| --- | --- |
| Released | November 8, 2021 |
| Support type | LTS |
| End of support | November 12, 2024 |
| C# version | C# 10 |

## What changed that matters

- **Minimal hosting.** `Startup.cs` is no longer needed. `Program.cs` sets up services and middleware.
- **Minimal APIs.** You can map a route to a function without a controller.
- **C# 10:** global `using`, file-scoped namespaces.
- **New types:** `DateOnly`, `TimeOnly`, `PriorityQueue`, `PeriodicTimer`.
- **LINQ:** `Chunk`, `DistinctBy`, `MaxBy`, `MinBy`.
- **EF Core 6:** SQL Server temporal tables, migration bundles.
- **Hot Reload** shows code changes while the app runs.

```csharp
// .NET 6 and later
var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

app.MapGet("/health", () => Results.Ok("Healthy"));
app.Run();
```

## What interviewers ask

### Q1. Where did `Startup.cs` go?

**Say this first:** New templates put everything in `Program.cs`. `builder.Services` replaces `ConfigureServices`, and `app` replaces `Configure`.

<details>
<summary>Deeper answer</summary>

You can still keep a `Startup` class in an upgraded app. The order of middleware still matters.

</details>

**Follow-ups:**
- How do you keep `Program.cs` from getting long?

### Q2. Minimal API or controllers?

**Say this first:** Minimal APIs suit small services. Controllers suit large APIs with many shared rules. Both use the same pipeline.

<details>
<summary>Deeper answer</summary>

Group minimal API routes with extension methods, so `Program.cs` stays short. Later versions added route groups and endpoint filters.

</details>

**Avoid saying:** "Controllers are old." They are fully supported.

### Q3. What is a temporal table?

**Say this first:** It is a SQL Server table that keeps old versions of each row. You can ask what the data looked like at a past time.

<details>
<summary>Deeper answer</summary>

In EF Core 6, mark the table with `IsTemporal()`. Then query with methods such as `TemporalAsOf`.

</details>

## Remember this

- November 2021, LTS, ended November 2024.
- Minimal hosting and minimal APIs.
- C# 10: global usings and file-scoped namespaces.
- `DateOnly` and `TimeOnly`.
- EF Core 6: temporal tables.
