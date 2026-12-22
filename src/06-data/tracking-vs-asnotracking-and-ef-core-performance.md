# Tracking vs AsNoTracking and EF Core performance

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An order list page loads 5,000 rows with Entity Framework. The page is slow and the server uses a lot of memory. Nobody changes these rows. The page only shows them.

The reason is change tracking. EF keeps a copy of every row it loads, in case you change it later. For a read-only page, that work is wasted. `AsNoTracking()` turns it off. Interviewers use this topic to check if you know how EF works inside and how you make it fast.

## The idea in plain words

Think of a society security guard with a register. When a visitor's car enters, the guard writes down the car number and the time. When the car leaves, the guard compares the register with the car at the gate.

- The register is the **change tracker**.
- Writing the entry is taking a **snapshot** of each loaded row.
- Comparing at exit time is **DetectChanges**, which runs inside `SaveChanges`.

If a car only drives past the gate and never enters, the guard does not need to write anything. That is `AsNoTracking()`.

**Tracking** means EF remembers each entity it loads, so it can save your changes later. **AsNoTracking** means EF gives you the data and forgets it.

## How it works

1. You run a normal query, such as `db.Orders.Where(...).ToList()`. EF reads the rows from SQL Server.
2. For each row, EF creates an entity object. It also stores a copy of the original values. This copy is the **snapshot**.
3. EF adds the entity to the **change tracker**. The change tracker is a list inside the `DbContext` of every entity it watches, with a state for each one.
4. The states are `Unchanged`, `Added`, `Modified`, `Deleted` and `Detached`. A freshly loaded entity is `Unchanged`.
5. You change a property, for example `order.Status = Shipped`.
6. You call `SaveChanges()`. EF runs **DetectChanges**. It compares each tracked entity with its snapshot. It finds that only `Status` changed.
7. EF sends one `UPDATE` with only the changed column. Then it marks the entity `Unchanged` again.

With `AsNoTracking()`, EF skips steps 2 to 4. It creates the objects and gives them to you. No snapshot, no state, no work at save time. So the query is faster and uses less memory.

Tracking also gives **identity resolution**. If the same row comes back twice, a tracking query gives you the same object both times. A no-tracking query gives you two separate objects.

```mermaid
flowchart LR
    Q[LINQ query] --> SQL[SQL Server returns rows]
    SQL --> T{Tracking?}
    T -->|Yes| S[Create entity + snapshot<br/>add to change tracker]
    T -->|No: AsNoTracking| N[Create entity only]
    S --> SC[SaveChanges: compare with snapshot<br/>send UPDATE for changed columns]
    N --> R[Read-only use: show on screen, return from API]
```

## Code you would write at work

**Read-only list with AsNoTracking** (EF Core, any version):

```csharp
public async Task<List<Product>> GetActiveProductsAsync()
{
    return await _db.Products
        .AsNoTracking()                 // read-only: skip snapshots and change tracking
        .Where(p => p.IsActive)
        .OrderBy(p => p.Name)
        .ToListAsync();
}
```

**Projection to a DTO.** This is often the fastest read. EF selects only the columns you name. DTOs are never tracked, so `AsNoTracking()` is not needed here:

```csharp
// EF Core 3.0 and later
public async Task<List<OrderRowDto>> GetOrdersPageAsync(int customerId, int page, int size)
{
    return await _db.Orders
        .Where(o => o.CustomerId == customerId)
        .OrderByDescending(o => o.CreatedAt)   // paging needs a fixed order
        .Skip((page - 1) * size)
        .Take(size)
        .Select(o => new OrderRowDto
        {
            Id = o.Id,
            CreatedAt = o.CreatedAt,
            Total = o.Total,
            ItemCount = o.Items.Count()         // becomes a COUNT subquery in SQL, no N+1
        })
        .ToListAsync();
}
```

**Update with tracking.** Here tracking is what you want:

```csharp
var order = await _db.Orders.FirstAsync(o => o.Id == id); // tracked
order.Status = OrderStatus.Shipped;                         // EF notices this at save time
await _db.SaveChangesAsync();                               // UPDATE Orders SET Status = ... WHERE Id = ...
```

**No tracking for a whole context**, for example a reporting context:

```csharp
// Program.cs, ASP.NET Core 6 and later
builder.Services.AddDbContext<ReportingDbContext>(options =>
    options.UseSqlServer(builder.Configuration.GetConnectionString("Reporting"))
           .UseQueryTrackingBehavior(QueryTrackingBehavior.NoTracking)); // every query is read-only
// In one query you can still opt back in with .AsTracking()
```

**Bulk update without loading rows** (EF Core 7 and later):

```csharp
// One UPDATE statement in SQL Server. No entities are loaded or tracked.
int rows = await _db.Orders
    .Where(o => o.Status == OrderStatus.Pending && o.CreatedAt < cutoff)
    .ExecuteUpdateAsync(s => s.SetProperty(o => o.Status, OrderStatus.Cancelled));
```

**The same ideas in EF6 on .NET Framework 4.6.1:**

```csharp
using (var db = new ShopContext())
{
    // EF6 also has AsNoTracking (namespace System.Data.Entity)
    var products = db.Products.AsNoTracking().Where(p => p.IsActive).ToList();

    // Bulk insert: DetectChanges on every Add is slow in EF6, so turn it off for this work
    db.Configuration.AutoDetectChangesEnabled = false;
    db.Products.AddRange(newProducts);
    db.SaveChanges(); // EF6 still sends one INSERT per row; use SqlBulkCopy for very large loads
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| EF6 (.NET Framework 4.x) | `AsNoTracking()` exists. `db.Configuration.AutoDetectChangesEnabled` and `ProxyCreationEnabled` control tracking cost. `SaveChanges` sends one command per row, with no batching. `db.Database.Log` shows the SQL. | "In EF6 we used AsNoTracking for reads and turned off AutoDetectChanges for big imports. For very large imports we used SqlBulkCopy." |
| EF Core 1.0 to 2.x | `AsNoTracking()`, `ChangeTracker.QueryTrackingBehavior`. `SaveChanges` batches many rows into fewer round trips. EF Core 2.0 added DbContext pooling and compiled queries. | "EF Core batches inserts and updates, so it is much faster than EF6 for saves." |
| EF Core 3.0 | No-tracking queries stopped doing identity resolution. LINQ that cannot become SQL now throws, instead of running quietly in memory. | "Since 3.0, EF throws if it cannot translate a query. This stops hidden slow queries." |
| EF Core 5.0 | `AsNoTrackingWithIdentityResolution()`, `AsSplitQuery()`, `ToQueryString()`, `LogTo()`, `AddDbContextFactory`. | "We used ToQueryString and LogTo to see the SQL, and AsSplitQuery for big Includes." |
| EF Core 6.0 | Compiled models (`dotnet ef dbcontext optimize`) for faster startup with large models. Big speed gains in queries. | "EF Core 6 made queries much faster. Compiled models help startup in big models." |
| EF Core 7.0 to 10 and later | `ExecuteUpdate` and `ExecuteDelete` run set-based SQL without loading rows. Later versions keep improving SQL translation. | "For bulk changes we use ExecuteUpdate. It skips the change tracker completely." |

## Interview questions

### Q1. What is change tracking in Entity Framework?

**Say this first:** When EF loads an entity, it keeps a snapshot of its original values in the change tracker. At `SaveChanges`, it compares the entity with the snapshot. Then it sends SQL only for what changed.

<details>
<summary>Deeper answer</summary>

Each tracked entity has a state: `Unchanged`, `Added`, `Modified`, `Deleted` or `Detached`. `Add` marks an entity `Added`. `Remove` marks it `Deleted`. Changing a property is found by **DetectChanges**, which runs automatically inside `SaveChanges` and some other calls. You can see the states with `db.ChangeTracker.Entries()`, or `db.ChangeTracker.DebugView.LongView` in EF Core 5 and later.

Tracking also does identity resolution. The same primary key gives the same object inside one `DbContext`. And `Find()` checks the change tracker first, so it may not hit the database at all.

</details>

**Follow-ups:**
- What does `Find()` do differently from `FirstOrDefault()`?
- What are the entity states?

**Avoid saying:** "EF compares with the database at save time." It compares with its own snapshot in memory, not with the database.

### Q2. When do you use AsNoTracking, and when not?

**Say this first:** I use `AsNoTracking()` for read-only queries, like lists, reports and GET APIs. It is faster and uses less memory. I do not use it when I load an entity to change it and save it.

<details>
<summary>Deeper answer</summary>

Good places for no-tracking:

- GET endpoints that return data to Angular.
- Reports and exports.
- Lookups, like a country list.

Keep tracking when:

- You load, change and save in the same `DbContext`.
- You need identity resolution, so the same row is one object.

If most queries in a context are read-only, set `UseQueryTrackingBehavior(QueryTrackingBehavior.NoTracking)` on the whole context. Then use `.AsTracking()` for the few update queries.

</details>

**Follow-ups:**
- How much faster is it? (It depends. Measure with a benchmark on your data.)
- Can you set no-tracking as the default?

**Avoid saying:** "Always use AsNoTracking for speed." Then updates silently do nothing.

### Q3. I load an entity with AsNoTracking, change it and call SaveChanges. What happens?

**Say this first:** Nothing is saved. The entity is not in the change tracker, so EF does not know it changed. `SaveChanges` returns 0.

<details>
<summary>Deeper answer</summary>

To save it, attach it to the context:

```csharp
var product = await _db.Products.AsNoTracking().FirstAsync(p => p.Id == id);
product.Price = 499;

_db.Products.Update(product); // marks the entity and ALL its properties as Modified
await _db.SaveChangesAsync();  // UPDATE sets every column, not only Price
```

`Update` marks every column as modified. If you want only one column in the `UPDATE`, use `Attach` and mark that property:

```csharp
_db.Products.Attach(product);
_db.Entry(product).Property(p => p.Price).IsModified = true; // only Price goes in the UPDATE
```

This is the same pattern used for disconnected data, like a DTO coming from an Angular form.

</details>

**Follow-ups:**
- What is the difference between `Attach` and `Update`?
- What happens if two tracked objects have the same key? (EF throws an error that another instance with the same key is already tracked.)

**Avoid saying:** "SaveChanges throws an error." It does not throw. It saves nothing, which is worse because nobody notices.

### Q4. What is the difference between AsNoTracking and AsNoTrackingWithIdentityResolution?

**Say this first:** Both skip change tracking. `AsNoTracking` creates a new object for every row, even if the same row appears twice. `AsNoTrackingWithIdentityResolution` makes sure the same key gives the same object inside that one query. It came in EF Core 5.

<details>
<summary>Deeper answer</summary>

Example: you load 100 orders with `Include(o => o.Customer)`. Ten orders belong to the same customer. With `AsNoTracking`, you get ten separate `Customer` objects with the same data. With identity resolution, you get one `Customer` object shared by the ten orders.

Identity resolution uses a little more work during the query. It uses a short-lived tracker that is thrown away after the query. Use it when you build an object graph and duplicate objects would cause bugs or waste memory.

</details>

**Follow-ups:**
- Did EF Core 2.x do identity resolution in no-tracking queries? (Yes. It stopped in 3.0.)
- What does a tracking query do for the same case?

**Avoid saying:** "AsNoTrackingWithIdentityResolution tracks the entities." They are not tracked after the query ends.

### Q5. Are results of a Select projection tracked?

**Say this first:** If you select into a DTO or an anonymous type, the result is not tracked. If the projection contains a full entity, that entity is tracked in a tracking query. A projection is often the fastest read because EF selects only the needed columns.

<details>
<summary>Deeper answer</summary>

```csharp
// Not tracked: OrderDto is not an entity type
var dtos = _db.Orders.Select(o => new OrderDto { Id = o.Id, Total = o.Total }).ToList();

// The Customer entity inside is tracked
var rows = _db.Orders.Select(o => new { o.Id, o.Customer }).ToList();
```

Keyless entity types are never tracked either. A projection also avoids loading big columns, like a product description or an image, that the screen does not show.

</details>

**Follow-ups:**
- Why is projection faster than loading the full entity?
- How do you avoid N+1 with a projection?

**Avoid saying:** "Projections must use AsNoTracking." DTO projections are already untracked.

### Q6. An EF Core query is slow. How do you find and fix the problem?

**Say this first:** First I look at the SQL that EF sends. I use `LogTo` or `ToQueryString()`, or Query Store in SQL Server. Then I check the execution plan, missing indexes, N+1 queries and how many columns and rows come back.

<details>
<summary>Deeper answer</summary>

A checklist that works in most projects:

1. **See the SQL.** Use `optionsBuilder.LogTo(Console.WriteLine)` or the `Microsoft.EntityFrameworkCore.Database.Command` log category. `query.ToQueryString()` shows the SQL without running it. `TagWith("Orders page")` adds a comment, so you can find the query in Query Store or Profiler.
2. **Count round trips.** Many small queries in a loop means **N+1**. Fix it with `Include` or a projection.
3. **Fetch less.** Use `Select` for only the needed columns. Use `Skip` and `Take` for paging.
4. **Check the plan in SSMS.** Look for table scans and key lookups. Add an index on the filter and sort columns.
5. **Read-only?** Add `AsNoTracking()`.
6. **Big Include with many collections?** Try `AsSplitQuery()`.
7. **Keep the query as `IQueryable` until the end.** A `ToList()` too early loads the whole table into memory.

Measure before and after each change. Do not guess.

</details>

**Follow-ups:**
- What is the N+1 problem?
- How do you see the SQL in EF6? (`db.Database.Log = s => Debug.Write(s);`)

**Avoid saying:** "EF is slow, so we move everything to stored procedures." Most slow EF queries are fixed by better LINQ and indexes.

### Q7. What is a cartesian explosion, and what does AsSplitQuery do?

**Say this first:** When one query uses `Include` on two or more collections, SQL joins multiply the rows. One order with 10 items and 10 payments gives 100 rows. `AsSplitQuery()` sends one SQL query per collection instead, so no rows are repeated.

<details>
<summary>Deeper answer</summary>

```csharp
// EF Core 5 and later
var orders = await _db.Orders
    .Include(o => o.Items)
    .Include(o => o.Payments)
    .AsSplitQuery()          // 3 SQL queries: orders, items, payments
    .ToListAsync();
```

Trade-offs of split queries:

- More round trips to the database.
- The queries are separate. If data changes between them, the results may not match, unless you use a transaction with a strong isolation level.
- Paging with `Skip` and `Take` needs a unique order, or the parts can disagree.

You can make split queries the default with `UseQuerySplittingBehavior(QuerySplittingBehavior.SplitQuery)` inside `UseSqlServer(...)`.

</details>

**Follow-ups:**
- What did EF Core 1 and 2 do? (They split Include queries by default. EF Core 3.0 changed to a single query.)
- When is a single query better? (Small collections, one round trip.)

**Avoid saying:** "Split queries are always faster." They add round trips and can give inconsistent data.

### Q8. How do you update or delete many rows with EF Core?

**Say this first:** In EF Core 7 and later, I use `ExecuteUpdateAsync` or `ExecuteDeleteAsync`. They send one set-based SQL statement and load nothing. Before EF Core 7, we used raw SQL or a bulk library.

<details>
<summary>Deeper answer</summary>

```csharp
// EF Core 7 and later: one DELETE statement
await _db.AuditLogs.Where(a => a.CreatedAt < cutoff).ExecuteDeleteAsync();
```

Important points:

- These calls skip the change tracker. Entities already tracked in the context are not updated in memory.
- They run immediately. They do not wait for `SaveChanges`.
- They do not run your `SaveChanges` code, like audit fields set in an override. They do not run EF concurrency checks either.

For inserts of many rows, `AddRange` plus `SaveChanges` batches well in EF Core. For hundreds of thousands of rows, use `SqlBulkCopy` or a library such as EFCore.BulkExtensions.

</details>

**Follow-ups:**
- How did you do this in EF6? (`Database.ExecuteSqlCommand`, or a library like EntityFramework.Extended.)
- Do these calls join a transaction? (Yes, if one is open on the context.)

**Avoid saying:** "Load all rows, change them in a loop, then SaveChanges." It works, but it loads every row and sends many statements.

### Q9. What are DbContext pooling and compiled queries?

**Say this first:** DbContext pooling reuses `DbContext` objects instead of creating a new one for every request. Compiled queries cache the work of turning LINQ into SQL. Both help only in very busy code paths, so measure first.

<details>
<summary>Deeper answer</summary>

```csharp
// Pooling: Program.cs, EF Core 2.0 and later
builder.Services.AddDbContextPool<AppDbContext>(o => o.UseSqlServer(connString));

// Compiled query: build once, run many times
private static readonly Func<AppDbContext, int, Task<Product?>> GetById =
    EF.CompileAsyncQuery((AppDbContext db, int id) => db.Products.FirstOrDefault(p => p.Id == id));
```

With pooling, the context is reset when it goes back to the pool. So do not keep your own state in fields of the `DbContext`. EF Core already caches query plans for repeated queries. Compiled queries only remove the last bit of that work.

</details>

**Follow-ups:**
- Is pooling the same as SQL connection pooling? (No. Connection pooling is in ADO.NET and is on by default.)
- What is a compiled model in EF Core 6?

**Avoid saying:** "Pooling makes every query faster." It saves object setup time, not query time.

### Q10. Why are large inserts slow in EF6, and how do you fix them?

**Say this first:** EF6 runs DetectChanges on every `Add`, so the cost grows with each row. It also sends one `INSERT` per row. I turn off `AutoDetectChangesEnabled`, use `AddRange`, save in chunks, or use `SqlBulkCopy` for big loads.

<details>
<summary>Deeper answer</summary>

Saving in chunks keeps the change tracker small. For example, save every 1,000 rows and create a new context. `SqlBulkCopy` (in `System.Data.SqlClient` or `Microsoft.Data.SqlClient`) writes rows to SQL Server in a stream. It is the fastest way from .NET.

EF Core improved this a lot. It batches many inserts into one round trip.

</details>

**Follow-ups:**
- What other EF6 setting slows reads? (Lazy loading proxies, which can cause N+1.)
- How do you insert a million rows from a file?

**Avoid saying:** "Call SaveChanges after every Add." That makes it much slower.

## Mistakes in real projects

1. **AsNoTracking on an update path.** A developer adds `AsNoTracking()` to a shared "get by id" method. Now edits stop saving, with no error. Fix: keep separate read and update methods, or call `Update`/`Attach` on purpose.
2. **One DbContext living too long.** A `DbContext` in a Windows service runs for days. The change tracker grows, and memory and save time grow with it. Fix: one context per unit of work, scoped per request, or `IDbContextFactory`.
3. **ToList too early.** `_db.Orders.ToList().Where(...)` loads the whole table, then filters in memory. Fix: filter and page in the `IQueryable`, then call `ToListAsync()` last.
4. **Loading full entities for a grid.** The query pulls 40 columns when the screen shows 5. Fix: `Select` into a DTO.
5. **No index for the filter.** EF sends good SQL, but SQL Server scans the table. Fix: check the plan and add an index on the `WHERE` and `ORDER BY` columns.

## Compare with

| | Tracking query | AsNoTracking | AsNoTrackingWithIdentityResolution | Select to DTO |
| --- | --- | --- | --- | --- |
| Snapshot kept | Yes | No | No | No |
| Changes saved by SaveChanges | Yes | No | No | No |
| Same row gives same object | Yes | No | Yes, within the query | Not applicable |
| Speed and memory | Slowest | Fast | Fast, a little slower | Usually fastest |
| Use for | Load, change, save | Lists, GET APIs | Read-only object graphs | Grids, reports, API responses |

See also: [EF Core: DbContext, DbSet and change tracking](ef-core-dbcontext-dbset-and-change-tracking.md), [Execution plans and query tuning](execution-plans-and-query-tuning.md) and [Indexes](indexes.md).

## Where I used this

- Which screens or APIs in your project are read-only? Did they use `AsNoTracking` or projections?
- Did you ever find an edit that silently did not save? What was the cause?
- Name one slow EF query you fixed. How did you find it, and what changed?
- In your EF6 project, how did you handle large imports?

## Remember this

- Tracking = EF keeps a snapshot and saves your changes. AsNoTracking = read-only, faster, less memory.
- A no-tracking entity is not saved by `SaveChanges` unless you `Attach` or `Update` it.
- A `Select` into a DTO is untracked and fetches only the columns you need.
- Find slow queries by looking at the SQL first: `LogTo`, `ToQueryString`, Query Store, the execution plan.
- EF Core 5: `AsSplitQuery`, identity resolution option. EF Core 7: `ExecuteUpdate` and `ExecuteDelete`.
