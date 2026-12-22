# MVC 5 request lifecycle

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A user opens `/orders/details/5` and gets a 404. The controller exists. The action exists. Your breakpoint in the action never hits. Where did the request stop?

It may have stopped in IIS, in routing, in the controller search, or in a filter. If you know the steps in order, you check them one by one. You find the bug in minutes, not hours.

Interviewers ask this question often, because the answer shows if you know what happens around your code.

## The idea in plain words

Think of a visit to a doctor in a big hospital.

- You enter through the main gate. The gate is **IIS**, the Windows web server.
- You pass common checks, like security and the visitor register. These are **HTTP modules**. Every visitor passes them.
- The help desk reads your slip and says "Eye department, Dr. Rao". This is **routing**.
- The department calls the right doctor. This is the **controller factory**, which creates the controller.
- A nurse checks your ID, then fills in your file. These are **filters** and **model binding**.
- The doctor sees you. This is your **action method**.
- The doctor's notes become a printed report. This is the **action result**, which renders the view.
- You leave through the same gate, and the register notes your exit time.

The **MVC 5 request lifecycle** is the fixed list of steps between the browser's request and the HTML response.

## How it works

The path has two halves. The first half is **ASP.NET**, which is the same for WebForms, MVC and other handlers. The second half is **MVC**.

```mermaid
flowchart TD
    B[Browser] --> I[IIS and app pool]
    I --> M[HTTP modules: BeginRequest, authentication, authorization]
    M --> U[UrlRoutingModule finds a route]
    U -->|no route| S[Static file or 404]
    U --> RH[MvcRouteHandler]
    RH --> MH[MvcHandler]
    MH --> CF[Controller factory creates the controller]
    CF --> AI[Action invoker: filters, model binding, action]
    AI --> AR[Action result runs]
    AR --> V[View engine finds and renders the view]
    V --> E[Modules again: EndRequest]
    E --> B
```

### Part 1: IIS and ASP.NET

1. **IIS receives the request.** A Windows driver called `HTTP.sys` accepts it and puts it in the queue of the right **app pool**. An app pool is a group of sites that run in their own worker process, `w3wp.exe`.
2. **The app starts, if this is the first request.** `Application_Start` in `Global.asax` runs once. It registers routes, filters and bundles.
3. **ASP.NET picks an `HttpApplication` object.** It also creates the `HttpContext`, which holds the request, the response and the user.
4. **The pipeline raises events in a fixed order.** HTTP modules listen to these events. An **HTTP module** is a class that can run code at any event, for every request.

In **integrated mode**, IIS and ASP.NET share one pipeline. So a .NET module can run for images and CSS too. In the older **classic mode**, IIS runs its own steps first and then passes some requests to ASP.NET.

These are the main events, in order:

| Event | What usually happens there |
| --- | --- |
| `BeginRequest` | First event. Start timers, redirect HTTP to HTTPS |
| `AuthenticateRequest` | Find out who the user is (Forms or Windows login) |
| `AuthorizeRequest` | Check URL rules from `web.config` |
| `ResolveRequestCache` | The output cache module may send a saved page |
| `PostResolveRequestCache` | `UrlRoutingModule` matches the route here |
| `MapRequestHandler` | The handler for this request is chosen |
| `AcquireRequestState` | Session is loaded |
| `ExecuteRequestHandler` | **All of MVC runs inside this one step** |
| `ReleaseRequestState` | Session is saved |
| `UpdateRequestCache` | The page may be saved in the output cache |
| `EndRequest` | Last clean-up and logging |

Read more in [IIS app pools, modules and handlers](iis-app-pools-pipelines-modules-and-handlers.md) and [Global.asax events](global-asax-and-application-events.md).

### Part 2: from the URL to the controller

5. **`UrlRoutingModule` matches the URL.** It checks the route table from top to bottom. The first match wins. The match gives **route data**, for example `controller = Orders`, `action = Details`, `id = 5`.
6. **If nothing matches, MVC never runs.** The request goes on to other handlers, such as the static file handler. If a real file exists at that path, routing also steps aside by default.
7. **`MvcRouteHandler` gives back an `MvcHandler`.** A route handler has one job: return the HTTP handler for this route. An **HTTP handler** is the one object that produces the response.
8. **`MvcHandler` starts MVC.** It reads the controller name from the route data. Then it asks the controller factory for that controller.
9. **The controller factory creates the controller.** `DefaultControllerFactory` looks for a class named `OrdersController`. If a DI container is set, the container creates it and passes in its dependencies. If no class is found, you get a 404.

Read more in [Routing in MVC 5](routing-in-mvc-5.md) and [Dependency injection in MVC 5](dependency-injection-in-mvc-5-unity-autofac-ninject.md).

### Part 3: inside the controller

The controller passes the work to the **action invoker**. This is a class that picks the action, runs the filters and calls the method. The default one builds on `ControllerActionInvoker`.

```mermaid
flowchart TD
    A[Pick the action method] --> B[Authentication filters]
    B --> C[Authorization filters]
    C -->|denied| X[Run the 401 or redirect result]
    C --> D[Model binding fills the parameters]
    D --> E[OnActionExecuting]
    E --> F[Action method]
    F --> G[OnActionExecuted]
    G --> H[OnResultExecuting]
    H --> I[Action result runs, view renders]
    I --> J[OnResultExecuted]
    F -.exception.-> Z[Exception filters]
    I -.exception.-> Z
```

10. **Pick the action.** The invoker matches the action name. Then it checks attributes like `[HttpPost]`. No match gives a 404. Two equal matches give an "ambiguous" error.
11. **Authentication filters run.** They find or change the user. They are new in MVC 5.
12. **Authorization filters run.** `[Authorize]` and `[ValidateAntiForgeryToken]` run here. If one sets a result, the action is skipped.
13. **Model binding runs.** It reads the form, the route data and the query string. It fills the action parameters and records errors in `ModelState`.
14. **Action filters and the action run.** First `OnActionExecuting`, then your method, then `OnActionExecuted`.
15. **The action returns an `ActionResult`.** This is only an object that says what to do. No HTML exists yet.

Many people miss the order of steps 12 and 13. **Model binding runs after authorization and before action filters.** So an action filter can read `ModelState`, but an authorization filter runs too early for that.

Read more in [Filters in MVC 5](filters-in-mvc-5.md) and [Model binding and validation](model-binding-and-validation-in-mvc-5.md).

### Part 4: from the result to the HTML

16. **Result filters run around the result.** `OnResultExecuting` runs, then the result, then `OnResultExecuted`.
17. **MVC calls `ExecuteResult`.** Each result type does its own work. `JsonResult` writes JSON. `RedirectResult` sends a redirect. Only `ViewResult` and `PartialViewResult` need a view.
18. **The view engine finds the view.** A **view engine** turns a view name into a view file. Razor looks in `Views/Orders/`, then in `Views/Shared/`. In an area, it checks the area's folders first.
19. **The view renders.** The `.cshtml` file is compiled into a class on first use. `_ViewStart.cshtml` runs first, then the view, then the layout around it.
20. **Clean-up.** MVC saves `TempData`, then the factory releases the controller, which calls `Dispose`. ASP.NET runs the last events, and IIS sends the response.

Read more in [Controllers and action results](controllers-action-results-nonaction-and-child-actions.md).

If an exception happens in steps 11 to 19, **exception filters** get it first. If none handles it, it goes up to `Application_Error` in `Global.asax`.

## Code you would write at work

An HTTP module that logs slow requests. It sees the whole request, not only the MVC part (.NET Framework 4.x):

```csharp
public class SlowRequestModule : IHttpModule
{
    private const string Key = "__requestTimer";

    public void Init(HttpApplication app)
    {
        app.BeginRequest += (s, e) =>
        {
            // Keep state in Items: the module object is reused for many requests
            ((HttpApplication)s).Context.Items[Key] = Stopwatch.StartNew();
        };

        app.EndRequest += (s, e) =>
        {
            var context = ((HttpApplication)s).Context;
            var timer = context.Items[Key] as Stopwatch;
            if (timer != null && timer.ElapsedMilliseconds > 1000)
                Trace.TraceWarning("{0} took {1} ms",
                    context.Request.RawUrl, timer.ElapsedMilliseconds);
        };
    }

    public void Dispose() { }
}
```

```xml
<!-- web.config: system.webServer is the section for integrated mode -->
<system.webServer>
  <modules>
    <add name="SlowRequest" type="Shop.Web.SlowRequestModule, Shop.Web" />
  </modules>
</system.webServer>
```

A filter that prints the MVC steps. Use it once on your own project to see the order (MVC 5):

```csharp
public class TraceStepsAttribute : ActionFilterAttribute
{
    public override void OnActionExecuting(ActionExecutingContext ctx)
    {
        // Model binding is already done, so ModelState is ready here
        Trace.WriteLine("1. Before action. Model valid: " + ctx.Controller.ViewData.ModelState.IsValid);
    }

    public override void OnActionExecuted(ActionExecutedContext ctx)
    {
        Trace.WriteLine("3. After action. Result: " + ctx.Result); // no HTML yet
    }

    public override void OnResultExecuting(ResultExecutingContext ctx)
    {
        Trace.WriteLine("4. Before the view renders");
    }

    public override void OnResultExecuted(ResultExecutedContext ctx)
    {
        Trace.WriteLine("6. After the view renders");
    }
}
```

```csharp
public class OrdersController : Controller
{
    private readonly IOrderService _orders;

    // Runs before any filter: the factory creates the controller first
    public OrdersController(IOrderService orders) { _orders = orders; }

    [TraceSteps]
    public ActionResult Details(int id)
    {
        Trace.WriteLine("2. Inside the action");
        var model = _orders.GetDetails(id);
        if (model == null) return HttpNotFound();
        return View(model); // only creates a ViewResult; rendering is step 5
    }
}
```

The same path in ASP.NET Core. You write the pipeline yourself, in order:

```csharp
// Program.cs, ASP.NET Core 6 and later
var builder = WebApplication.CreateBuilder(args);
builder.Services.AddControllersWithViews();
var app = builder.Build();

app.UseExceptionHandler("/Home/Error"); // like Application_Error, but placed first
app.UseStaticFiles();                   // files are served before MVC
app.UseRouting();                       // like UrlRoutingModule
app.UseAuthentication();                // like AuthenticateRequest
app.UseAuthorization();
app.MapControllerRoute("default", "{controller=Home}/{action=Index}/{id?}");
app.Run();
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET WebForms (.NET Framework) | Same IIS and module events. The handler is the `.aspx` page itself, with its own page lifecycle. | "The first half is the same. In WebForms the page is the handler. In MVC it is MvcHandler." |
| ASP.NET MVC 3 and 4 | Same path as MVC 5, but no authentication filters. Global filters, Razor and `DependencyResolver` came in MVC 3. | "The path is the same. MVC 5 added one filter step at the start." |
| ASP.NET MVC 5 (.NET Framework 4.5 and later) | Adds **authentication filters** and attribute routing. The new ASP.NET Identity login runs as OWIN middleware inside the ASP.NET pipeline. | "In MVC 5, authentication filters run before authorization filters." |
| ASP.NET Core 1.0 to 2.2 | No `System.Web`, HTTP modules or `Global.asax`. Kestrel and **middleware** replace them. Routing runs inside MVC. | "Middleware replaced modules, and I choose the order in code." |
| ASP.NET Core 3.0 to 10 and later | **Endpoint routing**: `UseRouting` picks the endpoint early. Later middleware, like authorization, can see which action will run. MVC and Web API are one framework. | "Routing now picks the endpoint first, so authorization middleware knows the target." |

## Interview questions

### Q1. Explain the ASP.NET MVC 5 request lifecycle.

**Say this first:** IIS receives the request and runs the ASP.NET modules. `UrlRoutingModule` matches a route, and `MvcHandler` asks the controller factory for the controller. The action invoker runs filters, model binding and the action. Then the action result runs, and Razor renders the view.

<details>
<summary>Deeper answer</summary>

Say it in this order:

1. IIS and the app pool.
2. Module events, such as `BeginRequest` and `AuthenticateRequest`.
3. `UrlRoutingModule` matches the route.
4. `MvcRouteHandler` returns `MvcHandler`.
5. The controller factory creates the controller.
6. Authentication filters, then authorization filters.
7. Model binding.
8. Action filters around the action method.
9. Result filters around the action result.
10. The view engine finds the view and renders it.
11. The controller is released, and `EndRequest` runs.

Then add one real example. For instance, say how you used this order to find a 404 or a slow page.

</details>

**Follow-ups:**
- At which step does model binding run?
- What happens on the very first request? (`Application_Start` runs, and views compile on first use)

**Avoid saying:** "The request goes to the controller, then the model, then the view." That describes the MVC pattern, not the lifecycle.

### Q2. What does `UrlRoutingModule` do?

**Say this first:** It is an HTTP module that connects ASP.NET to MVC. It compares the URL with the route table and takes the first match. Then it gets the handler for that route, which is `MvcHandler` for MVC routes.

<details>
<summary>Deeper answer</summary>

It runs at the `PostResolveRequestCache` event. That is before the handler is chosen and before Session is loaded. It asks the route's handler, `MvcRouteHandler`, for an HTTP handler. Then it tells ASP.NET to use that handler for this request.

It steps aside in three cases:

- No route matches.
- The URL matches an `IgnoreRoute`, like `{resource}.axd/{*pathInfo}`.
- A real file exists at that path and `RouteExistingFiles` is false, which is the default.

</details>

**Follow-ups:**
- Why does route order matter?
- What does `routes.IgnoreRoute` do?

**Avoid saying:** "Routing creates the controller." Routing only gives route data and a handler. The factory creates the controller.

### Q3. What is the difference between an HTTP module and an HTTP handler?

**Say this first:** A module runs for every request and can join at many events. A handler is the one end point that produces the response. Many modules run for a request, but only one main handler does.

<details>
<summary>Deeper answer</summary>

A module implements `IHttpModule`. Use it for work around all requests, like logging or security headers. A handler implements `IHttpHandler`, with `ProcessRequest`. Use it for one kind of output, like an image or a file download.

In MVC, `UrlRoutingModule` is a module and `MvcHandler` is a handler. In ASP.NET Core, middleware replaces both.

</details>

**Follow-ups:**
- When would you write a module and not a filter?
- What replaces modules in ASP.NET Core?

**Avoid saying:** "They are two names for the same thing."

### Q4. In what order do filters run, and where does model binding fit?

**Say this first:** Authentication filters run first, then authorization filters. Model binding comes next. After that, action filters run around the action, and result filters run around the result. Exception filters run only when something throws.

<details>
<summary>Deeper answer</summary>

This order has two useful effects:

- MVC does not bind a big form for a user who is not allowed in.
- An action filter can check `ModelState`, because binding is finished.

MVC 5 also calls `OnAuthenticationChallenge` before the result runs. An authentication filter can use it to change a 401 into a login redirect.

If an authorization filter sets a result, MVC runs that result at once. The action, action filters and result filters are skipped. If `OnActionExecuting` sets a result, the action is skipped, but result filters still run.

</details>

**Follow-ups:**
- How do global, controller and action filters order themselves?
- Can an exception filter catch an error from the view? (yes, rendering is inside its reach)

**Avoid saying:** "Model binding runs before all filters." Authentication and authorization filters run before it.

### Q5. What does the controller factory do, and why would you replace it?

**Say this first:** The controller factory finds the controller class and creates the object for each request. The default one needs a constructor with no parameters, unless you set a dependency resolver. People replaced or extended it to support dependency injection.

<details>
<summary>Deeper answer</summary>

`DefaultControllerFactory` looks for a public class whose name ends with `Controller`. To create it, it asks an `IControllerActivator`, which asks the `DependencyResolver`. So today you set a resolver, for example from Autofac or Unity. You rarely write a factory yourself.

To plug in your own factory, call `ControllerBuilder.Current.SetControllerFactory(...)` in `Application_Start`. After the request, `ReleaseController` disposes the controller.

A common error here is "No parameterless constructor defined for this object". It means the container is not set, or a dependency is not registered.

</details>

**Follow-ups:**
- Is one controller object shared between requests? (no, each request gets a new one)
- What happens if two controllers have the same name in different namespaces?

**Avoid saying:** "Controllers are singletons." MVC creates a new controller for each request.

### Q6. What happens after the action returns `View()`?

**Say this first:** `View()` only creates a `ViewResult` object. Then `OnActionExecuted` and `OnResultExecuting` run. After that, MVC calls `ExecuteResult`. The view engine finds the `.cshtml` file and renders it into the response.

<details>
<summary>Deeper answer</summary>

With no name given, MVC uses the action name as the view name. Razor searches the controller's folder, then `Shared`. If nothing is found, the error lists every path it searched.

This order explains a common bug. The action returns an EF query that has not run yet. The code already disposed the `DbContext` in a `using` block. The query runs only when the view loops over it. Then it fails, because the context is disposed. Fix: call `ToList()` in the action, or fill a view model.

</details>

**Follow-ups:**
- What does a view engine do? Can you have more than one?
- What are the types of action results?

**Avoid saying:** "`return View()` renders the HTML." It returns an object. Rendering happens later.

### Q7. A URL returns 404. How do you find the step that failed?

**Say this first:** I go through the lifecycle in order. First I check if the request reached ASP.NET. Then I check if a route matched. Then I check the controller name, the action name and the HTTP verb. Last, I check if the action itself returned `HttpNotFound()`.

<details>
<summary>Deeper answer</summary>

| What you see | Step that failed | What to check |
| --- | --- | --- |
| IIS error page, no ASP.NET page | Before routing | Site, app pool, IIS modules |
| 404 for every MVC URL after deploy | Routing | Is `Application_Start` registering routes? |
| "The controller for path was not found" | Controller factory | Controller name, namespace, area |
| "A public action method was not found" | Action selection | Action name, `[HttpPost]` on a GET, `[NonAction]` |
| "The view or its master was not found" (this is a 500) | View engine | File name, folder, file not published |

A breakpoint in `Application_BeginRequest` tells you if the request reached ASP.NET. IIS **Failed Request Tracing** shows every module that ran, with times.

</details>

**Follow-ups:**
- Why does the view work locally but not on the server? (the `.cshtml` file was not published)
- How do you get a 404 with a POST-only action? (open it in the browser, which sends a GET)

**Avoid saying:** "I restart IIS and try again." The interviewer wants to hear your steps.

### Q8. Where is Session available in the lifecycle?

**Say this first:** Session is loaded at `AcquireRequestState`, which is after routing and before the controller runs. So you can use it in filters and actions. In `Application_BeginRequest` it is not ready yet.

<details>
<summary>Deeper answer</summary>

`MvcRouteHandler` sets the session mode for the request, based on the controller. By default, a request with session takes a **write lock** on it. So two requests from the same user run one after the other. A page with many AJAX calls then feels slow.

The fix is one attribute on the controller:

```csharp
[SessionState(SessionStateBehavior.ReadOnly)] // requests from one user can now run together
public class DashboardController : Controller { }
```

In ASP.NET Core, session is off until you add it, and it does not lock like this.

</details>

**Follow-ups:**
- Why are parallel AJAX calls slow in some MVC 5 apps?
- Where is `TempData` stored by default? (in Session)

**Avoid saying:** "Session is available everywhere." It is null or throws an error in the early events.

### Q9. When do you use an HTTP module, a filter or a base controller?

**Say this first:** I use a module when the code must run for every request, even static files. I use a filter when the code needs MVC facts, like the action name or the model. I use a base controller only for small helper methods.

<details>
<summary>Deeper answer</summary>

| Need | Best place | Reason |
| --- | --- | --- |
| Add a security header to all responses | Module or `web.config` | Covers static files too |
| Check a role for some actions | Authorization filter | Knows the action and the user |
| Return an error page if the model is invalid | Action filter | Runs after model binding |
| Read the current user's id in actions | Base controller property | A small helper |

A module cannot see `ModelState`. A filter cannot see requests that never reach MVC.

</details>

**Follow-ups:**
- What is the same choice in ASP.NET Core? (middleware or filter)
- Which is easier to unit test?

**Avoid saying:** "I put everything in a base controller." It grows large, and every controller then depends on it.

### Q10. How is the ASP.NET Core pipeline different from the MVC 5 lifecycle?

**Say this first:** MVC 5 runs inside the IIS and `System.Web` pipeline, which has fixed events. ASP.NET Core has its own pipeline of middleware, and I set the order in `Program.cs`. After routing, the MVC part is very similar in both.

<details>
<summary>Deeper answer</summary>

- **Server:** MVC 5 needs `System.Web`, normally on IIS. Core runs on Kestrel, on Windows or Linux. IIS or Nginx can sit in front of it.
- **Order:** module events are fixed. Middleware runs in the order you add it, and in reverse on the way out.
- **Filters:** Core has no authentication filters, because middleware does that work. Core adds **resource filters**, which run after authorization and before model binding.
- **DI:** Core creates controllers with the built-in container.
- **Child actions:** Core has no `Html.Action`. It uses view components.
- **Errors:** `UseExceptionHandler` replaces `Application_Error`.

Read more in [The middleware pipeline](../05-aspnet-core/middleware-pipeline.md) and [Filters vs middleware](../05-aspnet-core/filters-vs-middleware.md).

</details>

**Follow-ups:**
- What happens if `UseAuthorization` comes before `UseAuthentication`?
- How do you move an HTTP module to ASP.NET Core?

**Avoid saying:** "Core has the same `Global.asax` events with new names." Core has no such events.

## Mistakes in real projects

1. **Slow work in the controller constructor.** The constructor runs before `[Authorize]`. So the work runs even for users who are then refused. Fix: keep constructors light and load data in the action.
2. **Storing request data in a filter or module field.** These objects are reused, so one user can see another user's data. Fix: use `HttpContext.Items`.
3. **Passing an open EF query to the view.** It runs during rendering, and may fail or make many small queries. Fix: load the data in the action with `ToList()` or a view model.
4. **Protecting only pages in `web.config`.** URL rules do not fit MVC, because many URLs can reach one action. Fix: use `[Authorize]` as a global filter and `[AllowAnonymous]` where needed.
5. **Too many child actions in the layout.** Each `Html.Action` runs its own filters, binding and action. The page becomes slow. Fix: load the data once, or cache the child action.

## Compare with

| Step | MVC 5 | ASP.NET Core |
| --- | --- | --- |
| Web server | IIS with `System.Web` | Kestrel, often behind IIS or Nginx |
| Start-up code | `Application_Start` in `Global.asax` | `Program.cs` |
| Code for every request | HTTP modules, fixed events | Middleware, order set by you |
| Routing | `UrlRoutingModule` | `UseRouting` and endpoints |
| Start of MVC | `MvcRouteHandler`, `MvcHandler` | The matched endpoint |
| Creating controllers | Controller factory, optional DI container | Built-in DI |
| Filter order | Authentication, authorization, action, result | Authorization, resource, action, result |
| Model binding | After authorization filters | After resource filters |
| Last error handler | `Application_Error` | `UseExceptionHandler` |

## Where I used this

- Did you ever debug a 404 or a redirect loop? Which step was wrong?
- Did your project have a custom HTTP module or a global filter? What did it do?
- Which container created your controllers, and where was it set up?
- Did you find a slow page where the time was in the view, not in the action?

## Remember this

- Path: IIS, modules, `UrlRoutingModule`, `MvcRouteHandler`, `MvcHandler`, controller factory, action invoker, result, view.
- Filter order: authentication, authorization, **model binding**, action, result. Exception filters run only on errors.
- `return View()` creates an object. The HTML is made later, when the result runs.
- Session is ready from `AcquireRequestState`, not in `BeginRequest`.
- In Core, middleware replaces modules, and `Program.cs` sets the order.
