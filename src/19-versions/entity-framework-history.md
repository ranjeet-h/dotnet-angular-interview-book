# Entity Framework history

> Type: Guide · Checked on: 2026-12-22

## In one line

Entity Framework started with visual designers, moved to Code First, and was then rewritten as EF Core.

## Release facts

| Release | Year | Main idea |
|---|---|---|
| EF 1 (with .NET 3.5 SP1) | 2008 | Database First with an EDMX file |
| EF 4 | 2010 | Plain classes, lazy loading, Model First |
| EF 4.1 | 2011 | `DbContext` and Code First |
| EF 4.3 | 2012 | Code First migrations |
| EF 6 | 2013 | Async queries, connection retry |
| EF Core 1.0 | 2016 | Full rewrite |
| EF Core 3.0 | 2019 | New LINQ translator |
| EF Core 5 | 2020 | Many-to-many, split queries |
| EF Core 7 | 2022 | Bulk update and delete, JSON columns |
| EF Core 8 | 2023 | Complex types, primitive collections |
| EF Core 9 | 2024 | Seeding hooks, safer migrations |
| EF Core 10 | 2025 | Named query filters, `LeftJoin` |
| EF Core 11 | 2026 | `FullJoin`, JSON indexes, level 160 default |

## What changed that matters

**EF 6** is the version most .NET Framework apps use. EF 6.3 also runs on .NET Core 3.0 and later. It gets fixes, not big features. See [EF6 approaches](../06-data/ef6-dbcontext-edmx-and-the-three-approaches.md).

**EF Core** is a new codebase. It is faster and cross-platform. It has no EDMX designer.

**EF Core 3.0** changed LINQ in an important way. Older versions could silently filter rows in memory. From 3.0, a query it cannot turn into SQL throws an error. Only the final `Select` may run on the client.

**EF Core 5** added many-to-many without a join class. It also added `AsSplitQuery` and filtered `Include`.

**EF Core 7** added `ExecuteUpdate` and `ExecuteDelete`. They change many rows with one SQL statement, without loading them.

```csharp
// EF Core 7 and later. Runs one UPDATE; no entities are loaded.
await db.Orders
    .Where(o => o.Status == "New" && o.CreatedOn < cutoff)
    .ExecuteUpdateAsync(s => s.SetProperty(o => o.Status, "Expired"));
```

**EF Core 8** added complex types, for value objects such as an address. It also lets you keep a list of numbers or strings in one JSON column.

**EF Core 9** added `UseSeeding` for start-up data. It also stops `Migrate()` when the model has changes without a migration.

**EF Core 10** added named query filters and `LeftJoin`. It maps JSON to the native type on newer SQL Server.

**EF Core 11** added `FullJoin`, `MaxBy` and `MinBy` translation, and JSON indexes. The default SQL Server level is now 160.

### The same query in EF6 and EF Core

```csharp
// EF6
var order = db.Orders.Include("Lines").FirstOrDefault(o => o.Id == id);

// EF Core
var same = await db.Orders
    .Include(o => o.Lines)
    .ThenInclude(l => l.Product)
    .FirstOrDefaultAsync(o => o.Id == id);
```

### Points that bite during a move

- Lazy loading is off in EF Core, so related data can be empty.
- `GroupBy` and some functions translate differently.
- `DbFunctions` becomes `EF.Functions`.
- Store the SQL for key queries before the move, and compare after it.

## What interviewers ask

### Q1. What are the main differences between EF 6 and EF Core?

**Say this first:** EF Core is a rewrite that runs on any platform. It is Code First friendly, has no EDMX designer, and is usually faster. EF 6 is stable and mainly for .NET Framework apps.

<details>
<summary>Deeper answer</summary>

| Area | EF 6 | EF Core |
|---|---|---|
| EDMX designer | Yes | No |
| Lazy loading | On by default | Needs proxies or `ILazyLoader` |
| Bulk update | Third-party or raw SQL | `ExecuteUpdate` (7+) |
| Config class | `EntityTypeConfiguration` | `IEntityTypeConfiguration` |

</details>

**Follow-ups:**
- Can you scaffold from an existing database in EF Core?
- How do you move EDMX to Code First?

**Avoid saying:** "EF Core does not support Database First." You can scaffold classes from a database.

### Q2. Why did a query that worked in EF Core 2 fail in EF Core 3?

**Say this first:** EF Core 2 ran the parts it could not translate in memory. It only logged a warning. EF Core 3 throws instead, so you see the problem early.

<details>
<summary>Deeper answer</summary>

A custom C# method inside `Where` cannot become SQL. Rewrite the filter with supported operators. Or call `AsEnumerable()` on purpose, after filtering as much as you can in SQL.

</details>

**Follow-ups:**
- How do you see the SQL that EF generates?

**Avoid saying:** "Add `ToList()` first." That loads the whole table into memory.

### Q3. Is EF 6 dead?

**Say this first:** No. It is supported, but new features go to EF Core. For new projects I would pick EF Core.

<details>
<summary>Deeper answer</summary>

Teams often keep EF 6 during a move to modern .NET. They port the app first, then move data access to EF Core later.

</details>

**Follow-ups:**
- What risks come with moving to EF Core?

**Avoid saying:** "You can swap the package and it works." Mappings, lazy loading and queries behave differently.

### Q4. What is the difference between Database First, Model First and Code First?

**Say this first:** Database First builds classes from a database. Model First draws a model and creates the database. Code First starts from classes.

<details>
<summary>Deeper answer</summary>

EF Core keeps two of these ideas: scaffolding from a database, and Code First with migrations. The visual model designer is gone.

</details>

**Follow-ups:**
- Which fits a database that another team owns?

### Q5. Why does an entity's navigation property come back empty after a move to EF Core?

**Say this first:** EF Core does not lazy load by default. You must ask for the data with `Include` or a projection.

<details>
<summary>Deeper answer</summary>

Projection is often best, because it reads only the columns you need. See [loading data](../06-data/loading-data-and-the-n-1-problem.md).

</details>

**Follow-ups:**
- What is the N+1 problem?

### Q6. What are complex types?

**Say this first:** They are value objects inside an entity, such as `Address`. They have no key of their own.

<details>
<summary>Deeper answer</summary>

Owned entity types did a similar job, but behave like entities. Complex types compare and copy like values.

</details>

**Follow-ups:**
- How are they stored in the table?

### Q7. How would you move from EF6 to EF Core?

**Say this first:** After the app runs on modern .NET, I move data access in slices. Each slice gets tests that compare results.

<details>
<summary>Deeper answer</summary>

EF 6.3 and later can run on modern .NET, so the two moves can be separate. That lowers risk. See [EF6 to EF Core](../04-moving-to-modern-dotnet/ef6-to-ef-core.md).

</details>

**Follow-ups:**
- What happens to your EDMX file?

### Q8. Why check the SQL after an EF Core upgrade?

**Say this first:** Each major version can translate the same LINQ into different SQL. A plan can get slower.

<details>
<summary>Deeper answer</summary>

Log the SQL for the busiest queries. Test them with real data volumes. Query Store helps you see changes in production.

</details>

**Follow-ups:**
- How do you log SQL in EF Core?

## Common mistakes

- Saying EF Core is EF6 with a new version number.
- Assuming lazy loading and then getting null or empty lists.
- Running `ExecuteUpdate` and expecting tracked objects to change.
- Upgrading the runtime and EF in one step on a large app.
- Trusting the in-memory provider to behave like SQL Server in tests.

## Remember this

- EDMX and Database First came first; Code First came in EF 4.1.
- EF Core 1.0 (2016) is a rewrite.
- EF Core 3.0 stops silent client filtering.
- EF Core 7 added `ExecuteUpdate` and `ExecuteDelete`.
