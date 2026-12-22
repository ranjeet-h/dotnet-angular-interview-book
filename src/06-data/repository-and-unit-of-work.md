# Repository and Unit of Work

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Open almost any .NET Framework project from 2012 to 2018. You will find `GenericRepository<T>`, a `UnitOfWork` class with ten repository properties, and services that call them. Many teams copied this from tutorials.

Now the team moves to EF Core. Someone asks: "EF Core already has `DbSet` and `DbContext`. Why do we have three extra layers?" Interviewers ask this question to check if you follow patterns blindly or understand when they help.

## The idea in plain words

**Repository.** Think of a library counter. You ask the librarian for "the book on SQL Server tuning". You do not walk into the store room or know which shelf it is on. The librarian hides how books are stored.

**Unit of Work.** Think of a supermarket billing counter. You collect rice, oil and soap in one cart. At the counter, you pay once for everything. If your card fails, you buy nothing. Nobody bills you item by item.

- A **repository** is a class that hides data access behind simple methods, like `GetById` and `Add`. Your business code asks it for objects. It does not write SQL or LINQ itself.
- A **unit of work** keeps track of all changes in one business operation. At the end, it saves them together, in one transaction. A **transaction** means all the changes succeed together, or none of them happen.

## How it works

1. A service, such as `OrderService`, needs to place an order.
2. It asks `IOrderRepository` for the customer's open cart, and asks `IProductRepository` for the products.
3. It changes objects in memory: it adds an order and reduces stock.
4. It calls `unitOfWork.SaveChangesAsync()` once.
5. The unit of work saves all the changes in one transaction. If one fails, all are rolled back.

In EF Core, this already exists:

- `DbSet<Order>` behaves like a repository for orders.
- `DbContext` is a unit of work. Its change tracker remembers all changes, and `SaveChanges` writes them in one transaction.

Microsoft's own docs say this. So the real question is not "how to build them". It is "do I need my own layer on top of EF?"

```mermaid
flowchart LR
    C[Controller] --> S[OrderService]
    S -->|GetCartAsync| OR[IOrderRepository]
    S -->|GetByIdsAsync| PR[IProductRepository]
    S -->|SaveChangesAsync once| U[IUnitOfWork]
    OR --> DB[(AppDbContext)]
    PR --> DB
    U --> DB
    DB -->|one transaction| SQL[(SQL Server)]
```

All three use the **same** scoped `DbContext` in one request. That is why one `SaveChanges` saves the work of both repositories.

## Code you would write at work

**A specific repository.** Methods have business names. They return finished results, not `IQueryable`:

```csharp
public interface IOrderRepository
{
    Task<Order?> GetWithItemsAsync(int orderId);
    Task<IReadOnlyList<OrderSummaryDto>> GetRecentForCustomerAsync(int customerId, int take);
    void Add(Order order); // no SaveChanges here: the unit of work saves
}

public class OrderRepository : IOrderRepository
{
    private readonly AppDbContext _db;
    public OrderRepository(AppDbContext db) => _db = db;

    public Task<Order?> GetWithItemsAsync(int orderId) =>
        _db.Orders.Include(o => o.Items).FirstOrDefaultAsync(o => o.Id == orderId);

    public async Task<IReadOnlyList<OrderSummaryDto>> GetRecentForCustomerAsync(int customerId, int take) =>
        await _db.Orders.AsNoTracking()
            .Where(o => o.CustomerId == customerId)
            .OrderByDescending(o => o.CreatedAt)
            .Take(take)
            .Select(o => new OrderSummaryDto(o.Id, o.CreatedAt, o.Total))
            .ToListAsync();

    public void Add(Order order) => _db.Orders.Add(order);
}
```

**The unit of work** is a thin wrapper over the same `DbContext`:

```csharp
public interface IUnitOfWork
{
    Task<int> SaveChangesAsync(CancellationToken ct = default);
}

// AppDbContext can implement it directly: public class AppDbContext : DbContext, IUnitOfWork
```

**A service that uses both:**

```csharp
public class OrderService
{
    private readonly IOrderRepository _orders;
    private readonly IProductRepository _products;
    private readonly IUnitOfWork _uow;

    public OrderService(IOrderRepository orders, IProductRepository products, IUnitOfWork uow)
    { _orders = orders; _products = products; _uow = uow; }

    public async Task<int> PlaceOrderAsync(int customerId, int productId, int qty)
    {
        var product = await _products.GetByIdAsync(productId)
                      ?? throw new NotFoundException("Product not found");
        product.ReduceStock(qty);                          // business rule lives in the entity
        var order = Order.Create(customerId, product, qty);
        _orders.Add(order);

        await _uow.SaveChangesAsync();                     // one transaction for stock + order
        return order.Id;
    }
}
```

**Registration** (ASP.NET Core 6 and later). Everything is scoped, so all share one `DbContext` per request:

```csharp
builder.Services.AddDbContext<AppDbContext>(o => o.UseSqlServer(connString));
builder.Services.AddScoped<IUnitOfWork>(sp => sp.GetRequiredService<AppDbContext>());
builder.Services.AddScoped<IOrderRepository, OrderRepository>();
builder.Services.AddScoped<IProductRepository, ProductRepository>();
```

**The generic repository many old projects have.** Know it, and know its problems:

```csharp
// Common in EF6 projects. It mostly copies what DbSet already does.
public interface IRepository<T> where T : class
{
    IQueryable<T> GetAll();   // leaks IQueryable: callers write any query, the layer hides nothing
    T GetById(int id);
    void Insert(T entity);
    void Delete(T entity);
    void Save();              // a Save per repository breaks the unit of work idea
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ADO.NET era (.NET Framework 1.x to 3.x) | Repositories or "DAL" classes wrapped `SqlCommand` and stored procedures. A clear win: they hid a lot of plumbing. | "With raw ADO.NET, a data access layer saved a lot of repeated code." |
| EF4 to EF6 (.NET Framework 4.x) | Generic repository plus `UnitOfWork` was very common in MVC tutorials. One reason: `DbContext` was hard to fake in unit tests. EF6 made `DbSet` members virtual, so mocking became possible. | "Our MVC 5 project had a generic repository and unit of work. It helped testing back then." |
| EF Core 1.0 to 10 and later | `DbSet` is a repository and `DbContext` is a unit of work. Microsoft's guidance: a custom repository is optional. Use one per aggregate when the domain is rich, or skip it for simple CRUD. | "With EF Core I add repositories only when they hide real query logic, not as a copy of DbSet." |
| Testing in EF Core | The in-memory provider does not behave like SQL Server. Microsoft does not recommend it for testing. Prefer SQLite in-memory, or a real SQL Server in a container. | "We test repositories against real SQL Server in a container, and fake the repository in service tests." |

## Interview questions

### Q1. What is the Repository pattern?

**Say this first:** A repository hides data access behind simple methods, such as `GetById`, `Add` and `GetRecentOrders`. Business code asks the repository for objects. It does not know if the data comes from EF, Dapper or an API.

<details>
<summary>Deeper answer</summary>

Martin Fowler describes it as an object that works like an in-memory collection of domain objects. In **Domain-Driven Design (DDD)**, you make one repository per **aggregate root**. An aggregate root is the main entity of a group that is saved together, like `Order` with its `OrderItems`.

Benefits:

- Business code does not repeat queries.
- Complex queries live in one place with a clear name.
- Service tests can use a fake repository.

</details>

**Follow-ups:**
- What is an aggregate root?
- Would you make one repository per table? (No, one per aggregate.)

**Avoid saying:** "Repository means one class per table with CRUD methods." That is a table gateway, and it usually adds no value over `DbSet`.

### Q2. What is Unit of Work?

**Say this first:** Unit of Work keeps track of all changes in one business operation. At the end, it saves them together in one transaction. In EF, the `DbContext` is the unit of work, and `SaveChanges` is the commit.

<details>
<summary>Deeper answer</summary>

Without a unit of work, each repository saves on its own. Then placing an order could save the order and fail on the stock update. The data is now wrong.

With a unit of work:

1. All repositories in the request share one `DbContext`.
2. They only add or change objects.
3. The service calls `SaveChanges` once.
4. EF wraps all the SQL in one transaction.

If you need two `SaveChanges` calls in one operation, use `BeginTransactionAsync` and commit at the end.

</details>

**Follow-ups:**
- How do the repositories share the same `DbContext`? (Scoped lifetime in DI.)
- What if one operation touches SQL Server and a message queue? (Use the outbox pattern.)

**Avoid saying:** "Unit of Work is a class that holds all repositories." That is one way to build it, not what it means.

### Q3. Do we need a repository layer with EF Core?

**Say this first:** Not always. `DbSet` is already a repository, and `DbContext` is already a unit of work. I add my own repository when it hides real query logic, keeps the domain clean, or makes service tests easier. For simple CRUD, I use the `DbContext` directly in the service.

<details>
<summary>Deeper answer</summary>

When a repository helps:

- **Rich domain (DDD):** the domain project should not reference EF Core.
- **Complex, repeated queries:** one named method instead of the same LINQ in five services.
- **More than one data source:** some data from SQL Server, some from an API or Cosmos DB.
- **Testing services:** fake `IOrderRepository` instead of setting up a database.

When it does not help:

- Small CRUD apps. The layer is only extra code.
- A generic repository that copies `DbSet` method by method.
- When it hides useful EF features, like `Include`, projection and `AsNoTracking`.

A good answer shows you can choose. "It depends on the domain, and here is how I decide."

</details>

**Follow-ups:**
- What would you do in a new .NET 8 microservice with five tables?
- How do you keep EF Core out of the domain layer?

**Avoid saying:** "Repository is always required for clean code." Or the opposite: "Repository is an anti-pattern." Both are too strong.

### Q4. What is wrong with a generic repository?

**Say this first:** A generic `IRepository<T>` usually copies what `DbSet<T>` already does. If it returns `IQueryable`, it hides nothing, because callers still write LINQ. If each repository has its own `Save`, it breaks the unit of work.

<details>
<summary>Deeper answer</summary>

Typical problems:

1. **No business meaning.** `GetAll()` and `Find(predicate)` do not say what the query is for.
2. **Leaky.** Returning `IQueryable<T>` lets every caller build its own query. The data layer no longer controls what SQL runs.
3. **Hides EF features.** You lose `Include`, `AsNoTracking` and projections, or you add them back as more generic methods.
4. **Load everything.** `GetAll().ToList()` then filtering in memory is a common bug.

A middle path: a small generic base for `GetById`, `Add` and `Remove`, plus specific methods in each repository.

</details>

**Follow-ups:**
- What is the specification pattern? (An object that holds one query's filter, includes and order. The repository runs it.)
- How would you refactor a big generic repository?

**Avoid saying:** "Generic repository is fine because it reduces code." It often adds code and hides the data access you need to tune.

### Q5. Should a repository return IQueryable or IEnumerable?

**Say this first:** I prefer finished results, like `List<T>`, a DTO or one entity. `IQueryable` lets callers change the query after it leaves the repository. Then the repository no longer controls the SQL. `IEnumerable` from a repository should be already loaded, not a lazy query.

<details>
<summary>Deeper answer</summary>

`IQueryable` is a query that has not run yet. If a controller adds `.Where(...)` and `.ToList()`, that runs SQL outside the data layer. It may also run after the `DbContext` is disposed, which throws an error.

Some teams allow `IQueryable` inside the infrastructure layer only, for example to feed a paging helper. That is fine if it never reaches controllers or views.

</details>

**Follow-ups:**
- What is the difference between `IQueryable` and `IEnumerable`?
- How do you support paging and filtering without `IQueryable`? (Pass a filter object or a specification.)

**Avoid saying:** "IQueryable is always better because it is faster." It is not faster. It only moves query building to the caller.

### Q6. Where should SaveChanges be called: in the repository or in the service?

**Say this first:** In the service, or in a unit of work called by the service, once per business operation. If each repository method calls `SaveChanges`, one operation becomes many transactions. A failure in the middle leaves half-saved data.

<details>
<summary>Deeper answer</summary>

Bad:

```csharp
_orders.Add(order);       // calls SaveChanges inside
_products.Update(product); // calls SaveChanges inside: if this fails, the order is already saved
```

Good: repositories only change the context. The service calls `_uow.SaveChangesAsync()` once.

Some teams use a filter or middleware to call `SaveChanges` at the end of each request. That works, but it hides when saving happens. I prefer an explicit call in the service.

</details>

**Follow-ups:**
- How do you raise domain events after saving?
- What about background jobs? (Create a scope per job and save once per job item.)

**Avoid saying:** "Each repository should save its own data." That breaks the unit of work.

### Q7. How do you unit test code that uses EF Core?

**Say this first:** For services, I fake the repository interfaces with Moq or NSubstitute. For repositories and queries, I test against a real database, usually SQL Server in a Docker container or LocalDB. I avoid the EF Core in-memory provider for this, because it does not behave like SQL Server.

<details>
<summary>Deeper answer</summary>

The in-memory provider has no real SQL, no transactions and no relational constraints. A query can pass in the test and fail on SQL Server. Microsoft's docs advise against using it for testing.

Options, from fast to realistic:

1. **Fake repositories** for service logic.
2. **SQLite in-memory** for fast tests with a real SQL engine. It still differs from SQL Server in places.
3. **SQL Server in a container**, for example with the Testcontainers library, in the CI pipeline in Azure DevOps.

In EF6 days, people mocked `DbSet` with Moq. It needs a lot of setup, and LINQ against a fake list does not match real SQL either.

</details>

**Follow-ups:**
- How do you run database tests in an Azure DevOps pipeline?
- What is the difference between a unit test and an integration test here?

**Avoid saying:** "We use the InMemory provider, so our queries are tested." They are tested against LINQ to Objects, not SQL Server.

### Q8. How does Unit of Work relate to database transactions?

**Say this first:** One `SaveChanges` call already runs in one transaction. So one unit of work with one save is atomic. If an operation needs more than one `SaveChanges`, or mixes EF with Dapper, I open an explicit transaction and commit it at the end.

<details>
<summary>Deeper answer</summary>

```csharp
await using var tx = await _db.Database.BeginTransactionAsync();
_db.Orders.Add(order);
await _db.SaveChangesAsync();                 // need the new order Id
_db.Invoices.Add(Invoice.For(order.Id));
await _db.SaveChangesAsync();
await tx.CommitAsync();                       // both or neither
```

A unit of work cannot cover two different systems, like SQL Server and Azure Service Bus. For that, use the **outbox pattern**. You save the message in a SQL table inside the same transaction. A background job sends it later.

</details>

**Follow-ups:**
- What is the outbox pattern?
- What is `TransactionScope`, and when is it risky? (It can escalate to a distributed transaction.)

**Avoid saying:** "Unit of Work makes distributed transactions safe." It works only inside one database connection.

## Mistakes in real projects

1. **SaveChanges inside every repository method.** One operation becomes many transactions. Fix: save once in the service or unit of work.
2. **Repositories with different `DbContext` objects.** Someone registers a repository as transient with its own context. One save does not see the other's changes. Fix: make the context and repositories scoped.
3. **Returning `IQueryable` to controllers.** Queries run in views or after the context is disposed. Fix: return lists or DTOs.
4. **Generic `GetAll()` then filter in memory.** The whole table loads for one row. Fix: specific methods with `Where` in SQL.
5. **Testing with the EF in-memory provider only.** Tests pass, production fails on SQL translation or constraints. Fix: integration tests on real SQL Server.

## Compare with

| | Your own repository + UoW | DbContext used directly | Generic repository |
| --- | --- | --- | --- |
| Extra code | Some | None | Some, often wasted |
| Hides EF from business code | Yes | No | Partly, if no `IQueryable` |
| Named, reusable queries | Yes | No, unless you add query classes | No |
| Easy to fake in service tests | Yes | Harder | Yes |
| Good for | DDD, complex domains, many data sources | Small CRUD apps, microservices | Old EF6 codebases you maintain |

See also: [EF Core: DbContext, DbSet and change tracking](ef-core-dbcontext-dbset-and-change-tracking.md) and [Dependency injection and service lifetimes](../05-aspnet-core/dependency-injection.md).

## Where I used this

- Does your current project have a generic repository? What would you change about it?
- Where is `SaveChanges` called in your code: repository, service or a filter?
- Name one complex query that you put behind a repository method. Why was it worth it?
- How do you test your data access code in Azure DevOps pipelines?

## Remember this

- Repository = hide data access behind business-named methods. Unit of Work = save all changes of one operation together.
- In EF, `DbSet` is a repository and `DbContext` is a unit of work.
- Add your own repository only when it hides real logic, keeps the domain clean, or helps tests.
- Call `SaveChanges` once per business operation, not inside each repository.
- Do not return `IQueryable` to callers. Test queries against real SQL Server.
