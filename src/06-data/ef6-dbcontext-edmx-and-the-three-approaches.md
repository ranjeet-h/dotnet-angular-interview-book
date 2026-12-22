# EF6: DbContext, EDMX and the three approaches

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

You join a .NET Framework 4.6.1 project. In the data project you see a file called `ShopModel.edmx`, with a big diagram of tables. In another project there is no diagram, only C# classes and a `Migrations` folder. Both use Entity Framework 6.

Which one should you change when a new column is added? What happens if you edit the generated classes? Interviewers for .NET Framework roles ask about EF6 because most older enterprise apps still run on it. They want to know you can work safely in both styles.

## The idea in plain words

Think of building a house. There are three ways to start:

- **Database First:** the house is already built. An architect visits and draws the plan from the real house.
- **Model First:** you draw the plan first on paper. Then the builders build the house from your drawing.
- **Code First:** you write the plan as a list in words, not a drawing. The builders build from the list, and they can add rooms later from new lists.

In EF6:

- The real house is the SQL Server database.
- The drawing is the **EDMX** file, opened in the Visual Studio designer.
- The written list is your C# classes plus **Code First Migrations**.

**Entity Framework 6 (EF6)** is the ORM for .NET Framework. Your code talks to it through a **DbContext**, a class that represents one session with the database. The **three approaches** are three ways to create the mapping between classes and tables: Database First, Model First and Code First.

## How it works

1. **You create a context.** Your class inherits from `DbContext`. Each `DbSet<T>` property stands for one table, such as `DbSet<Order> Orders`.
2. **EF builds a model.** The model says which class maps to which table, column and key. It comes from the EDMX file or from your classes and setup code.
3. **You query with LINQ.** EF turns the LINQ into SQL using the model.
4. **EF tracks loaded objects.** `SaveChanges` writes inserts, updates and deletes in one transaction.

**What is inside an EDMX file.** An EDMX is one XML file with three parts:

| Part | Full name | What it describes |
| --- | --- | --- |
| CSDL | Conceptual schema definition language | Your entities and their properties, the C# side |
| SSDL | Store schema definition language | The tables and columns, the database side |
| MSL (also called C-S mapping) | Mapping specification language | Which entity maps to which table |

Visual Studio uses **T4 templates** (`.tt` files) to generate C# classes from the EDMX. T4 is a text template engine that writes code files. The generated classes are **partial**, so you can add code in a separate file.

**The three approaches compared:**

| Approach | You start with | Where the mapping lives | How changes flow |
| --- | --- | --- | --- |
| Database First | An existing database | EDMX, made from the database | Change the database, then "Update Model from Database" |
| Model First | An empty designer | EDMX, drawn by hand | Change the diagram, then "Generate Database from Model" |
| Code First | C# classes | Classes, attributes and `OnModelCreating` | Change classes, then add a migration |

There is a fourth path that people often mix up. **Code First from an existing database** reads the database once and writes Code First classes. After that, you work in Code First with migrations.

```mermaid
flowchart TD
    A{What do you have?} -->|A database that a DBA owns| B[Database First: EDMX]
    A -->|Nothing yet, want a diagram| C[Model First: EDMX]
    A -->|Nothing yet, want code| D[Code First + Migrations]
    A -->|A database, but want code| E[Code First from database, then migrations]
```

## Code you would write at work

**A Code First context in EF6.** It reads the connection string by name from `web.config`:

```csharp
// EF6 on .NET Framework 4.x
public class ShopContext : DbContext
{
    public ShopContext() : base("name=ShopDb") { } // <connectionStrings><add name="ShopDb" .../>

    public DbSet<Customer> Customers { get; set; }
    public DbSet<Order> Orders { get; set; }

    protected override void OnModelCreating(DbModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Order>().Property(o => o.Total).HasPrecision(18, 2);
        modelBuilder.Entity<Customer>().Property(c => c.Name).IsRequired().HasMaxLength(100);
    }
}
```

**Using the context in an MVC 5 controller.** Keep one context per request and dispose it:

```csharp
public class OrdersController : Controller
{
    private readonly ShopContext _db = new ShopContext(); // or inject it with Autofac

    public ActionResult Details(int id)
    {
        var order = _db.Orders.Include(o => o.Customer)   // lambda Include needs System.Data.Entity
                              .FirstOrDefault(o => o.Id == id);
        if (order == null) return HttpNotFound();
        return View(order);
    }

    protected override void Dispose(bool disposing)
    {
        if (disposing) _db.Dispose(); // releases the connection and tracked objects
        base.Dispose(disposing);
    }
}
```

**Code First Migrations in the Package Manager Console:**

```powershell
Enable-Migrations                  # once per project: creates the Migrations folder and Configuration.cs
Add-Migration AddOrderStatus       # compares classes with the last migration and writes a C# file
Update-Database                    # runs pending migrations on the database
Update-Database -Script            # makes a SQL script instead, for the DBA or the release pipeline
Update-Database -TargetMigration AddCustomers  # go back to an older migration
```

EF6 stores applied migrations in the `__MigrationHistory` table.

**A database initializer.** It decides what EF does when the context is first used:

```csharp
// Global.asax.cs, Application_Start
// Production: turn initializers off. Migrations or DBA scripts manage the schema.
Database.SetInitializer<ShopContext>(null);
```

**Calling a stored procedure in EF6:**

```csharp
var orders = _db.Database.SqlQuery<OrderSummary>(
    "EXEC dbo.GetOrdersByCustomer @CustomerId",
    new SqlParameter("@CustomerId", customerId)).ToList();
```

With EDMX, you can also add a **function import**. The designer then creates a C# method on the context that calls the procedure.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| EF 1 (.NET 3.5 SP1) and EF 4 (.NET 4.0) | `ObjectContext` and EDMX only. EF 4 added Model First, POCO support and lazy loading. | "Early EF was EDMX with ObjectContext." |
| EF 4.1 to 4.3 | `DbContext` API and Code First (4.1). Code First Migrations (4.3). | "DbContext is a simpler wrapper around ObjectContext." |
| EF 5 | Enum support and spatial types, on .NET 4.5. | "EF 5 added enums." |
| EF 6.0 to 6.2 (2013 onward) | Open source, shipped on NuGet, not inside .NET Framework. Async queries, `SaveChangesAsync`, interceptors, connection resiliency, stored procedure mapping in Code First. | "Our 4.6.1 app uses EF 6.x with async queries." |
| EF 6.3 and 6.4 | Also runs on .NET Core 3.0 and later. The EDMX designer still needs a .NET Framework project. | "We could move the web app to .NET Core first and keep EF6 for a while." |
| EF 6.5 | Adds a SQL Server provider built on `Microsoft.Data.SqlClient`. Fixes only. | "EF6 still gets fixes, but new features go to EF Core." |
| EF Core (all versions) | No EDMX, no Model First. Database First becomes **scaffolding** into code. | "In EF Core there is only code. Database First means scaffolding." |

## Interview questions

### Q1. What are the three approaches in Entity Framework, and when do you use each?

**Say this first:** Database First starts from an existing database and makes an EDMX model from it. Model First starts from a diagram in the designer and makes the database from it. Code First starts from C# classes and creates the database with migrations. I use Database First when a DBA owns the schema, and Code First for new apps.

<details>
<summary>Deeper answer</summary>

- **Database First:** best when the database already exists, is shared by many apps, or is managed by DBAs with their own scripts. You refresh the EDMX with "Update Model from Database".
- **Model First:** rarely used today. It is good for a quick visual design. Generating the database again from the model can drop data, so teams moved away from it.
- **Code First:** best for new apps where developers own the schema. The schema lives in source control as migrations. It is easy to review in pull requests and to run in an Azure DevOps pipeline.

Also say: EF Core has only code-based models. Database First in EF Core is scaffolding.

</details>

**Follow-ups:**
- Your project uses EDMX. How do you add a new column?
- Can you move from Database First to Code First?

**Avoid saying:** "Code First means there is no database at the start." Code First can also work with an existing database.

### Q2. What is DbContext, and what does it do?

**Say this first:** `DbContext` is the main class you use to work with the database in EF. It holds `DbSet` properties for tables, runs LINQ queries, tracks changes to loaded entities, and saves them with `SaveChanges`. It acts as a unit of work and a set of repositories.

<details>
<summary>Deeper answer</summary>

Main jobs:

- **Connection:** it opens and closes connections as needed.
- **Querying:** LINQ on a `DbSet` becomes SQL.
- **Change tracking:** it remembers original values. `Entry(entity).State` shows the state.
- **Saving:** `SaveChanges` writes all changes in one transaction.
- **Caching by key:** `Find(id)` looks in the tracked objects first, then the database.

It is not thread-safe. Create one per request or per unit of work and dispose it. Do not keep it in a static field.

</details>

**Follow-ups:**
- What is the difference between `DbContext` and `ObjectContext`?
- What is the right lifetime for a `DbContext` in a web app?

**Avoid saying:** "DbContext is the database connection." It uses connections, but it is much more, and it does not keep one open all the time.

### Q3. What is an EDMX file, and what is inside it?

**Say this first:** EDMX is the XML file used by Database First and Model First. It has three parts. The conceptual model (CSDL) describes entities. The storage model (SSDL) describes tables. The mapping (MSL) connects the two. Visual Studio shows it as a diagram and uses T4 templates to generate the C# classes.

<details>
<summary>Deeper answer</summary>

At build time, these three parts become embedded resources, or separate `.csdl`, `.ssdl` and `.msl` files. The connection string then has a special `metadata=res://*/...` part that points to them. That is why EDMX connection strings look different:

```xml
<add name="ShopEntities"
     connectionString="metadata=res://*/ShopModel.csdl|res://*/ShopModel.ssdl|res://*/ShopModel.msl;provider=System.Data.SqlClient;provider connection string=&quot;data source=.;initial catalog=Shop;integrated security=True;MultipleActiveResultSets=True&quot;"
     providerName="System.Data.EntityClient" />
```

Generated classes are partial. Never edit the generated `.cs` files, because "Update Model from Database" overwrites them. Put extra code in a separate partial class file.

</details>

**Follow-ups:**
- Why does an EDMX connection string have a `metadata` part?
- What happens to your changes in generated classes after you update the model?

**Avoid saying:** "EDMX is the database." It is only the mapping and model description.

### Q4. What is the difference between DbContext and ObjectContext?

**Say this first:** `ObjectContext` is the original EF API from EF 1 and EF 4. `DbContext` came in EF 4.1 as a simpler wrapper around it. `DbContext` has an easier API, supports Code First, and is what EF6 and EF Core use. You can still reach the `ObjectContext` from a `DbContext` in EF6 if you need it.

<details>
<summary>Deeper answer</summary>

In EF6 you get the inner `ObjectContext` like this:

```csharp
var objectContext = ((IObjectContextAdapter)_db).ObjectContext;
objectContext.CommandTimeout = 120; // one place where people still use it
```

`DbContext` gave simpler names: `DbSet<T>` instead of `ObjectSet<T>`, `Add` instead of `AddObject`, and `Entry(...)` for state. EF Core has only `DbContext`.

</details>

**Follow-ups:**
- How do you set a command timeout in EF6? (`Database.CommandTimeout` also works on `DbContext`)

**Avoid saying:** "ObjectContext is the EF Core version." It is the oldest API.

### Q5. What are database initializers in EF6?

**Say this first:** An initializer decides what Code First does with the database when the context is first used. The default is `CreateDatabaseIfNotExists`. Others are `DropCreateDatabaseIfModelChanges`, `DropCreateDatabaseAlways` and `MigrateDatabaseToLatestVersion`. In production, I turn it off with `SetInitializer(null)` and run migration scripts in the release pipeline.

<details>
<summary>Deeper answer</summary>

- **CreateDatabaseIfNotExists:** makes the database if it is missing. It throws if the model and database do not match.
- **DropCreateDatabaseIfModelChanges:** drops and recreates when the model changes. All data is lost. Only for local development.
- **DropCreateDatabaseAlways:** drops on every start. Good for some integration tests.
- **MigrateDatabaseToLatestVersion:** runs pending migrations at start-up.

You can set it in code in `Application_Start`, or in `web.config` under `<entityFramework><contexts>`. A custom initializer can also add seed data by overriding `Seed`.

</details>

**Follow-ups:**
- Why is `MigrateDatabaseToLatestVersion` risky with many web servers?
- What is the `Seed` method in the migrations `Configuration` class?

**Avoid saying:** "We used DropCreateDatabaseIfModelChanges in production." This deletes all data.

### Q6. How do migrations work in EF6? What are automatic migrations?

**Say this first:** `Enable-Migrations` sets up the folder. `Add-Migration` compares the current model with the last migration and writes a C# file with `Up` and `Down` methods. `Update-Database` applies pending migrations and records them in `__MigrationHistory`. Automatic migrations apply model changes without migration files. Teams avoid them because changes are not reviewed.

<details>
<summary>Deeper answer</summary>

Each migration stores a snapshot of the model in a resource file. EF compares with it to find what changed. When two developers add migrations on separate branches, the snapshots clash. The usual fix is to remove one migration and add it again after merging.

For releases, generate a SQL script with `Update-Database -Script -SourceMigration:$InitialDatabase`. That script then runs in the Azure DevOps release, or the DBA runs it.

Automatic migrations are turned on with `AutomaticMigrationsEnabled = true` in `Configuration`. They hide schema changes and can lose data. EF Core removed them.

</details>

**Follow-ups:**
- How do you roll back a migration in EF6?
- How do you fix a migration conflict after a merge?

**Avoid saying:** "Update-Database is how we deploy to production from Visual Studio." Production changes should go through reviewed scripts in the pipeline.

### Q7. Your project uses EDMX. A DBA adds a column. What do you do?

**Say this first:** I open the EDMX in Visual Studio, right-click, and choose "Update Model from Database". On the Refresh tab, the changed table is picked up and the T4 template regenerates the class. I check the diff in source control before committing. My own code lives in partial classes, so nothing is lost.

<details>
<summary>Deeper answer</summary>

Watch for these problems:

- **Renamed columns** often appear as a removed and a new property. Check the mapping.
- **Deleted tables** are not always removed from the model. Delete them by hand in the designer.
- **Big EDMX files** are slow and cause merge conflicts. Some teams split them, or move to Code First from database.
- **Stored procedures** need their function import refreshed too.

</details>

**Follow-ups:**
- How do you resolve a merge conflict in an EDMX file?
- How would you move this project to EF Core? (scaffolding)

**Avoid saying:** "I edit the generated class and add the property." It is overwritten on the next update.

### Q8. Is lazy loading on by default in EF6? How does it work?

**Say this first:** Yes. In EF6, lazy loading is on by default. Navigation properties must be `virtual`, and EF creates a proxy class at run time that loads related data when you first read the property. This is easy, but it often causes the N+1 problem.

<details>
<summary>Deeper answer</summary>

A **proxy** is a class that EF generates at run time. It inherits from your entity and overrides the virtual navigation properties.

Two settings control it:

```csharp
Configuration.LazyLoadingEnabled = false;   // stop automatic loading
Configuration.ProxyCreationEnabled = false; // no proxy classes at all
```

Many Web API 2 projects turn both off. Proxies and lazy loading cause JSON loops and many hidden queries during serialization. If the context is disposed and you read a lazy property, EF6 throws "The ObjectContext instance has been disposed".

</details>

**Follow-ups:**
- What is the N+1 problem?
- Why does serializing an EF6 entity to JSON sometimes fail?

**Avoid saying:** "EF Core also lazy loads by default." It does not.

## Mistakes in real projects

1. **Editing generated EDMX classes.** The changes vanish on the next update. Fix: use partial classes in a separate file.
2. **One static or long-lived context.** It grows forever and breaks under parallel requests. Fix: one context per request, disposed at the end.
3. **`DropCreateDatabaseIfModelChanges` left on.** A deploy can wipe the database. Fix: `Database.SetInitializer<T>(null)` outside local development.
4. **Running `Update-Database` against production from a laptop.** No review, no record. Fix: make an idempotent script and run it from the Azure DevOps release pipeline.
5. **Huge single EDMX for 300 tables.** The designer is slow and merges are painful. Fix: split by area, or move to Code First from database.

## Compare with

| | EF6 | EF Core |
| --- | --- | --- |
| Runs on | .NET Framework 4.x; also .NET Core 3.0+ from EF 6.3 | Modern .NET (and .NET Framework only for old EF Core versions) |
| EDMX and Model First | Yes | No |
| Database First | EDMX designer | Scaffolding to code |
| Lazy loading | On by default | Off; opt in |
| Migrations table | `__MigrationHistory` | `__EFMigrationsHistory` |
| Automatic migrations | Yes | No |
| New features | No, fixes only | Yes, every year |

For the full move between them, see [EF6 to EF Core](../04-moving-to-modern-dotnet/ef6-to-ef-core.md).

## Where I used this

- Does your 4.6.1 project use EDMX, Code First, or both? Who owns the schema, the team or a DBA?
- Describe one time you updated the model after a database change. What went wrong, if anything?
- How are EF6 migrations or SQL scripts deployed in your Azure DevOps release?
- Did you ever turn off lazy loading or proxy creation? What problem did it fix?

## Remember this

- Three approaches: Database First (EDMX from DB), Model First (DB from EDMX), Code First (DB from classes plus migrations).
- EDMX = CSDL (entities) + SSDL (tables) + MSL (mapping). Never edit generated classes; use partial classes.
- `DbContext` (EF 4.1+) wraps the older `ObjectContext`. One per request, always disposed.
- EF6 migrations: `Enable-Migrations`, `Add-Migration`, `Update-Database`, table `__MigrationHistory`.
- EF6 lazy loads by default with virtual properties and proxies. EF Core does not.
