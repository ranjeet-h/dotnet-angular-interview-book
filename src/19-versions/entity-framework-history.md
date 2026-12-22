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
| EF Core 10 | 2025 | Named query filters, `LeftJoin` |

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

## Remember this

- EDMX and Database First came first; Code First came in EF 4.1.
- EF Core 1.0 (2016) is a rewrite.
- EF Core 3.0 stops silent client filtering.
- EF Core 7 added `ExecuteUpdate` and `ExecuteDelete`.
