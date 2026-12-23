# EF6 to EF Core

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your .NET Framework 4.6.1 app uses Entity Framework 6 with SQL Server. Some parts use an EDMX file made from the database. Other parts use Code First with migrations. Now the app is moving to modern .NET.

EF6 still gets fixes, but no new features. EF Core is where all new work happens: faster queries, bulk updates, JSON columns and better SQL. But EF Core is not EF7 of the same code. It is a rewrite, so some EF6 habits break. Interviewers ask this to see if you know those breaks before they hit production.

## The idea in plain words

Think of moving from a manual car to an automatic car of a new model. You still drive on the same roads to the same places. The roads are your SQL Server tables. But the controls are a little different. Some old habits, like pressing the clutch, now do nothing or do the wrong thing.

- Same roads: your database, tables and most LINQ queries.
- Different controls: `DbModelBuilder` becomes `ModelBuilder`, `Include` paths change, raw SQL methods change.
- Old habits that hurt: expecting lazy loading, expecting EDMX, expecting EF to run any C# inside a query.

**Moving from EF6 to EF Core** means you keep your entities and database. You rewrite the `DbContext` setup, the mapping and some queries for EF Core, and you start a new migrations history.

## How it works

1. **Decide the order.** You can move the web app to ASP.NET Core first and keep EF6 for a while. EF 6.3 and later run on modern .NET. Then move to EF Core later as a separate step. This keeps each change small.
2. **Get the model into code.** If you use EDMX (Database First), EF Core cannot read it. Run **scaffolding**, which reads the database and writes entity classes and a `DbContext` for you.
3. **Rewrite the `DbContext`.** It now takes `DbContextOptions` in its constructor and gets registered with `AddDbContext`. Mapping moves from `DbModelBuilder` to `ModelBuilder` in `OnModelCreating`.
4. **Fix loading.** EF Core does not lazy load by default. Add `Include` and `ThenInclude` where code reads related data.
5. **Fix queries.** Some EF6 query helpers, like `DbFunctions.TruncateTime`, do not exist in EF Core. Some complex `GroupBy` queries also translate differently. EF Core throws at run time when it cannot turn a query into SQL, so run every query in tests.
6. **Start a new migrations history.** EF Core cannot use EF6 migrations. Create a **baseline migration** that matches the current database, and do not let it change anything.
7. **Compare the SQL.** Turn on logging and check the SQL for important screens. EF Core often writes different, and usually better, SQL.

```mermaid
flowchart TD
    A[.NET Framework app + EF6] --> B[Move web app to ASP.NET Core, keep EF6 6.3+]
    B --> C[Scaffold or rewrite DbContext for EF Core]
    C --> D[Fix Include, raw SQL and untranslatable queries]
    D --> E[Add baseline migration for the existing SQL Server database]
    E --> F[Run tests and compare SQL, then release]
```

What each EF6 piece becomes:

| EF6 | EF Core |
| --- | --- |
| EDMX (Database First, Model First) | Scaffolding with `Scaffold-DbContext` or `dotnet ef dbcontext scaffold` |
| `DbModelBuilder` | `ModelBuilder` |
| Connection string name in `web.config` | `DbContextOptions` from `appsettings.json` through DI |
| Lazy loading on by default (virtual properties) | Off by default; opt in with the Proxies package |
| `Include(c => c.Orders.Select(o => o.Lines))` | `Include(c => c.Orders).ThenInclude(o => o.Lines)` |
| `Database.SqlQuery<T>`, `DbSet.SqlQuery` | `FromSql`, `FromSqlRaw`, `Database.SqlQuery<T>` (EF Core 8 for unmapped types) |
| `Database.ExecuteSqlCommand` | `ExecuteSql`, `ExecuteSqlRaw` |
| `__MigrationHistory` table | `__EFMigrationsHistory` table |
| Automatic migrations | Not supported. Every change is an explicit migration. |
| Database initializers (`DropCreateDatabaseIfModelChanges`) | `Database.Migrate()` or `EnsureCreated()` |
| `[ComplexType]` | Owned types, and complex types in EF Core 8 and later |
| `DbGeography`, `DbGeometry` | NetTopologySuite types |
| `SqlAzureExecutionStrategy` | `EnableRetryOnFailure()` |

## Code you would write at work

**The `DbContext` in EF6.** It reads a named connection string from `web.config`:

```csharp
// EF6 on .NET Framework 4.x
public class ShopContext : DbContext
{
    public ShopContext() : base("name=ShopDb") { } // looks in <connectionStrings>

    public DbSet<Order> Orders { get; set; }

    protected override void OnModelCreating(DbModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Order>().Property(o => o.Total).HasPrecision(18, 2);
    }
}
```

**The same context in EF Core.** DI passes the options in, so tests can pass other options:

```csharp
// EF Core 5 and later
public class ShopContext : DbContext
{
    public ShopContext(DbContextOptions<ShopContext> options) : base(options) { }

    public DbSet<Order> Orders => Set<Order>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Order>().Property(o => o.Total).HasPrecision(18, 2);
    }
}

// Program.cs. EnableRetryOnFailure retries short network faults, common with Azure SQL.
builder.Services.AddDbContext<ShopContext>(o =>
    o.UseSqlServer(builder.Configuration.GetConnectionString("ShopDb"),
                   sql => sql.EnableRetryOnFailure()));
```

**Loading related data.** EF6 code often relied on lazy loading. In EF Core you load it on purpose:

```csharp
// EF6: Lines were loaded later, one query per order (the N+1 problem)
var orders = db.Orders.Where(o => o.CustomerId == id).ToList();
var count = orders.Sum(o => o.Lines.Count); // lazy loading fires here

// EF Core: say what you need up front
var orders = await db.Orders
    .Where(o => o.CustomerId == id)
    .Include(o => o.Lines)
        .ThenInclude(l => l.Product)
    .AsNoTracking()          // read-only screen, so skip change tracking
    .ToListAsync();
```

**Raw SQL.** EF Core turns the interpolated values into SQL parameters, so this is safe from SQL injection:

```csharp
// EF6
var list = db.Orders.SqlQuery("SELECT * FROM dbo.Orders WHERE CustomerId = @p0", customerId).ToList();

// EF Core 7 and later. Each {value} becomes a parameter, not text.
var list = await db.Orders
    .FromSql($"SELECT * FROM dbo.Orders WHERE CustomerId = {customerId}")
    .ToListAsync();
```

**Bulk update without loading rows.** EF6 had no built-in way. EF Core 7 added `ExecuteUpdate` and `ExecuteDelete`:

```csharp
// EF Core 7 and later: sends one UPDATE statement to SQL Server
var expired = await db.Orders
    .Where(o => o.Status == OrderStatus.Pending && o.CreatedOn < cutoff)
    .ExecuteUpdateAsync(s => s.SetProperty(o => o.Status, OrderStatus.Expired));
// It skips the change tracker, so entities already loaded in this context are not updated.
```

**Baseline migration for an existing database.** You want EF Core to record the current schema without trying to create it again:

```powershell
# Package Manager Console, EF Core
Scaffold-DbContext "Name=ConnectionStrings:ShopDb" Microsoft.EntityFrameworkCore.SqlServer -OutputDir Models
Add-Migration Baseline
# Now open the Baseline migration and delete the code inside Up() and Down().
Update-Database   # writes "Baseline" into __EFMigrationsHistory, changes no tables
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| EF 4 and EF 5 on .NET Framework | `ObjectContext` and EDMX first. `DbContext` and Code First came in EF 4.1. | "Older apps may still have ObjectContext code." |
| EF6 on .NET Framework 4.x | Mature ORM. EDMX or Code First, lazy loading, migrations, interceptors. Now in maintenance mode. | "Our app uses EF6 with Code First migrations on SQL Server." |
| EF 6.3 and later | Also runs on .NET Core 3.0 and later. Lets you move the web app first and EF later. | "We can run EF6 on modern .NET as a bridge." |
| EF Core 1.x and 2.x | New code base. Missing features like many-to-many without a join class. Ran some LINQ in memory without warning. | "Early EF Core had gaps, so many teams waited." |
| EF Core 3.x | Rewrote LINQ translation. Throws if a query cannot be translated, instead of running it on the client. Uses Microsoft.Data.SqlClient. | "3.0 made queries predictable. No more silent client evaluation." |
| EF Core 5 and 6 | 5: many-to-many, table-per-type, filtered include, split queries. 6: SQL Server temporal tables, compiled models, `[Precision]`. | "From 5 on, EF Core covers almost everything EF6 did." |
| EF Core 7 and 8 | 7: `ExecuteUpdate`, `ExecuteDelete`, JSON columns, table-per-concrete-type, stored procedure mapping for saves. 8: complex types, primitive collections, raw SQL for unmapped types. | "Bulk updates and JSON columns are built in now." |
| EF Core 9, 10 and later | Smaller yearly changes. The upgrade between these is usually easy. | "Once on EF Core, I read the breaking changes page for each new version." |

## Interview questions

### Q1. What are the main differences between EF6 and EF Core?

**Say this first:** EF Core is a lightweight rewrite that runs on modern .NET and is faster. It has no EDMX, lazy loading is off by default, and some EF6 query helpers are gone. It also adds new features like bulk updates, global query filters and JSON columns.

<details>
<summary>Deeper answer</summary>

Key points:

- **Model:** EF6 supports EDMX. EF Core is code only; you scaffold from the database.
- **Loading:** EF6 lazy loads `virtual` properties by default. EF Core needs `Include`, or the Proxies package for lazy loading.
- **Queries:** EF Core translates LINQ to SQL or throws, like EF6. EF Core 1 and 2 ran some parts in memory without a warning. EF Core 3.0 stopped that.
- **Query helpers:** EF6 `DbFunctions` and `SqlFunctions` are gone. EF Core has `EF.Functions`, like `EF.Functions.Like`.
- **Migrations:** EF Core has no automatic migrations. It keeps a model snapshot file in the project.
- **New in EF Core:** global query filters, shadow properties, `ExecuteUpdate`, split queries, DbContext pooling, compiled models.
- **Providers:** EF Core supports SQL Server, PostgreSQL, SQLite, Cosmos DB and an in-memory provider.

</details>

**Follow-ups:**
- What is a global query filter? (A `Where` added to every query, used for soft delete or multi-tenant data.)
- What is a shadow property?

**Avoid saying:** "EF Core is EF7, just an upgrade." It is a new code base with different behaviour.

### Q2. How would you migrate from EF6 to EF Core?

**Say this first:** I move in two steps. First, I move the web app to ASP.NET Core and keep EF6, because EF 6.3 and later run on modern .NET. Then I move the data layer to EF Core, one area at a time if needed. I add a baseline migration and test every query against SQL Server.

<details>
<summary>Deeper answer</summary>

Steps:

1. Put the data access behind repositories or services, so the rest of the app does not see EF types.
2. Scaffold or hand-write the EF Core `DbContext`. Copy the Fluent API mapping and fix the names.
3. Replace lazy loading with `Include`, or turn on lazy loading proxies for now.
4. Fix raw SQL calls and queries that EF Core cannot translate.
5. Add a baseline migration with an empty `Up()`. Run `Update-Database` once on each environment.
6. Run integration tests against a real SQL Server, not the in-memory provider.
7. Compare the SQL of slow screens with SQL Server Profiler, Extended Events or EF Core logging.

Two contexts can live side by side for a while, one EF6 and one EF Core. Keep each table owned by one of them to avoid confusion.

</details>

**Follow-ups:**
- Why not test with the in-memory provider? (It does not behave like SQL Server. For example, it has no real transactions or SQL translation.)
- How do you handle stored procedures?

**Avoid saying:** "Change the NuGet package and fix compile errors." It compiles, then fails at run time on loading and queries.

### Q3. Our app used EDMX Database First. What do we do in EF Core?

**Say this first:** EF Core does not support EDMX. We use scaffolding, `Scaffold-DbContext` or `dotnet ef dbcontext scaffold`, to create entity classes and a `DbContext` from the SQL Server database. After that, we either re-scaffold when the database changes, or switch to Code First migrations.

<details>
<summary>Deeper answer</summary>

Tips:

- Use `-Tables` or `--table` to scaffold only the tables you need.
- Put custom code in **partial classes**, so re-scaffolding does not overwrite it.
- Use `-DataAnnotations` if you prefer attributes over Fluent API.
- Stored procedure imports from EDMX do not come across. Call them with `FromSql` or `Database.SqlQuery<T>`.

</details>

**Follow-ups:**
- Database First or Code First: which do you prefer, and why?
- How do you keep scaffolded code and your changes apart?

**Avoid saying:** "We can open the EDMX in EF Core." There is no designer or EDMX support.

### Q4. After the move, navigation properties are null. Why?

**Say this first:** EF Core does not lazy load by default. In EF6, a `virtual` navigation property loaded itself when you touched it. In EF Core, you must load it with `Include`, or turn on lazy loading proxies.

<details>
<summary>Deeper answer</summary>

Three ways to load related data in EF Core:

- **Eager loading:** `Include` and `ThenInclude`. Best in most cases.
- **Explicit loading:** `await db.Entry(order).Collection(o => o.Lines).LoadAsync();`
- **Lazy loading:** install `Microsoft.EntityFrameworkCore.Proxies` and call `UseLazyLoadingProxies()`. Navigation properties must be `virtual`.

I prefer `Include`, or a `Select` into a DTO. Lazy loading causes the **N+1 problem**: one query for the list, then one more query for each row.

</details>

**Follow-ups:**
- What is the N+1 problem, and how do you find it?
- What is `AsSplitQuery`? (It loads each `Include` in its own SQL query, to avoid huge joins.)

**Avoid saying:** "EF Core does not support lazy loading." It does, through the Proxies package, since EF Core 2.1.

### Q5. A query worked before the move but throws in EF Core. Why?

**Say this first:** EF Core could not turn part of the query into SQL. After an EF6 move, the usual cause is an EF6-only helper like `DbFunctions.TruncateTime`, or a complex `GroupBy`. I fix it by using what EF Core can translate, or by moving that part after `ToListAsync()`.

<details>
<summary>Deeper answer</summary>

```csharp
// EF6 only. DbFunctions does not exist in EF Core.
var oldWay = db.Orders.Where(o => DbFunctions.TruncateTime(o.CreatedOn) == date).ToList();

// EF Core: .Date becomes CONVERT(date, ...) on SQL Server
var newWay = db.Orders.Where(o => o.CreatedOn.Date == date).ToList();
```

A call to your own C# method inside `Where` also throws, in EF6 and in EF Core 3.0 and later. EF Core 1 and 2 ran it in memory without a warning. So code that came from EF Core 2 can break too.

```csharp
// Throws: EF cannot turn IsVip(c) into SQL
var broken = db.Customers.Where(c => IsVip(c)).ToList();

// Fix 1: write the rule in a form EF can translate
var fix1 = db.Customers.Where(c => c.TotalSpent > 100000).ToList();

// Fix 2: filter on the server first, then run C# in memory on a small set
var fix2 = db.Customers.Where(c => c.City == city).AsEnumerable().Where(IsVip).ToList();
```

EF Core still runs C# in the **last** `Select`, because that is safe. For example, `Select(c => FormatName(c))` works.

Other common causes are string methods with options EF cannot map, like `string.Equals` with a `StringComparison`.

</details>

**Follow-ups:**
- What is the difference between `IQueryable` and `IEnumerable` here?
- How do you see the SQL EF Core sends? (`ToQueryString()`, or logging with `LogTo`.)

**Avoid saying:** "Call ToList() at the start and filter in memory." That loads the whole table.

### Q6. How do you handle existing EF6 migrations and the live database?

**Say this first:** EF Core cannot run EF6 migrations. So I create a baseline migration from the current model and empty its `Up()` method. When I run it, EF Core only writes a row into `__EFMigrationsHistory`. Every change after that is a normal EF Core migration.

<details>
<summary>Deeper answer</summary>

- First make sure the EF Core model matches the live schema exactly. Run `Add-Migration Check` after the baseline. If it is not empty, the model and database differ.
- The old `__MigrationHistory` table can stay. EF Core ignores it.
- For production, do not call `Database.Migrate()` at app start on many servers at once. Create a SQL script with `Script-Migration` or a migration bundle, and run it from the Azure DevOps release pipeline.
- Keep the scripts **idempotent**, which means safe to run twice. Use `Script-Migration -Idempotent`.

</details>

**Follow-ups:**
- What is a migration bundle? (A small exe that applies migrations, made with `dotnet ef migrations bundle`.)
- How do you roll back a migration?

**Avoid saying:** "Let EF Core create the database again." That would drop live data or fail.

### Q7. After upgrading, the app cannot connect to SQL Server. The error is about a certificate. Why?

**Say this first:** EF Core 3.0 and later use the `Microsoft.Data.SqlClient` driver. Version 4.0 of that driver made `Encrypt=True` the default. EF Core 7 and later ship with a driver that has this default. If the server certificate is not trusted, the connection fails.

<details>
<summary>Deeper answer</summary>

Fixes, from best to quick:

1. Install a trusted certificate on the SQL Server. Azure SQL already has one, so it works.
2. For a local or dev server only, add `TrustServerCertificate=True` to the connection string.
3. As a last choice, set `Encrypt=False`. This sends data without encryption.

The error message usually says, "The certificate chain was issued by an authority that is not trusted."

</details>

**Follow-ups:**
- What is the difference between `System.Data.SqlClient` and `Microsoft.Data.SqlClient`?
- How do you connect to Azure SQL without a password? (Managed identity, with `Authentication=Active Directory Default` in newer drivers.)

**Avoid saying:** "Always set Encrypt=False." It turns off encryption in production too.

### Q8. Which EF Core features would you use after the move?

**Say this first:** `AsNoTracking` for read screens, `ExecuteUpdate` and `ExecuteDelete` for bulk changes, and global query filters for soft delete. For high traffic, DbContext pooling and compiled queries. I also log slow SQL in Application Insights.

<details>
<summary>Deeper answer</summary>

```csharp
// Global query filter: every query skips soft-deleted rows
modelBuilder.Entity<Order>().HasQueryFilter(o => !o.IsDeleted);

// Turn it off for one admin query
var all = await db.Orders.IgnoreQueryFilters().ToListAsync();
```

- **DbContext pooling** (`AddDbContextPool`) reuses context objects, so there is less setup per request.
- **Split queries** (`AsSplitQuery`) help when many `Include` calls make one huge join.
- **Temporal tables** (EF Core 6 and later) read SQL Server history tables with `TemporalAsOf`.
- **JSON columns** (EF Core 7 and later) map an owned type to a JSON column with `ToJson()`.

</details>

**Follow-ups:**
- When is `AsNoTracking` wrong? (When you plan to change and save the entities.)
- What are the risks of `ExecuteUpdate`? (It skips the change tracker and `SaveChanges` logic, like audit code in an override.)

**Avoid saying:** "EF Core is always faster, so we do not need to check." Bad queries are slow in any ORM.

## Mistakes in real projects

1. **Missing `Include` after the move.** Pages show empty lists or throw null errors. Fix: search for every navigation property use and load it on purpose.
2. **Testing only with the in-memory provider.** Queries pass in tests and fail on SQL Server. Fix: run integration tests on real SQL Server, for example in a container or a test database.
3. **Calling `Database.Migrate()` at startup on many Azure instances.** Two instances run the same migration at once. EF Core 9 added a database lock for this. Still, fix it by running migrations as a step in the Azure DevOps release.
4. **Changing the model before the baseline matches.** The first EF Core migration tries to recreate tables. Fix: check that a test migration right after the baseline is empty.
5. **A singleton or static `DbContext`, copied from old code.** It breaks under parallel requests. Fix: keep `DbContext` scoped, one per request.

## Compare with

| | EF6 | EF Core |
| --- | --- | --- |
| Runs on | .NET Framework 4.x; 6.3+ also on modern .NET | .NET Core and .NET 5 and later |
| New features | No, fixes only | Yes, every year |
| EDMX designer | Yes | No, scaffolding instead |
| Lazy loading | On by default | Opt in with Proxies |
| Untranslatable LINQ | Throws | Throws (since 3.0); a C# call in the last `Select` runs in memory |
| Bulk update or delete | Not built in | `ExecuteUpdate`, `ExecuteDelete` (7+) |
| Many-to-many without join class | Yes | Yes, since EF Core 5 |
| Global query filters | No | Yes |
| Databases | Mostly SQL Server | SQL Server, PostgreSQL, SQLite, Cosmos DB and more |

Related pages:

- [web.config to appsettings.json and options](web-config-to-appsettings-json-and-options.md)
- [Dependency injection and service lifetimes](../05-aspnet-core/dependency-injection.md)

## Where I used this

- Does your app use EDMX, Code First, or both? How many tables and migrations?
- Do you rely on lazy loading today? Which screens would need `Include`?
- Do you call stored procedures from EF6? How would you call them in EF Core?
- How are migrations run on your SQL Server today: by hand, at startup, or from Azure DevOps?

## Remember this

- EF Core is a rewrite, not EF6 version 7. No EDMX: use scaffolding.
- Lazy loading is off by default. Use `Include`, `ThenInclude` or a DTO `Select`.
- EF Core 3.0 and later throw on LINQ that cannot become SQL.
- Start EF Core migrations with an empty baseline migration on the existing database.
- EF 6.3+ runs on modern .NET, so you can move the web app first and EF later.
