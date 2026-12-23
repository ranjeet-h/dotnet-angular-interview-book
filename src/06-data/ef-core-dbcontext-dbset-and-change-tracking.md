# EF Core: DbContext, DbSet and change tracking

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An Angular form sends an updated customer to your API. You write `db.Customers.Update(customer)` and save. It works, but SQL Profiler shows that every column was updated, including `CreatedOn`, which the form never sent. Now `CreatedOn` is NULL in the database.

Another day, two parallel tasks use the same `DbContext` and the app throws "A second operation was started on this context instance". Both bugs come from not knowing how `DbContext` and change tracking work. This is one of the most asked EF Core topics.

## The idea in plain words

Think of the security guard in a housing society with a register. When a visitor enters, the guard writes their name and the time. When they leave, the guard notes it. At the end of the day, the society secretary reads the register and updates the records in one go.

- The guard is the **change tracker**.
- The register lines are the tracked entities and their states.
- Visitors who came in are "Added". Visitors who left are "Deleted". Residents who changed their flat are "Modified".
- The secretary updating the records at day end is `SaveChanges`.
- If someone walks in without the guard seeing them, the register knows nothing. That is a "Detached" entity.

A **DbContext** is a class that represents one session with the database. It runs queries and saves changes. A **DbSet** is a property on the context that stands for one table, such as `DbSet<Order> Orders`. **Change tracking** means the context remembers the entities it loaded and what changed, so `SaveChanges` knows which SQL to send.

## How it works

1. **You query.** `db.Orders.Where(...).ToList()` runs SQL. By default, the context starts **tracking** each entity it returns.
2. **EF takes a snapshot.** For each tracked entity, EF stores a copy of its original property values.
3. **You change objects.** You set properties, add new entities, or remove some. These are normal C# changes. EF does not see them yet.
4. **EF detects changes.** `SaveChanges` calls `DetectChanges`. It compares each tracked entity with its snapshot and marks changed ones as Modified. Only changed properties are marked.
5. **EF writes SQL.** Added becomes INSERT, Modified becomes UPDATE of changed columns, Deleted becomes DELETE. EF sends them in batches inside one transaction.
6. **EF updates the tracker.** New identity values, like the new `Id`, are copied back into your objects. All saved entities become Unchanged.

Every tracked entity has one **entity state**:

| State | Meaning | What `SaveChanges` does |
| --- | --- | --- |
| Added | New, not in the database yet | INSERT |
| Unchanged | Loaded, nothing changed | Nothing |
| Modified | Loaded, one or more properties changed | UPDATE of changed columns |
| Deleted | Marked for removal | DELETE |
| Detached | Not tracked by this context | Nothing; EF does not know it |

```mermaid
stateDiagram-v2
    [*] --> Detached
    Detached --> Added: Add()
    Detached --> Unchanged: query or Attach()
    Unchanged --> Modified: property changed
    Unchanged --> Deleted: Remove()
    Added --> Unchanged: SaveChanges
    Modified --> Unchanged: SaveChanges
    Deleted --> Detached: SaveChanges
```

What each `DbSet` method does to state:

- `Add(entity)`: marks it Added, and any new related entities too.
- `Attach(entity)`: marks it Unchanged. EF assumes it already exists in the database.
- `Update(entity)`: marks it Modified, with **every** property marked changed.
- `Remove(entity)`: marks it Deleted. If it was Added and never saved, it becomes Detached.
- `Find(id)`: looks in the tracker first. It goes to the database only if the entity is not tracked.

Inside one context, a tracked query returns **one object per primary key**. If two queries return customer 5, you get the same C# object both times. This is called **identity resolution**.

## Code you would write at work

**The context and its registration.** For ASP.NET Core 6 and later:

```csharp
public class ShopContext : DbContext
{
    // DI passes options in, so tests can use another database
    public ShopContext(DbContextOptions<ShopContext> options) : base(options) { }

    public DbSet<Customer> Customers => Set<Customer>();
    public DbSet<Order> Orders => Set<Order>();
}

// Program.cs: scoped by default, one context per HTTP request
builder.Services.AddDbContext<ShopContext>(o =>
    o.UseSqlServer(builder.Configuration.GetConnectionString("Shop")));
```

**The safe update for an API.** Load first, copy only the fields the form may change, then save:

```csharp
public async Task<bool> UpdateCustomerAsync(int id, CustomerUpdateDto dto)
{
    var customer = await _db.Customers.FindAsync(id); // tracked, snapshot taken
    if (customer == null) return false;

    customer.Name = dto.Name;   // only these two are marked Modified
    customer.Phone = dto.Phone; // CreatedOn is untouched

    await _db.SaveChangesAsync(); // UPDATE Customers SET Name = @p0, Phone = @p1 WHERE Id = @p2
    return true;
}
```

**Set audit columns in one place.** Override `SaveChangesAsync` and look at the tracker:

```csharp
public override Task<int> SaveChangesAsync(CancellationToken ct = default)
{
    var now = DateTime.UtcNow;
    foreach (var entry in ChangeTracker.Entries<IAuditable>())
    {
        if (entry.State == EntityState.Added) entry.Entity.CreatedOn = now;
        if (entry.State == EntityState.Modified)
        {
            entry.Entity.ModifiedOn = now;
            entry.Property(e => e.CreatedOn).IsModified = false; // never overwrite it
        }
    }
    return base.SaveChangesAsync(ct);
}
```

**See what the tracker holds while you debug.** EF Core 5 and later:

```csharp
_db.ChangeTracker.DetectChanges();
Console.WriteLine(_db.ChangeTracker.DebugView.LongView); // every entity, its state and changed values
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| EF6 on .NET Framework 4.x | `DbContext` with `DbSet`. Same five states. `context.Entry(e).State = EntityState.Modified` marks all columns. No `Update` method on `DbSet`. | "In EF6 we set Entry().State to Modified. EF Core added DbSet.Update." |
| EF Core 1.0 to 2.x | `DbContextOptions` through DI. `Update`, `Attach` and `TrackGraph`. `AddDbContextPool` from 2.0. | "Pooling reuses context objects to save set-up time." |
| EF Core 3.0 and 3.1 | Queries that cannot become SQL throw instead of running in memory. Cascade deletes happen at once when you remove a parent, not at save. | "3.0 had breaking changes in queries and tracking." |
| EF Core 5 | `ChangeTracker.DebugView`, `ChangeTracker.Clear()`, `AsNoTrackingWithIdentityResolution`, `AddDbContextFactory`, `SaveChanges` interceptors. | "Clear() resets the tracker without a new context." |
| EF Core 6 to 10 and later | Same tracking model. EF Core 7 added `ExecuteUpdate` and `ExecuteDelete`, which skip the tracker. Newer versions keep improving speed. | "For bulk changes I use ExecuteUpdate, which does not load entities." |

## Interview questions

### Q1. What is DbContext, and what is its lifetime in a web app?

**Say this first:** `DbContext` is one session with the database. It runs queries, tracks changes and saves them in a transaction. In ASP.NET Core it is registered as scoped, so each HTTP request gets its own context. It is not thread-safe, so it must never be shared across requests or parallel tasks.

<details>
<summary>Deeper answer</summary>

Why scoped is right:

- A singleton would track every entity forever and fail under parallel requests.
- A transient would give different repositories different contexts. Then one `SaveChanges` would not save the other's changes.
- Scoped gives one unit of work per request.

For background jobs, create a scope with `IServiceScopeFactory`, or use `IDbContextFactory<T>` from `AddDbContextFactory` (EF Core 5 and later). For high traffic, `AddDbContextPool` reuses context objects. It resets them between requests.

More on lifetimes: [Dependency injection and service lifetimes](../05-aspnet-core/dependency-injection.md).

</details>

**Follow-ups:**
- What does `AddDbContextPool` do, and what is its limit?
- How do you use a `DbContext` in a `BackgroundService`?

**Avoid saying:** "Make DbContext a singleton to reuse the connection." Connection pooling already reuses connections.

### Q2. What are the entity states in EF Core?

**Say this first:** There are five: Added, Unchanged, Modified, Deleted and Detached. `SaveChanges` turns Added into INSERT, Modified into UPDATE and Deleted into DELETE. Unchanged and Detached entities produce no SQL.

<details>
<summary>Deeper answer</summary>

You can read and set the state:

```csharp
var state = _db.Entry(order).State;        // for example, Modified
_db.Entry(order).State = EntityState.Deleted;
```

After a successful save, Added and Modified become Unchanged, and Deleted become Detached. A new entity's generated key, such as an identity `Id`, is filled in after the save.

</details>

**Follow-ups:**
- What happens if you call `Remove` on an Added entity?
- How do you check which properties are modified? (`Entry(e).Property(p => p.Name).IsModified`)

**Avoid saying:** "Detached means deleted." Detached only means this context does not track the entity.

### Q3. How does change tracking work? What is DetectChanges?

**Say this first:** When EF loads an entity, it stores a snapshot of the original values. `DetectChanges` compares the current values with that snapshot and marks changed properties as modified. `SaveChanges` calls it for you, so only changed columns are written.

<details>
<summary>Deeper answer</summary>

`DetectChanges` also runs on calls like `ChangeTracker.Entries()` and `Entry()`. With thousands of tracked entities, it gets slow, because it checks every one. For a big import loop, you can turn off `ChangeTracker.AutoDetectChangesEnabled` and call `DetectChanges` once before saving.

The snapshot approach is the default. EF Core can also use **notification entities**, which implement `INotifyPropertyChanged` and tell EF about each change. Few teams use this.

</details>

**Follow-ups:**
- Why is a loop of `Add` and `SaveChanges` slow?
- What is the cost of tracking for read-only queries?

**Avoid saying:** "EF updates all columns on save." It updates only changed columns. The exception is `Update()` or setting the state to Modified.

### Q4. What is the difference between Add, Attach, Update and Remove?

**Say this first:** `Add` marks an entity as new, so it is inserted. `Attach` starts tracking it as Unchanged, so nothing is sent unless you change it. `Update` marks every property as modified, so all columns are updated. `Remove` marks it as Deleted.

<details>
<summary>Deeper answer</summary>

`Update` and `Attach` look at the key. In EF Core, a key can have its default value, such as 0 for an identity column. Then the entity is treated as new and marked Added.

When to use which in an API:

- **Create:** `Add`.
- **Update from a DTO:** load the entity, copy the allowed fields, save. Only changed columns are written.
- **Update with no extra query, when you have all fields:** `Update`. Every column is written.
- **Change one column with no load:** `Attach`, then set `IsModified = true` on that property. Or use `ExecuteUpdate` in EF Core 7 and later.

```csharp
var order = new Order { Id = id, Status = "Cancelled" };
_db.Attach(order);                                    // Unchanged
_db.Entry(order).Property(o => o.Status).IsModified = true; // only Status
await _db.SaveChangesAsync();
```

</details>

**Follow-ups:**
- What is `TrackGraph` for?
- Why can `Update` overwrite data with NULL?

**Avoid saying:** "Update is always the right way to save an edited object." It writes every column, including ones the client never sent.

### Q5. Why do you get "A second operation was started on this context instance"?

**Say this first:** `DbContext` is not thread-safe. This error means two operations ran on the same context at the same time. Usually someone forgot an `await`, or used `Task.WhenAll` or `Parallel.ForEach` with one context. The fix is to await each call, or give each parallel task its own context.

<details>
<summary>Deeper answer</summary>

```csharp
// Wrong: two queries on one context at the same time
var t1 = _db.Orders.CountAsync();
var t2 = _db.Customers.CountAsync();
await Task.WhenAll(t1, t2);

// Right: one after another
var orders = await _db.Orders.CountAsync();
var customers = await _db.Customers.CountAsync();
```

If you really need parallel queries, create one context per task with `IDbContextFactory<T>`. Also check for a singleton that holds a scoped context, and for `async void` methods.

</details>

**Follow-ups:**
- How would a singleton cause this error?
- When would you use `IDbContextFactory`?

**Avoid saying:** "Add a lock around the context." It hides the design problem and slows every request.

### Q6. What is identity resolution in EF Core?

**Say this first:** Within one context, a tracked query returns only one object for each primary key. If two queries return the same customer, you get the same C# object. This keeps data consistent, because there is only one copy to change.

<details>
<summary>Deeper answer</summary>

This is the **identity map** pattern. It also explains a common error. The message starts: "The instance of entity type 'Customer' cannot be tracked". It says another instance with the same key is already tracked. It happens when you `Attach` or `Update` a new object while another object with the same key is already tracked. The fix is to update the tracked object, or to detach the old one.

`AsNoTracking()` queries skip identity resolution. They return a new object per row, even for the same key. `AsNoTrackingWithIdentityResolution()` (EF Core 5 and later) does not track, but still returns one object per key within that query.

</details>

**Follow-ups:**
- How do you fix "another instance with the same key value is already being tracked"?
- What does `ChangeTracker.Clear()` do?

**Avoid saying:** "Each query always returns new objects." That is true only for no-tracking queries.

### Q7. What is the difference between DbSet.Find and FirstOrDefault?

**Say this first:** `Find` looks up an entity by primary key. It checks the change tracker first and goes to the database only if the entity is not already tracked. `FirstOrDefault` always runs a SQL query, and it can filter on any column.

<details>
<summary>Deeper answer</summary>

- `Find` is fast when the entity is already loaded in this context.
- `Find` can return an entity that is Added but not yet saved.
- `Find` cannot use `Include` or `AsNoTracking`. Use `FirstOrDefault` or `SingleOrDefault` for that.
- `SingleOrDefault` throws if more than one row matches. It checks that the key is unique.

</details>

**Follow-ups:**
- When would `Find` return data that is not in the database yet?

**Avoid saying:** "They are the same." `Find` uses the tracker first.

### Q8. How does SaveChanges handle transactions?

**Say this first:** By default, `SaveChanges` runs all its commands inside one database transaction. If any command fails, everything rolls back. To group several `SaveChanges` calls, or EF and raw SQL, I start a transaction with `Database.BeginTransaction()`.

<details>
<summary>Deeper answer</summary>

```csharp
await using var tx = await _db.Database.BeginTransactionAsync();
_db.Orders.Add(order);
await _db.SaveChangesAsync();                 // gets order.Id
await _db.Database.ExecuteSqlAsync($"EXEC dbo.ReserveStock {order.Id}");
await tx.CommitAsync();                       // both or neither
```

On Azure SQL, turn on retries with `UseSqlServer(conn, o => o.EnableRetryOnFailure())`. With retries on, wrap a manual transaction in `_db.Database.CreateExecutionStrategy().ExecuteAsync(...)`. Otherwise EF throws, because it cannot safely retry half a transaction.

</details>

**Follow-ups:**
- What is an execution strategy?
- How do EF Core and Dapper share one transaction?

**Avoid saying:** "Each INSERT runs in its own transaction." One `SaveChanges` is one transaction.

### Q9. What are global query filters in EF Core?

**Say this first:** A global query filter is a `Where` condition that EF adds to every query for one entity. Teams use it for soft delete and for multi-tenant data. `IgnoreQueryFilters()` turns it off for one query.

<details>
<summary>Deeper answer</summary>

```csharp
// In OnModelCreating. _tenantId is a field on this DbContext.
modelBuilder.Entity<Customer>()
    .HasQueryFilter(c => !c.IsDeleted && c.TenantId == _tenantId);

// An admin screen that must see deleted rows too
var all = await _db.Customers.IgnoreQueryFilters().ToListAsync();
```

EF reads the field value from the current context each time. So each request filters by its own tenant.

Watch two things:

- A filter on a parent can hide child rows that use a required navigation to it.
- `IgnoreQueryFilters()` also removes the tenant check. EF Core 10 adds named filters, so you can turn off only one.

EF6 has no built-in query filters.

</details>

**Follow-ups:**
- How do you implement soft delete? (Set `IsDeleted` in `SaveChanges`, and filter it out with a query filter.)

**Avoid saying:** "A query filter is enough security." Raw SQL outside the `DbSet` and `IgnoreQueryFilters()` can skip it.

## Mistakes in real projects

1. **`Update(dto)` straight from the API body.** All columns are written, so missing fields become NULL or 0. Fix: load the entity and copy the allowed fields.
2. **One context shared across threads.** It throws or corrupts data. Fix: scoped lifetime, `await` every call, and `IDbContextFactory` for parallel work.
3. **A long-lived context in a batch job.** It tracks 500,000 entities and gets slower each loop. Fix: save in chunks and call `ChangeTracker.Clear()`, or use a new context per chunk.
4. **Tracking queries for read-only screens.** The tracker uses memory for nothing. Fix: `AsNoTracking()` for reads.
5. **Calling `SaveChanges` inside a loop.** One round trip per row. Fix: add all entities, then save once. EF batches the commands.

## Compare with

| | Tracked query | `AsNoTracking()` query |
| --- | --- | --- |
| Snapshot kept | Yes | No |
| Changes saved by `SaveChanges` | Yes | No; you must attach first |
| One object per key | Yes | No (unless `AsNoTrackingWithIdentityResolution`) |
| Speed and memory | Slower, more memory | Faster, less memory |
| Use for | Load, change, save | Lists, reports, API reads |

## Where I used this

- Did you ever see columns overwritten with NULL after an update? Was `Update()` or `State = Modified` the cause?
- Where in your project do you set `CreatedBy` and `ModifiedOn`? In `SaveChanges`, in each service, or in SQL triggers?
- Did you ever get the "second operation" error? What was the real cause?
- In your EF6 app, how do you update an entity that comes from a form?

## Remember this

- `DbContext` = one unit of work. Scoped per request. Not thread-safe.
- Five states: Added, Unchanged, Modified, Deleted, Detached.
- EF keeps a snapshot and `DetectChanges` compares with it. Only changed columns are updated.
- `Update()` marks all columns modified. For APIs, load then copy allowed fields.
- One `SaveChanges` = one transaction. `Find` checks the tracker before the database.
