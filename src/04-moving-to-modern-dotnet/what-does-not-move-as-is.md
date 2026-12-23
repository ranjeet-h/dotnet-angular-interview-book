# What does not move as is

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Your team changes a class library to target .NET 10. It builds on the first try, and everyone is happy. Then you try the web project. Hundreds of errors appear: `System.Web` not found, `HttpContext.Current` not found, `.aspx` pages not supported.

Some parts of .NET Framework were never brought to modern .NET. You must replace them, not just recompile them. Interviewers ask about this list to see if you have done a real migration. A good answer names each part and its replacement.

## The idea in plain words

Think of moving from an old house to a new flat. Your clothes, books and utensils move in boxes. But the built-in wooden cupboard, the old water heater and the fixed wall shelves stay behind. In the new flat you buy new ones that fit the new walls.

- The boxes are your **business logic**: plain C# classes, LINQ, models.
- The fixed items are the **Windows-only and IIS-only parts**: WebForms, `System.Web`, WCF hosting, AppDomains.
- The new fittings are the **modern replacements**: middleware, Razor Pages, gRPC, `AssemblyLoadContext`.

**"Does not move as is"** means the feature does not exist in modern .NET, or works only on Windows. You must rewrite that part or swap it for a replacement.

## How it works

Sort every part of your app into one of three groups.

1. **Moves with little change.** Plain C# code, LINQ, `async` code, most NuGet packages, ADO.NET with `Microsoft.Data.SqlClient`, and EF6 6.3 or later.
2. **Moves, but only on Windows.** WinForms and WPF, the registry, Windows Event Log, WMI and `System.Drawing.Common`. They need the **Windows Compatibility Pack**, a NuGet package that adds many Windows-only APIs. They will not run on Linux.
3. **Does not move.** You must replace it.

The main items in group 3:

| Old part | What happens on modern .NET | Replace it with |
| --- | --- | --- |
| ASP.NET WebForms (`.aspx`, ViewState, server controls) | Not available | Razor Pages, MVC, Blazor, or an Angular front end with a Web API |
| `System.Web`: `HttpContext.Current`, `Global.asax`, HTTP modules and handlers | Not available | Middleware, `IHttpContextAccessor`, `Program.cs` |
| WCF service hosting | Not in .NET | CoreWCF (open source, backed by Microsoft), gRPC, or a Web API |
| ASMX web services hosting | Not available | Web API or gRPC. Old clients can still call a new SOAP host built with CoreWCF. |
| AppDomains (`AppDomain.CreateDomain`) | Throws `PlatformNotSupportedException` | `AssemblyLoadContext` to load and unload code; a separate process for isolation |
| .NET Remoting | Not available | gRPC, HTTP APIs, or named pipes |
| Code Access Security and partial trust | Not available | Operating system security, containers and least-privilege accounts |
| Windows Workflow Foundation | Not in .NET | CoreWF (a community port) or a workflow service such as Azure Logic Apps or Durable Functions |
| `BinaryFormatter` | Marked obsolete; from .NET 9 it always throws | `System.Text.Json`, XML, or protobuf |
| MSMQ (`System.Messaging`) | Not available | Azure Service Bus or another message queue |
| COM+ (`System.EnterpriseServices`) | Not available | Plain classes with DI, and transactions through `TransactionScope` |
| Bundling (`System.Web.Optimization`) | Not available | The Angular CLI, another front-end build tool, or a library such as WebOptimizer |
| Child actions (`Html.Action`) | Not available | View components |
| OWIN and Katana middleware | Not used | ASP.NET Core middleware |
| The GAC (Global Assembly Cache) | No GAC | Each app carries its own DLLs |

Some items need care but do move:

- **`web.config` settings** become `appsettings.json`. The `System.Configuration.ConfigurationManager` package can read old config files during the move.
- **ASP.NET Identity 2** becomes ASP.NET Core Identity. The tables differ, but Core Identity can still check old Identity password hashes. Old **Membership** provider hashes need custom code.
- **Session state** is off by default in ASP.NET Core. You turn it on, and for many servers you store it in Redis or SQL Server.
- **Distributed transactions** with MSDTC work again on Windows from .NET 7.

```mermaid
flowchart TD
    A[A part of the old app] --> B{Does it use System.Web, WebForms, WCF hosting, AppDomains or Remoting?}
    B -->|Yes| C[Replace it]
    B -->|No| D{Does it call Windows-only APIs?}
    D -->|Yes| E[Moves, but Windows only. Use the Windows Compatibility Pack.]
    D -->|No| F[Moves with little change]
```

## Code you would write at work

**HTTP module to middleware.** An HTTP module is a class that runs on every request in IIS. In .NET Framework:

```csharp
// .NET Framework 4.x: registered in web.config under <system.webServer><modules>
public class TimingModule : IHttpModule
{
    public void Init(HttpApplication app)
    {
        app.BeginRequest += (s, e) => app.Context.Items["sw"] = Stopwatch.StartNew();
        app.EndRequest += (s, e) =>
        {
            var sw = (Stopwatch)app.Context.Items["sw"];
            Trace.WriteLine($"{app.Request.Path} took {sw.ElapsedMilliseconds} ms");
        };
    }
    public void Dispose() { }
}
```

The same job as ASP.NET Core middleware. **Middleware** is code that runs on every request, before and after the rest of the pipeline:

```csharp
// ASP.NET Core 6 and later, in Program.cs
app.Use(async (context, next) =>
{
    var sw = Stopwatch.StartNew();
    await next(context);   // the rest of the pipeline, including the controller, runs here
    app.Logger.LogInformation("{Path} took {Ms} ms", context.Request.Path, sw.ElapsedMilliseconds);
});
```

**`HttpContext.Current` to `IHttpContextAccessor`.** The static `HttpContext.Current` does not exist. You ask for the context through DI:

```csharp
// .NET Framework: static, works anywhere, hard to unit test
var userName = HttpContext.Current.User.Identity.Name;

// ASP.NET Core: register once in Program.cs ...
builder.Services.AddHttpContextAccessor();

// ... and ask for it in the class that needs it (primary constructor, C# 12)
public class AuditService(IHttpContextAccessor accessor)
{
    // HttpContext is null outside a request, for example in a background job
    public string? CurrentUser => accessor.HttpContext?.User.Identity?.Name;
}
```

**AppDomain to `AssemblyLoadContext`.** For loading and unloading plugin DLLs:

```csharp
// .NET Core 3.0 and later. AppDomain.CreateDomain would throw PlatformNotSupportedException here.
var context = new AssemblyLoadContext("ReportPlugin", isCollectible: true);
Assembly plugin = context.LoadFromAssemblyPath(@"C:\plugins\ReportPlugin.dll");
// ... create types from the plugin and use them ...
context.Unload();   // memory is freed once nothing holds a reference to the plugin
```

**A WCF client still works.** Only WCF hosting is missing. Generate a client for an old SOAP service with the `dotnet-svcutil` tool:

```bash
dotnet tool install --global dotnet-svcutil
dotnet-svcutil https://legacy.contoso.internal/BillingService.svc?wsdl
```

**Mark Windows-only code.** If a project must call the registry or WMI, target Windows on purpose:

```xml
<!-- The build analyzer CA1416 then stops warning about Windows-only APIs in this project -->
<TargetFramework>net10.0-windows</TargetFramework>
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | Everything is here: WebForms, `System.Web`, WCF hosting, AppDomains, Remoting, WF, MSMQ. Windows only. | "Our app used WebForms pages and a WCF service. Those were the two parts we had to plan for." |
| .NET Core 1.0 to 2.x | Small API set. Many Windows APIs missing. ASP.NET Core 2.x could also run on .NET Framework. | "Early .NET Core was missing many APIs, so teams waited." |
| .NET Core 3.0 and 3.1 | WinForms and WPF added, on Windows only. Windows Compatibility Pack available. EF 6.4 runs here. | "From 3.0, desktop apps and EF6 could move. Web apps still lost WebForms." |
| .NET 5 to .NET 8 | CoreWCF 1.0 released in 2022. `BinaryFormatter` marked obsolete. `System.Drawing.Common` became Windows only in .NET 6. Distributed transactions came back on Windows in .NET 7. | "We used CoreWCF to keep our SOAP contract while moving to .NET 8." |
| .NET 9 and later | `BinaryFormatter` always throws. The rest of the list is the same. | "If old code uses BinaryFormatter, it breaks on .NET 9 and later. We replaced it with System.Text.Json." |

## Interview questions

### Q1. Which parts of a .NET Framework app cannot move to modern .NET as is?

**Say this first:** WebForms, anything in `System.Web` such as `HttpContext.Current` and HTTP modules, WCF service hosting, AppDomains, .NET Remoting and Windows Workflow Foundation. These do not exist in modern .NET. You must replace them.

<details>
<summary>Deeper answer</summary>

I sort the app into three groups.

1. **Moves easily:** business logic, models, LINQ, ADO.NET, EF6 6.3 or later.
2. **Moves on Windows only:** WinForms, WPF, registry, WMI, Event Log, `System.Drawing.Common`.
3. **Must be replaced:** WebForms, `System.Web`, WCF hosting, ASMX hosting, AppDomains, Remoting, CAS, WF, MSMQ, COM+, `BinaryFormatter`.

Then I plan the work for group 3, because that is where the time goes.

</details>

**Follow-ups:**
- How do you find these parts in a big code base?
- Which one took the most time in your project?

**Avoid saying:** "Everything moves if you change the target framework." Only plain libraries do.

### Q2. What do you replace WebForms with?

**Say this first:** There is no direct port. For server-rendered pages, I would use Razor Pages or MVC. For a rich client, I would use Angular with an ASP.NET Core Web API. Blazor is a good choice if the team wants to stay in C#.

<details>
<summary>Deeper answer</summary>

WebForms uses ViewState, postbacks and server controls with events. None of these exist in ASP.NET Core.

- **Razor Pages** is closest in feel: one page, one model class, with handler methods like `OnPost`.
- **Blazor** keeps a component model with C# event handlers. It is the closest to WebForms events.
- **Angular + Web API** suits teams that already have Angular skills.

In practice, a big WebForms app moves page by page. A reverse proxy sends moved pages to the new app and the rest to the old one. This is the strangler fig approach.

</details>

**Follow-ups:**
- What is ViewState, and why is it a problem?
- How would you move a WebForms app with 300 pages?

**Avoid saying:** "We can run WebForms on .NET 8 with a package." No supported package does that.

### Q3. What happens to WCF services?

**Say this first:** The WCF client still works on modern .NET through NuGet packages. WCF hosting does not. To host, you use CoreWCF to keep the same SOAP contract, or move to gRPC or a Web API.

<details>
<summary>Deeper answer</summary>

- **Client:** the `System.ServiceModel` client packages support common bindings like `BasicHttpBinding` and `NetTcpBinding`. Some bindings are missing, such as the MSMQ binding. You generate a proxy with `dotnet-svcutil` or Visual Studio Connected Services.
- **Server, keep SOAP:** CoreWCF is an open source port of the WCF server, backed by Microsoft. Good when outside clients call your SOAP service and cannot change.
- **Server, change contract:** gRPC for fast internal service-to-service calls. Web API with JSON for browsers and most clients.

The decision depends on who calls the service. If you control all callers, move to gRPC or REST. If you do not, keep SOAP with CoreWCF.

</details>

**Follow-ups:**
- What is the difference between WCF and gRPC?
- Does gRPC work in a browser? (Only through gRPC-Web.)

**Avoid saying:** "WCF does not work at all on .NET Core." The client works. Only hosting is missing.

### Q4. What replaces `HttpContext.Current`, `Global.asax` and HTTP modules?

**Say this first:** `HttpContext.Current` is replaced by `IHttpContextAccessor` through DI, or by the `HttpContext` property in controllers. `Global.asax` code moves into `Program.cs`. HTTP modules and handlers become middleware and endpoints.

<details>
<summary>Deeper answer</summary>

| Old | New |
| --- | --- |
| `Application_Start` | Code in `Program.cs` before `app.Run()` |
| `Application_Error` | Exception handling middleware, `app.UseExceptionHandler` |
| `Application_BeginRequest` | Custom middleware |
| `IHttpModule` | Middleware |
| `IHttpHandler` (`.ashx`) | A minimal API endpoint or a controller action |
| `HttpContext.Current` | `IHttpContextAccessor` or the controller's `HttpContext` |

Microsoft also ships **System.Web adapters**. They give a `System.Web`-like API on ASP.NET Core, so shared libraries can move with fewer changes.

</details>

**Follow-ups:**
- Why is `HttpContext.Current` bad practice even in old code? (It is static and hard to test.)
- What is the order of middleware, and why does it matter?

**Avoid saying:** "ASP.NET Core still has Global.asax." It does not.

### Q5. What replaces AppDomains and .NET Remoting?

**Say this first:** Modern .NET has only one AppDomain per process. To load and unload plugins, use `AssemblyLoadContext`. For real isolation, run code in a separate process. For calls between processes, use gRPC, HTTP or named pipes instead of Remoting.

<details>
<summary>Deeper answer</summary>

Old apps used AppDomains for two reasons: to unload plugin code, and to isolate code that might crash. `AssemblyLoadContext` with `isCollectible: true` covers unloading. It does not give security isolation. For that, use a separate process or a container. See [App domains vs AssemblyLoadContext](../02-dotnet-runtime/app-domains-vs-assemblyloadcontext.md).

Remoting let one .NET process call objects in another. It is not supported. gRPC is the usual replacement, because it is fast and typed.

</details>

**Follow-ups:**
- Why did ASP.NET restart the app when `web.config` changed? (It unloaded the AppDomain.)
- What keeps an `AssemblyLoadContext` from unloading? (A live reference to any type from it.)

**Avoid saying:** "AssemblyLoadContext is a secure sandbox." It is not. It only controls loading.

### Q6. What happens to Windows-only code when you move to Linux?

**Say this first:** It builds, but it fails at run time on Linux. Registry, WMI, Event Log and `System.Drawing.Common` work only on Windows. The build analyzer CA1416 warns you about these calls, so you can replace them or keep that part on Windows.

<details>
<summary>Deeper answer</summary>

The **Windows Compatibility Pack** (`Microsoft.Windows.Compatibility`) adds many Windows APIs to modern .NET. It helps the move, but the code still runs only on Windows.

Common swaps for Linux:

- Registry settings → `appsettings.json` or Azure App Configuration.
- Event Log → `ILogger` with Application Insights.
- `System.Drawing` for images → a cross-platform image library.
- Windows authentication in IIS → Microsoft Entra ID with OpenID Connect, or Negotiate authentication where supported.

</details>

**Follow-ups:**
- What does a `net10.0-windows` target mean?
- How would you find all Windows-only calls in a project?

**Avoid saying:** "If it compiles, it runs on Linux." Windows-only APIs compile and then throw.

### Q7. Why is `BinaryFormatter` a problem?

**Say this first:** `BinaryFormatter` has known security problems, because reading untrusted data with it can run an attacker's code. Microsoft marked it obsolete, and from .NET 9 it always throws an exception. So old code that uses it must change to `System.Text.Json` or another safe format.

<details>
<summary>Deeper answer</summary>

Old apps often used it for session state, caching objects, or saving files. Before you move, search the code for `BinaryFormatter` and `[Serializable]` classes that are saved to disk or sent over the network. Replace them with `System.Text.Json` or protobuf. Microsoft offers an unsupported compatibility NuGet package for emergencies, but do not plan around it. If old files must be read, write a one-time converter that runs on .NET Framework.

</details>

**Follow-ups:**
- What is the difference between `System.Text.Json` and `Newtonsoft.Json`?
- How would you move data that is already stored in binary format?

**Avoid saying:** "It was removed because it was slow." It was removed for security.

### Q8. How do you find all these blockers early?

**Say this first:** I run an analysis tool on the solution before any code change. The assessment step of the GitHub Copilot upgrade agent in Visual Studio reports problem APIs and packages. I also search the code for `System.Web`, `.aspx`, `.svc`, `AppDomain` and `BinaryFormatter`.

<details>
<summary>Deeper answer</summary>

A simple inventory has three lists:

1. **Projects:** which are libraries, which are web apps, and which are WebForms or WCF.
2. **Packages:** for each NuGet package, does a version exist for modern .NET?
3. **APIs:** which calls are Windows-only or missing.

From this, I estimate the work and decide the order. Shared libraries go first, web projects last. Microsoft's older .NET Portability Analyzer is no longer updated, so I do not rely on it.

</details>

**Follow-ups:**
- Which project do you move first?
- What did you do with a package that had no modern .NET version?

**Avoid saying:** "We find problems as we go." That makes the estimate useless.

## Mistakes in real projects

1. **Estimating by counting projects.** One WebForms project can be more work than ten libraries. Fix: estimate by the group 3 parts, not by project count.
2. **Hiding `HttpContext.Current` in shared libraries.** Business code calls it deep inside, so the library cannot move. Fix: pass the user or request data in as parameters, or inject an interface.
3. **Forgetting Windows-only calls.** The app moves to Linux App Service and fails when it reads the registry. Fix: treat CA1416 warnings as errors and replace those calls.
4. **Keeping `BinaryFormatter` for "later".** The app works on .NET 8 and breaks after an upgrade to .NET 10. Fix: replace it during the migration.
5. **Rewriting a WCF service nobody owns.** Outside partners cannot change their SOAP clients. Fix: ask who calls the service first, and use CoreWCF when callers cannot change.

## Compare with

| | Moves with little change | Moves, Windows only | Must be replaced |
| --- | --- | --- | --- |
| Examples | Business logic, LINQ, ADO.NET, EF 6.3+ | WinForms, WPF, registry, WMI, `System.Drawing.Common` | WebForms, `System.Web`, WCF hosting, AppDomains, Remoting, WF |
| Runs on Linux | Yes | No | Not at all until replaced |
| Effort | Small | Small to medium | Medium to large |
| Typical plan | Retarget or multi-target | Windows Compatibility Pack, `net10.0-windows` | Rewrite with a modern replacement |

## Where I used this

- Did your app use WebForms, WCF, or `HttpContext.Current` in shared code? How much of it?
- Which part of your app would be hardest to move, and what would you replace it with?
- Have you ever generated a WCF client with `dotnet-svcutil` or Connected Services?
- Did your app use the registry, Windows authentication or `System.Drawing`? How would that work on Linux?

## Remember this

- Must replace: WebForms, `System.Web`, WCF hosting, ASMX hosting, AppDomains, Remoting, CAS, WF, MSMQ, `BinaryFormatter`.
- WCF client works; WCF hosting needs CoreWCF, gRPC or a Web API.
- `Global.asax` → `Program.cs`. HTTP modules → middleware. `HttpContext.Current` → `IHttpContextAccessor`.
- Windows-only APIs build but fail on Linux. CA1416 warns you.
- Find blockers with an analysis tool before you estimate.
