# EF Core: code-first, migrations and scaffolding

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Five developers work on one API. One adds a `Phone` column to `Customers`. Another adds an `Invoices` table. Without a shared record of schema changes, the test database and the production database slowly drift apart. Then a release fails at 11 at night because a column is missing.

Other teams have the opposite problem. The database already exists, with 200 tables built by DBAs over ten years. Nobody wants to type 200 entity classes by hand. Migrations solve the first problem. Scaffolding solves the second.

## The idea in plain words

Think of a building under construction with a site register. Every change to the building is written as a numbered entry. For example: "Entry 12: add a window on floor 3." Any new site engineer reads the register and knows exactly what has been done. To build a copy of the building, you follow the entries in order.

- The register is your `Migrations` folder in source control.
- Each entry is one **migration** file.
- The list of entries already done on a site is the `__EFMigrationsHistory` table in each database.
- **Scaffolding** is the reverse. An engineer visits an old building and draws its full plan from what is already there.

**Code first** means you write C# entity classes first, and EF Core creates the database from them. A **migration** is a C# file that describes one schema change, with an `Up` method to apply it and a `Down` method to undo it. **Scaffolding** (also called reverse engineering) reads an existing database and writes the entity classes and the `DbContext` for you.

## How it works

**Migrations, step by step:**

1. **Change the model.** Add a property, a class or a relationship in C#.
2. **Add a migration.** Run `dotnet ef migrations add AddCustomerPhone`. EF compares your current model with the **model snapshot**, a file that records the model as of the last migration. It writes the difference as a new migration.
3. **Review the file.** The migration is plain C# with calls like `AddColumn` and `CreateIndex`. Read it before you commit, because EF can guess wrong.
4. **Apply it.** `dotnet ef database update` runs every migration not yet listed in `__EFMigrationsHistory`. It adds a row for each one it applies.
5. **Deploy it.** For test and production, make a SQL script or a **migration bundle** in the pipeline. A bundle is a small executable that applies migrations. Run it as a release step.

Each migration creates three kinds of files:

| File | What it holds |
| --- | --- |
| `20261222101500_AddCustomerPhone.cs` | `Up` and `Down` methods: the actual change |
| `20261222101500_AddCustomerPhone.Designer.cs` | Metadata EF needs; do not edit |
| `ShopContextModelSnapshot.cs` | The full current model; updated on every migration |

```mermaid
flowchart LR
    A[Change C# entities] --> B[dotnet ef migrations add]
    B --> C[Review migration in pull request]
    C --> D[Azure DevOps build: idempotent script or bundle]
    D --> E[Release: apply to test, then production]
    E --> F[__EFMigrationsHistory updated]
```

**Scaffolding, step by step:**

1. Install the tools and the SQL Server provider package.
2. Run `dotnet ef dbcontext scaffold` with a connection string and the provider name.
3. EF reads tables, columns, keys and indexes. It writes one class per table and a `DbContext` with the Fluent API mapping.
4. Put your own code in **partial classes** in other files. Scaffolding again with `--force` overwrites the generated files.

**The tools you need:**

- `dotnet tool install --global dotnet-ef` gives the `dotnet ef` command.
- The NuGet package `Microsoft.EntityFrameworkCore.Design` must be in the startup project.
- For the Visual Studio Package Manager Console, add `Microsoft.EntityFrameworkCore.Tools`. It gives commands like `Add-Migration`.

## Code you would write at work

**The common CLI commands.** Run them from the solution folder:

```bash
# Add a migration. The DbContext lives in Shop.Data; the app with the config is Shop.Api
dotnet ef migrations add AddCustomerPhone --project Shop.Data --startup-project Shop.Api

dotnet ef database update                  # apply all pending migrations (local)
dotnet ef database update AddInvoices      # go back to, or forward to, a named migration
dotnet ef migrations remove                # delete the last migration, if not applied
dotnet ef migrations list                  # show migrations and which are applied

# For releases: a script that checks __EFMigrationsHistory before each step
dotnet ef migrations script --idempotent --output migrate.sql

# EF Core 6 and later: a self-contained executable that applies migrations
dotnet ef migrations bundle --output efbundle.exe
```

**A migration you should fix by hand.** You renamed `Name` to `FullName`. EF cannot tell a rename from a delete plus an add, so it writes `DropColumn` and `AddColumn`. That loses data. Change it to a rename:

```csharp
public partial class RenameCustomerName : Migration
{
    protected override void Up(MigrationBuilder migrationBuilder)
    {
        // EF generated DropColumn + AddColumn here. Replaced to keep the data.
        migrationBuilder.RenameColumn(name: "Name", table: "Customers", newName: "FullName");
    }

    protected override void Down(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.RenameColumn(name: "FullName", table: "Customers", newName: "Name");
    }
}
```

You can also add raw SQL inside a migration with `migrationBuilder.Sql("...")`. Use it to fill a new column from old data.

**Scaffold an existing SQL Server database.** `Name=` reads the connection string from configuration, so no password lands in the code:

```bash
dotnet ef dbcontext scaffold "Name=ConnectionStrings:Shop" Microsoft.EntityFrameworkCore.SqlServer \
  --project Shop.Data --startup-project Shop.Api \
  --output-dir Entities --context ShopContext \
  --table dbo.Customers --table dbo.Orders \
  --no-onconfiguring --force
```

`--no-onconfiguring` skips the `OnConfiguring` method, so the connection string comes only from DI. `--force` overwrites files from an earlier scaffold.

**Apply migrations in an Azure DevOps YAML pipeline.** Build the bundle once, then run it in each stage:

```yaml
# Build stage
- script: |
    dotnet tool install --global dotnet-ef
    dotnet ef migrations bundle --project Shop.Data --startup-project Shop.Api --output $(Build.ArtifactStagingDirectory)/efbundle --self-contained -r linux-x64
  displayName: Build EF migration bundle

# Deploy stage: the connection string comes from a secret variable or Azure Key Vault
- script: ./efbundle --connection "$(ShopDbConnection)"
  displayName: Apply database migrations
```

**Seed fixed lookup data.** `HasData` puts the rows into a migration:

```csharp
// In OnModelCreating, EF Core 2.1 and later
modelBuilder.Entity<OrderStatus>().HasData(
    new OrderStatus { Id = 1, Name = "Placed" },
    new OrderStatus { Id = 2, Name = "Shipped" });
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| EF6 on .NET Framework 4.x | `Enable-Migrations`, `Add-Migration`, `Update-Database`. Table `__MigrationHistory`. Automatic migrations exist. Database First uses EDMX. | "In EF6, each migration stored a model snapshot inside a resource file. EF Core uses one snapshot class." |
| EF Core 1.x and 2.x | Migrations and `Scaffold-DbContext` from the start. One snapshot file. No automatic migrations. `HasData` from 2.1. | "EF Core dropped automatic migrations. Every change is a reviewed file." |
| EF Core 3.0 to 5 | `dotnet ef` is no longer in the SDK. Install it as a global or local tool. EF Core 5 adds the `--connection` option for `database update`. | "On a new machine or build agent, install dotnet-ef first." |
| EF Core 6 | **Migration bundles** with `dotnet ef migrations bundle`. | "We moved from running scripts to running a bundle in the release." |
| EF Core 7 and 8 | Scaffolding can use your own T4 templates, so generated code follows team style. | "We customised scaffolding with T4 templates." |
| EF Core 9 and 10 and later | `Migrate()` now throws if the model has changes with no migration. EF Core 9 also adds protection when two processes migrate at the same time. Check the docs for your version. | "Newer EF Core catches a forgotten migration at run time." |

## Interview questions

### Q1. What is code first, and how do migrations work in EF Core?

**Say this first:** Code first means I write entity classes and EF creates the schema from them. When the model changes, I run `migrations add`. EF compares the model with the model snapshot and writes a migration with `Up` and `Down` methods. `database update` applies pending migrations and records them in `__EFMigrationsHistory`.

<details>
<summary>Deeper answer</summary>

Three parts work together:

- **Migration files** hold each change.
- **The model snapshot** holds the model after the last migration. EF compares against it, not against the database.
- **`__EFMigrationsHistory`** is a table in each database. It lists the migration IDs already applied there.

So EF never looks at the live database when you add a migration. If someone changed the database by hand, EF does not know. That is why hand changes to a code-first database cause trouble.

</details>

**Follow-ups:**
- What is the model snapshot file for?
- What happens if someone adds a column directly in SSMS?

**Avoid saying:** "EF compares my classes with the database to make a migration." It compares with the snapshot file.

### Q2. How do you apply migrations to production?

**Say this first:** I do not run `database update` from my laptop. In the Azure DevOps pipeline, I build an idempotent SQL script or a migration bundle as an artifact. The release stage applies it to each environment, with an approval before production. The DBA can review the script first.

<details>
<summary>Deeper answer</summary>

Options and trade-offs:

- **Idempotent SQL script** (`--idempotent`). Each step checks the history table first, so it is safe to run on any database version. Good when DBAs want to read the SQL.
- **Migration bundle** (EF Core 6 and later). One executable that applies migrations. It needs no .NET SDK on the agent if built self-contained.
- **`Database.Migrate()` at app start-up.** Simple, but risky. With several app instances in Azure App Service, they may all try to migrate at once. The app also needs rights to change the schema. Some teams accept it for small internal apps.

Also: take a backup or use point-in-time restore on Azure SQL before a risky migration. Keep each migration small.

</details>

**Follow-ups:**
- What does `--idempotent` do?
- How do you roll back a bad migration in production?

**Avoid saying:** "We call `EnsureCreated()` at start-up." It creates the schema without migrations, and later migrations cannot be applied on top.

### Q3. What is scaffolding? When do you use it?

**Say this first:** Scaffolding reads an existing database and generates entity classes and a `DbContext`. I use it when the database already exists, such as when moving an EF6 EDMX app to EF Core, or when DBAs own the schema. It is EF Core's version of Database First.

<details>
<summary>Deeper answer</summary>

After scaffolding, a team picks one of two paths:

1. **The database stays the master.** DBAs change the schema with their own scripts. The team re-scaffolds with `--force` after each change. Custom code lives in partial classes so it is not lost.
2. **Code becomes the master.** Scaffold once, then add a baseline migration and switch to code first. All later changes are migrations.

Useful options:

- `--table` and `--schema`: scaffold only some tables or schemas.
- `--data-annotations`: use attributes instead of the Fluent API where possible.
- `--use-database-names`: keep table and column names exactly as in the database.
- `--context-dir`: put the context in another folder.

</details>

**Follow-ups:**
- How do you keep custom code when you re-scaffold?
- How do you start using migrations on a scaffolded database? (add a baseline migration and mark it as applied)

**Avoid saying:** "Scaffolding generates the database." It generates code from the database. Migrations generate the database from code.

### Q4. How do you undo a migration?

**Say this first:** If it is not applied anywhere, I run `migrations remove`. It deletes the file and resets the snapshot. If it is already applied, I first run `database update` to the previous migration, which runs its `Down` method. Then I remove it. In production, I write a new migration that fixes the problem.

<details>
<summary>Deeper answer</summary>

- `dotnet ef database update PreviousMigrationName` runs `Down` for every migration after it.
- `dotnet ef database update 0` reverts all migrations.
- `Down` methods can lose data, for example by dropping a column you just filled. So in shared environments, moving forward with a new fixing migration is safer than going back.
- Never delete a migration file that is already applied in test or production. Other databases still have its row in the history table.

</details>

**Follow-ups:**
- Why is rolling forward often safer than rolling back?

**Avoid saying:** "I delete the migration file from the folder." The snapshot stays wrong, and the next migration will be broken.

### Q5. Two developers add migrations on separate branches. What happens after the merge?

**Say this first:** Both migrations change the model snapshot, so the snapshot file gets a merge conflict. Even without a conflict, the order may be wrong. I keep one migration. I remove the other, merge, and add it again so it builds on the merged snapshot.

<details>
<summary>Deeper answer</summary>

Steps that work:

1. Merge main into your branch.
2. If your migration is not applied outside your machine, revert it locally and remove it.
3. Accept the snapshot from main.
4. Run `migrations add` again. The new migration now includes only your change, on top of the other one.

A team rule helps: one migration per pull request, and rebase before merge.

</details>

**Follow-ups:**
- How does the migration ID decide the order? (it starts with a timestamp)

**Avoid saying:** "Git merges the snapshot, so it is fine." A clean text merge can still leave a wrong snapshot.

### Q6. Why did EF rename my column by dropping it?

**Say this first:** EF cannot tell if you renamed a property or deleted one and added another. So it often writes `DropColumn` and `AddColumn`, which loses the data. I always read the migration and change it to `RenameColumn` by hand.

<details>
<summary>Deeper answer</summary>

Other cases where the generated migration needs a human:

- **Changing a column type**, such as `nvarchar` to `int`. Existing data may not convert.
- **Adding a required column** to a table with rows. EF needs a default value.
- **Splitting a column into two.** Use `migrationBuilder.Sql(...)` to copy data between the add and the drop.
- **Large tables.** Adding an index can lock the table for a long time. Plan it for a quiet hour, or use `ONLINE = ON` on editions that support it.

</details>

**Follow-ups:**
- How do you run custom SQL in a migration?
- How do you add a required column to a table with a million rows?

**Avoid saying:** "Migrations are generated, so I never read them." Generated code needs review like any code.

### Q7. What are the ways to seed data in EF Core?

**Say this first:** For fixed lookup data, such as statuses or countries, I use `HasData` in `OnModelCreating`. EF puts the rows into a migration. For data that depends on the environment, such as a first admin user, I use a script in the pipeline or start-up code.

<details>
<summary>Deeper answer</summary>

`HasData` rules: you must give the primary key values. EF compares seed data like any other model change, so changing a seed row creates an update in the next migration.

EF Core 9 also added `UseSeeding` and `UseAsyncSeeding` options for custom seeding code. Check the docs for your version before you rely on them.

</details>

**Follow-ups:**
- Why must `HasData` include the key values?

**Avoid saying:** "We insert seed data in the `Up` method by hand for everything." It works, but `HasData` keeps lookup data in the model.

### Q8. What is IDesignTimeDbContextFactory, and when do you need it?

**Say this first:** The `dotnet ef` tools must create your `DbContext` at design time to read the model. Usually they get it from the app's DI setup in `Program.cs`. Sometimes that does not work, for example in a class library with no host. Then I add a class that implements `IDesignTimeDbContextFactory<T>` and builds the context.

<details>
<summary>Deeper answer</summary>

```csharp
// Used only by the dotnet ef tools, never at run time
public class ShopContextFactory : IDesignTimeDbContextFactory<ShopContext>
{
    public ShopContext CreateDbContext(string[] args)
    {
        var options = new DbContextOptionsBuilder<ShopContext>()
            .UseSqlServer("Server=(localdb)\\MSSQLLocalDB;Database=Shop;Trusted_Connection=True")
            .Options;
        return new ShopContext(options);
    }
}
```

The common error that leads here is "Unable to create an object of type 'ShopContext'". Often the fix is only to pass the right `--startup-project`.

</details>

**Follow-ups:**
- Why do the tools need a startup project?

**Avoid saying:** "Put the production connection string in the factory." Use a local database. The real string comes from the pipeline.

## Mistakes in real projects

1. **Not reading generated migrations.** A rename becomes drop and add, and data is lost. Fix: review every migration in the pull request.
2. **Changing the database by hand in SSMS.** The model and the database drift. Fix: every change goes through a migration, or the team agrees the database is the master and re-scaffolds.
3. **Editing or deleting a migration that is already applied.** Other databases no longer match. Fix: add a new migration instead.
4. **`Database.Migrate()` in every instance at start-up.** Instances race, and the app login needs schema rights. Fix: apply migrations once in the Azure DevOps release with a script or bundle.
5. **Editing scaffolded classes directly.** The next `--force` scaffold wipes the changes. Fix: partial classes and separate configuration files.

## Compare with

| | Code first with migrations | Database first with scaffolding |
| --- | --- | --- |
| Master of the schema | C# model | The database |
| How a change happens | Change class, add migration | Change database, re-scaffold |
| Schema in source control | Yes, as migrations | Only if DBAs keep scripts |
| Good for | New apps, teams that own their database | Shared or old databases, DBA-owned schemas |
| EF6 equivalent | Code First Migrations | EDMX Database First |

## Where I used this

- Does your project keep schema changes as EF migrations, DBA scripts, or a database project (SSDT)?
- How do database changes reach production in your Azure DevOps release? Who approves them?
- Did a migration ever fail or lose data? What did you change in your process?
- If you moved an EDMX project to EF Core, how did you scaffold it and start migrations?

## Remember this

- Migration = one schema change with `Up` and `Down`. History lives in `__EFMigrationsHistory`.
- EF compares the model with the snapshot file, not with the live database.
- Always read generated migrations. Renames often come out as drop and add.
- Production: idempotent script or bundle from the Azure DevOps pipeline, not `database update` from a laptop.
- Scaffolding = EF Core's Database First. Keep custom code in partial classes.
