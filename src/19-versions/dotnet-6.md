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

### Why the changes matter

**Less start-up code.** Before .NET 6, a new API had `Program.cs` and `Startup.cs`. Now one short file does both jobs.

```csharp
// .NET 5 style: two methods in Startup.cs
public void ConfigureServices(IServiceCollection services) => services.AddControllers();
public void Configure(IApplicationBuilder app)
{
    app.UseRouting();
    app.UseEndpoints(e => e.MapControllers());
}
```

```csharp
// .NET 6 style: one file
var builder = WebApplication.CreateBuilder(args);
builder.Services.AddControllers();
var app = builder.Build();
app.MapControllers();
app.Run();
```

**`DateOnly` and `TimeOnly`** stop the old bug where a date of birth shifts by a day after a time zone change.

```csharp
var dob = new DateOnly(1995, 3, 14);    // no time, no time zone
var opens = new TimeOnly(9, 30);        // no date

var best = orders.MaxBy(o => o.Total);  // the whole order, not only the number
foreach (var batch in ids.Chunk(500)) { Send(batch); } // safe batch size
```

### Upgrade and breaking-change points

- Old `Startup.cs` apps keep working. You do not need to move to minimal hosting.
- New templates turn on nullable reference types and implicit usings. Old projects do not change by themselves.
- Npgsql 6 changed how `DateTime` maps to PostgreSQL timestamps. Check this if you use it.
- EF Core 6 reports more warnings for nullable settings. Read them before you ignore them.
- Support has ended, so plan the move to .NET 10.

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

### Q4. What problem does `DateOnly` solve?

**Say this first:** Some values have no time, like a birthday or a holiday. `DateTime` adds a time and a kind, which can shift the date.

<details>
<summary>Deeper answer</summary>

EF Core 6 did not map `DateOnly` on SQL Server by itself. EF Core 8 added that support. Before that, teams used a value converter.

</details>

**Follow-ups:**
- How do you store a meeting time for users in two countries?

### Q5. What are global using directives?

**Say this first:** A `global using` applies to every file in the project. It cuts repeated lines at the top of files.

<details>
<summary>Deeper answer</summary>

```csharp
// Usings.cs
global using Microsoft.EntityFrameworkCore;
```

The SDK can also add common ones for you. That setting is `ImplicitUsings`.

</details>

**Follow-ups:**
- When can this cause a name clash?

### Q6. What is a migration bundle?

**Say this first:** It is one program file that applies your database migrations. The server does not need the SDK or the source code.

<details>
<summary>Deeper answer</summary>

Build it in the pipeline with `dotnet ef migrations bundle`. Run it in the release stage with a connection string. See [migrations](../06-data/ef-core-code-first-migrations-and-scaffolding.md).

</details>

**Follow-ups:**
- Why not call `Migrate()` at app start-up?

### Q7. How do you keep minimal API code tidy?

**Say this first:** I group routes in extension methods, one file per feature. `Program.cs` then reads like a table of contents.

<details>
<summary>Deeper answer</summary>

```csharp
public static class OrderEndpoints
{
    public static void MapOrders(this WebApplication app)
    {
        app.MapGet("/orders/{id:int}", (int id, IOrderService s) => s.GetAsync(id));
    }
}
```

</details>

**Avoid saying:** "Put all routes in `Program.cs`." That grows without limit.

## Common mistakes

- Rewriting a working `Startup.cs` during an urgent upgrade. Upgrade first, tidy later.
- Using `DateTime.Now` on a server, then storing it as if it were UTC.
- Turning off nullable warnings for the whole project to make the build quiet.
- Reusing one `DbContext` in several tasks at once.
- Saying minimal APIs are only for demos. Many real services use them.

### Q8. What is Hot Reload, and what can it not do?

**Say this first:** It applies code changes while the app runs. Some changes still need a restart.

<details>
<summary>Deeper answer</summary>

Small edits inside methods usually work. Changes to start-up code do not run again. Use `dotnet watch` to try it. It is a developer tool, not a release method.

</details>

**Follow-ups:**
- How do you release without downtime?

**Avoid saying:** "We use Hot Reload in production."

## Remember this

- November 2021, LTS, ended November 2024.
- Minimal hosting and minimal APIs.
- C# 10: global usings and file-scoped namespaces.
- `DateOnly` and `TimeOnly`.
- EF Core 6: temporal tables.
