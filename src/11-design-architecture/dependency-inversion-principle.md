# Dependency inversion principle

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Your `OrderService` has the business rules. Inside it you wrote `new SmtpEmailSender()` and `new SqlOrderRepository()`. It works well.

Then the company decides to send messages by Azure instead of SMTP. A change in a small technical detail now forces a change in your most important class. You also cannot test the rules without a mail server.

The important code depends on the unimportant code. The dependency inversion principle turns this around.

## The idea in plain words

Think of the electric socket in your home. The wiring does not depend on a brand of fan. The fan does not depend on your house. Both follow one standard: the shape of the plug.

- Your house is the business code. It is the **high-level** part.
- The fan is the technical code, like SQL or email. It is the **low-level** part.
- The plug standard is the interface.

**Dependency inversion principle (DIP)** has two parts:

1. High-level code should not depend on low-level code. Both should depend on an **abstraction**, such as an interface.
2. The abstraction should not depend on details. The details should depend on the abstraction.

It is the "D" in SOLID.

## How it works

1. **Find the high-level code.** It holds the rules of the business, such as "an order above 5,000 gets free delivery".
2. **Find the low-level details.** SQL Server, SMTP, the file system, Azure Blob Storage, the clock.
3. **Write an interface in the words of the business.** Use `IOrderNotifier.OrderPlaced(order)`, not `ISmtpClient.Send(...)`.
4. **Put that interface next to the high-level code.** The business project owns it.
5. **Write the detail class in another project.** It references the business project and implements the interface.
6. **Connect them at startup.** This place is called the **composition root**. In ASP.NET Core it is `Program.cs`.

```mermaid
flowchart LR
    subgraph Before
      A1[OrderService] --> B1[SmtpEmailSender]
    end
    subgraph After
      A2[OrderService] --> I[IOrderNotifier]
      B2[AzureEmailNotifier] -.implements.-> I
    end
```

Look at the arrow to the email class. Before, the business code pointed to the detail. After, the detail points to the business interface. The direction is **inverted**. This gives the principle its name.

## Code you would write at work

Before: the rules know about SMTP and SQL Server.

```csharp
public class OrderService
{
    private readonly SqlOrderRepository _repository = new SqlOrderRepository();
    private readonly SmtpEmailSender _email = new SmtpEmailSender("smtp.company.com");

    public void PlaceOrder(Order order)
    {
        _repository.Insert(order);
        _email.Send(order.CustomerEmail, "Order placed"); // to change the tool, edit this class
    }
}
```

After: two projects. The interface lives with the business code.

```csharp
// Project: Shop.Core. It has no reference to SQL Server, SMTP or Azure.
public interface IOrderRepository { Task AddAsync(Order order); }
public interface IOrderNotifier   { Task OrderPlacedAsync(Order order); }

public class OrderService
{
    private readonly IOrderRepository _repository;
    private readonly IOrderNotifier _notifier;

    public OrderService(IOrderRepository repository, IOrderNotifier notifier)
    {
        _repository = repository;
        _notifier = notifier;
    }

    public async Task PlaceOrderAsync(Order order)
    {
        await _repository.AddAsync(order);
        await _notifier.OrderPlacedAsync(order); // "tell the customer", not "send SMTP"
    }
}

// Project: Shop.Infrastructure. It references Shop.Core, never the other way round.
public class SqlOrderRepository : IOrderRepository
{
    private readonly ShopDbContext _db;
    public SqlOrderRepository(ShopDbContext db) => _db = db;

    public async Task AddAsync(Order order)
    {
        _db.Orders.Add(order);
        await _db.SaveChangesAsync();
    }
}
```

The web project connects them (ASP.NET Core 6 and later):

```csharp
// Shop.Web, Program.cs: the composition root
builder.Services.AddScoped<IOrderRepository, SqlOrderRepository>();
builder.Services.AddScoped<IOrderNotifier, AzureEmailNotifier>(); // change the tool here only
builder.Services.AddScoped<OrderService>();
```

Now the test needs no database and no mail server:

```csharp
public class FakeNotifier : IOrderNotifier
{
    public int Calls;
    public Task OrderPlacedAsync(Order order) { Calls++; return Task.CompletedTask; }
}
// In the test: new OrderService(new FakeRepository(), new FakeNotifier())
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: WebForms | No constructor injection by default. ASP.NET 4.7.2 added a hook, `HttpRuntime.WebObjectActivator`, for DI in WebForms. | "In 4.6.1 we kept rules in a separate project behind interfaces. The page asked a container for the service." |
| .NET Framework 4.x: MVC 5, Web API 2 | The principle works fully. You add a container such as Autofac or Unity. | "Interfaces were in the core project, and Autofac connected them at startup." |
| ASP.NET Core 1.0 to 10 and later | A container is built in. The framework itself gives interfaces such as `ILogger<T>` and `IConfiguration`. | "`Program.cs` is our composition root." |
| .NET 8 and later | `TimeProvider` is a built-in abstraction for the clock. | "I inject `TimeProvider` instead of calling `DateTime.UtcNow`, so I can test dates." |
| Angular 2 to 22 | TypeScript interfaces do not exist at run time. Use an abstract class or an `InjectionToken` as the abstraction. | "I inject an abstract class and give the real class in the providers." |

## Interview questions

### Q1. What is the dependency inversion principle?

**Say this first:** Business code should not depend on technical details like SQL or email. Both should depend on an interface. So I can change the detail without touching the business rules.

<details>
<summary>Deeper answer</summary>

Without DIP, the arrow goes from rules to details: `OrderService` to `SqlOrderRepository`. With DIP, the business project owns `IOrderRepository`. The SQL project references the business project and implements the interface. So the arrow in the source code is reversed.

At run time, the order service still calls the SQL class. Only the source code dependency is inverted.

</details>

**Follow-ups:**
- What is high-level and what is low-level code?
- Which project should hold the interface?

**Avoid saying:** "It means using a DI container." You can follow the principle with no container at all.

### Q2. What is the difference between DIP, IoC and DI?

**Say this first:** DIP is a principle: depend on interfaces, not details. IoC is a wider idea: something outside my class controls the flow or the creation. DI is a technique: the object is passed in from outside.

<details>
<summary>Deeper answer</summary>

| Term | What it is | Example |
| --- | --- | --- |
| Dependency inversion (DIP) | A design rule | `OrderService` depends on `IOrderRepository` |
| Inversion of control (IoC) | A general idea | ASP.NET calls your action method; you do not call it |
| Dependency injection (DI) | A way to do it | Pass the repository in the constructor |
| IoC or DI container | A tool | Autofac, or the built-in container |

You can use DI and still break DIP. If the constructor takes the concrete class `SqlOrderRepository`, it is injected, but it is not inverted.

</details>

**Follow-ups:**
- Can you do DI without a container? (Yes, use `new` in the startup code.)
- Is a service locator also IoC?

**Avoid saying:** "All three are the same." This is the most common wrong answer on this topic.

### Q3. Where should the interface live?

**Say this first:** With the code that uses it, not with the code that implements it. So `IOrderRepository` is in the core project, and `SqlOrderRepository` is in the infrastructure project.

<details>
<summary>Deeper answer</summary>

If the interface sits in the SQL project, the core project must reference the SQL project. Then the core still depends on the detail, and nothing is inverted.

This is the main rule of **clean architecture** and **onion architecture**. All project references point inward, to the core. If a developer tries to use `SqlConnection` in the core, it does not compile, because the reference is not there.

</details>

**Follow-ups:**
- How do the layers look in clean architecture?
- Can you make a build check that stops wrong references?

**Avoid saying:** "It does not matter where the interface is."

### Q4. Do you need an interface for every class?

**Say this first:** No. I add one when the class talks to something outside, like a database, an API or the clock. I also add one when there are two or more implementations. A plain calculation class does not need it.

<details>
<summary>Deeper answer</summary>

An interface with one implementation is still useful at a border, because tests can use a fake. Inside the business code, extra interfaces only add files. A `PriceCalculator` with no outside calls can be used directly, even in tests.

Stable framework types such as `string`, `List<T>` and `StringBuilder` need no interface. They do not change in a way that hurts you.

</details>

**Follow-ups:**
- What is a stable dependency and what is a volatile one?
- How do you test code that uses `DateTime.Now`?

**Avoid saying:** "Yes, every class must have an interface, it is a best practice."

### Q5. What is a leaky abstraction?

**Say this first:** It is an interface that shows the detail it should hide. For example, `IOrderRepository` with a method that takes a `SqlTransaction`. The name says abstraction, but the caller still knows about SQL Server.

<details>
<summary>Deeper answer</summary>

Common leaks:

- A repository returns `IQueryable<Order>`. The caller then depends on what the database provider can translate.
- An interface method throws `SqlException`.
- A method is named `SendSmtpMail`.
- A parameter is of type `HttpContext` deep in the business code.

Fix it by using business words and your own types in the interface. This is the second half of the principle: abstractions should not depend on details.

</details>

**Follow-ups:**
- Would you return `IQueryable` from a repository?
- How do you handle a transaction across two repositories?

**Avoid saying:** "Any interface is a good abstraction."

### Q6. How would you bring this principle into an old .NET Framework app?

**Say this first:** I start with one class that hurts. I extract an interface for its database or email part and pass it in the constructor. I do not change the whole app at once.

<details>
<summary>Deeper answer</summary>

A safe path:

1. Pick one service with `new SqlSomething()` inside.
2. Extract the interface and add a constructor that takes it.
3. Keep a second constructor with no parameters that creates the real class. Old callers still work.
4. Write unit tests with a fake.
5. Later, add a container and remove the second constructor.

Step 3 is sometimes called **poor man's DI**. It is a bridge, not the final design. This work also helps a later move to modern .NET, because the core project has no `System.Web`.

</details>

**Follow-ups:**
- How do you handle static classes and `HttpContext.Current`?
- Why does this help a migration?

**Avoid saying:** "It is not possible in .NET Framework." The principle works in any version.

### Q7. How do you do this in Angular?

**Say this first:** I inject an abstract class or an `InjectionToken`. The real class is set in the providers. I cannot inject a TypeScript interface, because it is removed at compile time.

<details>
<summary>Deeper answer</summary>

```typescript
export abstract class OrderApi {            // exists at run time, so DI can use it
  abstract getOrders(): Observable<Order[]>;
}

@Injectable()
export class HttpOrderApi extends OrderApi {
  private http = inject(HttpClient);
  getOrders() { return this.http.get<Order[]>('/api/orders'); }
}

// app.config.ts. In a test, provide a fake class for the same token.
providers: [provideHttpClient(), { provide: OrderApi, useClass: HttpOrderApi }]
```

The component calls `inject(OrderApi)`. It does not know which class it gets.

For most apps, a normal service class is enough. Tests can replace it with the same `provide` syntax.

</details>

**Follow-ups:**
- What is an `InjectionToken`?
- When is the extra abstract class worth it?

**Avoid saying:** "Angular injects interfaces, just like C#."

## Mistakes in real projects

1. **The interface is in the infrastructure project.** The core still references it. Fix: move the interface to the core project.
2. **The interface copies a library.** `ISmtpWrapper` has the same methods as `SmtpClient`. Fix: name what the business needs, like `IOrderNotifier`.
3. **`DateTime.Now` inside business rules.** Tests fail on some days. Fix: inject a clock (`TimeProvider` in .NET 8 and later, or your own `IClock`).
4. **Entity Framework types in the core service.** The rules now depend on EF. Some teams accept this to keep the code small. Fix: decide it as a team, and write down why.
5. **Passing the container around.** A class takes `IServiceProvider` and asks for what it wants. Fix: list real dependencies in the constructor.

## Compare with

| | Dependency inversion (DIP) | Dependency injection (DI) |
| --- | --- | --- |
| Type | Principle | Technique |
| Question | "What should my class depend on?" | "How does my class get the object?" |
| Answer | An interface owned by the business code | From outside, usually in the constructor |
| Needs a container? | No | No, but a container helps |

See [dependency injection and service lifetimes](../05-aspnet-core/dependency-injection.md) for lifetimes. See [dependency injection in MVC 5](../03-classic-dotnet-framework/dependency-injection-in-mvc-5-unity-autofac-ninject.md) for older apps.

## Where I used this

- Which project in your solution holds the interfaces? Which way do the references go?
- Did you ever change an email, storage or payment provider? How many files changed?
- Which class was impossible to test because of `new` or a static call? How did you fix it?
- Did clean interfaces help you plan a move from .NET Framework 4.6.1?

## Remember this

- DIP: rules and details both depend on an interface.
- The business code owns the interface. The detail implements it.
- DIP is the principle, DI is the technique, a container is the tool.
- Use business words in the interface, not SQL or SMTP words.
- Add interfaces at the borders: database, API, email, clock. Not for every class.
