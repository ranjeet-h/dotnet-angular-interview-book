# ORM basics

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your C# code works with objects: an `Order` with a list of `OrderLine` items. SQL Server works with tables and rows: an `Orders` table and an `OrderLines` table joined by a key. Someone must turn rows into objects and objects back into rows.

With raw ADO.NET, you write that code by hand for every table. You read each column from a reader, set each property, and write each INSERT and UPDATE. It is slow to write and easy to get wrong. An ORM writes this code for you.

## The idea in plain words

Think of a translator at a meeting between a Marathi speaker and a Japanese speaker. Each one speaks their own language. The translator listens to one side and says the same thing in the other language. Neither speaker has to learn the other language.

- The Marathi speaker is your C# code, which thinks in objects.
- The Japanese speaker is SQL Server, which thinks in tables.
- The translator is the **ORM**.
- A good translator is fast. But for a difficult speech, you may still want to write the words yourself. That is raw SQL.

An **ORM (object-relational mapper)** is a library that maps C# classes to database tables. It turns your object code, such as a LINQ query, into SQL. It turns the result rows back into objects.

## How it works

1. **You describe the model.** You write C# classes, called **entities**, and tell the ORM which table and column each one maps to. The ORM can learn this from names (conventions), attributes, or setup code.
2. **You query with objects.** You write `db.Orders.Where(o => o.Total > 1000)`. The ORM turns this into `SELECT ... FROM Orders WHERE Total > 1000`.
3. **The ORM runs the SQL.** It uses ADO.NET under the hood, with the same connection pool.
4. **It builds objects from rows.** This step is called **materialization**. Each row becomes an object with its properties filled in.
5. **It tracks changes.** A full ORM remembers the objects it loaded. When you change a property and save, it writes only the needed UPDATE. This is called **change tracking**.
6. **It saves in one go.** A **unit of work** collects all inserts, updates and deletes. It sends them in one transaction when you call `SaveChanges`.

```mermaid
flowchart LR
    A[C# LINQ query] --> B[ORM translates to SQL]
    B --> C[ADO.NET runs SQL on SQL Server]
    C --> D[Rows come back]
    D --> E[ORM builds C# objects]
    E --> F[You change objects]
    F --> G[SaveChanges writes INSERT, UPDATE, DELETE]
```

The gap between objects and tables has a name: the **object-relational impedance mismatch**. Examples of the gap:

- Objects have inheritance. Tables do not.
- Objects point to each other by reference. Tables use foreign keys.
- Objects have lists inside them. Tables need a second table and a join.
- C# compares objects by reference. Tables compare rows by primary key.

**Two kinds of ORM:**

| | Full ORM | Micro ORM |
| --- | --- | --- |
| Examples in .NET | Entity Framework 6, EF Core, NHibernate | Dapper, PetaPoco, RepoDB |
| You write SQL | No, mostly LINQ | Yes |
| Change tracking | Yes | No |
| Migrations | Yes | No |
| Mapping rows to objects | Yes | Yes |

## Code you would write at work

**The same read with ADO.NET, Dapper and EF Core.** All three run about the same SQL.

```csharp
// ADO.NET: you map every column yourself
var orders = new List<Order>();
using (var cmd = new SqlCommand("SELECT Id, Total FROM dbo.Orders WHERE CustomerId = @Id", conn))
{
    cmd.Parameters.Add("@Id", SqlDbType.Int).Value = customerId;
    using (var r = cmd.ExecuteReader())
        while (r.Read())
            orders.Add(new Order { Id = r.GetInt32(0), Total = r.GetDecimal(1) });
}

// Dapper (micro ORM): you write SQL, Dapper maps columns to properties by name
var orders2 = conn.Query<Order>(
    "SELECT Id, Total FROM dbo.Orders WHERE CustomerId = @Id", new { Id = customerId }).ToList();

// EF Core (full ORM): you write LINQ, EF writes the SQL
var orders3 = db.Orders.Where(o => o.CustomerId == customerId).ToList();
```

**Update with a full ORM.** Change tracking finds what changed:

```csharp
// EF Core (same idea in EF6)
var order = db.Orders.Single(o => o.Id == orderId); // EF remembers the loaded values
order.Status = "Shipped";                            // a normal property change
db.SaveChanges();                                    // UPDATE dbo.Orders SET Status = @p0 WHERE Id = @p1
```

**See the SQL the ORM writes.** Always check it for important queries:

```csharp
// EF Core 5 and later
var query = db.Orders.Where(o => o.Total > 1000);
Console.WriteLine(query.ToQueryString()); // prints the SQL without running it
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 3.5 | **LINQ to SQL** ships. SQL Server only, simple one-table-to-one-class mapping. Now legacy. | "LINQ to SQL was the first LINQ ORM. Microsoft moved on to Entity Framework." |
| .NET Framework 3.5 SP1 to 4.0 | **Entity Framework 1 and 4**, with `ObjectContext` and EDMX designer files. | "Early EF was designer-based, using EDMX." |
| .NET Framework 4.x: EF 4.1 to EF6 | `DbContext` API and Code First. EF6 (2013) becomes open source and a NuGet package. Lazy loading on by default. | "Our 4.6.1 app uses EF6. EF6 still gets fixes but no new features." |
| NHibernate (all versions) | A port of Java's Hibernate. Mapping with XML or code. Still used in some older enterprise apps. | "I know NHibernate exists. Most .NET teams I saw use EF or Dapper." |
| .NET Core 1.0 to .NET 10 and later | **EF Core**, a rewrite. Lighter, faster, many database providers. Lazy loading is off by default. Dapper works on every version. | "New projects use EF Core, often with Dapper for heavy read queries." |

## Interview questions

### Q1. What is an ORM, and why do we use it?

**Say this first:** An ORM maps C# classes to database tables. It turns LINQ into SQL and turns rows back into objects. We use it to write less data code, get type safety, and keep the database details in one place.

<details>
<summary>Deeper answer</summary>

Benefits:

- **Less code.** No hand-written reader loops or INSERT statements for every table.
- **Type safety.** A wrong column name is a compile error in LINQ, not a run-time SQL error.
- **Change tracking and unit of work.** You change objects, and one `SaveChanges` writes everything in a transaction.
- **Safe by default.** LINQ queries are parameterized, so they are safe from SQL injection.
- **Migrations.** The database schema can follow the code, with versioned scripts.
- **Provider choice.** The same code can work on SQL Server, PostgreSQL or SQLite. In practice, teams rarely switch.

Costs: some speed, less control over the SQL, and a learning curve. Bad LINQ can create slow SQL.

</details>

**Follow-ups:**
- What ORMs have you used in .NET?
- When would you not use an ORM?

**Avoid saying:** "With an ORM you do not need to know SQL." You must read the SQL it writes to find slow queries.

### Q2. What is the difference between a full ORM and a micro ORM?

**Say this first:** A full ORM like EF Core writes the SQL for you, tracks changes, and handles relationships and migrations. A micro ORM like Dapper only maps query results to objects. You write all the SQL yourself. Dapper is faster and simpler. EF Core saves more code.

<details>
<summary>Deeper answer</summary>

Dapper is a set of extension methods on `IDbConnection`, such as `Query<T>` and `Execute`. It has no `DbContext`, no change tracker and no migrations. It is close to raw ADO.NET in speed.

Many teams use both in one app:

- **EF Core** for writes, where change tracking and transactions help.
- **Dapper** for complex reports and read-heavy screens, where hand-tuned SQL matters.

Both use the same `SqlConnection`, so they share the connection pool.

</details>

**Follow-ups:**
- Can EF Core and Dapper share one transaction?
- How does Dapper map columns to properties?

**Avoid saying:** "Dapper is not an ORM." It is a micro ORM. It does map rows to objects.

### Q3. What are the disadvantages of an ORM?

**Say this first:** An ORM can write slow SQL if you are not careful, for example too many joins or the N+1 problem. It adds memory and CPU cost for tracking. It hides the SQL, so developers may forget to check it. For heavy reports or bulk work, raw SQL or Dapper is often better.

<details>
<summary>Deeper answer</summary>

Real problems I have seen:

- **N+1 queries.** Lazy loading in a loop sends one query per row.
- **Over-fetching.** Loading full entities when the screen needs two columns.
- **Bulk changes.** Updating 100,000 rows one entity at a time. EF Core 7 added `ExecuteUpdate` and `ExecuteDelete` for this.
- **Complex queries.** Some LINQ cannot be turned into SQL. EF Core 3.0 and later throw an error instead of running it in memory.
- **Hidden cost.** A small LINQ change can create a very different plan.

The fix is not "no ORM". It is: log the SQL, project with `Select`, use no-tracking reads, and drop to SQL where needed.

</details>

**Follow-ups:**
- What is the N+1 problem?
- How do you see the SQL that EF Core sends?

**Avoid saying:** "ORMs are always slow." For normal CRUD the difference is small. The bad cases come from how the ORM is used.

### Q4. What is the object-relational impedance mismatch?

**Say this first:** It is the gap between how objects work and how tables work. Objects have inheritance, references and lists inside them. Tables have rows, foreign keys and joins. An ORM's job is to bridge this gap.

<details>
<summary>Deeper answer</summary>

Main parts of the gap:

- **Inheritance.** C# has `Payment`, `CardPayment` and `UpiPayment`. Tables have no inheritance. The ORM uses a pattern such as one table for all types (TPH), one table per type (TPT) or one table per concrete type (TPC).
- **Identity.** In C#, two objects can hold the same data but be different objects. In SQL, the primary key decides identity. An ORM keeps one object per key inside one context. This is called the **identity map**.
- **Relationships.** An `Order` holds a `List<OrderLine>`. SQL keeps lines in another table with an `OrderId` foreign key.
- **Navigation.** Objects can walk from order to customer to address. SQL needs joins, and each join costs time.

</details>

**Follow-ups:**
- What is TPH vs TPT vs TPC?
- What is an identity map?

**Avoid saying:** "It is about performance." It is about the different shapes of data.

### Q5. What is change tracking in an ORM?

**Say this first:** The ORM remembers each object it loaded and its original values. When you call `SaveChanges`, it compares current values with the originals. Then it sends UPDATE statements only for changed properties.

<details>
<summary>Deeper answer</summary>

In EF, each tracked entity has a **state**: Added, Unchanged, Modified, Deleted or Detached. `SaveChanges` turns Added into INSERT, Modified into UPDATE and Deleted into DELETE. It runs them all in one transaction.

Tracking costs memory and time. For read-only screens, turn it off with `AsNoTracking()`. Micro ORMs like Dapper have no tracking. You write the UPDATE yourself.

</details>

**Follow-ups:**
- What is the difference between `Attach` and `Add`?
- When would you turn tracking off?

**Avoid saying:** "SaveChanges updates all columns of every loaded row." It updates only changed columns of changed entities.

### Q6. What ORMs are there in .NET, and which would you pick?

**Say this first:** The main ones are EF Core, EF6 for older .NET Framework apps, Dapper, and NHibernate. LINQ to SQL is legacy. For a new app, I pick EF Core for most of the work. I add Dapper for heavy read queries that need hand-tuned SQL.

<details>
<summary>Deeper answer</summary>

How I decide:

- **Simple CRUD, many tables, team with mixed SQL skills:** EF Core.
- **Reports, dashboards, complex joins, existing stored procedures:** Dapper.
- **Existing .NET Framework app on EF6:** keep EF6 until the app moves to modern .NET. Then plan a move to EF Core.
- **Very high write volume or bulk loads:** `SqlBulkCopy` or `ExecuteUpdate`, not row-by-row tracking.

</details>

**Follow-ups:**
- What is the difference between LINQ to SQL and Entity Framework?
- Have you used NHibernate?

**Avoid saying:** "EF Core for everything, always." A senior answer picks the tool for each part of the app.

### Q7. What is the difference between LINQ to SQL and Entity Framework?

**Say this first:** LINQ to SQL came first, in .NET Framework 3.5. It works only with SQL Server and maps one class to one table. Entity Framework supports many databases, richer mapping like inheritance, and migrations. Microsoft kept building EF and left LINQ to SQL as legacy.

<details>
<summary>Deeper answer</summary>

LINQ to SQL uses a `DataContext` and a `.dbml` designer file. It is still in .NET Framework, so old apps keep running. It was never ported to .NET Core. If an old app uses it, moving to modern .NET means moving to EF Core or Dapper.

</details>

**Follow-ups:**
- What is the difference between `DataContext` and `DbContext`?

**Avoid saying:** "LINQ to SQL is the same as LINQ." LINQ is the query syntax. LINQ to SQL is one old ORM that uses it.

## Mistakes in real projects

1. **Never looking at the generated SQL.** Slow screens ship to production. Fix: log SQL in development and check important queries with `ToQueryString()` or SQL Server Profiler.
2. **Loading whole entities for a list screen.** Fifty columns load when three are shown. Fix: project with `Select` into a small view model.
3. **Using the ORM for bulk jobs.** Saving 100,000 tracked rows is slow. Fix: use `SqlBulkCopy`, `ExecuteUpdate` or a stored procedure.
4. **Returning entities from the API.** This leaks columns and causes loops in JSON. Fix: return DTOs, which are small classes made only to carry data.
5. **Treating the ORM as a reason to skip indexes.** An ORM does not make a missing index fast. Fix: check plans and add indexes as you would for hand-written SQL.

## Compare with

| | Raw ADO.NET | Micro ORM (Dapper) | Full ORM (EF Core) |
| --- | --- | --- | --- |
| SQL | You write it | You write it | ORM writes it from LINQ |
| Mapping | By hand | Automatic | Automatic |
| Change tracking | No | No | Yes |
| Relationships | By hand | Multi-mapping by hand | Built in |
| Migrations | No | No | Yes |
| Best for | Tiny hot paths, bulk work | Reports, complex reads | CRUD, business logic, writes |

## Where I used this

- Which ORM does your current .NET Framework 4.6.1 project use? EF6, Dapper, or raw ADO.NET?
- Name one screen where you replaced ORM code with raw SQL or Dapper. What was the reason, and what improved?
- Did you ever find a slow query that came from LINQ? How did you find it?
- If your team mixes EF and stored procedures, how do you decide which to use?

## Remember this

- ORM = maps classes to tables, LINQ to SQL text, rows to objects.
- Full ORM (EF6, EF Core) = SQL generation, change tracking, migrations. Micro ORM (Dapper) = mapping only.
- An ORM uses ADO.NET and the same connection pool under the hood.
- Always check the generated SQL for important queries.
- Good answer: EF Core for most work, Dapper or SQL for heavy reads and bulk work.
