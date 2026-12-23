# Filters vs middleware

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your team wants to log how long each API call takes. One developer writes middleware. Another writes an action filter. Both work. In code review, someone asks, "Which one is right?"

Then a new need comes. Log the action name and the input values too. Now middleware cannot do it easily, because it does not know about actions and their arguments. A filter can. This is the heart of the question: both run code around a request, but they sit at different levels and see different things.

## The idea in plain words

Think of a large office building. The **security guard at the main gate** checks everyone who enters, whether they go to the canteen, a meeting room or the parking. He knows your face and your ID card, but not why you came. That is **middleware**.

Inside, each department has a **receptionist**. She knows which officer you are meeting, what papers you carry and what the meeting is about. She can check your papers before the meeting and stamp them after. That is a **filter**.

- **Middleware** runs for every HTTP request in the app pipeline. It only knows the `HttpContext`.
- A **filter** runs inside MVC, around controller actions. It knows the action, its arguments, `ModelState` and the result.

## How it works

1. A request passes through all middleware in order: exception handler, HTTPS, static files, routing, CORS, authentication, authorization.
2. It reaches the **endpoint middleware**. If the endpoint is an MVC action, the **MVC filter pipeline** starts.
3. Filters run in this order:
   1. **Authorization filters** decide if the user may run this action.
   2. **Resource filters** run before model binding and after everything else. Good for caching.
   3. **Model binding** and validation happen here.
   4. **Action filters** run just before and just after the action method.
   5. **Exception filters** handle exceptions from model binding, action filters and the action.
   6. **Result filters** run before and after the result is written, like JSON output.
4. Control goes back out through the filters, then back out through the middleware in reverse.

```mermaid
flowchart TD
    R[Request] --> MW[Middleware: exception handler, routing, auth...]
    MW --> AF[Authorization filters]
    AF --> RF[Resource filters: before]
    RF --> MB[Model binding and validation]
    MB --> ACT[Action filters: before]
    ACT --> A[Action method]
    A --> ACT2[Action filters: after]
    ACT2 --> RES[Result filters, then result is written]
    RES --> RF2[Resource filters: after]
    RF2 --> MW2[Middleware on the way out]
    A -.exception.-> EF[Exception filters]
```

Filters have three **scopes**: global, controller and action. By default, the order is global "before", controller "before", action "before", then the action, then action "after", controller "after", global "after". You can change this with the `Order` property. A lower `Order` runs its "before" code first.

Minimal APIs do not use MVC filters. They have **endpoint filters**, added in .NET 7.

## Code you would write at work

Middleware for something every request needs, like timing (ASP.NET Core 6 and later):

```csharp
app.Use(async (context, next) =>
{
    var watch = Stopwatch.StartNew();
    await next(context);                   // static files, APIs, health checks: all timed
    watch.Stop();
    app.Logger.LogInformation("{Method} {Path} took {Ms} ms",
        context.Request.Method, context.Request.Path, watch.ElapsedMilliseconds);
});
```

An action filter for something that needs action details, like an audit log:

```csharp
public class AuditFilter : IAsyncActionFilter
{
    private readonly IAuditService _audit; // filters registered by type get DI

    public AuditFilter(IAuditService audit) => _audit = audit;

    public async Task OnActionExecutionAsync(ActionExecutingContext context, ActionExecutionDelegate next)
    {
        var action = context.ActionDescriptor.DisplayName;  // middleware cannot see this
        var args = context.ActionArguments;                  // bound parameters, after model binding

        var executed = await next();                          // run the action

        if (executed.Exception is null)
            await _audit.WriteAsync(context.HttpContext.User.Identity?.Name, action, args);
    }
}

// Program.cs: global filter; its constructor gets services from DI
builder.Services.AddScoped<IAuditService, AuditService>();
builder.Services.AddControllers(o => o.Filters.Add<AuditFilter>());
```

Use it on one action only with `ServiceFilter`. The filter must then be registered in DI:

```csharp
builder.Services.AddScoped<AuditFilter>();

[ServiceFilter(typeof(AuditFilter))]
[HttpPost("{id:int}/approve")]
public IActionResult Approve(int id) => NoContent();
```

The same audit idea in MVC 5 on .NET Framework 4.x:

```csharp
// .NET Framework 4.x, MVC 5. Registered in FilterConfig: filters.Add(new AuditAttribute());
public class AuditAttribute : ActionFilterAttribute
{
    public override void OnActionExecuting(ActionExecutingContext filterContext)
    {
        var action = filterContext.ActionDescriptor.ActionName;
        var args = filterContext.ActionParameters; // MVC 5 name for the bound arguments
        // write the audit row ...
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: MVC 5 | Filters in `System.Web.Mvc`: authentication (new in MVC 5), authorization, action, result and exception filters. Global filters in `FilterConfig`. HTTP modules play the role of middleware. | "In MVC 5 we had global filters in FilterConfig and HTTP modules for every-request work." See [Filters in MVC 5](../03-classic-dotnet-framework/filters-in-mvc-5.md). |
| .NET Framework 4.x: Web API 2 | A separate set of filters in `System.Web.Http.Filters`, with the same names. An MVC filter does not run on Web API controllers. OWIN middleware is possible. | "MVC and Web API filters looked the same but were different types. That confused many teams." |
| ASP.NET Core 1.0 to 2.2 | One filter system for MVC and APIs. Adds **resource filters**. Middleware replaces modules. `[MiddlewareFilter]` can run a middleware pipeline as a filter. | "Core has one filter pipeline and adds resource filters." |
| ASP.NET Core 3.0 to 5 | Endpoint routing. Middleware after `UseRouting` can read endpoint metadata, like attributes, with `context.GetEndpoint()`. | "From 3.0, middleware can see which endpoint will run, so the gap got smaller." |
| ASP.NET Core 7 to 10 and later | **Endpoint filters** (`IEndpointFilter`, `AddEndpointFilter`) for minimal APIs. MVC filters unchanged. .NET 8 adds `IExceptionHandler` for global errors in middleware. | "Minimal APIs use endpoint filters. For global errors I use exception handler middleware, not exception filters." |

## Interview questions

### Q1. What is the difference between a filter and middleware?

**Say this first:** Middleware runs for every request in the app pipeline and only knows the `HttpContext`. Filters run only for MVC actions, inside the endpoint. Filters know the action, its bound arguments, `ModelState` and the result. So I use middleware for app-wide work, and filters when I need action details.

<details>
<summary>Deeper answer</summary>

| Need | My choice |
| --- | --- |
| Correlation ID, request timing, security headers | Middleware |
| Global error handling | Middleware (`UseExceptionHandler`) |
| Audit with action name and arguments | Action filter |
| Validation response shape | Action filter or `[ApiController]` behaviour |
| Cache a whole action result | Resource filter |
| Wrap all JSON results in an envelope | Result filter |

</details>

**Follow-ups:**
- Which runs first, middleware or filters? (Middleware, then filters inside the endpoint.)
- Can a filter run for a static file request? (No.)

**Avoid saying:** "They are the same, just two names." They live at different levels.

### Q2. What types of filters are there, and in what order do they run?

**Say this first:** Authorization filters run first, then resource filters, then model binding, then action filters around the action. Exception filters handle errors from the action, and result filters run around writing the result. On the way out, the "after" parts run in reverse order.

<details>
<summary>Deeper answer</summary>

Each type has a sync and an async interface, like `IActionFilter` and `IAsyncActionFilter`. Implement only one of them on a class. If you implement both, only the async one is called.

- **Authorization:** `IAuthorizationFilter`. Today, policies and `[Authorize]` cover most needs.
- **Resource:** `IResourceFilter`. Runs before model binding, so it can short-circuit early.
- **Action:** `IActionFilter`. Sees and can change `ActionArguments`.
- **Exception:** `IExceptionFilter`.
- **Result:** `IResultFilter`. Runs only when the action or an action filter produced a result.

Short-circuit by setting `context.Result` in a "before" method. The action then does not run.

</details>

**Follow-ups:**
- Where would you put response caching? (Resource filter, or output caching middleware.)
- Does a result filter run when an authorization filter short-circuits? (No. A filter that implements `IAlwaysRunResultFilter` does.)

**Avoid saying:** "Exception filters catch every error in the app." See the next question.

### Q3. Should you use an exception filter or middleware for global error handling?

**Say this first:** Middleware. Exception filters only catch errors from controller creation, model binding, action filters and the action. They miss errors in middleware, result filters and result writing. `UseExceptionHandler` at the top of the pipeline catches everything. In .NET 8 and later I add an `IExceptionHandler` class for the logic.

<details>
<summary>Deeper answer</summary>

```csharp
// .NET 8 and later
public class GlobalExceptionHandler(ILogger<GlobalExceptionHandler> logger) : IExceptionHandler
{
    public async ValueTask<bool> TryHandleAsync(HttpContext ctx, Exception ex, CancellationToken ct)
    {
        logger.LogError(ex, "Unhandled error");
        ctx.Response.StatusCode = StatusCodes.Status500InternalServerError;
        await ctx.Response.WriteAsJsonAsync(new ProblemDetails { Title = "Something went wrong" }, ct);
        return true; // handled: stop here
    }
}
// builder.Services.AddExceptionHandler<GlobalExceptionHandler>(); builder.Services.AddProblemDetails();
// app.UseExceptionHandler();
```

An exception filter is still fine for MVC-only rules. For example, turn a `DomainException` from an action into a 409.

</details>

**Follow-ups:**
- How did you handle global errors in .NET Framework? (`Application_Error`, `HandleErrorAttribute`, or an `ExceptionFilterAttribute` in Web API.)
- Where do you log the exception? (Application Insights, Serilog.)

**Avoid saying:** "An exception filter is enough for the whole app." It misses middleware errors.

### Q4. How do you use dependency injection in a filter?

**Say this first:** A filter attribute cannot take services in its constructor, because attribute arguments must be constants. So I use `[ServiceFilter(typeof(MyFilter))]`, which gets the filter from DI. Or I use `[TypeFilter(typeof(MyFilter))]`, which creates it and fills its constructor from DI without registering it. Global filters added by type with `Filters.Add<T>()` also get DI.

<details>
<summary>Deeper answer</summary>

| Way | Must register filter in DI? | Can pass constant arguments? |
| --- | --- | --- |
| `[ServiceFilter(typeof(T))]` | Yes | No |
| `[TypeFilter(typeof(T), Arguments = ...)]` | No | Yes |
| `IFilterFactory` | Your choice | Yes, you control creation |
| `Filters.Add<T>()` global | No | No |

A common pattern is a small attribute that implements `IFilterFactory`. The attribute reads its arguments, then gets services from `IServiceProvider` to build the real filter.

</details>

**Follow-ups:**
- What lifetime does a `ServiceFilter` filter get? (Whatever you registered it as.)
- What is `IsReusable` on `IFilterFactory`?

**Avoid saying:** "I inject the service through a static property on the attribute." It hides the dependency and breaks tests.

### Q5. In what order do global, controller and action filters run?

**Say this first:** By default, the outer scope wraps the inner one. Global "before" runs first, then controller, then action. After the action, it reverses: action "after", then controller, then global. I can change this with the `Order` property, where a lower number runs its "before" code earlier.

<details>
<summary>Deeper answer</summary>

Example output for one request, with one action filter at each scope:

```text
Global before
Controller before
Action before
  (action runs)
Action after
Controller after
Global after
```

A controller class can also act as a filter. `Controller` and `ControllerBase` subclasses can override `OnActionExecuting` and `OnActionExecuted`. Those run as part of the controller scope.

</details>

**Follow-ups:**
- How do you make an action-level filter run before the global one? (Give it a lower `Order`.)
- How do you skip a global filter on one action? (A marker attribute that the filter checks.)

**Avoid saying:** "Filters run in the order they appear in the file." Scope and `Order` decide.

### Q6. Can middleware know which action will run?

**Say this first:** Yes, partly. Since ASP.NET Core 3.0, middleware placed after `UseRouting` can call `context.GetEndpoint()`. It can read the endpoint's metadata, like custom attributes. It still cannot see bound arguments, `ModelState` or the action result. For that, you need a filter.

<details>
<summary>Deeper answer</summary>

```csharp
app.Use(async (context, next) =>
{
    var endpoint = context.GetEndpoint();
    if (endpoint?.Metadata.GetMetadata<SkipTimingAttribute>() is null)
    {
        // time this request ...
    }
    await next(context);
});
```

This is how `UseAuthorization` reads `[Authorize]` and `[AllowAnonymous]`. It is middleware, and it uses endpoint metadata.

</details>

**Follow-ups:**
- Why must `UseAuthorization` come after `UseRouting`?
- What is endpoint metadata?

**Avoid saying:** "Middleware has no idea about the controller." Since 3.0 it can read endpoint metadata.

### Q7. How did filters and HTTP modules work in .NET Framework compared with Core?

**Say this first:** In .NET Framework, HTTP modules did every-request work by hooking IIS events. MVC 5 and Web API 2 each had their own filter types, with the same names in different namespaces. In Core, middleware replaced modules, and there is one filter system for MVC and APIs.

<details>
<summary>Deeper answer</summary>

MVC 5 added **authentication filters** (`IAuthenticationFilter`). In Core, authentication is middleware, so that filter type is gone. A common bug in old apps: a global filter was added to MVC's `GlobalFilters`. It never ran for Web API controllers, which needed `config.Filters` in `WebApiConfig`. When you migrate, check both lists.

</details>

**Follow-ups:**
- Where did you register Web API 2 global filters? (`config.Filters.Add(...)` in `WebApiConfig.Register`.)
- What replaced `HandleErrorAttribute`?

**Avoid saying:** "MVC 5 filters also ran for Web API." They are separate types and pipelines.

## Mistakes in real projects

1. **Global error handling in an exception filter only.** Errors in middleware or result writing return a raw 500. Fix: `UseExceptionHandler` first in the pipeline.
2. **Logic that needs action arguments written as middleware.** The code reads and re-parses the body by hand. Fix: use an action filter and `ActionArguments`.
3. **Filter that needs DI used as a plain attribute.** The constructor needs a service, so it does not compile, or a static service locator appears. Fix: `ServiceFilter`, `TypeFilter` or `IFilterFactory`.
4. **Expecting MVC filters on minimal APIs.** The global audit filter never runs for them. Fix: an endpoint filter on the route group, or middleware.
5. **Implementing both `IActionFilter` and `IAsyncActionFilter`.** Only the async method runs, so the sync code is dead. Fix: implement one of them.

## Compare with

| | Middleware | MVC filter | Endpoint filter (minimal API) |
| --- | --- | --- | --- |
| Runs for | Every request | MVC controller actions | Minimal API endpoints |
| Knows | `HttpContext`, endpoint metadata | Action, arguments, `ModelState`, result | Handler arguments, `HttpContext` |
| Scope | Whole app or a branch | Global, controller, action | Endpoint or route group |
| Registered in | `Program.cs` with `app.Use...` | `AddControllers(o => o.Filters...)` or attributes | `.AddEndpointFilter(...)` |
| Typical use | Errors, CORS, auth, headers, logging | Audit, validation, per-action caching | Validation, small checks |

## Where I used this

- Which custom filters does your project have? Audit, validation, logging, tenant checks?
- How is global error handling done in your app today: `Application_Error`, a filter or middleware?
- Have you seen a filter that did not run when you expected? Why?
- If you moved from MVC 5 or Web API 2, how did your filters and modules change?

## Remember this

- Middleware: every request, knows only `HttpContext` (plus endpoint metadata after routing).
- Filters: MVC only, know action, arguments, `ModelState` and result.
- Order: authorization, resource, model binding, action, exception, result.
- Global errors belong in `UseExceptionHandler`, not only in an exception filter.
- DI in filters: `ServiceFilter`, `TypeFilter` or `IFilterFactory`. Minimal APIs use endpoint filters.
