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

See [change tracking](../06-data/ef-core-dbcontext-dbset-and-change-tracking.md) and [N+1](../06-data/loading-data-and-the-n-1-problem.md).
