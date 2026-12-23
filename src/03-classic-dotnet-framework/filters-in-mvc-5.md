# Filters in MVC 5

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Every action in an admin area must check that the user is an admin. Every action must log how long it took. Every error must be logged and show a friendly page. If you copy this code into 200 actions, someone forgets one, and that action becomes a security hole.

These are **cross-cutting concerns**. A cross-cutting concern is a need that applies to many actions, not to one feature. **Filters** let you write that code once and attach it where it is needed.

## The idea in plain words

Think of entering an office building. A guard at the gate checks your ID card. A register at the desk notes the time you came in and left. If you fall ill inside, first aid takes over. The meeting room does not care about any of this. It only holds the meeting.

- The ID check is an **authorization filter**.
- The in and out register is an **action filter**.
- First aid is an **exception filter**.
- The meeting is your action method.

A **filter** is code that runs before or after an action, or around its result, without being part of the action. In MVC 5 you usually attach filters as attributes, like `[Authorize]`.

## How it works

MVC 5 has five kinds of filters. They run in this order for each request:

1. **Authentication filters** (`IAuthenticationFilter`, new in MVC 5). They find out who the user is. Methods: `OnAuthentication` and `OnAuthenticationChallenge`.
2. **Authorization filters** (`IAuthorizationFilter`). They decide if the user may run the action. Method: `OnAuthorization`. Examples: `[Authorize]`, `[RequireHttps]`, `[ValidateAntiForgeryToken]`, `[ChildActionOnly]`.
3. **Action filters** (`IActionFilter`). They run just before and just after the action. Methods: `OnActionExecuting` and `OnActionExecuted`.
4. **Result filters** (`IResultFilter`). They run just before and after the result runs, for example around view rendering. Methods: `OnResultExecuting` and `OnResultExecuted`. `[OutputCache]` is both an action and a result filter.
5. **Exception filters** (`IExceptionFilter`). They run only when an unhandled exception happens in the steps above. Method: `OnException`. Example: `[HandleError]`.

```mermaid
flowchart TD
    A[Authentication filters] --> B[Authorization filters]
    B -->|denied| X[Set Result, stop: 401 or redirect]
    B --> C[OnActionExecuting]
    C --> D[Action method]
    D --> E[OnActionExecuted]
    E --> F[OnResultExecuting]
    F --> G[Result runs: view renders]
    G --> H[OnResultExecuted]
    D -.exception.-> Z[Exception filters]
    G -.exception.-> Z
```

**Where you attach a filter** sets its scope:

- **Global:** `filters.Add(new HandleErrorAttribute())` in `FilterConfig.RegisterGlobalFilters`. It runs for every action.
- **Controller:** an attribute on the controller class. It runs for every action in it.
- **Action:** an attribute on one method.

**Order inside one filter type:**

- A lower `Order` value runs first. The default is -1.
- With the same `Order`, "before" methods run Global, then Controller, then Action.
- "After" methods run in reverse: Action, then Controller, then Global. Think of layers of an onion.
- Exception filters also run in reverse, so an action-level exception filter runs before a global one.

**Stopping the pipeline.** A filter can set `filterContext.Result` in `OnAuthorization` or `OnActionExecuting`. MVC then skips the action and runs that result instead. This is called **short-circuiting**.

## Code you would write at work

A timing action filter (ASP.NET MVC 5, .NET Framework 4.x):

```csharp
public class LogTimeAttribute : ActionFilterAttribute
{
    private const string Key = "__timer";

    public override void OnActionExecuting(ActionExecutingContext ctx)
    {
        // Filter attributes can be shared across requests, so keep state in HttpContext
        ctx.HttpContext.Items[Key] = Stopwatch.StartNew();
    }

    public override void OnActionExecuted(ActionExecutedContext ctx)
    {
        var sw = (Stopwatch)ctx.HttpContext.Items[Key];
        Trace.TraceInformation("{0}.{1} took {2} ms",
            ctx.ActionDescriptor.ControllerDescriptor.ControllerName,
            ctx.ActionDescriptor.ActionName, sw.ElapsedMilliseconds);
    }
}
```

Registering global filters in `App_Start/FilterConfig.cs`:

```csharp
public static void RegisterGlobalFilters(GlobalFilterCollection filters)
{
    filters.Add(new HandleErrorAttribute()); // needs <customErrors mode="On" /> to show Error.cshtml
    filters.Add(new AuthorizeAttribute());   // every action needs login...
    filters.Add(new LogTimeAttribute());
}
```

```csharp
public class AccountController : Controller
{
    [AllowAnonymous] // ...except this one
    public ActionResult Login() { return View(); }
}
```

A custom authorization filter that stops the request:

```csharp
public class OfficeHoursOnlyAttribute : AuthorizeAttribute
{
    protected override bool AuthorizeCore(HttpContextBase httpContext)
    {
        if (!base.AuthorizeCore(httpContext)) return false; // keeps the login and role checks
        var hour = DateTime.Now.Hour;
        return hour >= 9 && hour < 19;
    }

    protected override void HandleUnauthorizedRequest(AuthorizationContext ctx)
    {
        // Setting Result short-circuits: the action never runs
        ctx.Result = new ViewResult { ViewName = "OutsideOfficeHours" };
    }
}
```

An exception filter that logs and shows a friendly page:

```csharp
public class LogExceptionAttribute : FilterAttribute, IExceptionFilter
{
    public void OnException(ExceptionContext ctx)
    {
        if (ctx.ExceptionHandled) return;   // another filter already handled it
        Log.Error(ctx.Exception, "Unhandled error");     // assume a static Log class
        ctx.Result = new ViewResult { ViewName = "Error" };
        ctx.ExceptionHandled = true;        // stop the yellow error screen
        ctx.HttpContext.Response.StatusCode = 500;
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET MVC 1 and 2 | Authorization, action, result and exception filters as attributes. | "Filters have been part of MVC from the start." |
| ASP.NET MVC 3 and 4 | **Global filters** with `GlobalFilters.Filters`. MVC 4 adds `[AllowAnonymous]`. | "We registered logging and error filters globally in FilterConfig." |
| ASP.NET MVC 5 | Adds **authentication filters** (`IAuthenticationFilter`) and **filter overrides** like `[OverrideAuthorization]` and `[OverrideActionFilters]`. | "MVC 5 added authentication filters and a way to switch off higher-level filters for one action." |
| ASP.NET Web API 2 | Separate filters in `System.Web.Http.Filters`: `ActionFilterAttribute`, `ExceptionFilterAttribute`, `AuthorizeAttribute`. Also global `IExceptionHandler`. | "Web API has its own filter classes. MVC filters do not work on ApiController." |
| ASP.NET Core 1.0 to 10 and later | Filter types: authorization, **resource** (new), action, exception, result. Async versions like `IAsyncActionFilter`. `[ServiceFilter]` and `[TypeFilter]` for DI. Middleware handles most global concerns. .NET 7 adds **endpoint filters** for minimal APIs. | "In Core, cross-cutting code that does not need MVC details goes in middleware. Filters are for MVC-specific things." |

## Interview questions

### Q1. What are filters in MVC? What types are there?

**Say this first:** Filters run code before or after an action, without putting that code in the action. MVC 5 has five types: authentication, authorization, action, result and exception filters. We use them for login checks, logging, caching and error handling.

<details>
<summary>Deeper answer</summary>

- **Authentication:** who is the user? New in MVC 5. Good for custom token or header schemes on some actions.
- **Authorization:** can this user run this action? `[Authorize(Roles = "Admin")]`.
- **Action:** before and after the action. Logging, timing, changing parameters.
- **Result:** before and after the result runs. Changing headers or output, `[OutputCache]`.
- **Exception:** unhandled errors in the action, other filters or the result. `[HandleError]`.

`ActionFilterAttribute` is a handy base class. It implements both `IActionFilter` and `IResultFilter`.

</details>

**Follow-ups:**
- Which filter type runs first?
- Is `[OutputCache]` an action or a result filter? (both)

**Avoid saying:** "There are four types of filters." That was true before MVC 5. Authentication filters made it five.

### Q2. In what order do filters run?

**Say this first:** By type: authentication, authorization, action, result. Exception filters run only if something throws. Inside a type, lower `Order` runs first. With the same order, Global runs before Controller, and Controller before Action for the "before" methods. The "after" methods run in reverse.

<details>
<summary>Deeper answer</summary>

Say a global, a controller and an action filter all log in both methods. The output is:

1. Global `OnActionExecuting`
2. Controller `OnActionExecuting`
3. Action `OnActionExecuting`
4. The action runs
5. Action `OnActionExecuted`
6. Controller `OnActionExecuted`
7. Global `OnActionExecuted`

The `Order` property beats scope. A global filter with `Order = 1` runs after an action filter with `Order = 0`. The controller class is also a filter. Its own `OnActionExecuting` override runs before all attribute filters. Its `OnActionExecuted` and `OnException` overrides run after them.

</details>

**Follow-ups:**
- What is the default `Order`? (-1)
- In which order do exception filters run? (reverse, action level first)

**Avoid saying:** "Filters run in the order they are written in the code." Type, `Order` and scope decide it.

### Q3. How do you stop a request inside a filter?

**Say this first:** Set `filterContext.Result` to a result, like a redirect or a 403. In `OnAuthorization` or `OnActionExecuting`, this skips the action. MVC runs that result instead. This is called short-circuiting.

<details>
<summary>Deeper answer</summary>

```csharp
public override void OnActionExecuting(ActionExecutingContext ctx)
{
    if (!ctx.HttpContext.Request.IsAjaxRequest())
        ctx.Result = new HttpStatusCodeResult(400, "AJAX only"); // action is skipped
}
```

When an action filter short-circuits, later action filters and the action do not run. The `OnActionExecuted` methods of filters that already ran still run. Throwing an exception also stops the request, but then exception filters handle it. Use a result for expected cases like "not allowed". Use exceptions for real errors.

</details>

**Follow-ups:**
- What does `HandleUnauthorizedRequest` return by default? (`HttpUnauthorizedResult`, 401, which forms auth turns into a login redirect)
- Can a result filter cancel the result? (yes, set `Cancel = true` in `OnResultExecuting`)

**Avoid saying:** "Use `Response.Redirect` inside the filter." It ends the response in an unclean way. Set a result instead.

### Q4. How do you write a custom authorization filter?

**Say this first:** The usual way is to derive from `AuthorizeAttribute` and override `AuthorizeCore` to return true or false. Override `HandleUnauthorizedRequest` to choose what the user sees. Calling `base.AuthorizeCore` keeps the normal login and role checks.

<details>
<summary>Deeper answer</summary>

You can also implement `IAuthorizationFilter` directly. `AuthorizeAttribute` is better, because it handles `[AllowAnonymous]`, output caching and child actions. `AuthorizeCore` must be thread-safe, because one attribute object can serve many requests. For a 403 instead of a login redirect, return `new HttpStatusCodeResult(403)` for users who are logged in but lack the role.

</details>

**Follow-ups:**
- What is the difference between 401 and 403?
- How do roles get to `User.IsInRole`? (from the auth cookie or Identity claims)

**Avoid saying:** "Put the check in `OnActionExecuting`." That runs after other filters. Authorization belongs in an authorization filter.

### Q5. Why is `[HandleError]` not showing my error page?

**Say this first:** `HandleErrorAttribute` works only when custom errors are on, with `<customErrors mode="On" />` or `RemoteOnly` from a remote machine. It also handles only errors inside MVC, with status 500. It does not catch 404s or errors outside the MVC pipeline.

<details>
<summary>Deeper answer</summary>

It looks for `Views/Shared/Error.cshtml` and passes a `HandleErrorInfo` model. It skips child actions and ignores errors that are already handled. For a full solution in MVC 5:

- Log in an exception filter or in `Application_Error` in `Global.asax`.
- Use `customErrors` for ASP.NET errors and `httpErrors` in `system.webServer` for IIS errors like 404.
- Use a global logging tool, such as ELMAH or Azure Application Insights.

</details>

**Follow-ups:**
- What is the difference between `customErrors` and `httpErrors`?
- Where would you log errors in MVC 5?

**Avoid saying:** "HandleError catches every error in the app." It only sees MVC errors.

### Q6. How do you skip a global filter for one action?

**Say this first:** For `[Authorize]`, add `[AllowAnonymous]` on the action. For other filters, MVC 5 has override attributes, like `[OverrideActionFilters]` and `[OverrideAuthorization]`. They remove filters of that type from higher scopes.

<details>
<summary>Deeper answer</summary>

Override attributes in MVC 5:

- `[OverrideAuthentication]`
- `[OverrideAuthorization]`
- `[OverrideActionFilters]`
- `[OverrideResultFilters]`
- `[OverrideExceptionFilters]`

They clear filters of that type from the global and controller levels. You can then add a different one on the action. For example: `[OverrideAuthorization, Authorize(Roles = "Manager")]`. With custom filters, you can also check for a marker attribute, using `ActionDescriptor.IsDefined(typeof(SkipLogAttribute), true)`.

</details>

**Follow-ups:**
- Does `[AllowAnonymous]` skip custom authorization filters? (only if they check for it, like `AuthorizeAttribute` does)
- How would you skip logging for health-check actions?

**Avoid saying:** "You cannot skip global filters."

### Q7. How do you use dependency injection inside a filter?

**Say this first:** .NET creates filter attributes, not the DI container, so constructor injection does not work. In MVC 5 we use property injection through the container, or `DependencyResolver.Current.GetService`. A cleaner way is a global filter created by the container, plus a plain marker attribute.

<details>
<summary>Deeper answer</summary>

- **Property injection:** Autofac's `builder.RegisterFilterProvider()` injects properties into filter attributes.
- **Service locator:** `DependencyResolver.Current.GetService<ILogger>()` inside the method. Easy, but it hides the dependency.
- **Passive attribute:** a marker attribute with no logic, plus a global filter registered from the container. The global filter checks for the marker.

Do not keep per-request objects, like a `DbContext`, in fields of a filter attribute. MVC can cache and reuse filter objects across requests. In ASP.NET Core, use `[ServiceFilter(typeof(MyFilter))]` or `[TypeFilter]`.

</details>

**Follow-ups:**
- Why is it risky to keep state in a filter attribute field?
- How does Core's `ServiceFilter` work?

**Avoid saying:** "Add a constructor parameter to the attribute." Attribute arguments must be constants.

### Q8. What is the difference between a filter and an HTTP module (or middleware)?

**Say this first:** An HTTP module runs for every request in IIS, before MVC even picks a controller. A filter runs only for MVC actions, and it knows the controller, action and parameters. Use modules for app-wide things like headers. Use filters when you need MVC details.

<details>
<summary>Deeper answer</summary>

Modules implement `IHttpModule` and handle events like `BeginRequest` and `AuthenticateRequest`. They see static files and WebForms pages too, if configured. Filters see `ActionDescriptor`, model state and the action result. In ASP.NET Core, middleware replaces modules. The same rule holds: middleware for every request, filters for MVC-specific logic.

</details>

**Follow-ups:**
- Name a built-in HTTP module. (`FormsAuthenticationModule`, `UrlRoutingModule`, `SessionStateModule`)
- What are resource filters in Core?

**Avoid saying:** "Filters and modules are the same thing with different names."

## Mistakes in real projects

1. **Using the MVC `[Authorize]` on a Web API 2 controller.** It is the wrong namespace and does nothing there. Fix: use `System.Web.Http.AuthorizeAttribute` for `ApiController`.
2. **Keeping request data in a filter field.** Two requests share one attribute object and mix their data. Fix: store per-request data in `HttpContext.Items`.
3. **`[HandleError]` with custom errors off.** Users see the yellow error screen, which leaks stack traces. Fix: turn on `customErrors` and log errors.
4. **Authorization logic in `OnActionExecuting`.** Other filters, and even model binding, already ran. Fix: use an authorization filter.
5. **Forgetting `[AllowAnonymous]` on the login action after adding a global `[Authorize]`.** Users get a redirect loop. Fix: mark login, register and error actions as anonymous.

## Compare with

| | Filters in MVC 5 | Filters in ASP.NET Core |
| --- | --- | --- |
| Types | Authentication, authorization, action, result, exception | Authorization, resource, action, exception, result |
| Async filters | No async interfaces | `IAsyncActionFilter` and others |
| DI | Property injection or service locator | `[ServiceFilter]`, `[TypeFilter]`, `IFilterFactory` |
| Global registration | `GlobalFilters.Filters` in `FilterConfig` | `AddControllers(o => o.Filters.Add(...))` |
| App-wide concerns | HTTP modules | Middleware |

## Where I used this

- Which custom filters did your MVC 5 project have? Think of logging, audit or tenant checks.
- Did you register filters globally? Which ones, and why?
- Did you ever debug a filter that ran in the wrong order? What was the fix?
- How did your app handle and log errors: filter, `Application_Error`, or a tool like Application Insights?

## Remember this

- Five types in MVC 5: authentication, authorization, action, result, exception.
- Order: by type first, then `Order` value, then scope. Global, Controller, Action going in; reverse coming out.
- Set `filterContext.Result` to short-circuit. The action is skipped.
- `[HandleError]` needs `customErrors` on. `[AllowAnonymous]` and `[Override*]` skip higher filters.
- Web API 2 has its own filter classes; Core adds resource filters and endpoint filters.
