# Cheat sheet: Entity Framework

> Type: Guide · Checked on: 2026-12-22

## Entity states

| State | On `SaveChanges` |
| --- | --- |
| Added | `INSERT` |
| Modified | `UPDATE` |
| Deleted | `DELETE` |
| Unchanged | Nothing |
| Detached | Not tracked, so nothing |

## DbContext

- It tracks changes and works as a unit of work.
- It is not thread safe. Use one per request.
- One `SaveChanges` call runs in one transaction by default.

## Loading related data

| Way | How |
| --- | --- |
| Eager | `Include` and `ThenInclude` |
| Explicit | `Entry(x).Collection(...).Load()` |
| Lazy | On first access. Needs proxies in EF Core. |

N+1 means one query for the list, then one more for each row. Fix it with `Include` or a projection.

## Speed checklist

- `AsNoTracking()` for read-only queries.
- `Select` only the columns you need.
- Filter and page in the database, before `ToList()`.
- `AsSplitQuery()` when many includes multiply the rows.
- `ExecuteUpdate` and `ExecuteDelete` (EF Core 7 and later) for bulk changes. They skip change tracking.

## Migrations

| Task | EF Core | EF6 (Package Manager Console) |
| --- | --- | --- |
| Add | `dotnet ef migrations add Name` | `Add-Migration Name` |
| Apply | `dotnet ef database update` | `Update-Database` |
| Script | `dotnet ef migrations script --idempotent` | `Update-Database -Script` |

Run a reviewed script in production. Do not change the schema by hand.

## Concurrency

Add a `rowversion` column. EF throws `DbUpdateConcurrencyException` when someone else saved first.

## Raw SQL

`FromSqlInterpolated` turns values into parameters. `FromSqlRaw` with joined strings is unsafe.

## Model and query tips

```csharp
// Global filter: soft-deleted rows never appear by accident
modelBuilder.Entity<Claim>().HasQueryFilter(c => !c.IsDeleted);

var page = await db.Claims
    .AsNoTracking()
    .Where(c => c.Status == Status.Open)
    .OrderBy(c => c.Id)
    .Skip(20).Take(20)
    .Select(c => new ClaimRow(c.Id, c.Number))
    .ToListAsync();
```

Always order before `Skip` and `Take`. Without an order, pages can repeat rows.

## Relationships

| Kind | How to set it |
| --- | --- |
| One to many | `HasMany().WithOne().HasForeignKey()` |
| One to one | `HasOne().WithOne()` with a key on one side |
| Many to many | Implicit join table (EF Core 5 and later) or your own join entity |

Check the delete behaviour. Cascade delete can remove more than you expect.

## Transactions and retries

- One `SaveChanges` is already atomic.
- For several saves, use `Database.BeginTransactionAsync()`.
- With `EnableRetryOnFailure`, wrap your own transaction in an execution strategy.

## Common mistakes

| Mistake | Fix |
| --- | --- |
| `ToList()` then filter | Filter first |
| Lazy load in a loop | `Include` or project |
| Long-lived `DbContext` | One per unit of work |
| Parallel queries on one context | Await each, or use separate contexts |
| Returning entities from the API | Return a DTO |

## EF6 or EF Core

| Point | EF6 | EF Core |
| --- | --- | --- |
| Runs on | .NET Framework and modern .NET | Modern .NET (older versions also .NET Framework) |
| Designer | EDMX supported | No EDMX designer |
| New features | Maintenance mostly | Active work |

## Ten-second answers

| Question | Answer |
| --- | --- |
| `Find` or `FirstOrDefault`? | `Find` checks the tracked entities first. |
| Does `SaveChanges` detect changes? | Yes, it calls change detection first. |
| `Attach` or `Update`? | `Attach` starts unchanged. `Update` marks it modified. |
| What is a shadow property? | A column in the model with no class property. |
| How to see the SQL? | Logging, or `ToQueryString()` in EF Core. |
| Code first or database first? | Code first generates the schema. Database first scaffolds code. |
| Compiled query? | Skips repeated query translation for hot paths. |
| Lazy loading in EF Core? | Off unless you add proxies. |
| Soft delete? | A flag column plus a global query filter. |
| Is `DbSet` a repository? | Yes, and `DbContext` is a unit of work. |

See [change tracking](../06-data/ef-core-dbcontext-dbset-and-change-tracking.md) and [N+1](../06-data/loading-data-and-the-n-1-problem.md).
