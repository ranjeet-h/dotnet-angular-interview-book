# Loading data and the N+1 problem

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A customer list page loads 50 customers and shows the order count for each. On your laptop it takes half a second. In production, with 500 customers on the page, it takes 20 seconds. SQL Profiler shows 501 queries for one page load.

The code looked innocent: a loop that reads `customer.Orders.Count`. Lazy loading ran one hidden query for every customer. This is the **N+1 problem**, and it is the most common EF performance bug. Interviewers ask about it in almost every .NET data round.

## The idea in plain words

Think of a dabbawala collecting tiffins from 50 homes in one building. A smart dabbawala takes one trip up the building and collects all 50 at once. A careless one goes up for the first home, comes down, then goes up again for the second home. That is 50 trips instead of one.

- Each trip up the building is one database round trip.
- The careless way is **N+1**: one trip for the list, then one trip for each item.
- The smart way is **eager loading** or a **projection**: get everything you need in one or two trips.

The **N+1 problem** happens when code runs one query to get a list of N rows. Then it runs one more query for each row to get related data. That is N+1 queries in total, where one or two would do.

## How it works

EF gives you four ways to load related data:

1. **Eager loading.** You say up front what to load with `Include`. EF loads the main entities and the related ones in the same query, using a JOIN.
2. **Lazy loading.** EF loads related data the first time you read a navigation property. This needs proxies or a lazy loader. It is on by default in EF6 and off by default in EF Core.
3. **Explicit loading.** You load related data later, on purpose, with `Entry(...).Collection(...).Load()`. You decide when the extra query runs.
4. **Projection.** You use `Select` to pick only the fields you need, including fields from related tables. EF writes one query with only those columns. No `Include` is needed.

How N+1 happens with lazy loading:

```mermaid
sequenceDiagram
    participant Code
    participant EF
    participant SQL as SQL Server
    Code->>EF: db.Customers.ToList()
    EF->>SQL: SELECT * FROM Customers (1 query)
    loop for each of N customers
        Code->>EF: customer.Orders.Count
        EF->>SQL: SELECT * FROM Orders WHERE CustomerId = @id
    end
```

Each query may take only 2 ms. But 500 of them, plus network time between the app and Azure SQL, add up to many seconds. The database also does 500 times the work it needs to.

**The cartesian explosion.** Eager loading has its own trap. When you `Include` two collections, the JOIN multiplies rows. One customer with 100 orders and 50 addresses returns 5,000 rows. **Split queries** fix this. EF runs one query per collection and joins the results in memory.

## Code you would write at work

**The bug.** EF Core with lazy loading proxies turned on:

```csharp
var customers = db.Customers.ToList();          // 1 query
foreach (var c in customers)
{
    // Each read of c.Orders runs a new query: N more queries
    Console.WriteLine($"{c.Name}: {c.Orders.Count}");
}
```

**Fix 1: projection.** The best fix when you only show data. One query, only the needed columns:

```csharp
var rows = await db.Customers
    .Select(c => new CustomerRowDto
    {
        Name = c.Name,
        OrderCount = c.Orders.Count()        // becomes a COUNT subquery in the same SQL
    })
    .ToListAsync();
```

**Fix 2: eager loading.** Use it when you need full entities, for example to change and save them:

```csharp
// EF Core 3.0 and later: Include becomes one SQL query with JOINs
var customers = await db.Customers
    .Include(c => c.Orders)
        .ThenInclude(o => o.Lines)          // the next level down
    .ToListAsync();
```

**Filtered include.** Load only some of the children. EF Core 5 and later:

```csharp
var customers = await db.Customers
    .Include(c => c.Orders.Where(o => o.Status == "Open")) // only open orders are loaded
    .ToListAsync();
```

**Fix 3: split query for several collections.** EF Core 5 and later:

```csharp
var customers = await db.Customers
    .Include(c => c.Orders)
    .Include(c => c.Addresses)
    .AsSplitQuery()          // 3 queries instead of 1 huge JOIN; avoids row multiplication
    .ToListAsync();
```

**Explicit loading.** Load one collection only when a condition needs it:

```csharp
var customer = await db.Customers.FindAsync(id);
if (customer.IsPremium)
{
    await db.Entry(customer).Collection(c => c.Orders).LoadAsync(); // one extra query, on purpose
}
```

**The same ideas in EF6** (.NET Framework 4.x). Lazy loading is on, so you must turn N+1 off yourself:

```csharp
// using System.Data.Entity; is needed for the lambda Include
var customers = db.Customers
    .Include(c => c.Orders.Select(o => o.Lines))   // EF6 uses Select for the next level
    .ToList();

db.Database.Log = s => Debug.WriteLine(s);         // EF6: print every SQL statement
```

**See the queries.** Turn on SQL logging in development, EF Core 5 and later:

```csharp
builder.Services.AddDbContext<ShopContext>(o => o
    .UseSqlServer(connectionString)
    .LogTo(Console.WriteLine, LogLevel.Information)); // count the SELECTs per request
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| EF6 on .NET Framework 4.x | Lazy loading on by default, with `virtual` navigations and proxies. `Include` with a string or a lambda. Nested levels use `Select` inside `Include`. Log with `Database.Log`. | "In EF6, N+1 is easy to hit because lazy loading is on. We turned it off in Web API projects." |
| EF Core 1.0 to 2.0 | No lazy loading. `Include` and `ThenInclude`. Explicit loading from 1.1. | "Early EF Core had no lazy loading, so N+1 was less common." |
| EF Core 2.1 and 2.2 | Lazy loading arrives as opt-in, with `UseLazyLoadingProxies()` from the Proxies package. | "Lazy loading is opt-in in EF Core." |
| EF Core 3.0 and 3.1 | `Include` of collections becomes one SQL query with JOINs. Before 3.0 it was split into several queries. | "From 3.0, one query per LINQ query. This brought the cartesian explosion problem." |
| EF Core 5 to 10 and later | `AsSplitQuery()` and filtered include. `LogTo` for simple logging. EF warns when it sees several collection includes in a single query. | "I use split queries when I include two or more collections." |

## Interview questions

### Q1. What is the N+1 problem, and how do you fix it?

**Say this first:** N+1 means one query loads a list of N items. Then the code runs one more query for each item to load related data. So 100 items cost 101 queries. I fix it by loading related data up front with `Include`, or better, with a `Select` projection that gets everything in one query.

<details>
<summary>Deeper answer</summary>

The usual cause is lazy loading inside a loop, or inside JSON serialization. A second cause is a repository method called in a loop, such as `GetOrdersByCustomerId(id)` for each customer.

Fixes, in the order I try them:

1. **Projection with `Select`** into a DTO. One query, only the columns the screen needs.
2. **`Include` / `ThenInclude`** when I need full entities.
3. **Batch loading:** collect all IDs, then one query with `Where(x => ids.Contains(x.CustomerId))`. Then group in memory.
4. **Turn off lazy loading** in API projects, so the bug cannot hide.

</details>

**Follow-ups:**
- How do you find N+1 in an existing app?
- Can N+1 happen without an ORM? (yes, any loop that calls the database)

**Avoid saying:** "N+1 is only an EF problem." Any code that queries inside a loop has it, including Dapper and ADO.NET.

### Q2. What is the difference between eager, lazy and explicit loading?

**Say this first:** Eager loading loads related data in the same query, using `Include`. Lazy loading loads it automatically the first time you touch the navigation property. Explicit loading loads it later when you ask, with `Entry().Collection().Load()`. Eager is the safe default for APIs. Lazy is convenient but hides queries.

<details>
<summary>Deeper answer</summary>

| | Eager | Lazy | Explicit |
| --- | --- | --- | --- |
| When related data loads | With the main query | On first access | When you call `Load()` |
| Queries | One (or a few with split) | One per access | One per `Load()` |
| Risk | Loading too much | N+1, hidden queries | Forgetting to load |
| Setup in EF Core | `Include` | Proxies package + `virtual` | `Entry(...).Collection/Reference(...).Load()` |

Explicit loading can also filter or count without loading everything:

```csharp
int openCount = await db.Entry(customer).Collection(c => c.Orders)
    .Query().CountAsync(o => o.Status == "Open"); // runs a COUNT only
```

</details>

**Follow-ups:**
- Is lazy loading on by default in EF Core?
- What does `Query()` on a navigation entry do?

**Avoid saying:** "Eager loading is always faster." Including big collections you do not need is slower than a small second query.

### Q3. How do you find N+1 queries in a running application?

**Say this first:** I count the SQL queries per request. In development, I turn on EF logging with `LogTo` and watch for the same SELECT repeating. On the server, I use SQL Server Profiler or Extended Events. In Azure, Application Insights shows each SQL dependency call per request, so a request with 300 calls stands out.

<details>
<summary>Deeper answer</summary>

Tools I use:

- **EF Core logging** (`LogTo`, or `ILoggerFactory` in ASP.NET Core). Look for repeated statements with different parameter values.
- **EF6:** `db.Database.Log = s => Debug.WriteLine(s);`.
- **SQL Server:** Extended Events or Profiler filtered on the app name. Query Store shows queries with very high execution counts.
- **Application Insights:** the end-to-end transaction view lists every SQL dependency with its time.
- **MiniProfiler:** shows the query count on the page while you test.

A simple team rule helps: a list endpoint should run a fixed number of queries, whatever the page size.

</details>

**Follow-ups:**
- How would you write a test that fails on N+1?
- What does Query Store show you?

**Avoid saying:** "I check if the page feels slow." With small test data, N+1 does not feel slow. It shows up only with real data.

### Q4. What is the cartesian explosion, and what is a split query?

**Say this first:** When you include two or more collections, the JOIN repeats each parent row for every combination of children. A customer with 100 orders and 50 addresses becomes 5,000 rows. `AsSplitQuery()`, in EF Core 5 and later, runs one query per collection instead. EF then stitches the results together.

<details>
<summary>Deeper answer</summary>

Split queries trade one big query for a few smaller ones. Trade-offs:

- **More round trips.** Three queries instead of one.
- **Consistency.** Data may change between the queries, unless you use a transaction with a suitable isolation level.
- **Paging.** With `Skip` and `Take`, add an `OrderBy` on a unique key. Otherwise each split query may pick different rows.

You can make split the default for a context with `UseQuerySplittingBehavior(QuerySplittingBehavior.SplitQuery)` in `UseSqlServer` options. Then use `AsSingleQuery()` where one query is better.

Before EF Core 3.0, `Include` always split collections. EF Core 3.0 changed it to one query, and EF Core 5 brought splitting back as an option.

</details>

**Follow-ups:**
- When is a single query better than a split query?
- Why does paging need an `OrderBy` with split queries?

**Avoid saying:** "Split queries are always faster." With small collections, one query is often faster.

### Q5. Why is lazy loading risky in a Web API?

**Say this first:** When the API returns an entity, the JSON serializer reads every navigation property. With lazy loading on, each read runs a query, so one response can run hundreds of queries. It can also loop forever between a customer and its orders. So I turn lazy loading off in APIs and return DTOs.

<details>
<summary>Deeper answer</summary>

Problems you see:

- **N+1 during serialization.** It happens after your controller code, so it is hard to spot.
- **Reference loops.** `Customer.Orders[0].Customer.Orders...`. `System.Text.Json` throws by default on cycles. In Web API 2, Json.NET throws "Self referencing loop detected" by default.
- **Disposed context.** If the context is already disposed, EF6 throws "The ObjectContext instance has been disposed". EF Core logs a warning or throws, depending on settings.
- **Too much data.** Whole entity graphs go to the client, including columns the UI never uses.

The fix is the same in every version: project into DTOs with `Select`, and keep lazy loading off.

</details>

**Follow-ups:**
- How did you turn off lazy loading in EF6? (`Configuration.LazyLoadingEnabled = false`)
- Why return DTOs instead of entities?

**Avoid saying:** "Set ReferenceLoopHandling to Ignore and the problem is solved." That hides the loop, but the extra queries still run.

### Q6. When should you use Include, and when should you use Select?

**Say this first:** I use `Select` projection for read-only screens and API responses. It fetches only the columns I need and does not track entities. I use `Include` when I need full entities that I will change and save, such as an order with its lines.

<details>
<summary>Deeper answer</summary>

With `Select`, EF writes the joins itself from the navigations you use. `Include` is not needed, and EF ignores it if the result is not an entity.

```csharp
var dto = await db.Orders
    .Where(o => o.Id == id)
    .Select(o => new OrderDto
    {
        Id = o.Id,
        CustomerName = o.Customer.Name,          // join written by EF
        Lines = o.Lines.Select(l => new LineDto { Product = l.Product.Name, Qty = l.Quantity }).ToList()
    })
    .SingleOrDefaultAsync();
```

`Select` results are not tracked, so no snapshot memory is used.

</details>

**Follow-ups:**
- Does a projection need `AsNoTracking()`? (no, DTOs are not tracked)
- How would you use AutoMapper's `ProjectTo` here?

**Avoid saying:** "Include is the only way to get related data." Projection is often better.

### Q7. Can the N+1 problem happen between Angular and the API?

**Say this first:** Yes. If the Angular page loads a list of 50 orders, then calls `/api/customers/{id}` for each row, that is 51 HTTP calls. It is the same problem one level up. The fix is an API that returns what the screen needs in one call, such as orders with the customer name in the DTO.

<details>
<summary>Deeper answer</summary>

Other fixes:

- A batch endpoint, such as `GET /api/customers?ids=1,2,3`.
- Caching small lookup data, like a list of statuses, once in an Angular service.
- A backend-for-frontend (BFF), an API shaped around one front end. It joins data for each screen.

Using `forkJoin` to send the 50 calls at the same time is faster than one by one. But it is still 50 calls, and 50 database queries on the server.

</details>

**Follow-ups:**
- What is a backend-for-frontend?
- How do you cache lookup data in Angular?

**Avoid saying:** "forkJoin fixes it because the calls run in parallel." It hides the delay, but the server still does all the work.

## Mistakes in real projects

1. **Lazy loading in a loop.** One page runs hundreds of queries. Fix: project with `Select`, or `Include` before the loop.
2. **Returning entities from controllers.** The serializer walks the graph, runs lazy queries and hits loops. Fix: return DTOs.
3. **Including everything "just in case".** `Include` on five collections makes huge, slow queries. Fix: include only what the screen uses, or project.
4. **Repository called inside a loop.** `GetAddress(customerId)` for each customer is N+1, even with no lazy loading. Fix: one query with `Contains` on all IDs, then group in memory.
5. **Testing with ten rows.** N+1 never looks slow in development. Fix: log query counts, and test with production-sized data.

## Compare with

| | Eager (`Include`) | Projection (`Select`) | Lazy loading |
| --- | --- | --- | --- |
| Queries | One (or few with split) | One | One per navigation access |
| Columns fetched | All columns of each entity | Only the ones you pick | All columns, per access |
| Tracked | Yes, by default | No (for DTOs) | Yes |
| Best for | Load, change, save | Lists, reports, API reads | Rarely; small desktop apps |
| N+1 risk | No | No | High |

The next page, "Tracking vs AsNoTracking and EF Core performance", covers more ways to make reads fast.

## Where I used this

- Did you ever find a page that ran hundreds of queries? How did you find it, and what was the fix?
- Is lazy loading on in your EF6 project? Did you ever turn it off, and what broke?
- Which list screen in your app would gain most from a `Select` projection?
- Did your Angular app ever call the API once per row? How did you change the API?

## Remember this

- N+1 = one query for the list + one per item. It hides in loops and in JSON serialization.
- Fix with `Select` projection first, then `Include`. Batch with `Contains` for repository loops.
- EF6 lazy loads by default. EF Core does not; it needs the Proxies package and `virtual`.
- Two or more collection includes: use `AsSplitQuery()` (EF Core 5+) to avoid the cartesian explosion.
- Find it by counting queries: `LogTo`, Profiler or Extended Events, Application Insights.
