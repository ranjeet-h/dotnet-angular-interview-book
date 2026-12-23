# Program.cs, the host and WebApplication

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A web app needs many things before it can serve the first request. It must read settings, start logging, register services and open a port. It must also decide the order in which each request is handled.

In .NET Framework, IIS did much of this for you, and you added code in `Global.asax`. ASP.NET Core does not need IIS. So the app must start itself. `Program.cs` is the one place where this start-up work happens.

Interviewers ask about it because it shows if you understand how a request reaches your controller at all.

## The idea in plain words

Think of opening a new restaurant each morning.

- First the manager prepares: hires staff, stocks the kitchen and reads the day's notes. This is the **builder** stage.
- Then the manager decides the order of work: guard at the gate, then the cashier, then the waiter, then the kitchen. This is the **pipeline** stage.
- Then the doors open and customers come in. This is `app.Run()`.

The **host** is the object that owns the app's shared resources and runs it from start to stop. It holds configuration, logging, the DI container and the web server.

`WebApplication` is the host type for web apps since ASP.NET Core 6. You create it with `WebApplication.CreateBuilder(args)`.

## How it works

1. **Create the builder.** `WebApplication.CreateBuilder(args)` sets up good defaults. It loads configuration, adds logging, creates the DI container and sets up **Kestrel**. Kestrel is the fast, cross-platform web server inside ASP.NET Core.
2. **Register services.** You add services to `builder.Services`. This is the DI container. See [Dependency injection and service lifetimes](dependency-injection.md).
3. **Build the app.** `builder.Build()` creates the `WebApplication`. After this line the service list is locked. Adding a service now throws an error.
4. **Add middleware.** You call `app.UseXxx()` methods. Each one adds a step to the request pipeline. Order matters.
5. **Map endpoints.** You call `app.MapControllers()` or `app.MapGet(...)`. An **endpoint** is the code that finally handles a URL.
6. **Run.** `app.Run()` starts Kestrel and waits. It returns only when the app shuts down.

```mermaid
flowchart LR
    A[CreateBuilder] --> B[builder.Services: register]
    B --> C[builder.Build]
    C --> D[app.Use...: middleware]
    D --> E[app.Map...: endpoints]
    E --> F[app.Run: listen for requests]
```

What `CreateBuilder` sets up for you:

| Area | Default |
| --- | --- |
| Configuration | `appsettings.json`, `appsettings.{Environment}.json`, user secrets (Development only), environment variables, command-line arguments |
| Logging | Console, Debug and EventSource providers (EventLog on Windows) |
| Web server | Kestrel, plus IIS integration when hosted in IIS |
| DI | The built-in container, with scope checks in Development |
| Environment | Read from `ASPNETCORE_ENVIRONMENT`; Production if not set |

`WebApplication` is three things at once. It is an `IHost` (you can run it), an `IApplicationBuilder` (you add middleware) and an `IEndpointRouteBuilder` (you map endpoints).

## Code you would write at work

A normal `Program.cs` for an API (ASP.NET Core 6 and later):

```csharp
// Program.cs (ASP.NET Core 6 and later, top-level statements)
var builder = WebApplication.CreateBuilder(args); // config, logging, DI, Kestrel

builder.Services.AddControllers();
builder.Services.AddDbContext<AppDbContext>(o =>
    o.UseSqlServer(builder.Configuration.GetConnectionString("Default")));
builder.Services.AddHostedService<EmailQueueWorker>(); // background job, starts with the host
builder.Services.AddHealthChecks();

var app = builder.Build(); // services are locked after this line

if (!app.Environment.IsDevelopment())
{
    app.UseExceptionHandler("/error"); // first, so it catches errors from everything after it
    app.UseHsts();
}
app.UseHttpsRedirection();
app.UseAuthentication(); // who are you?
app.UseAuthorization();  // are you allowed?

app.MapControllers();
app.MapHealthChecks("/health"); // Azure App Service health check can call this

app.Run();
```

The older shape, with `Startup.cs` (ASP.NET Core 3.0 to 5). Many projects still look like this:

```csharp
// Program.cs (ASP.NET Core 3.x and 5)
public class Program
{
    public static void Main(string[] args) => CreateHostBuilder(args).Build().Run();

    public static IHostBuilder CreateHostBuilder(string[] args) =>
        Host.CreateDefaultBuilder(args)                          // the generic host
            .ConfigureWebHostDefaults(web => web.UseStartup<Startup>());
}

// Startup.cs
public class Startup
{
    public Startup(IConfiguration configuration) => Configuration = configuration;
    public IConfiguration Configuration { get; }

    public void ConfigureServices(IServiceCollection services) => services.AddControllers(); // DI

    public void Configure(IApplicationBuilder app, IWebHostEnvironment env)                  // pipeline
    {
        if (env.IsDevelopment()) app.UseDeveloperExceptionPage();
        app.UseRouting();
        app.UseAuthorization();
        app.UseEndpoints(endpoints => endpoints.MapControllers());
    }
}
```

The same job in .NET Framework 4.x (MVC 5 and Web API 2). IIS starts the app and calls `Application_Start` once:

```csharp
// Global.asax.cs (.NET Framework 4.x)
public class MvcApplication : System.Web.HttpApplication
{
    protected void Application_Start()
    {
        AreaRegistration.RegisterAllAreas();
        GlobalConfiguration.Configure(WebApiConfig.Register);      // Web API 2 routes
        FilterConfig.RegisterGlobalFilters(GlobalFilters.Filters); // MVC filters
        RouteConfig.RegisterRoutes(RouteTable.Routes);             // MVC routes
        BundleConfig.RegisterBundles(BundleTable.Bundles);
    }
}
```

For integration tests with `WebApplicationFactory<Program>`, the test project must see the `Program` class. With top-level statements that class is internal. On .NET 6 to 9, a common fix is one line at the end of `Program.cs`. .NET 10 does this for you.

```csharp
public partial class Program { } // makes Program visible to the test project
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x (MVC 5, Web API 2, WebForms) | IIS hosts the app through `System.Web`. Start-up code goes in `Global.asax` `Application_Start`. Settings come from `web.config`. | "IIS owned the app. We had Global.asax and the App_Start classes like RouteConfig and WebApiConfig." |
| .NET Framework 4.x with OWIN (Katana) | A `Startup` class with `Configuration(IAppBuilder app)`, found by the `[assembly: OwinStartup]` attribute. Often used for Web API self-host, SignalR 2 and OAuth. | "OWIN was the first step towards Core. It had a Startup class and middleware." |
| ASP.NET Core 1.x and 2.x | `WebHostBuilder`. Version 2.0 added `WebHost.CreateDefaultBuilder(args)`. Code split into `Program.cs` and `Startup.cs`. Version 2.2 added in-process hosting in IIS. | "Core started with the web host and a Startup class." |
| ASP.NET Core 3.0 to 5 | The **generic host**: `Host.CreateDefaultBuilder(args).ConfigureWebHostDefaults(...)`. Endpoint routing with `UseRouting` and `UseEndpoints`. In-process IIS hosting is the default. | "From 3.0 the web app runs on the same generic host as worker services." |
| ASP.NET Core 6 to 10 and later | **Minimal hosting**: `WebApplication.CreateBuilder(args)` and top-level statements in one `Program.cs`. `UseRouting` and `UseEndpoints` are added for you. `Startup.cs` still works if you wire it up. .NET 8 added `WebApplication.CreateSlimBuilder` for small, Native AOT apps. | "Since .NET 6 everything is in Program.cs. It is the same generic host underneath, just a simpler API." |

## Interview questions

### Q1. What happens in Program.cs in ASP.NET Core 6 and later?

**Say this first:** `Program.cs` is where the app starts. First I create a builder and register services. Then I call `Build`, add middleware in order, map endpoints and call `Run` to start the server.

<details>
<summary>Deeper answer</summary>

There are two stages. The **builder stage** works on `builder.Services`, `builder.Configuration` and `builder.Logging`. The **app stage** works on the built `WebApplication`. You add middleware with `app.Use...` and endpoints with `app.Map...`.

After `Build()` the service collection is read-only. So all `AddXxx` calls must come before it. `app.Run()` blocks. Code after it runs only after the app shuts down.

</details>

**Follow-ups:**
- Can you add a service after `builder.Build()`? (No, it throws.)
- Where did this code live before .NET 6?

**Avoid saying:** "Program.cs only has the Main method." Since .NET 6 it holds all the start-up and pipeline code.

### Q2. What is the host, and what is the difference between the generic host and the web host?

**Say this first:** The host owns the app's shared resources: configuration, logging, DI, hosted services and the web server. It starts and stops the app. The web host was the first version, only for web apps. The generic host came in 3.0 and works for web apps and background worker apps.

<details>
<summary>Deeper answer</summary>

`IWebHostBuilder` and `WebHost.CreateDefaultBuilder` belong to ASP.NET Core 1.x and 2.x. From 3.0, Microsoft moved web apps onto the **generic host** (`IHostBuilder`, `Host.CreateDefaultBuilder`). The web part is added with `ConfigureWebHostDefaults`.

A worker service uses the same host with no web server. Newer worker templates use `Host.CreateApplicationBuilder(args)`, which came in .NET 7. `WebApplication` in .NET 6 and later sits on top of the generic host. So it is the same engine with a simpler API.

</details>

**Follow-ups:**
- What is a worker service?
- What is `IHostedService`?

**Avoid saying:** "The generic host is only for console apps." Web apps use it too since 3.0.

### Q3. What does CreateBuilder set up by default?

**Say this first:** It loads configuration from appsettings files, user secrets in Development, environment variables and command-line arguments. It adds console and debug logging, the DI container and Kestrel. It also reads the environment name from `ASPNETCORE_ENVIRONMENT`.

<details>
<summary>Deeper answer</summary>

Configuration sources load in this order, and a later one wins:

1. `appsettings.json`
2. `appsettings.{Environment}.json`
3. User secrets, only in Development
4. Environment variables
5. Command-line arguments

If `ASPNETCORE_ENVIRONMENT` is not set, the environment is **Production**. In Development, the container also checks for scope mistakes, like a singleton that holds a scoped service. The appsettings files reload when they change on disk.

</details>

**Follow-ups:**
- How do you override a setting on Azure App Service? (App settings, which become environment variables.)
- What is the default environment?

**Avoid saying:** "It reads web.config." Only IIS reads `web.config` in Core, for the hosting module.

### Q4. What happened to Startup.cs? Can you still use it?

**Say this first:** In .NET 6 the templates merged `Startup.cs` into `Program.cs`. `ConfigureServices` became `builder.Services`, and `Configure` became the `app` code after `Build`. You can still use a Startup class with the generic host, so old projects can upgrade without a rewrite.

<details>
<summary>Deeper answer</summary>

When I upgrade an old project, I have two choices:

- Keep `Host.CreateDefaultBuilder(...).ConfigureWebHostDefaults(w => w.UseStartup<Startup>())`. This still works in new versions.
- Move the code. Put `ConfigureServices` lines under `builder.Services`. Put `Configure` lines after `var app = builder.Build();`.

With `WebApplication`, you can drop explicit `UseRouting` and `UseEndpoints`. `app.MapControllers()` is enough.

</details>

**Follow-ups:**
- Why did Microsoft make this change? (Less code, one file, easier for new developers.)
- What do you do with `IWebHostEnvironment` in the new style? (`app.Environment` or `builder.Environment`.)

**Avoid saying:** "Startup.cs is not supported any more." It is supported. It is only gone from the templates.

### Q5. What is Kestrel, and why do we still use IIS or a proxy in front of it?

**Say this first:** Kestrel is the cross-platform web server built into ASP.NET Core. It can face the internet by itself. Many teams still put IIS, Nginx or Azure's front end in front of it for process management, Windows authentication, TLS offload and port sharing.

<details>
<summary>Deeper answer</summary>

With IIS, the **ASP.NET Core Module** (ANCM) connects IIS to your app. It has two modes:

- **In-process**: the app runs inside the IIS worker process (`w3wp.exe`). This is faster and is the default since 3.0.
- **Out-of-process**: IIS forwards requests to a separate Kestrel process, like a reverse proxy.

A **reverse proxy** is a server that takes the request first and passes it to your app. On Azure App Service for Windows, your app runs behind IIS with this module. On App Service for Linux, it runs with Kestrel behind Azure's front end.

</details>

**Follow-ups:**
- What is `web.config` used for in an ASP.NET Core app? (Only the IIS module settings.)
- What is HTTP.sys? (A Windows-only server you can use instead of Kestrel.)

**Avoid saying:** "ASP.NET Core needs IIS to run." It does not. It runs on Linux, in Docker and as a console app.

### Q6. How is start-up in ASP.NET Core different from Global.asax in .NET Framework?

**Say this first:** In .NET Framework, IIS owns the app. It raises events like `Application_Start` and `Application_BeginRequest` in `Global.asax`. In ASP.NET Core, the app owns itself. `Program.cs` builds the host, and request handling is a middleware pipeline, not IIS events.

<details>
<summary>Deeper answer</summary>

| .NET Framework | ASP.NET Core |
| --- | --- |
| `Application_Start` | Code in `Program.cs` before `app.Run()` |
| `RouteConfig`, `WebApiConfig` | `app.MapControllers()`, attribute routes |
| `FilterConfig` global filters | `AddControllers(o => o.Filters.Add(...))` |
| HTTP modules and `Application_BeginRequest` | Middleware |
| `web.config` app settings | `appsettings.json` and the options pattern |
| `Application_End` | `IHostApplicationLifetime.ApplicationStopping` |

</details>

**Follow-ups:**
- How did you move HTTP modules to Core? (As middleware.)
- Where do you put code that ran in `Application_Error`? (`UseExceptionHandler`.)

**Avoid saying:** "They are the same, only the file name changed." The hosting model is very different.

### Q7. How do you run code when the app starts or stops?

**Say this first:** For long-running work, I register a hosted service with `AddHostedService`. Usually I inherit from `BackgroundService`. For a quick hook, I use `IHostApplicationLifetime` and its `ApplicationStarted` and `ApplicationStopping` events.

<details>
<summary>Deeper answer</summary>

```csharp
var app = builder.Build();
var lifetime = app.Services.GetRequiredService<IHostApplicationLifetime>();
lifetime.ApplicationStopping.Register(() =>
    app.Logger.LogInformation("Shutting down, finishing open work")); // graceful shutdown hook
```

For one-time start-up work, like a cache warm-up, you can create a scope before `app.Run()` and call the service. Be careful with EF Core migrations at start-up. If many instances start at once, they can race. A safer choice is to run migrations as a step in the Azure DevOps release pipeline.

</details>

**Follow-ups:**
- What happens to a running request when the app stops? (The host waits for a short timeout, set by `HostOptions.ShutdownTimeout`.)
- How do you use a scoped `DbContext` in a `BackgroundService`? (Create a scope with `IServiceScopeFactory`.)

**Avoid saying:** "I start a thread with `new Thread()` in Program.cs." The host cannot stop it cleanly.

### Q8. Why do integration tests need `public partial class Program`?

**Say this first:** `WebApplicationFactory<Program>` needs to see the `Program` class to start the real app in memory. With top-level statements, the compiler makes `Program` internal. Adding `public partial class Program { }` makes it public, so the test project can use it.

<details>
<summary>Deeper answer</summary>

From .NET 10, the web SDK makes `Program` public for you, so the extra line is not needed. On .NET 6 to 9 you add it yourself, or use `InternalsVisibleTo` for the test project. The factory starts the app with an in-memory test server. You can replace services in `ConfigureWebHost`, for example to use a test database.

</details>

**Follow-ups:**
- How do you swap a service in an integration test? (`ConfigureTestServices`.)
- What is the difference between a unit test and an integration test here?

**Avoid saying:** "You cannot integration test minimal hosting apps." You can, with this one line.

## Mistakes in real projects

1. **Middleware in the wrong order.** `UseAuthorization` placed before `UseAuthentication`, so every user looks anonymous. Fix: follow the order from the docs: exception handler, HTTPS, static files, routing, CORS, authentication, authorization, endpoints.
2. **Calling `builder.Services.BuildServiceProvider()` to get a service early.** This creates a second container and duplicate singletons. Fix: use `app.Services` after `Build()`, or use the options pattern.
3. **Secrets in `appsettings.json` checked into Git.** Fix: use user secrets on your machine, and Azure Key Vault or App Service settings in Azure.
4. **Heavy work before `app.Run()`.** Slow start-up makes Azure think the app failed to start. Fix: move the work to a hosted service or a pipeline step.
5. **Forgetting `ASPNETCORE_ENVIRONMENT` on a test server.** The app runs as Production and hides detailed errors, or reads the wrong settings file. Fix: set it in App Service settings or in the Azure DevOps release.

## Compare with

| | Global.asax (.NET Framework) | Startup.cs (Core 1 to 5) | Program.cs minimal hosting (Core 6+) |
| --- | --- | --- | --- |
| Who starts the app | IIS | The app itself | The app itself |
| Where services go | Third-party container setup | `ConfigureServices` | `builder.Services` |
| Where the pipeline goes | IIS events and HTTP modules | `Configure` | `app.Use...` after `Build()` |
| Files | `Global.asax` and `App_Start` classes | `Program.cs` and `Startup.cs` | `Program.cs` only |
| Runs on Linux | No | Yes | Yes |

## Where I used this

- Which start-up style does your current project use: `Global.asax`, OWIN `Startup`, `Startup.cs` or minimal hosting?
- Did you ever fix a bug caused by middleware order? What was the order before and after?
- Have you moved start-up code from `Global.asax` to `Program.cs`? Which parts were hard, like HTTP modules or filters?
- Where does your app run: IIS on a VM, or Azure App Service? Which environment names do you use?

## Remember this

- `CreateBuilder` → register services → `Build()` → middleware → endpoints → `Run()`.
- The host owns config, logging, DI, hosted services and the server.
- Generic host since 3.0. `WebApplication` and one `Program.cs` since 6.
- `Startup.cs` still works; it is just gone from the templates.
- Kestrel is the built-in server; IIS in-process is the default when hosted in IIS.
