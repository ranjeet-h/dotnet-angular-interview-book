# Dependency injection in MVC 5: Unity, Autofac, Ninject

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An MVC 5 controller writes `var repo = new SqlOrderRepository();`. Now you cannot unit test the controller without a real SQL Server. Every controller also creates its own `DbContext`, so one request opens many contexts and saves do not line up.

ASP.NET Core has a DI container built in. MVC 5 and Web API 2 on .NET Framework do not. So teams add a third-party **DI container**, like Unity, Autofac, Ninject or Simple Injector. Most legacy projects you join will have one of these.

## The idea in plain words

Think of a hotel kitchen. The chef does not go to the market. The chef writes "need tomatoes and onions" on a list. The store manager brings them. In MVC 5, the hotel has no store manager by default. You must hire one from outside. Unity, Autofac and Ninject are three agencies that supply store managers.

- The chef is your controller.
- The list is the constructor parameters.
- The store manager is the **DI container**.
- The door where the manager enters the kitchen is MVC's **`DependencyResolver`**.

**Dependency injection (DI)** means a class gets the objects it needs from outside, usually through its constructor. A **DI container** is a library that creates those objects and passes them in. MVC 5 lets you plug a container in through one interface, `IDependencyResolver`.

## How it works

1. **Install the container and its MVC package from NuGet.** For example, `Autofac.Mvc5`, `Unity.Mvc5` or `Ninject.MVC5`. Web API 2 needs a second package, like `Autofac.WebApi2`.
2. **Register types at startup.** In `Application_Start` (or a file in `App_Start`), you say "for `IOrderRepository`, give `SqlOrderRepository`". You also pick a **lifetime**: how long one object lives.
3. **Set the resolver.** You call `DependencyResolver.SetResolver(...)` for MVC. For Web API 2 you set `GlobalConfiguration.Configuration.DependencyResolver`. They are two different interfaces in two namespaces.
4. **A request comes in.** MVC's `DefaultControllerFactory` asks the resolver for the controller type.
5. **The container builds the object graph.** It reads the constructor, creates each dependency, and passes them in. An **object graph** is the controller plus everything it needs, and everything those need.
6. **End of request.** The container disposes per-request objects, like `DbContext`.

```mermaid
flowchart LR
    R[Request] --> F[DefaultControllerFactory]
    F -->|GetService OrdersController| D[DependencyResolver]
    D --> C[Container: Autofac, Unity, Ninject]
    C --> S[OrderService - per request]
    S --> Repo[SqlOrderRepository - per request]
    Repo --> Db[AppDbContext - per request]
    C --> O[OrdersController with all parts]
```

If no resolver is set, or it returns `null`, MVC uses `Activator.CreateInstance`. That needs a constructor with no parameters. So you get the famous error: **"No parameterless constructor defined for this object."**

The same lifetime has a different name in each container:

| Lifetime | Autofac | Unity | Ninject | ASP.NET Core |
| --- | --- | --- | --- | --- |
| New each time (default) | `InstancePerDependency` | `TransientLifetimeManager` | `InTransientScope` | `AddTransient` |
| One per HTTP request | `InstancePerRequest` | `PerRequestLifetimeManager`, or `HierarchicalLifetimeManager` with a child container per request | `InRequestScope` | `AddScoped` |
| One for the whole app | `SingleInstance` | `ContainerControlledLifetimeManager` | `InSingletonScope` | `AddSingleton` |

## Code you would write at work

**Autofac** with MVC 5 and Web API 2 in one app (.NET Framework 4.x, packages `Autofac.Mvc5` and `Autofac.WebApi2`):

```csharp
// Global.asax.cs, Application_Start
var builder = new ContainerBuilder();
builder.RegisterControllers(typeof(MvcApplication).Assembly);     // MVC controllers
builder.RegisterApiControllers(typeof(MvcApplication).Assembly);  // Web API controllers

builder.RegisterType<AppDbContext>().AsSelf().InstancePerRequest(); // one EF context per request
builder.RegisterType<SqlOrderRepository>().As<IOrderRepository>().InstancePerRequest();
builder.RegisterType<OrderService>().As<IOrderService>().InstancePerRequest();
builder.RegisterType<CurrencyRates>().As<ICurrencyRates>().SingleInstance(); // shared cache

var container = builder.Build();
DependencyResolver.SetResolver(new AutofacDependencyResolver(container));         // MVC
GlobalConfiguration.Configuration.DependencyResolver =
    new AutofacWebApiDependencyResolver(container);                               // Web API
```

**Unity** with the `Unity.Mvc5` package:

```csharp
// App_Start/UnityConfig.cs, called from Application_Start
public static void RegisterComponents()
{
    var container = new UnityContainer();
    // Unity.Mvc5 makes a child container per request, so this means "per request"
    container.RegisterType<IOrderRepository, SqlOrderRepository>(new HierarchicalLifetimeManager());
    container.RegisterType<ICurrencyRates, CurrencyRates>(new ContainerControlledLifetimeManager());
    DependencyResolver.SetResolver(new UnityDependencyResolver(container));
}
```

**Ninject** with the `Ninject.MVC5` package. The package adds `App_Start/NinjectWebCommon.cs`, which starts the kernel for you:

```csharp
// Inside NinjectWebCommon.RegisterServices(IKernel kernel)
kernel.Bind<IOrderRepository>().To<SqlOrderRepository>().InRequestScope();
kernel.Bind<ICurrencyRates>().To<CurrencyRates>().InSingletonScope();
```

The controller looks the same for every container. It only asks for interfaces:

```csharp
public class OrdersController : Controller
{
    private readonly IOrderService _orders;

    // The container passes this in. A unit test passes a fake.
    public OrdersController(IOrderService orders)
    {
        _orders = orders;
    }

    public ActionResult Index() => View(_orders.GetRecent(20));
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET WebForms | No constructor injection for pages. Teams used property injection or a service locator from a base page. | "In WebForms we could not use constructor injection, so we used a base page that resolved services." |
| ASP.NET MVC 1 and 2 | Custom `IControllerFactory`, set with `ControllerBuilder.Current.SetControllerFactory`. | "Early MVC used a custom controller factory to plug in the container." |
| ASP.NET MVC 3 to 5 | `IDependencyResolver` and `DependencyResolver.SetResolver`. Container packages: Unity, Autofac, Ninject, Simple Injector, StructureMap, Castle Windsor. | "In MVC 5 we set the dependency resolver to Autofac and used InstancePerRequest." |
| ASP.NET Web API 1 and 2 | A separate `System.Web.Http.Dependencies.IDependencyResolver` with `BeginScope()`. Web API creates one scope per request. | "Web API has its own resolver interface, so we registered the container twice." |
| ASP.NET Core 1.0 to 10 and later | Built-in container (`Microsoft.Extensions.DependencyInjection`). You can still plug in Autofac with `UseServiceProviderFactory`. .NET 8 adds keyed services. | "In Core the container is built in. We kept Autofac only where we needed its extra features." |

Note: Unity and Ninject have had little active development in recent years. Autofac and Simple Injector are still maintained. Check each project's repository before you pick one for new work.

## Interview questions

### Q1. How do you do dependency injection in ASP.NET MVC 5?

**Say this first:** MVC 5 has no built-in container, so we add one like Autofac, Unity or Ninject from NuGet. We register types in `Application_Start` with a lifetime. Then we call `DependencyResolver.SetResolver` so MVC asks the container for controllers and their dependencies.

<details>
<summary>Deeper answer</summary>

`IDependencyResolver` has two methods: `GetService(Type)` and `GetServices(Type)`. MVC calls them for controllers and for some internal services too. So `GetService` must return `null`, not throw, when it does not know a type. Container packages like `Autofac.Mvc5` give you a ready resolver class. For Web API 2, you also set `HttpConfiguration.DependencyResolver`, because Web API uses a different interface.

</details>

**Follow-ups:**
- What happens if you forget to set the resolver?
- Why must `GetService` return null instead of throwing?

**Avoid saying:** "MVC 5 cannot do DI." It can. It only lacks a built-in container.

### Q2. You get "No parameterless constructor defined for this object." What is wrong?

**Say this first:** MVC tried to create the controller with `Activator.CreateInstance`, which needs an empty constructor. This means the DI container did not build it. Usually the resolver is not set, the controller is not registered, or one of its dependencies is not registered.

<details>
<summary>Deeper answer</summary>

Check in this order:

1. Is `DependencyResolver.SetResolver` called in `Application_Start`?
2. Are the controllers registered? Autofac needs `RegisterControllers`. Unity can build concrete classes without registration.
3. Is every interface in the constructor registered? A missing interface makes the container fail. Some resolvers then return null, and MVC falls back to `Activator`.
4. For an `ApiController`, is the Web API resolver set too?

Look at the inner exception. It often names the missing type.

</details>

**Follow-ups:**
- How does this error look in Web API 2? (a similar message about the controller type)
- How do you find all missing registrations at startup? (Simple Injector has `container.Verify()`)

**Avoid saying:** "Add an empty constructor." That hides the real problem and removes DI.

### Q3. Why does Web API 2 need its own resolver?

**Say this first:** Web API 2 is a separate framework with its own pipeline, in the `System.Web.Http` namespace. Its `IDependencyResolver` interface adds `BeginScope()`, which creates one scope per request. So in an app with both, you register the container with both MVC and Web API.

<details>
<summary>Deeper answer</summary>

Web API calls `BeginScope()` at the start of each request and disposes the scope at the end. Objects with a per-request lifetime live in that scope. Autofac's `AutofacWebApiDependencyResolver` and `Unity.WebAPI`'s resolver do this. With Unity, the scope is a child container. That is why Unity uses `HierarchicalLifetimeManager` for per-request objects in Web API.

</details>

**Follow-ups:**
- How do you share one container between MVC and Web API?
- What does `BeginScope` return? (`IDependencyScope`)

**Avoid saying:** "Setting the MVC resolver also covers ApiController." It does not.

### Q4. Which lifetime should `DbContext` have in an MVC 5 app, and why?

**Say this first:** One per HTTP request: `InstancePerRequest` in Autofac or `InRequestScope` in Ninject. All repositories in one request then share one context and one unit of work. The container disposes it at the end of the request.

<details>
<summary>Deeper answer</summary>

A singleton `DbContext` is a serious bug. EF6's `DbContext` is not thread-safe, and its change tracker grows forever. A transient context gives each repository its own context. Then one `SaveChanges` does not save the other repository's changes. Per request is the same idea as `AddScoped` in ASP.NET Core.

</details>

**Follow-ups:**
- What breaks if `DbContext` is a singleton?
- How do you use a `DbContext` in a background job? (create a new lifetime scope for the job)

**Avoid saying:** "Singleton is faster because it reuses the connection." ADO.NET connection pooling already reuses connections.

### Q5. Unity vs Autofac vs Ninject: which would you pick, and why?

**Say this first:** For a new .NET Framework project I would pick Autofac or Simple Injector, because they are still maintained and fast. In an existing project, I keep the container it already has. Changing containers costs time and adds risk without a business benefit.

<details>
<summary>Deeper answer</summary>

- **Autofac:** rich features, modules, good MVC and Web API packages, and it also works in ASP.NET Core.
- **Unity:** came from Microsoft patterns and practices and was common in older enterprise apps. It later moved to a community project.
- **Ninject:** easy fluent syntax, but known to be slower than the others.
- **Simple Injector:** strict, fast, and `Verify()` finds wrong registrations at startup.

When moving to ASP.NET Core, the built-in container covers most needs. Autofac can stay through `UseServiceProviderFactory(new AutofacServiceProviderFactory())`.

</details>

**Follow-ups:**
- What does Autofac give you that the Core container does not? (modules, property injection, decorators, assembly scanning)
- How would you move registrations to Core?

**Avoid saying:** "They are all the same." They differ in speed, features and maintenance.

### Q6. How do you inject services into a filter attribute?

**Say this first:** You cannot use constructor injection on an attribute, because .NET creates attributes from metadata. You have three options. Use property injection through the container. Register a global filter that the container builds. Or use a "passive" attribute, with a separate filter class that the container builds.

<details>
<summary>Deeper answer</summary>

With Autofac, call `builder.RegisterFilterProvider()`. Then Autofac sets public properties on filter attributes. Ninject has `BindFilter` to bind a filter class to an attribute. Be careful: MVC caches filter attribute objects and shares them across requests. So never inject a per-request `DbContext` into a filter's field. Resolve it inside the filter method with `DependencyResolver.Current.GetService<T>()`, or use a factory.

</details>

**Follow-ups:**
- Why are filter attributes shared across requests?
- How does ASP.NET Core solve this? (`[ServiceFilter]` and `[TypeFilter]`)

**Avoid saying:** "Add a constructor parameter to the attribute." Attribute arguments must be constants.

### Q7. Can you use the Microsoft.Extensions.DependencyInjection container in MVC 5?

**Say this first:** Yes. You write a small `IDependencyResolver` that creates one scope per request from an `IServiceProvider`. Teams do this to prepare for a move to ASP.NET Core, because the registrations then look the same. Check that the package version supports your .NET Framework version.

<details>
<summary>Deeper answer</summary>

```csharp
public class ServiceProviderResolver : IDependencyResolver
{
    private readonly IServiceProvider _root;
    public ServiceProviderResolver(IServiceProvider root) { _root = root; }

    // One scope per request, stored in HttpContext.Items
    private IServiceProvider Current
    {
        get
        {
            var items = HttpContext.Current.Items;
            var scope = items["di-scope"] as IServiceScope;
            if (scope == null) { scope = _root.CreateScope(); items["di-scope"] = scope; }
            return scope.ServiceProvider;
        }
    }

    public object GetService(Type type) => Current.GetService(type); // null if not registered
    public IEnumerable<object> GetServices(Type type) => Current.GetServices(type);
}
```

Dispose the scope in `Application_EndRequest`. This container does not build unregistered classes. So you must register each controller, for example with reflection over the assembly.

</details>

**Follow-ups:**
- Why must you register every controller with this container?
- What else changes when you move to Core? (registrations move to `Program.cs`)

**Avoid saying:** "The Core container only works in .NET Core." It is a normal NuGet package.

## Mistakes in real projects

1. **Per-request service inside a global filter.** `filters.Add(new AuditFilter(new AppDbContext()))` shares one context for the whole app. Fix: resolve the service inside the filter method.
2. **Only the MVC resolver is set.** API controllers fail with "parameterless constructor". Fix: also set the Web API resolver.
3. **Service locator everywhere.** Code calls `DependencyResolver.Current.GetService` in many classes. The dependencies are hidden. Fix: use constructor injection, and use the locator only where DI cannot reach.
4. **Singleton holding a per-request object.** A cache registered as `SingleInstance` takes a `DbContext` in its constructor. Fix: give the cache a factory, like `Func<Owned<AppDbContext>>` in Autofac, or create a scope.
5. **Two containers in one app.** One for MVC, another for Web API, with different registrations. Fix: use one container and register it with both.

## Compare with

| | MVC 5 + third-party container | ASP.NET Core built-in container |
| --- | --- | --- |
| Setup | NuGet package plus `SetResolver` | Built in, `builder.Services` |
| Where you register | `Application_Start` or `App_Start` | `Program.cs` |
| Per request | `InstancePerRequest`, `InRequestScope` | `AddScoped` |
| Web API | Separate resolver interface | Same container for everything |
| Extra features | Depends on the container | Basic, plus keyed services in .NET 8 and later |

## Where I used this

- Which container did your .NET Framework project use, and where were the registrations?
- Did you ever fix a "No parameterless constructor" error? What was missing?
- How did your app share one `DbContext` per request, and who disposed it?
- If you planned a move to Core, how did you plan to move the registrations?

## Remember this

- MVC 5 has no built-in container. Plug one in with `DependencyResolver.SetResolver`.
- Web API 2 has its own resolver. Set both in an app that has both.
- Per request = `InstancePerRequest` (Autofac), `InRequestScope` (Ninject), `HierarchicalLifetimeManager` with a child container (Unity).
- "No parameterless constructor" means the container did not build the controller.
- Filter attributes are shared. Never keep per-request objects in their fields.
