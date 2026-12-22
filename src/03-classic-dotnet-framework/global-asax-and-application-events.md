# Global.asax and application events

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Some code must run once, when the app starts: register routes, bundles, filters and the DI container. Some code must run on every request, like adding a header or timing the request. Some code must run when anything fails, like logging the error.

In a classic ASP.NET app on .NET Framework, the place for all of this is one file: **`Global.asax`**. You will find it in every MVC 5, Web API 2 and WebForms project. Interviewers ask about it to check you know the app's life cycle.

## The idea in plain words

Think of a bank branch. In the morning, the manager opens the strong room, switches on the token machine and starts the computers. This happens once per day. During the day, every customer takes a token, gets served and leaves. If something goes wrong, the manager writes it in the incident register. At closing time, the manager locks up.

- Morning opening is **`Application_Start`**.
- Each customer visit is one request, with **`Application_BeginRequest`** and **`Application_EndRequest`**.
- The incident register is **`Application_Error`**.
- Closing time is **`Application_End`**.

**`Global.asax`** is an optional file at the root of a classic ASP.NET app. Its class, usually `MvcApplication`, inherits from `HttpApplication`. You write methods with special names, and ASP.NET calls them when application, session or request events happen.

## How it works

1. **The first request arrives.** IIS starts the **app pool** worker process if it is not running. An app pool is a group of IIS settings and a process, `w3wp.exe`, that runs your app.
2. **The app domain starts.** ASP.NET creates an **app domain**, which is an isolated area inside the process for your app.
3. **`Application_Start` runs once.** It runs on the first request, not when IIS starts. MVC apps register areas, filters, routes and bundles here.
4. **Each request goes through a pipeline of events.** ASP.NET keeps a pool of `HttpApplication` objects. Each object handles one request at a time. The main events run in this order:
   - `BeginRequest`
   - `AuthenticateRequest`, then `PostAuthenticateRequest`
   - `AuthorizeRequest`
   - `ResolveRequestCache` (the output cache can answer here)
   - `AcquireRequestState` (session is loaded here)
   - `PreRequestHandlerExecute`, then the handler runs (your MVC controller)
   - `PostRequestHandlerExecute`, `ReleaseRequestState`, `UpdateRequestCache`
   - `EndRequest`
5. **Session events.** `Session_Start` runs when a new user session begins. `Session_End` runs when it times out, but only with `InProc` session mode.
6. **Errors.** `Application_Error` runs for any unhandled exception in the pipeline.
7. **Shutdown.** `Application_End` runs when the app domain stops. This happens on app pool recycle, idle timeout, a `web.config` change or a new DLL in `bin`.

```mermaid
flowchart TD
    F[First request] --> S[Application_Start: once]
    S --> B[BeginRequest]
    B --> A[AuthenticateRequest]
    A --> Z[AuthorizeRequest]
    Z --> Q[AcquireRequestState: session]
    Q --> H[Handler runs: MVC controller]
    H --> E[EndRequest]
    E --> B
    H -.exception.-> X[Application_Error]
    R[Recycle, idle timeout, web.config change] --> N[Application_End]
```

## Code you would write at work

The default `Global.asax.cs` in an MVC 5 project with Web API (.NET Framework 4.x):

```csharp
public class MvcApplication : System.Web.HttpApplication
{
    protected void Application_Start()
    {
        AreaRegistration.RegisterAllAreas();
        GlobalConfiguration.Configure(WebApiConfig.Register); // Web API routes first
        FilterConfig.RegisterGlobalFilters(GlobalFilters.Filters);
        RouteConfig.RegisterRoutes(RouteTable.Routes);
        BundleConfig.RegisterBundles(BundleTable.Bundles);
        // Remove the X-AspNetMvc-Version header so we do not reveal the version
        MvcHandler.DisableMvcResponseHeader = true;
    }
}
```

Timing every request and adding a header:

```csharp
protected void Application_BeginRequest(object sender, EventArgs e)
{
    // HttpContext.Items lives for one request only, so it is safe per user
    HttpContext.Current.Items["timer"] = Stopwatch.StartNew();
}

protected void Application_EndRequest(object sender, EventArgs e)
{
    var sw = HttpContext.Current.Items["timer"] as Stopwatch;
    if (sw != null && sw.ElapsedMilliseconds > 2000)
        Log.Warning("Slow request {Url} took {Ms} ms", Request.Url, sw.ElapsedMilliseconds);
}
```

Logging every unhandled error:

```csharp
protected void Application_Error(object sender, EventArgs e)
{
    Exception ex = Server.GetLastError();
    Log.Error(ex, "Unhandled error on {Url}", Request.Url);
    // Do not call Server.ClearError() here, so customErrors still shows the friendly page
}
```

The same work as a reusable **HTTP module**. A module is a class that plugs into the same request events, and you register it in `web.config`:

```csharp
public class SecurityHeadersModule : IHttpModule
{
    public void Init(HttpApplication app)
    {
        app.PreSendRequestHeaders += (s, e) =>
            app.Context.Response.Headers["X-Content-Type-Options"] = "nosniff";
    }
    public void Dispose() { }
}
// web.config: <system.webServer><modules><add name="SecurityHeaders" type="MyApp.SecurityHeadersModule" /></modules>
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| Classic ASP | `Global.asa` file with application and session events. | "Global.asa was the classic ASP version of the same idea." |
| ASP.NET 1.0 to 4.x (WebForms, MVC 1 to 5, Web API 1 and 2) | `Global.asax` with `HttpApplication`. HTTP modules plug into the same events. IIS 7 and later has the **integrated pipeline**, so modules also see static files. | "In our .NET Framework app, Global.asax registered routes, bundles and the DI container, and logged errors." |
| MVC 5 template with OWIN (VS 2013 and later) | A `Startup` class with `[assembly: OwinStartup(...)]` runs next to `Global.asax`. Identity, cookies and SignalR are set up there. | "Our MVC 5 app had both: Global.asax for MVC setup and the OWIN Startup class for auth." |
| ASP.NET Core 1.0 to 5 | No `Global.asax`. `Startup.ConfigureServices` and `Startup.Configure`. Middleware replaces request events. | "In Core, middleware replaces BeginRequest and EndRequest." |
| ASP.NET Core 6 to 10 and later | `Program.cs` with minimal hosting. `IHostApplicationLifetime` gives `ApplicationStarted`, `ApplicationStopping` and `ApplicationStopped`. Background work goes in `IHostedService` or `BackgroundService`. | "Application_Start becomes code in Program.cs. Application_End becomes ApplicationStopping." |

## Interview questions

### Q1. What is Global.asax, and what is it used for?

**Say this first:** Global.asax is an optional file at the root of a classic ASP.NET app. Its class inherits from `HttpApplication`. We use it to handle application events like `Application_Start` and `Application_Error`, session events, and request events like `BeginRequest`.

<details>
<summary>Deeper answer</summary>

In MVC 5, `Application_Start` registers areas, Web API config, global filters, routes and bundles. We also set up the DI container there. `Application_Error` is the central place to log unhandled errors. Request events can add headers or timing, but a reusable HTTP module is often cleaner for that. You can have only one `Global.asax` per app.

</details>

**Follow-ups:**
- Can an app work without Global.asax? (yes, it is optional)
- What is the difference between Global.asax and an HTTP module?

**Avoid saying:** "Global.asax is where we keep global variables." That is not its job, and global variables cause bugs.

### Q2. When does `Application_Start` run? Does it run when IIS starts?

**Say this first:** It runs once, on the first request to the app after the app domain starts. It does not run when IIS starts. It runs again after every app pool recycle, idle timeout or `web.config` change.

<details>
<summary>Deeper answer</summary>

So the first user after a restart waits longer. This is called a **cold start**. Fixes:

- Turn on the IIS **Application Initialization** feature, with `startMode="AlwaysRunning"` on the app pool and `preloadEnabled="true"` on the site.
- On Azure App Service, turn on **Always On**, so the app is not unloaded when idle.

In IIS integrated mode, `HttpContext.Current.Request` is not available inside `Application_Start`. If you try to read it, you get "Request is not available in this context".

</details>

**Follow-ups:**
- What is an app pool recycle, and when does it happen? (IIS default: every 1740 minutes, and after 20 minutes idle)
- How do you warm up an app after deployment?

**Avoid saying:** "It runs for every user." It runs once per app domain.

### Q3. What is the order of events in a request?

**Say this first:** The main order is BeginRequest, AuthenticateRequest, AuthorizeRequest, ResolveRequestCache, AcquireRequestState, then the handler runs, then ReleaseRequestState, UpdateRequestCache and EndRequest.

<details>
<summary>Deeper answer</summary>

Most events also have a `Post` version, like `PostAuthenticateRequest`. Some useful places:

- `PostAuthenticateRequest`: replace `HttpContext.User` with a principal that has your app's roles.
- `AcquireRequestState`: session is ready after this event, not in `BeginRequest`.
- `PreSendRequestHeaders`: add or remove response headers at the last moment.

The handler for MVC is `MvcHandler`. It creates the controller and runs the action.

</details>

**Follow-ups:**
- Can you read `Session` in `BeginRequest`? (no, it is not loaded yet)
- Where would you add custom roles to the user?

**Avoid saying:** "Session_Start runs before every request." It runs once per new session.

### Q4. What is the difference between Global.asax and an HTTP module?

**Say this first:** Both handle the same pipeline events. Global.asax belongs to one app, and you can have only one. An HTTP module is a class that implements `IHttpModule`. You can reuse it in many apps and register it in `web.config`.

<details>
<summary>Deeper answer</summary>

A module subscribes to events in its `Init(HttpApplication app)` method. In IIS integrated mode, you register it under `<system.webServer><modules>`. In classic mode, it goes under `<system.web><httpModules>`. ASP.NET itself uses modules for forms authentication, session, output cache and URL routing. **HTTP handlers** (`IHttpHandler`) are different. A handler produces the response for a request, while a module watches every request.

</details>

**Follow-ups:**
- What is the difference between a module and a handler?
- What replaces modules in ASP.NET Core? (middleware)

**Avoid saying:** "Modules and handlers are the same." A module sees every request; a handler answers one.

### Q5. Why is `Session_End` not firing?

**Say this first:** `Session_End` fires only with `InProc` session state. With `StateServer` or `SQLServer` mode, it never fires. Even with InProc, it fires only after the session times out, not when the user closes the browser.

<details>
<summary>Deeper answer</summary>

A web server cannot know when a user closes the browser. The session ends when no request comes for the timeout period, 20 minutes by default. Also, an app pool recycle loses all InProc sessions without calling `Session_End` for each one. So do not put important work, like saving a cart, in `Session_End`. Save it when the user acts.

</details>

**Follow-ups:**
- Which session modes exist? (InProc, StateServer, SQLServer, Custom, Off)
- Why do web farms not use InProc session?

**Avoid saying:** "Session_End runs when the user closes the browser." The server cannot see that.

### Q6. Is it safe to keep data in fields of the `MvcApplication` class?

**Say this first:** Not for shared data. ASP.NET creates several `HttpApplication` objects and reuses them for different requests. Instance fields are not shared between them. Static fields are shared by all requests, so they must be thread-safe.

<details>
<summary>Deeper answer</summary>

For per-request data, use `HttpContext.Current.Items`. For app-wide data, use a thread-safe singleton or `MemoryCache`. The old `Application["key"]` state also exists, with `Application.Lock()` and `UnLock()`. But it is lost on recycle and is not shared across servers. On a web farm or several Azure App Service instances, shared data must live in SQL Server or Redis.

</details>

**Follow-ups:**
- What is the difference between `HttpContext.Items`, `Session` and `Application`?
- What happens to static data on an app pool recycle?

**Avoid saying:** "There is one MvcApplication object for the whole app." There is a pool of them.

### Q7. How do you run background work from a classic ASP.NET app?

**Say this first:** Do not start plain threads from `Application_Start`, because IIS can recycle the app at any time. For short tasks, use `HostingEnvironment.QueueBackgroundWorkItem`, available from .NET Framework 4.5.2. For real jobs, use a Windows service, Hangfire, or an Azure WebJob or Azure Function.

<details>
<summary>Deeper answer</summary>

`QueueBackgroundWorkItem` tells ASP.NET about the work. On shutdown, ASP.NET waits a short time for it to finish. It is still not a job scheduler. Long or important jobs need something that survives recycles and retries on failure. In ASP.NET Core, the answer is a `BackgroundService` registered with `AddHostedService`.

</details>

**Follow-ups:**
- What happens to a running thread when the app pool recycles?
- How would you schedule a nightly job in Azure?

**Avoid saying:** "We used a Timer in Application_Start for nightly jobs." It stops when the app is idle or recycles.

## Mistakes in real projects

1. **Heavy work in `Application_Start`.** Loading big data makes the first request slow or time out. Fix: load lazily, or warm up with Application Initialization or Azure Always On.
2. **Relying on `Application_End` or `Session_End`.** They may not run, for example when the process crashes. Fix: save important data when the user acts.
3. **Per-request data in static fields.** Users see each other's data under load. Fix: use `HttpContext.Current.Items`.
4. **Calling `Server.ClearError()` in `Application_Error` without writing a response.** The user gets a blank page. Fix: do not clear it, or write a proper error response.
5. **Many concerns mixed in `Global.asax`.** It grows to 500 lines. Fix: move each concern to an `App_Start` class or an HTTP module.

## Compare with

| | Global.asax (.NET Framework) | ASP.NET Core |
| --- | --- | --- |
| App start | `Application_Start` | Code in `Program.cs`, `ApplicationStarted` event |
| App stop | `Application_End` | `IHostApplicationLifetime.ApplicationStopping` |
| Per-request code | `BeginRequest`, `EndRequest`, HTTP modules | Middleware |
| Unhandled errors | `Application_Error` | `UseExceptionHandler` middleware |
| Background work | `QueueBackgroundWorkItem`, Windows service | `BackgroundService` |

## Where I used this

- What did your project's `Application_Start` set up, and was any of it slow?
- Did you ever hunt a bug caused by an app pool recycle or a cold start? How did you fix it?
- Did you write an HTTP module, or a `BeginRequest` handler, for headers, logging or security?
- If you moved an app to Core, where did each Global.asax event go?

## Remember this

- `Global.asax` holds app, session and request events. Its class inherits `HttpApplication`.
- `Application_Start` runs once, on the first request, and again after each recycle.
- `Session_End` fires only with InProc session and only on timeout.
- Modules are reusable classes for the same events. Handlers produce the response.
- In Core: `Program.cs` for start-up, middleware for requests, `BackgroundService` for jobs.
