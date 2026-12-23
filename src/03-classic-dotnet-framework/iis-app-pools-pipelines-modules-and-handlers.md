# IIS: app pools, pipelines, modules and handlers

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Every morning at about 9:30, users say the app is slow for the first minute. At night, a memory leak in one app takes down two other apps on the same server. A custom header is added to MVC pages but not to images and CSS files.

All three problems are about how IIS runs your code. The slow start comes from idle timeout and recycling. The shared crash comes from apps sharing one app pool. The missing header comes from the pipeline mode. Interviewers ask about IIS because most .NET Framework apps in India still run on it.

## The idea in plain words

Think of a big railway station.

- **HTTP.sys** is the main gate. It receives every passenger (request) first.
- Each **app pool** is a separate platform with its own staff. A fight on one platform does not stop trains on another.
- The **worker process** (`w3wp.exe`) is the staff on that platform. They do the real work.
- **Modules** are checks that every passenger passes: ticket check, bag scan, security. They run for every request.
- A **handler** is the one train the passenger finally boards. Only one handler serves each request.

**IIS (Internet Information Services)** is the web server built into Windows. An **application pool** is a group of apps that share one or more worker processes, with one identity and one set of settings.

## How it works

1. **HTTP.sys receives the request.** HTTP.sys is a kernel-mode driver. It listens on ports 80 and 443 and queues requests for each app pool.
2. **WAS starts the worker process.** WAS (Windows Process Activation Service) starts `w3wp.exe` for the app pool if it is not running.
3. **The pipeline runs.** The worker process loads your app and runs the request through a series of events. A module can hook into any event.
4. **Modules run in order.** Common events, in order: `BeginRequest`, `AuthenticateRequest`, `AuthorizeRequest`, `ResolveRequestCache`, `MapRequestHandler`, `AcquireRequestState`, then the handler runs. After that: `ReleaseRequestState`, `UpdateRequestCache`, `LogRequest`, `EndRequest`.
5. **One handler makes the response.** IIS picks the handler from the URL, file extension or routing. For MVC, `UrlRoutingModule` picks the route, and `MvcHandler` runs the controller.
6. **Response goes back** through the modules, then through HTTP.sys to the client.

```mermaid
flowchart LR
    C[Browser] --> H[HTTP.sys]
    H --> W[w3wp.exe in app pool]
    W --> M1[Auth module]
    M1 --> M2[Session module]
    M2 --> HD[Handler: MvcHandler or static file]
    HD --> M3[Logging and EndRequest]
    M3 --> H
```

**Classic vs Integrated pipeline:**

| | Classic mode | Integrated mode (IIS 7 and later) |
| --- | --- | --- |
| How it runs ASP.NET | As an ISAPI extension, a separate pipeline | One pipeline for IIS and ASP.NET |
| Managed modules see | Only ASP.NET requests (like `.aspx`) | Every request, including `.jpg` and `.css` |
| Config section | `system.web/httpModules` | `system.webServer/modules` |
| Use it for | Very old apps only | All normal apps |

**Key app pool settings:**

| Setting | What it does | Default |
| --- | --- | --- |
| .NET CLR version | v4.0 for .NET Framework 4.x; "No Managed Code" for ASP.NET Core | v4.0 |
| Identity | The Windows account the worker runs as | ApplicationPoolIdentity |
| Idle time-out | Stops the worker after no requests | 20 minutes |
| Regular time interval (recycle) | Restarts the worker on a schedule | 1740 minutes (29 hours) |
| Start mode | `OnDemand` or `AlwaysRunning` | OnDemand |
| Maximum worker processes | More than 1 makes a **web garden** | 1 |

## Code you would write at work

A custom module that adds a request ID header and logs slow requests (.NET Framework 4.x):

```csharp
public class TimingModule : IHttpModule
{
    public void Init(HttpApplication app)
    {
        app.BeginRequest += (s, e) =>
        {
            app.Context.Items["start"] = Stopwatch.StartNew(); // Items lives for one request
            // Add headers early; late in the pipeline they may already be sent.
            app.Context.Response.AppendHeader("X-Request-Id", Guid.NewGuid().ToString());
        };

        app.EndRequest += (s, e) =>
        {
            var sw = (Stopwatch)app.Context.Items["start"];
            if (sw != null && sw.ElapsedMilliseconds > 2000)
                Trace.TraceWarning("Slow request {0}", app.Context.Request.RawUrl);
        };
    }

    public void Dispose() { }
}
```

A generic handler (`.ashx`) that returns a file from SQL Server:

```csharp
public class InvoiceHandler : IHttpHandler
{
    public void ProcessRequest(HttpContext context)
    {
        if (!context.User.Identity.IsAuthenticated)
        {
            context.Response.StatusCode = 401; // handlers get no [Authorize], so check here
            return;
        }
        var id = int.Parse(context.Request.QueryString["id"]);
        // Real code must also check that this user owns the invoice
        byte[] pdf = InvoiceStore.GetPdf(id); // reads varbinary(max) from SQL Server
        context.Response.ContentType = "application/pdf";
        context.Response.BinaryWrite(pdf);
    }

    public bool IsReusable => false; // true only if the handler keeps no per-request state
}
```

Register both in `web.config` for Integrated mode:

```xml
<system.webServer>
  <modules>
    <!-- runAllManagedModulesForAllRequests is not needed; preCondition="" makes it run for static files too -->
    <add name="TimingModule" type="MyApp.TimingModule" preCondition="" />
  </modules>
  <handlers>
    <add name="Invoice" path="invoice.pdf" verb="GET" type="MyApp.InvoiceHandler" />
  </handlers>
</system.webServer>
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| IIS 6 (Windows Server 2003) | ASP.NET runs as an ISAPI extension. App pools first appear. | "Old IIS had separate pipelines for IIS and ASP.NET." |
| IIS 7 to 10 with .NET Framework 4.x | Integrated pipeline. Managed modules run for all requests. ApplicationPoolIdentity is the default identity from IIS 7.5. | "Our 4.6.1 app ran in Integrated mode with its own app pool." |
| ASP.NET Core 2.2 and later on IIS | The ASP.NET Core Module (ANCM) starts the app. Set the app pool to "No Managed Code". In-process hosting (added in 2.2, default from 3.0) runs the app inside `w3wp.exe`. Out-of-process runs Kestrel behind IIS. | "For Core on IIS we install the Hosting Bundle. In-process is the default and is faster." |
| ASP.NET Core, any version | IIS modules and handlers do not run your app logic. Middleware replaces them. | "HTTP modules became middleware in ASP.NET Core." |

## Interview questions

### Q1. What is an application pool, and why use separate ones?

**Say this first:** An app pool is a group of web apps that share a worker process, an identity and settings. Separate pools isolate apps. If one app crashes or leaks memory, apps in other pools keep running.

<details>
<summary>Deeper answer</summary>

Each pool has its own `w3wp.exe`, its own .NET CLR version and its own identity. You can recycle one pool without touching others. You can also give each pool's identity access to only its own folders and its own SQL Server database. The cost is more memory, since each worker loads its own copy of the framework.

</details>

**Follow-ups:**
- What is ApplicationPoolIdentity?
- Can two apps with different .NET CLR versions share a pool? (No.)

**Avoid saying:** "An app pool is the same as a website." One pool can host many sites and apps.

### Q2. What is the difference between Classic and Integrated pipeline mode?

**Say this first:** In Classic mode, IIS and ASP.NET have separate pipelines, and ASP.NET runs as an ISAPI extension. In Integrated mode, there is one pipeline. Managed modules can then run for every request, including static files.

<details>
<summary>Deeper answer</summary>

Integrated mode came with IIS 7. It lets you use Forms authentication to protect PDFs and images, not only `.aspx` pages. It reads modules from `system.webServer/modules`. Classic mode exists for old apps that depend on the IIS 6 behaviour. New apps should always use Integrated.

</details>

**Follow-ups:**
- Where do you register a module in each mode?
- Why might a module not run for `.css` files?

**Avoid saying:** "Classic mode is faster." It is older, not faster.

### Q3. What is the difference between an HTTP module and an HTTP handler?

**Say this first:** A module runs for every request and hooks into pipeline events, like a filter. A handler produces the response for a request, and only one handler runs per request. Modules are for cross-cutting work, like logging and auth. Handlers are for content, like a page or a file.

<details>
<summary>Deeper answer</summary>

- **Module:** implements `IHttpModule` with `Init` and `Dispose`. In `Init`, it subscribes to events like `BeginRequest`. Examples: `FormsAuthenticationModule`, `SessionStateModule`, `UrlRoutingModule`.
- **Handler:** implements `IHttpHandler` with `ProcessRequest` and `IsReusable`. Examples: `MvcHandler`, the page handler for `.aspx`, the IIS static file handler, and your own `.ashx` files.
- For async work, use `IHttpAsyncHandler` or `HttpTaskAsyncHandler`.

</details>

**Follow-ups:**
- What does `IsReusable` mean?
- What replaces modules and handlers in ASP.NET Core? (middleware and endpoints)

**Avoid saying:** "A handler runs before a module." Modules wrap the handler, before and after.

### Q4. What is app pool recycling, and why is the first request slow after it?

**Say this first:** Recycling starts a new worker process and stops the old one. IIS does it on a schedule, after idle time or on memory limits. The new process must load and JIT compile the app, so the first request is slow.

<details>
<summary>Deeper answer</summary>

By default, IIS recycles every 1740 minutes and stops idle workers after 20 minutes. To fix the slow start:

1. Set the recycle to a fixed quiet time, like 3 AM.
2. Set idle time-out to 0 if the server has enough memory.
3. Set start mode to `AlwaysRunning`.
4. Turn on preload with the **Application Initialization** module, so IIS sends a warm-up request.

IIS uses **overlapped recycling** by default. The new worker starts before the old one stops, so in-flight requests finish.

</details>

**Follow-ups:**
- What data is lost on recycle? (in-process session, cache, static fields)
- How do you keep session across recycles? (SQL Server or Redis session state)

**Avoid saying:** "Recycling is a crash." It is a planned restart.

### Q5. What is a web garden, and what is a web farm?

**Say this first:** A web garden is one app pool with more than one worker process on the same server. A web farm is many servers behind a load balancer. Both break in-process session, so you need shared session state.

<details>
<summary>Deeper answer</summary>

In a web garden, each request may go to a different worker. In-process session and cache live in one worker only. So users seem to log out at random. Web gardens rarely help normal apps. A web farm is the usual way to scale. It needs the same **machine key** on every server, so encrypted cookies and ViewState work everywhere. It also needs SQL Server or Redis for session.

</details>

**Follow-ups:**
- What is the machine key used for?
- What is sticky session, and why avoid it?

**Avoid saying:** "A web garden makes the app faster for free." It often causes session bugs.

### Q6. How does ASP.NET Core run on IIS?

**Say this first:** You install the .NET Hosting Bundle, which adds the ASP.NET Core Module. The app pool uses "No Managed Code". In in-process mode, the app runs inside `w3wp.exe`. In out-of-process mode, IIS forwards requests to Kestrel.

<details>
<summary>Deeper answer</summary>

The publish step creates a `web.config` with an `aspNetCore` element and `hostingModel="inprocess"` or `"outofprocess"`. In-process is faster because there is no extra network hop. IIS still handles HTTPS bindings, Windows authentication and process management. Your own logic lives in middleware, not IIS modules. Startup errors go to the Windows Event Log or to stdout logs, if you turn them on.

</details>

**Follow-ups:**
- What causes "HTTP Error 500.30 - ASP.NET Core app failed to start"?
- Why choose "No Managed Code" for the app pool?

**Avoid saying:** "ASP.NET Core cannot run on IIS." It runs well with the module.

### Q7. How do you find why an IIS app is slow or failing?

**Say this first:** I start with IIS logs for status codes and time taken. Then I check the Windows Event Log and app logs for errors. For slow requests, I turn on Failed Request Tracing to see which module took the time.

<details>
<summary>Deeper answer</summary>

- **IIS logs** are in `C:\inetpub\logs\LogFiles` by default. Add the `time-taken` field.
- **Failed Request Tracing** (FREB) records every pipeline step for requests that match a rule, like "longer than 5 seconds".
- **Worker Processes** in IIS Manager shows requests running right now.
- For a hang or high CPU, take a memory dump with Task Manager or ProcDump. Then analyse it with DebugDiag or Visual Studio.
- On Azure, Application Insights shows slow dependencies like SQL calls.

</details>

**Follow-ups:**
- What does `sc-status 503` mean in an IIS log? (often the app pool stopped)
- What is rapid-fail protection?

**Avoid saying:** "I restart IIS and see if it helps." That hides the cause.

## Mistakes in real projects

1. **All apps in one app pool.** One leak or crash stops everything. Fix: one pool per app.
2. **Recycle at the default 29 hours.** The recycle time drifts into working hours. Fix: recycle at a fixed time at night.
3. **App pool identity without database rights.** The app fails with a SQL login error. Fix: grant `IIS AppPool\PoolName` a SQL login, or use a service account.
4. **Web garden with in-process session.** Users log out at random. Fix: keep one worker, or move session to SQL Server or Redis.
5. **Managed module that skips static files.** Headers or auth do not apply to PDFs. Fix: set `preCondition=""` on the module in Integrated mode.

## Compare with

| | HTTP module (.NET Framework) | Middleware (ASP.NET Core) |
| --- | --- | --- |
| Shape | Class with `Init`, hooks named events | Delegate or class with `InvokeAsync` |
| Order | Event order fixed by IIS, then registration | The order you add it in `Program.cs` |
| Registered in | `web.config` | Code |
| Runs on | IIS only | Kestrel, IIS, any host |

## Where I used this

- How many app pools did your servers have? Did each app get its own?
- Did users complain about a slow first request? What did you change in IIS?
- Did you ever write a custom HTTP module or `.ashx` handler? What did it do?
- Did you use Failed Request Tracing or a memory dump to find a production issue?

## Remember this

- Request path: HTTP.sys, then WAS starts `w3wp.exe`, then modules, then one handler.
- One app pool per app. Identity: ApplicationPoolIdentity.
- Integrated mode: one pipeline, modules see every request.
- Modules run for every request; one handler makes the response.
- Slow first request: fix recycle time, idle time-out, AlwaysRunning and Application Initialization.
