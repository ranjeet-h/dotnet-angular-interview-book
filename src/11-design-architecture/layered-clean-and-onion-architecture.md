# Layered, clean and onion architecture

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A WebForms page has SQL queries in the button click. The same discount rule is copied in six pages. When the rule changes, the team fixes five pages and forgets one.

So the team makes layers: screens, business code and data code. That helps. But the business layer still uses `SqlConnection` and `DbContext` directly. You cannot test a rule without a database. Moving from EF6 to EF Core touches every business class.

Architecture styles answer one question: which code is allowed to know about which other code?

## The idea in plain words

**Layered architecture** is like a restaurant. The waiter takes the order. The kitchen cooks. The store room keeps the food. The waiter talks to the kitchen, and the kitchen talks to the store room. Nobody skips a step.

**Clean and onion architecture** put the recipe in the centre. The recipe does not care which waiter brings the order. It does not care which market the onions come from. You can change the waiter or the market, and the recipe stays the same.

- **Layered (n-layer):** each layer calls the layer below it. The business layer depends on the data layer.
- **Onion and clean:** the business code is in the centre and depends on nothing. The database and the UI are on the outside and depend on the centre.

The main rule is the **dependency rule**: code may point only towards the centre. Code in the centre never names a class from outside.

## How it works

The classic three layers:

1. **Presentation:** controllers, Razor pages or the API.
2. **Business logic (BLL):** rules and calculations.
3. **Data access (DAL):** SQL, ADO.NET or EF.

Clean architecture in .NET usually has four projects:

1. **Domain:** entities and rules. No NuGet packages for data or web.
2. **Application:** use cases, like "place order". It defines interfaces for what it needs, such as `IOrderRepository`.
3. **Infrastructure:** EF Core, email and file storage. It implements those interfaces.
4. **Web or API:** controllers and `Program.cs`. It wires everything with DI.

```mermaid
flowchart TD
    subgraph Layered
        P[Presentation] --> B[Business logic] --> D[Data access] --> S[(SQL Server)]
    end
    subgraph Clean
        W[API] --> AP[Application]
        I[Infrastructure: EF Core] --> AP
        AP --> DO[Domain]
        W -.->|only to register DI| I
    end
```

Look at the arrow from Infrastructure. In layered style, business code points to data code. In clean style, the arrow turns around: data code points to business code. This turn is the **dependency inversion principle**. The inner layer owns the interface, and the outer layer implements it.

At run time the call still goes from the handler to the database. Only the compile-time reference is turned around.

## Code you would write at work

The projects and their references:

```text
Shop.Domain           -> (nothing)
Shop.Application      -> Shop.Domain
Shop.Infrastructure   -> Shop.Application
Shop.Api              -> Shop.Application, Shop.Infrastructure (for DI only)
```

Domain: the rule lives in the entity. There is no EF attribute and no `using Microsoft.EntityFrameworkCore`.

```csharp
// Shop.Domain (.NET 6 and later)
public class Order
{
    public int Id { get; private set; }
    public decimal Total { get; private set; }
    public OrderStatus Status { get; private set; } = OrderStatus.Placed;

    public void Cancel()
    {
        if (Status == OrderStatus.Shipped)
            throw new InvalidOperationException("A shipped order cannot be cancelled.");
        Status = OrderStatus.Cancelled;
    }
}

public enum OrderStatus { Placed, Shipped, Cancelled }
```

Application: the use case, and the interface it needs.

```csharp
// Shop.Application
public interface IOrderRepository               // the inner layer owns this interface
{
    Task<Order?> GetAsync(int id, CancellationToken ct);
    Task SaveChangesAsync(CancellationToken ct);
}

public class CancelOrderUseCase
{
    private readonly IOrderRepository _orders;
    public CancelOrderUseCase(IOrderRepository orders) => _orders = orders;

    public async Task<bool> ExecuteAsync(int orderId, CancellationToken ct)
    {
        var order = await _orders.GetAsync(orderId, ct);
        if (order is null) return false;
        order.Cancel();                         // the rule is in the domain, not here
        await _orders.SaveChangesAsync(ct);
        return true;
    }
}
```

Infrastructure and API: the outside details.

```csharp
// Shop.Infrastructure
public class EfOrderRepository : IOrderRepository
{
    private readonly AppDbContext _db;
    public EfOrderRepository(AppDbContext db) => _db = db;
    public Task<Order?> GetAsync(int id, CancellationToken ct) =>
        _db.Orders.FirstOrDefaultAsync(o => o.Id == id, ct);
    public Task SaveChangesAsync(CancellationToken ct) => _db.SaveChangesAsync(ct);
}

// Shop.Api, Program.cs: the only place that knows both sides
builder.Services.AddScoped<IOrderRepository, EfOrderRepository>();
builder.Services.AddScoped<CancelOrderUseCase>();
```

You can guard the rule with a test. This one uses the NetArchTest package:

```csharp
[Fact]
public void Domain_does_not_depend_on_EF_Core()
{
    var result = Types.InAssembly(typeof(Order).Assembly)
        .ShouldNot().HaveDependencyOn("Microsoft.EntityFrameworkCore")
        .GetResult();
    Assert.True(result.IsSuccessful);   // the build fails if someone breaks the rule
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework: WebForms | Code-behind often held UI, rules and SQL together. Teams added BLL and DAL class libraries. | "We moved the rules out of code-behind into a BLL project." |
| .NET Framework: MVC 5, Web API 2 with EF6 | Three layers with a repository are common. EF6 classes from an EDMX file are generated into the data project, so the domain depends on it. | "Our EDMX made the business layer depend on the data layer. Code First makes it easier to separate." |
| ASP.NET Core 1.0 to 5 | Built-in DI makes clean architecture easy. EF Core maps plain classes with the Fluent API. | "The domain has no EF attributes. The mapping is in Infrastructure." |
| ASP.NET Core 6 to 10 and later | Same idea. Many teams now use vertical slices or minimal APIs for smaller apps. | "The style is not tied to a version. I pick it by the size of the rules." |

## Interview questions

### Q1. Explain the architecture of your current project.

**Say this first:** It has three layers: an MVC front end, a business layer and a data layer with EF6 on SQL Server. Controllers are thin and call services. Services hold the rules and call repositories. We use a DI container to connect them.

<details>
<summary>Deeper answer</summary>

This is often the first question of the technical round. Prepare a two-minute answer with this order:

1. What the product does and who uses it.
2. The parts: Angular, API, database, jobs, and Azure services.
3. The path of one request from the click to the table.
4. One good choice and one thing you would change.

The last point shows seniority. For example: "The business layer uses `DbContext` directly, so tests need a database. In a new project I would put an interface there."

</details>

**Follow-ups:**
- Where do you put validation?
- What would you change if you started again?

**Avoid saying:** "We use MVC architecture" and nothing more. MVC is a pattern for the presentation layer. It is not the whole architecture.

### Q2. What is the difference between a layer and a tier?

**Say this first:** A layer is a logical split in the code, like separate projects. A tier is a physical split, like separate servers. Three layers can run on one server, which is one tier.

<details>
<summary>Deeper answer</summary>

An Angular app in the browser, an API on Azure App Service and Azure SQL are three tiers. Inside the API there can be four layers.

More tiers let you scale and secure each part. Each tier also adds a network call, which is slow and can fail. A call between layers in one process takes almost no time.

</details>

**Follow-ups:**
- Is your app 3-layer or 3-tier?
- Is the database a layer or a tier?

**Avoid saying:** "They are the same." Interviewers ask this to see if you know the difference.

### Q3. What is clean architecture?

**Say this first:** The business rules are in the centre and depend on nothing. The database, the UI and other services are on the outside. All references point inwards. So I can test the rules without a database.

<details>
<summary>Deeper answer</summary>

The name comes from Robert C. Martin. The rings are entities, use cases, interface adapters, and frameworks. In .NET we map them to Domain, Application, Infrastructure and API.

What you gain:

- Fast unit tests for rules and use cases.
- You can change EF Core, the email vendor or the UI with little effect on the rules.
- A new developer sees the use cases by name.

What you pay: more projects, more interfaces and more mapping between objects.

</details>

**Follow-ups:**
- Which layer defines `IOrderRepository`? (Application or Domain. Never Infrastructure.)
- Why does the API project reference Infrastructure? (Only to register the classes in DI.)

**Avoid saying:** "Clean architecture means four projects." The rule is about the direction of references. The number of projects is only a habit.

### Q4. What is the difference between onion, clean and hexagonal architecture?

**Say this first:** They share one idea: business code in the centre and dependencies pointing inwards. The names and drawings are different. In daily .NET work, the project structure looks nearly the same.

<details>
<summary>Deeper answer</summary>

- **Hexagonal (ports and adapters)**, by Alistair Cockburn: a **port** is an interface, and an **adapter** is the class that connects it to the outside. It treats the UI and the database as equal outside parts.
- **Onion**, by Jeffrey Palermo: rings around the domain model, with domain services and application services as rings.
- **Clean**, by Robert C. Martin: brings these ideas together and puts use cases at the front.

If the interviewer asks which one you use, name one, then draw your project references.

</details>

**Follow-ups:**
- Which one did you use, and why?
- What is a port in your project?

**Avoid saying:** "Onion is old and clean is new, so clean is better." They follow the same rule.

### Q5. What is wrong with traditional layered architecture?

**Say this first:** The business layer depends on the data layer. So a database change can reach the rules, and tests need a database or heavy mocks. For small apps, this is fine. It hurts when the rules are complex.

<details>
<summary>Deeper answer</summary>

Two more problems appear with time:

- **Pass-through layers.** A service method only calls the repository method with the same name. You write three files and get no value.
- **Changes cut through all layers.** One new field needs edits in the controller, DTO, service, repository and SQL.

You can fix the first problem in the same layered app. Put the repository interface in the business project. Let the data project reference the business project. That one change gives you most of the value of clean architecture.

</details>

**Follow-ups:**
- Can a controller call the repository directly? (In a simple read, some teams allow it. Agree on one rule for the team.)
- How would you move an old layered app to clean architecture? (One module at a time, starting with interfaces.)

**Avoid saying:** "Layered architecture is bad." Most working business apps use it.

### Q6. Do you need the repository pattern with EF Core in clean architecture?

**Say this first:** It depends. `DbContext` is already a unit of work, and `DbSet` works like a repository. I add a repository when I want the Application project free of EF Core, or when I need one clear place for complex queries.

<details>
<summary>Deeper answer</summary>

There are two common choices. The page on [repository and unit of work](../06-data/repository-and-unit-of-work.md) has more detail.

1. **Repository per aggregate root.** Application has no EF reference. Tests use a fake. You write more code.
2. **`IAppDbContext` interface in Application.** It exposes `DbSet<Order>`. This is less code, but Application now references the EF Core package.

Avoid the generic `IRepository<T>` with `GetAll()` that returns `IQueryable<T>`. It hides nothing, and the queries spread everywhere.

</details>

**Follow-ups:**
- How do you share one transaction across two repositories?
- How do you test code that uses `DbContext`?

**Avoid saying:** "Yes, always, because we may change the database." Teams rarely change the database. Testing and clear code are better reasons.

### Q7. What is vertical slice architecture?

**Say this first:** It groups code by feature and not by layer. Everything for "Place order" sits in one folder: the endpoint, the handler, the validation and the query. A change for one feature touches one folder.

<details>
<summary>Deeper answer</summary>

```text
Features/
  Orders/
    PlaceOrder.cs      // request, validator, handler, endpoint
    CancelOrder.cs
    GetOrderList.cs
```

Each slice can use its own style. A simple read can use Dapper. A complex command can use the domain model.

The risk is copied code between slices. Move shared business rules to the domain model. Do not share too early.

You can mix it with clean architecture: keep Domain and Infrastructure projects, and use feature folders inside Application.

</details>

**Follow-ups:**
- When would you choose slices over layers?
- How does this fit with CQRS? (Very well. One slice is one command or one query.)

**Avoid saying:** "Slices mean no structure." The structure is by feature.

### Q8. When is clean architecture too much?

**Say this first:** For a small CRUD app, an internal tool or a short-lived service. If most use cases only save a form, the extra projects and mapping give little value. I would use one project with feature folders.

<details>
<summary>Deeper answer</summary>

Ask three questions before you choose:

1. How many real business rules are there?
2. How long will the app live, and how many people will work on it?
3. How likely is a change in the outside parts?

You can start small and split later. This works if the rules are already in their own classes.

</details>

**Follow-ups:**
- How do you stop the rules from being broken over time? (Architecture tests, code reviews and project references.)
- How many projects does your solution have? Is that too many?

**Avoid saying:** "I always start with clean architecture." A senior developer explains the cost too.

## Mistakes in real projects

1. **The interface in the wrong project.** `IOrderRepository` sits in Infrastructure, so Application must reference Infrastructure. Fix: move the interface inwards.
2. **Anemic domain.** Entities have only get and set, and all rules sit in services. Fix: move rules like "cannot cancel a shipped order" into the entity.
3. **EF entities returned from the API.** The JSON changes when the table changes, and private columns leak out. Fix: return DTOs.
4. **Mapping for no reason.** The same five fields are copied through four classes. Fix: map only where the shapes are truly different.
5. **Business rules in controllers or stored procedures and also in C#.** Two places give two answers. Fix: choose one home for each rule.

## Compare with

| | Layered | Clean / onion | Vertical slice |
| --- | --- | --- | --- |
| Code is grouped by | Technical layer | Distance from the business rules | Feature |
| Business code depends on | Data access | Nothing outside | Up to each slice |
| Testing the rules | Needs mocks or a database | Easy, no database | Easy if rules are in the domain |
| Best for | Simple to medium apps | Complex rules, long life | Many separate features |
| Main cost | Tight link to the database | More files and mapping | Copied code between slices |

## Where I used this

- Draw your current project: which project references which? Where do the arrows point?
- Which business rule can you test today without a database? Which one can you not test?
- Did you move code out of WebForms code-behind or fat controllers? What got better?
- If you started the project again, what would you keep and what would you change?

## Remember this

- Layered: business depends on data. Clean: data depends on business.
- The dependency rule: references point to the centre only.
- The inner layer owns the interface. The outer layer implements it.
- Layer is logical. Tier is physical.
- Small CRUD app: keep it simple. Complex rules and long life: clean architecture pays back.
