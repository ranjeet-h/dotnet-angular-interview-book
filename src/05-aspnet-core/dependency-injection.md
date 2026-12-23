# Dependency injection and service lifetimes

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A controller needs to save an order. So the developer writes `new SqlOrderRepository()` inside the controller. It works. Then the team wants a unit test that does not touch the real database. They cannot, because the controller always creates the real repository.

Later the company moves from SQL Server to an API. Now every class that wrote `new SqlOrderRepository()` must change. Dependency injection fixes both problems.

## The idea in plain words

Think of a hotel kitchen. The chef does not go to the market for vegetables. The kitchen manager buys them and hands them over. The chef only says, "I need tomatoes and onions."

- The chef is your class.
- The list of vegetables is the constructor parameters.
- The kitchen manager is the **DI container**.
- Changing the vegetable supplier does not change how the chef cooks.

**Dependency injection (DI)** means a class does not create the objects it needs. It asks for them, usually in its constructor, and something else passes them in.

A **dependency** is any object your class needs to do its work, like a repository, a logger or an email sender.

## How it works

In ASP.NET Core, DI is built in. It works in three steps.

1. **Register.** In `Program.cs`, you tell the container which class to give for which interface. For example: "When someone asks for `IOrderRepository`, give them `SqlOrderRepository`."
2. **Ask.** A class lists what it needs in its constructor, using interfaces.
3. **Resolve.** When a request comes in, ASP.NET Core creates the controller. It looks at the constructor, finds each dependency in the container, creates it, and passes it in. This is called **resolving** a service.

Every registration also has a **lifetime**. The lifetime decides how long one object lives and who shares it.

| Lifetime | One object per… | Good for |
| --- | --- | --- |
| Transient | every time it is asked for | small, light classes with no shared data |
| Scoped | one HTTP request | DbContext, unit of work, per-request data |
| Singleton | the whole app, until it stops | caches, configuration, shared clients that are thread-safe |

```mermaid
flowchart LR
    R[HTTP request] --> C[Controller created]
    C -->|asks for IOrderService| S[OrderService - scoped]
    S -->|asks for IOrderRepository| Repo[SqlOrderRepository - scoped]
    Repo -->|asks for AppDbContext| Db[AppDbContext - scoped]
    S -->|asks for ILogger| L[Logger - singleton]
```

Within one request, the controller, the service and the repository all get the **same** `AppDbContext`. The next request gets a new one.

## Code you would write at work

Registering and using services in ASP.NET Core (6 and later, minimal hosting):

```csharp
// Program.cs
var builder = WebApplication.CreateBuilder(args);

builder.Services.AddDbContext<AppDbContext>(options =>
    options.UseSqlServer(builder.Configuration.GetConnectionString("Default"))); // scoped by default

builder.Services.AddScoped<IOrderRepository, SqlOrderRepository>(); // shares the request's DbContext
builder.Services.AddScoped<IOrderService, OrderService>();
builder.Services.AddTransient<IPriceCalculator, PriceCalculator>(); // light, no state
builder.Services.AddSingleton<ICurrencyRates, CachedCurrencyRates>(); // one cache for the whole app

builder.Services.AddControllers();
var app = builder.Build();
app.MapControllers();
app.Run();
```

The class only asks for interfaces. It never uses `new` for its helpers:

```csharp
public class OrderService : IOrderService
{
    private readonly IOrderRepository _repository;
    private readonly ILogger<OrderService> _logger;

    // The container passes these in. In a unit test, you pass fakes instead.
    public OrderService(IOrderRepository repository, ILogger<OrderService> logger)
    {
        _repository = repository;
        _logger = logger;
    }

    public async Task<int> PlaceOrderAsync(Order order)
    {
        var id = await _repository.AddAsync(order);
        _logger.LogInformation("Order {OrderId} placed", id);
        return id;
    }
}
```

The same idea in classic ASP.NET MVC 5 on .NET Framework 4.x. MVC 5 has no built-in container, so teams add one, such as Autofac:

```csharp
// Global.asax.cs, Application_Start (ASP.NET MVC 5 with Autofac.Mvc5)
var builder = new ContainerBuilder();
builder.RegisterControllers(typeof(MvcApplication).Assembly);
builder.RegisterType<SqlOrderRepository>().As<IOrderRepository>().InstancePerRequest(); // like "scoped"
builder.RegisterType<OrderService>().As<IOrderService>().InstancePerRequest();

var container = builder.Build();
DependencyResolver.SetResolver(new AutofacDependencyResolver(container)); // MVC now asks Autofac
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: WebForms | No DI support in the framework. Teams use a service locator or property injection. | "WebForms had no constructor injection, so we used a container through a base page or a static locator." |
| .NET Framework 4.x: MVC 5, Web API 2 | No built-in container. You plug one in with `DependencyResolver` (MVC) or `HttpConfiguration.DependencyResolver` (Web API). Common choices: Unity, Autofac, Ninject, Simple Injector. | "In our .NET Framework app we used Autofac with InstancePerRequest, which is the same idea as scoped in Core." |
| ASP.NET Core 1.0 to 5 | Built-in container. Services registered in `Startup.ConfigureServices`. | "The container is built in. We registered services in ConfigureServices." |
| ASP.NET Core 6 to 10 and later | Same container. Registration moved to `Program.cs` with `builder.Services`. .NET 8 added **keyed services** (`AddKeyedScoped`, `[FromKeyedServices]`). | "Same lifetimes. Since .NET 8 we can register several implementations under keys." |

## Interview questions

### Q1. What is dependency injection, and why do we use it?

**Say this first:** Dependency injection means a class gets the objects it needs from outside, instead of creating them with `new`. We use it so classes are loosely coupled. That makes them easy to test with fakes and easy to change.

<details>
<summary>Deeper answer</summary>

DI is one way to follow the **dependency inversion principle**: high-level code depends on interfaces, not on concrete classes. The container creates the concrete classes and wires them together. Benefits: unit testing with mocks, swapping implementations by changing one line in `Program.cs`, and one place that controls object lifetimes.

</details>

**Follow-ups:**
- What are the types of dependency injection? (constructor, property, method)
- What is the difference between DI and the dependency inversion principle?

**Avoid saying:** "DI is a design pattern for creating objects faster." It is about who creates objects, not speed.

### Q2. What is the difference between AddSingleton, AddScoped and AddTransient?

**Say this first:** Transient gives a new object every time it is asked for. Scoped gives one object per HTTP request. Singleton gives one object for the whole life of the app.

<details>
<summary>Deeper answer</summary>

Inside one request, two classes that ask for the same scoped service get the same object. In the next request they get a new one. A singleton is created the first time someone asks for it. All requests and all threads share it, so it must be thread-safe. The container also tracks disposable transient objects and disposes them at the end of the scope. So many transient disposables can hold memory longer than you expect.

</details>

**Follow-ups:**
- Which lifetime should `DbContext` have, and why?
- Is a singleton thread-safe by default?

**Avoid saying:** "Scoped means one per user session." It is one per request, not per session.

### Q3. What happens if a singleton depends on a scoped service?

**Say this first:** The scoped service gets trapped inside the singleton and lives for the whole app. This is called a **captive dependency**. ASP.NET Core throws an error for this at startup in the Development environment.

<details>
<summary>Deeper answer</summary>

For example, a singleton cache that takes `AppDbContext` in its constructor would keep one `DbContext` forever, shared by all requests. `DbContext` is not thread-safe, so you get random errors under load. The fix is to inject `IServiceScopeFactory` into the singleton and create a scope when you need the scoped service:

```csharp
public class ReportCache
{
    private readonly IServiceScopeFactory _scopeFactory;
    public ReportCache(IServiceScopeFactory scopeFactory) => _scopeFactory = scopeFactory;

    public async Task RefreshAsync()
    {
        using var scope = _scopeFactory.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>(); // fresh, short-lived
        // ... read data ...
    }
}
```

The startup check is called **scope validation**. It is on by default only in Development.

A transient inside a singleton has the same problem in a milder form. The singleton keeps that one object for the whole app. So "transient" no longer means a new object each time.

</details>

**Follow-ups:**
- How does a `BackgroundService` use a `DbContext`?
- Can a scoped service depend on a singleton? (Yes, that is fine.)

**Avoid saying:** "It works fine, the scoped one just becomes a singleton." It runs, but it is a real bug.

### Q4. Which lifetime should DbContext have?

**Say this first:** Scoped. `AddDbContext` registers it as scoped by default. One request gets one `DbContext`, so all repositories in that request share one unit of work and one change tracker.

<details>
<summary>Deeper answer</summary>

`DbContext` is not thread-safe and it caches the entities it tracks. As a singleton it would grow forever and break under parallel requests. As transient, two repositories in one request would get different contexts, so one `SaveChanges` would not save the other's changes. For background work, create a scope, or use `IDbContextFactory<T>` with `AddDbContextFactory`.

</details>

**Follow-ups:**
- What is `IDbContextFactory` for?
- What is DbContext pooling (`AddDbContextPool`)?

**Avoid saying:** "Singleton, so the connection is reused." Connection pooling already reuses connections under the hood.

### Q5. How did you do dependency injection in .NET Framework?

**Say this first:** MVC 5 and Web API 2 have no built-in container. So we added one, like Autofac or Unity, and plugged it in through the dependency resolver. Per-request lifetime in Autofac is `InstancePerRequest`, which is the same as scoped in Core.

<details>
<summary>Deeper answer</summary>

MVC 5 uses `DependencyResolver.SetResolver(...)`. Web API 2 uses `GlobalConfiguration.Configuration.DependencyResolver`. Each container has its own lifetime names: Autofac has `SingleInstance`, `InstancePerRequest`, `InstancePerDependency`. Unity uses lifetime managers such as `HierarchicalLifetimeManager` and `ContainerControlledLifetimeManager`. When moving to ASP.NET Core, you can keep Autofac through `UseServiceProviderFactory`, or move registrations to the built-in container.

</details>

**Follow-ups:**
- Did you keep Autofac when you moved to .NET Core?
- What is a service locator, and why is it called an anti-pattern?

**Avoid saying:** "There was no DI in .NET Framework." The framework had no container, but DI was common.

### Q6. What are the types of dependency injection?

**Say this first:** Constructor injection, property injection and method injection. Constructor injection is the normal choice in ASP.NET Core because the class cannot be created without its dependencies.

<details>
<summary>Deeper answer</summary>

- **Constructor injection:** dependencies are constructor parameters. Required, clear and easy to test.
- **Property injection:** dependencies are set through public properties. The built-in ASP.NET Core container does not support it; Autofac does. Useful only for optional dependencies.
- **Method injection:** the dependency is passed to one method. In ASP.NET Core, `[FromServices]` on an action parameter does this.

</details>

**Follow-ups:**
- How do you inject a service into a Razor view? (`@inject`)
- How do you inject into middleware? (constructor for singletons, `InvokeAsync` parameters for scoped)

**Avoid saying:** "Interface injection is the main type in .NET." It is rarely used.

### Q7. How do you register several implementations of one interface?

**Say this first:** Register each one. If you inject the interface, you get the last one registered. If you inject `IEnumerable<IMyService>`, you get all of them. Since .NET 8 you can also use keyed services to pick one by name.

<details>
<summary>Deeper answer</summary>

```csharp
builder.Services.AddScoped<INotifier, EmailNotifier>();
builder.Services.AddScoped<INotifier, SmsNotifier>();

public class AlertService(IEnumerable<INotifier> notifiers) // primary constructor, C# 12
{
    public Task SendAsync(string text) =>
        Task.WhenAll(notifiers.Select(n => n.SendAsync(text))); // sends by email and SMS
}
```

With keyed services (.NET 8 and later): `AddKeyedScoped<INotifier, SmsNotifier>("sms")` and `[FromKeyedServices("sms")] INotifier notifier`.

</details>

**Follow-ups:**
- What does `TryAdd` do? (registers only if nothing is registered yet)
- How would you choose an implementation at run time? (a factory or the strategy pattern)

**Avoid saying:** "You cannot register two classes for one interface."

## Mistakes in real projects

1. **Captive dependency.** A singleton takes a scoped service, often a `DbContext`. Fix: inject `IServiceScopeFactory` and create a scope.
2. **Using `new` for helpers inside a class that already uses DI.** The class becomes hard to test again. Fix: inject the helper.
3. **Calling `BuildServiceProvider()` inside `Program.cs` or `ConfigureServices`.** This creates a second container and duplicate singletons. Fix: use the options pattern or a factory overload such as `AddSingleton(sp => ...)`.
4. **Service locator everywhere.** Passing `IServiceProvider` around and calling `GetService` hides what a class needs. Fix: use constructor parameters.
5. **Constructors with 10 or more parameters.** The class does too much. Fix: split it into smaller classes.

## Compare with

| | Dependency injection | Service locator |
| --- | --- | --- |
| How the class gets helpers | They are passed in | It asks a global locator |
| What the class needs | Visible in the constructor | Hidden inside the code |
| Unit testing | Easy: pass fakes | Harder: must set up the locator |
| Typical use | Normal app code | Only where DI cannot reach, like old WebForms pages |

## Where I used this

- Which container did your .NET Framework project use? Unity, Autofac, Ninject, or none?
- Name one service you registered as a singleton and say why it was safe.
- Did you ever hit a captive dependency or a "cannot access a disposed object" error? What was the fix?
- If you moved a project to .NET Core, how did you move the registrations?

## Remember this

- DI: a class asks for what it needs; it does not `new` it up.
- Transient = every time. Scoped = per request. Singleton = whole app.
- `DbContext` is scoped. Never put a scoped service inside a singleton.
- .NET Framework MVC 5 and Web API 2 need a third-party container; ASP.NET Core has one built in.
- .NET 8 and later: keyed services pick one implementation by key.
