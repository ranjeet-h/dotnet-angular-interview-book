# MVC 5 to ASP.NET Core MVC

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Your team has an ASP.NET MVC 5 app on .NET Framework 4.6.1. It runs only on Windows and IIS. The company wants Linux containers on Azure, faster pages and a supported runtime. So the manager asks, "Can we move this to ASP.NET Core?"

The answer is yes, but not by changing a project setting. MVC 5 is built on `System.Web`, and ASP.NET Core does not have `System.Web`. Controllers and Razor views move with small changes. The plumbing around them, like `Global.asax`, HTTP modules and bundling, must be rewritten. Interviewers ask this to see if you know what moves easily and what does not.

## The idea in plain words

Think of moving your family from an old house to a new flat. Your furniture, clothes and books come with you. They are your controllers, views and models. But the old house had its own water tank, wiring and gas pipe. The new flat has different fittings, so you do not carry the old pipes. You connect your things to the new fittings.

- Furniture and books: controllers, view models, Razor views, business code.
- Old pipes and wiring: `Global.asax`, `web.config` settings, HTTP modules, `System.Web.Optimization`.
- New fittings: `Program.cs`, middleware, `appsettings.json`, built-in dependency injection.

**Moving MVC 5 to ASP.NET Core MVC** means you keep the MVC pattern and most of your code. You replace the hosting, startup, configuration and request pipeline with the ASP.NET Core versions.

## How it works

Here is the usual order of work for one MVC 5 app.

1. **Check what you have.** List every NuGet package, every use of `System.Web`, and every use of `HttpContext.Current`. These are the hard parts.
2. **Move shared code first.** Put models and business logic in class libraries. Make them target .NET Standard 2.0, or multi-target. A **multi-target** project builds the same code for two frameworks, for example `net48` and `net10.0`.
3. **Create a new ASP.NET Core project.** It uses an SDK-style `.csproj` and `Program.cs`. You do not convert the old project file in place for a web app.
4. **Move startup code.** Code from `Global.asax` and the `App_Start` folder goes into `Program.cs`. Routes, filters, DI and bundles each get a new home.
5. **Move controllers and views.** Change the `using` lines from `System.Web.Mvc` to `Microsoft.AspNetCore.Mvc`. Fix the small API differences, like `HttpNotFound()` becoming `NotFound()`.
6. **Move static files.** Files in `Content` and `Scripts` move to the `wwwroot` folder. ASP.NET Core serves only files under `wwwroot` by default.
7. **Replace modules, handlers and `Global.asax` events with middleware.** **Middleware** is code that runs on every request, in a fixed order, before and after your controller.
8. **Test every page.** Pay extra attention to login, session, file upload and JSON calls from JavaScript.

For a big app, teams often do this one part at a time. The new Core app sits in front, and a reverse proxy like **YARP** sends old URLs to the old app. A **reverse proxy** is a server that receives requests and forwards them to another server. This is the **strangler fig** approach: the new app slowly replaces the old one. The page [Migration strategies](migration-strategies-rewrite-side-by-side-strangler-fig.md) compares it with a full rewrite.

```mermaid
flowchart LR
    U[Browser] --> N[New ASP.NET Core app]
    N -->|pages already moved| C[Core controllers and views]
    N -->|pages not moved yet, via YARP| O[Old MVC 5 app on IIS]
    C --> DB[(SQL Server)]
    O --> DB
```

Where each old piece goes:

| MVC 5 piece | ASP.NET Core home |
| --- | --- |
| `Global.asax` `Application_Start` | `Program.cs` |
| `RouteConfig.RegisterRoutes` | `app.MapControllerRoute(...)` and attribute routes |
| `FilterConfig.RegisterGlobalFilters` | `AddControllersWithViews(o => o.Filters.Add(...))` |
| `BundleConfig` and `System.Web.Optimization` | A build tool (npm, Vite, webpack) or a library like WebOptimizer |
| Unity, Autofac or Ninject setup | Built-in DI in `builder.Services` (or keep Autofac) |
| HTTP modules and handlers | Middleware |
| `Application_Error` | `app.UseExceptionHandler(...)` |
| `Views/web.config` namespaces | `_ViewImports.cshtml` |
| Child actions, `Html.Action` | View components |
| `appSettings` in `web.config` | `appsettings.json` and the options pattern |
| Forms authentication | Cookie authentication |
| ASP.NET Identity 2 | ASP.NET Core Identity |

## Code you would write at work

**Startup.** MVC 5 spreads startup over `Global.asax` and `App_Start`:

```csharp
// MVC 5 on .NET Framework 4.x: Global.asax.cs
public class MvcApplication : System.Web.HttpApplication
{
    protected void Application_Start()
    {
        AreaRegistration.RegisterAllAreas();
        FilterConfig.RegisterGlobalFilters(GlobalFilters.Filters);
        RouteConfig.RegisterRoutes(RouteTable.Routes);   // "{controller}/{action}/{id}"
        BundleConfig.RegisterBundles(BundleTable.Bundles);
    }
}
```

The same app in ASP.NET Core 6 and later keeps it all in one file. The order of the `Use` lines matters:

```csharp
// ASP.NET Core 6 and later: Program.cs
var builder = WebApplication.CreateBuilder(args);

builder.Services.AddControllersWithViews(options =>
    options.Filters.Add(new AutoValidateAntiforgeryTokenAttribute())); // was a global filter
builder.Services.AddScoped<IOrderService, OrderService>();             // was Unity or Autofac

var app = builder.Build();

if (!app.Environment.IsDevelopment())
    app.UseExceptionHandler("/Home/Error");   // was Application_Error and customErrors

app.UseStaticFiles();     // serves wwwroot; .NET 9 and later can use app.MapStaticAssets()
app.UseRouting();
app.UseAuthentication();
app.UseAuthorization();

app.MapControllerRoute(
    name: "default",
    pattern: "{controller=Home}/{action=Index}/{id?}"); // same idea as RouteConfig

app.Run();
```

**A controller.** Most of the code stays the same. Only a few names change:

```csharp
// ASP.NET Core. In MVC 5 the base class came from System.Web.Mvc.
using Microsoft.AspNetCore.Mvc;

public class OrdersController : Controller
{
    private readonly IOrderService _orders;
    public OrdersController(IOrderService orders) => _orders = orders; // built-in DI

    public async Task<IActionResult> Details(int id)   // MVC 5 often returned ActionResult
    {
        var order = await _orders.GetAsync(id);
        if (order == null)
            return NotFound();                          // MVC 5: HttpNotFound()
        return View(order);
    }
}
```

**Child actions become view components.** MVC 5 used `[ChildActionOnly]` and `@Html.Action("Cart", "Shop")`. ASP.NET Core has no child actions. You write a **view component**, which is a small class with its own view:

```csharp
// ASP.NET Core: ViewComponents/CartSummaryViewComponent.cs
public class CartSummaryViewComponent : ViewComponent
{
    private readonly ICartService _cart;
    public CartSummaryViewComponent(ICartService cart) => _cart = cart;

    public async Task<IViewComponentResult> InvokeAsync()
    {
        var summary = await _cart.GetSummaryAsync();
        return View(summary); // looks in Views/Shared/Components/CartSummary/Default.cshtml
    }
}
// In the layout: @await Component.InvokeAsync("CartSummary")
```

**`HttpContext.Current` is gone.** Old service classes often read the user from a static property. In Core you ask for `IHttpContextAccessor` through DI:

```csharp
// MVC 5: var userName = HttpContext.Current.User.Identity.Name;

// ASP.NET Core: register it once with builder.Services.AddHttpContextAccessor();
public class AuditService
{
    private readonly IHttpContextAccessor _accessor;
    public AuditService(IHttpContextAccessor accessor) => _accessor = accessor;

    // HttpContext is null outside a request, for example in a background job.
    public string CurrentUser() => _accessor.HttpContext?.User.Identity?.Name ?? "system";
}
```

**Views.** Old HTML helpers still work. New code usually uses **tag helpers**, which look like normal HTML attributes:

```cshtml
@* MVC 5 style. Still works in Core. *@
@Html.ActionLink("Edit", "Edit", "Orders", new { id = Model.Id }, null)

@* ASP.NET Core tag helper. Needs @addTagHelper in _ViewImports.cshtml. *@
<a asp-controller="Orders" asp-action="Edit" asp-route-id="@Model.Id">Edit</a>
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET MVC 5 on .NET Framework 4.5 to 4.8 | Built on `System.Web` and IIS. Startup in `Global.asax` and `App_Start`. MVC and Web API are separate frameworks. No built-in DI. | "Our app is MVC 5 on 4.6.1. It is tied to IIS and System.Web." |
| .NET Framework 4.8 | Last major version of .NET Framework. Gets fixes but no new features. MVC 5 still works. | "Moving from 4.6.1 to 4.8 is the safe first step, but it is not modern .NET." |
| ASP.NET Core 1.x and 2.x | Uses `Startup.cs` with `ConfigureServices` and `Configure`. MVC and Web API are one framework. 2.x could also run on .NET Framework. | "Core joined MVC and Web API into one controller model." |
| ASP.NET Core 3.0 to 5 | Runs only on .NET Core and .NET 5. Adds **endpoint routing** (`UseRouting`, `UseEndpoints`) and `AddControllersWithViews`. JSON moves to System.Text.Json. | "From 3.0 on, Core no longer runs on .NET Framework, so you must move fully." |
| .NET 6 to .NET 8 | Minimal hosting: one `Program.cs`, no `Startup` class needed. `app.MapControllerRoute` directly on `app`. | "New projects put everything in Program.cs." |
| .NET 9, .NET 10 and later | Same MVC model. .NET 9 adds `MapStaticAssets` for better static file caching. Upgrades between these versions are small. | "Once you are on modern .NET, moving to the next version is a small change." |

## Interview questions

### Q1. What are the main differences between ASP.NET MVC 5 and ASP.NET Core MVC?

**Say this first:** MVC 5 runs only on .NET Framework, Windows and IIS, and it is built on `System.Web`. ASP.NET Core MVC is cross-platform, runs on Kestrel, and uses a middleware pipeline. Core also has built-in DI, JSON configuration, and one framework for both MVC and Web API.

<details>
<summary>Deeper answer</summary>

Main points to list:

- **Hosting:** MVC 5 needs IIS. Core runs on **Kestrel**, its own web server, behind IIS, Nginx or Azure App Service.
- **Startup:** `Global.asax` and `App_Start` become `Program.cs`.
- **Pipeline:** HTTP modules and handlers become middleware.
- **DI:** Core has a built-in container. MVC 5 needed Unity, Autofac or Ninject.
- **Config:** `web.config` `appSettings` become `appsettings.json` and the options pattern.
- **One framework:** In Core, MVC controllers and API controllers share one base and one pipeline.
- **Views:** Tag helpers and view components are new. Child actions and the `@helper` syntax are gone.
- **Static files:** Served from `wwwroot` by middleware, not by IIS from any folder.

</details>

**Follow-ups:**
- What is Kestrel, and why is it behind a reverse proxy?
- Can ASP.NET Core still run on IIS? (Yes, through the ASP.NET Core Module.)

**Avoid saying:** "Core is just the new version of MVC 5." It is a rewrite of the whole platform, not an upgrade.

### Q2. How would you migrate a large MVC 5 application to ASP.NET Core?

**Say this first:** I would not do a big-bang rewrite. First I move shared code into .NET Standard or multi-targeted libraries. Then I put a new ASP.NET Core app in front with YARP and move pages one area at a time. Each release is small, and the old app handles what is not moved yet.

<details>
<summary>Deeper answer</summary>

Steps I would explain:

1. Upgrade to .NET Framework 4.8 so the libraries can share code more easily.
2. Find blockers: `System.Web`, `HttpContext.Current`, WCF, old NuGet packages.
3. Move models and services to class libraries that both apps can use.
4. Create the Core app with YARP. Every route not yet moved goes to the old app.
5. Move one area at a time, with tests, and release each one.
6. Share login between the two apps. Microsoft's **System.Web adapters** packages help with this. They can share session and authentication between the old and new app.
7. When no traffic goes to the old app, switch it off.

This is the **strangler fig** pattern. Risk stays low because you can roll back one area, not the whole app.

</details>

**Follow-ups:**
- How do you share login between the old and new apps?
- How do you test that nothing broke?

**Avoid saying:** "We can right-click and upgrade the project." Tools help with project files, but web code needs real changes.

### Q3. Where do Global.asax, RouteConfig, FilterConfig and BundleConfig go in ASP.NET Core?

**Say this first:** All startup code goes into `Program.cs`. Routes become `MapControllerRoute` plus attribute routes. Global filters are added in `AddControllersWithViews`. Bundling is not built in, so we use a front-end build tool or a library like WebOptimizer.

<details>
<summary>Deeper answer</summary>

- `Application_Start` code runs in `Program.cs` before `app.Run()`.
- `Application_BeginRequest` and `Application_EndRequest` become a custom middleware.
- `Application_Error` becomes `UseExceptionHandler`, or an `IExceptionHandler` in .NET 8 and later.
- `Session_Start` has no direct match. Session is opt-in with `AddSession()` and `UseSession()`.
- `@Scripts.Render("~/bundles/jquery")` in views becomes plain `<script>` tags pointing to built files in `wwwroot`.

</details>

**Follow-ups:**
- Does the order of middleware matter? (Yes. For example, `UseAuthentication` must come before `UseAuthorization`.)
- How do you add environment-specific behaviour? (`app.Environment.IsDevelopment()`.)

**Avoid saying:** "Global.asax still works in Core." There is no `HttpApplication` class in Core.

### Q4. What replaces child actions and Html.Action in ASP.NET Core?

**Say this first:** View components. A view component is a class with an `InvokeAsync` method and its own view. You call it from a layout with `@await Component.InvokeAsync("Name")` or a tag helper like `<vc:name>`.

<details>
<summary>Deeper answer</summary>

A child action ran a full controller action again, with all its filters. That was slow. A view component does not go through the MVC action pipeline. It only renders a piece of the page. It can take parameters and use DI. It cannot be called directly from a URL, which is the same safety that `[ChildActionOnly]` gave you. Use it for a cart summary, a menu or a login panel.

For simple markup with no logic, a **partial view** is enough. In Core, prefer `<partial name="_Address" />` or `await Html.PartialAsync(...)` over the old sync `Html.Partial`.

</details>

**Follow-ups:**
- What is the difference between a partial view and a view component?
- Where does Core look for a view component's view?

**Avoid saying:** "Use a partial view for everything." A partial view has no logic of its own and gets no data by itself.

### Q5. Your old service classes use HttpContext.Current. What do you do in ASP.NET Core?

**Say this first:** `HttpContext.Current` does not exist in Core. Inside controllers I use the `HttpContext` property. In other classes I inject `IHttpContextAccessor`, which I register with `AddHttpContextAccessor()`.

<details>
<summary>Deeper answer</summary>

Better still, pass only the data the service needs, such as the user ID, as a method parameter. Then the service does not depend on the web at all, and tests become easy.

Two cautions:

- `IHttpContextAccessor.HttpContext` is null outside a request, such as in a `BackgroundService`.
- Do not keep the `HttpContext` in a field and use it after the request ends. It gets reused for other requests.

</details>

**Follow-ups:**
- Why did Microsoft remove the static `HttpContext.Current`?
- How do you get the current user's ID from claims?

**Avoid saying:** "I would write my own static HttpContext helper." That brings back the same hidden-dependency problem.

### Q6. What replaces HTTP modules and HTTP handlers?

**Say this first:** Middleware replaces both. A module that ran on every request becomes middleware added with `app.UseMiddleware<T>()`. A handler that served one path becomes an endpoint, such as `app.MapGet("/ping", ...)`, or middleware behind `app.Map("/path", ...)`.

<details>
<summary>Deeper answer</summary>

Modules used IIS events like `BeginRequest` and `AuthenticateRequest`. Middleware has no events. It runs in the order you add it in `Program.cs`. Each middleware can do work, call the next one, and do more work after it returns. So the order in `Program.cs` decides what runs first.

```csharp
// ASP.NET Core: a module that added a header becomes middleware
app.Use(async (context, next) =>
{
    context.Response.Headers["X-Frame-Options"] = "DENY";
    await next(context); // .NET 6 and later overload
});
```

</details>

**Follow-ups:**
- What is the difference between `Use`, `Run` and `Map`?
- What is the difference between a filter and middleware?

**Avoid saying:** "Modules still run if the app is on IIS." The IIS pipeline does not call your old `IHttpModule` classes in Core.

### Q7. What broke after you moved to ASP.NET Core that you did not expect?

**Say this first:** The most common surprise is JSON casing. Core returns camelCase property names by default, so jQuery or Angular code that read `data.OrderId` breaks. Others are `[FromBody]` binding, session setup and static file paths.

<details>
<summary>Deeper answer</summary>

Common breaks and fixes:

1. **JSON casing.** MVC 5 `Json()` kept PascalCase. Core uses camelCase. Fix the client, or set `PropertyNamingPolicy = null` in `AddJsonOptions`.
2. **`JsonRequestBehavior.AllowGet` is gone.** Core returns JSON for GET without it.
3. **JSON body binding.** MVC 5 bound a JSON body without help. In a Core MVC controller you need `[FromBody]` for a JSON body.
4. **Session.** It is off until you call `AddSession()` and `UseSession()`. It stores only bytes and strings, so you serialize objects yourself.
5. **Static files.** Files outside `wwwroot` return 404.
6. **Areas.** Each area controller needs the `[Area("Admin")]` attribute.
7. **Html helpers that wrote to the response.** `Html.RenderPartial` and `Html.RenderAction` habits need updating.

</details>

**Follow-ups:**
- How did you find these bugs before production?
- How would you keep PascalCase JSON for old clients?

**Avoid saying:** "Nothing broke." Interviewers know that is not true, and it sounds like you did not test.

### Q8. How do you move authentication from MVC 5 to ASP.NET Core?

**Say this first:** Forms authentication becomes cookie authentication with `AddAuthentication().AddCookie()`. ASP.NET Identity 2 becomes ASP.NET Core Identity, which has a different table schema. So we run a database migration for the Identity tables and keep the old password hashes working.

<details>
<summary>Deeper answer</summary>

- `[Authorize]` and `[AllowAnonymous]` work the same way.
- Role checks still work. Core adds **policies**, which are named rules like "must be in HR and have the Manager claim".
- Windows authentication works on IIS and with `Negotiate` authentication.
- During a side-by-side move, both apps must accept the same login. Shared cookies or System.Web adapters solve this.
- ASP.NET Core Identity can verify old Identity 2 password hashes and re-hash them on next login. Check the docs for your version before you rely on this.

</details>

**Follow-ups:**
- What is the difference between authentication and authorization?
- How would you move to Microsoft Entra ID instead?

**Avoid saying:** "We copy the machineKey and it works." Core does not use `machineKey`. It uses the Data Protection system for cookies.

## Mistakes in real projects

1. **Big-bang rewrite with no releases for months.** The business keeps changing the old app, and the new one never catches up. Fix: move one area at a time with YARP in front.
2. **Middleware in the wrong order.** For example, `UseAuthorization` before `UseRouting`, so `[Authorize]` does not work as expected. Fix: follow the order in the official template.
3. **Forgetting the JSON casing change.** Pages that call APIs with jQuery or Angular break quietly. Fix: decide one casing, and test every AJAX call.
4. **Copying `System.Web` helpers into the new app.** For example, a static `HttpContext` wrapper. Fix: use DI and `IHttpContextAccessor`, or pass values as parameters.
5. **Not setting up Data Protection keys for many servers.** Users get logged out when Azure App Service scales out. Fix: store keys in Azure Blob Storage, protected with Key Vault, or another shared store.

## Compare with

| | ASP.NET MVC 5 | ASP.NET Core MVC |
| --- | --- | --- |
| Runtime | .NET Framework 4.x only | .NET Core 3.0+, .NET 5 and later |
| OS and server | Windows, IIS | Windows, Linux, macOS; Kestrel behind IIS, Nginx or App Service |
| Startup | `Global.asax`, `App_Start` | `Program.cs` (older: `Startup.cs`) |
| Request pipeline | IIS modules and handlers | Middleware |
| DI | Third-party container | Built in |
| Config | `web.config` | `appsettings.json`, env variables, Key Vault |
| MVC and API | Two frameworks | One framework |
| Partial UI with logic | Child actions | View components |
| Bundling | `System.Web.Optimization` | Build tool or library |

Related pages:

- [.NET Standard and multi-targeting](dotnet-standard-and-multi-targeting.md)
- [What does not move as is](what-does-not-move-as-is.md)
- [Dependency injection and service lifetimes](../05-aspnet-core/dependency-injection.md)
- [Child actions in MVC 5](../03-classic-dotnet-framework/controllers-action-results-nonaction-and-child-actions.md)
- [Bundling and minification](../03-classic-dotnet-framework/bundling-and-minification.md)

## Where I used this

- Which MVC 5 app have you worked on? How many controllers and areas did it have?
- Which parts would be hardest to move: `HttpContext.Current`, session, child actions, WCF calls, or old packages?
- Did you ever move one library to .NET Standard or multi-target it? What changed?
- If you have not migrated yet, how would you plan it for your current app, step by step?

## Remember this

- Controllers, views and models move with small changes. `System.Web` plumbing must be rewritten.
- `Global.asax` and `App_Start` go to `Program.cs`. Modules and handlers become middleware.
- Child actions become view components. `HttpContext.Current` becomes `IHttpContextAccessor`.
- Watch for JSON camelCase, `[FromBody]`, session setup, `wwwroot` and the `[Area]` attribute.
- For a large app, move step by step with YARP in front (strangler fig).
