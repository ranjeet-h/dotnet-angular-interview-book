# Exception filters and global error handling

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your Angular app calls `POST /api/orders`. The service throws "Customer is blocked". The API returns 500 with a long stack trace in JSON. The Angular screen shows "Internal Server Error", and support has no idea which error it was.

Every action has its own try/catch, and each returns errors in a different shape. Some errors are never logged. An API needs one place that turns exceptions into the right status code, one error shape, and one log entry. Web API 2 gives you **exception filters**, **exception loggers** and an **exception handler** for this.

## The idea in plain words

Think of a hospital. A ward nurse handles small known problems, like a fever, on the spot. Every incident in the hospital goes into one register at the front desk. Anything the ward cannot handle goes to the emergency team, which follows one standard process.

- The ward nurse is an **exception filter**. It handles known exceptions for some actions.
- The register is an **exception logger** (`IExceptionLogger`). It records every unhandled exception.
- The emergency team is the **exception handler** (`IExceptionHandler`). It builds the response for anything nobody else handled.

An **exception filter** is a Web API filter that runs when an action throws. It can turn the exception into a response. **Global error handling**, added in Web API 2.1, means `IExceptionLogger` and `IExceptionHandler`. They see errors that filters cannot see.

## How it works

When an action throws an exception (other than `HttpResponseException`):

1. **Exception loggers run.** Every registered `IExceptionLogger` gets the exception. You can have many loggers, for example one for files and one for Application Insights.
2. **Exception filters run.** Action-level filters run before controller-level and global ones. A filter can set `context.Response` to handle the error.
3. **If no filter set a response, the exception handler runs.** There is only one `IExceptionHandler`. It sets `context.Result` to a response.
4. **If the handler also sets nothing,** Web API sends its default 500 response.

Some exceptions never reach exception filters:

- `HttpResponseException`. Web API turns it into its response directly. It is meant to be a response, not an error.
- Exceptions in controller constructors, for example a DI failure.
- Exceptions in **message handlers**. A message handler is a class that runs around every Web API request, before routing.
- Exceptions during routing and during response serialization.

`IExceptionLogger` and `IExceptionHandler` do see these. That is why Web API 2.1 added them.

```mermaid
flowchart TD
    A[Action throws] --> L[Exception loggers: log every error]
    L --> F{Exception filter sets a Response?}
    F -->|yes| R1[Send that response, e.g. 404 or 400]
    F -->|no| H[Exception handler sets Result]
    H --> R2[Send safe 500 with error id]
    O[Error in message handler, routing, constructor, serialization] --> L2[Exception loggers]
    L2 --> H
```

**Web API errors do not reach `Application_Error`** in `Global.asax`. Web API catches them itself and sends a 500 response. So you must log them inside Web API.

## Code you would write at work

An exception filter that maps your own exception types to status codes (Web API 2, .NET Framework 4.x):

```csharp
// NotFoundException and BusinessRuleException are our own exception classes
public class DomainExceptionFilter : ExceptionFilterAttribute
{
    public override void OnException(HttpActionExecutedContext ctx)
    {
        if (ctx.Exception is NotFoundException)
            ctx.Response = ctx.Request.CreateErrorResponse(HttpStatusCode.NotFound, ctx.Exception.Message);
        else if (ctx.Exception is BusinessRuleException)
            ctx.Response = ctx.Request.CreateErrorResponse(HttpStatusCode.BadRequest, ctx.Exception.Message);
        // Anything else: leave Response null, so the global handler builds a safe 500
    }
}
```

A global logger and a global handler (Web API 2.1 and later):

```csharp
public class SerilogExceptionLogger : ExceptionLogger
{
    public override void Log(ExceptionLoggerContext context)
    {
        // The correlation id is the same Guid for the whole request
        Serilog.Log.Error(context.Exception, "API error {ErrorId} on {Method} {Url}",
            context.Request.GetCorrelationId(), context.Request.Method, context.Request.RequestUri);
    }
}

public class SafeErrorHandler : ExceptionHandler
{
    public override void Handle(ExceptionHandlerContext context)
    {
        var body = new
        {
            errorId = context.Request.GetCorrelationId(), // user can quote this to support
            message = "Something went wrong. Please try again later."
        };
        // No stack trace in the body
        context.Result = new ResponseMessageResult(
            context.Request.CreateResponse(HttpStatusCode.InternalServerError, body));
    }
}
```

Registration in `WebApiConfig.Register`:

```csharp
config.Filters.Add(new DomainExceptionFilter());                              // global filter
config.Services.Add(typeof(IExceptionLogger), new SerilogExceptionLogger());   // many allowed
config.Services.Replace(typeof(IExceptionHandler), new SafeErrorHandler());    // only one
config.IncludeErrorDetailPolicy = IncludeErrorDetailPolicy.LocalOnly;          // no details for remote callers
```

One shape for validation errors too, with an action filter:

```csharp
public class ValidateModelAttribute : ActionFilterAttribute
{
    public override void OnActionExecuting(HttpActionContext ctx)
    {
        if (!ctx.ModelState.IsValid) // returns 400 before the action runs
            ctx.Response = ctx.Request.CreateErrorResponse(HttpStatusCode.BadRequest, ctx.ModelState);
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET MVC 5 (not Web API) | `HandleErrorAttribute`, `Controller.OnException`, `Application_Error`. These do not cover `ApiController`. | "MVC and Web API have separate error systems. HandleError does nothing for API controllers." |
| ASP.NET Web API 1 and 2.0 | `ExceptionFilterAttribute`, `HttpResponseException`, `HttpError`. No global hook for errors outside actions. People used message handlers to catch the rest. | "Before 2.1, some errors could not be caught by filters, so we used a message handler too." |
| ASP.NET Web API 2.1 and later | Adds **`IExceptionLogger`** (many) and **`IExceptionHandler`** (one), with base classes `ExceptionLogger` and `ExceptionHandler`. | "From Web API 2.1 we logged with IExceptionLogger and shaped all 500s with IExceptionHandler." |
| ASP.NET Core 1.0 to 10 and later | `UseExceptionHandler` middleware for everything. MVC exception filters (`IExceptionFilter`) still exist. Core 2.1 `[ApiController]` returns ProblemDetails for 400. .NET 7 adds `AddProblemDetails()`. .NET 8 adds the **`IExceptionHandler`** interface with `TryHandleAsync`, registered by `AddExceptionHandler<T>()`. | "In Core we use the exception handler middleware with ProblemDetails, and since .NET 8 an IExceptionHandler class." |

Note: ASP.NET Core's `IExceptionHandler` has the same name as Web API's, but it is a different interface in a different namespace.

## Interview questions

### Q1. How do you handle exceptions globally in ASP.NET Web API 2?

**Say this first:** I use three parts. Exception filters map known exceptions, like NotFound, to status codes. An `IExceptionLogger` logs every unhandled exception. An `IExceptionHandler` turns anything left into a safe 500 with an error id. All three are registered once in `WebApiConfig`.

<details>
<summary>Deeper answer</summary>

Filters only see exceptions from the action pipeline. Loggers and the handler, from Web API 2.1, also see errors from controller constructors, message handlers, routing and serialization. You can register many loggers, but only one handler, so you use `Services.Replace` for the handler. Set `IncludeErrorDetailPolicy` so remote callers never get stack traces. Log a correlation id and return the same id to the client.

</details>

**Follow-ups:**
- Which errors do exception filters miss?
- Why only one exception handler but many loggers?

**Avoid saying:** "We use Application_Error for API errors." Web API errors usually do not reach it.

### Q2. What is the difference between an exception filter and `IExceptionHandler`?

**Say this first:** An exception filter runs only for exceptions from actions and their filters. You can scope it to one action, a controller or the whole API. `IExceptionHandler` is one global service. It handles every unhandled exception that no filter handled, including errors outside the action pipeline.

<details>
<summary>Deeper answer</summary>

Use filters for known business cases, like mapping `NotFoundException` to 404. Use the handler as the final safety net that builds the standard 500 response. Loggers are separate. They only log and cannot change the response. That split keeps logging in one place, so you never log the same error twice from many catch blocks.

</details>

**Follow-ups:**
- Can a filter and the handler both run for one error? (only if the filter leaves `Response` null)
- What is `IExceptionLogger` for?

**Avoid saying:** "They are the same." Scope and coverage differ.

### Q3. What is `HttpResponseException`, and do exception filters catch it?

**Say this first:** `HttpResponseException` is a Web API exception that carries a ready `HttpResponseMessage`, like a 404. Web API turns it straight into that response. Exception filters do not catch it, because it is meant to be a response, not an error.

<details>
<summary>Deeper answer</summary>

```csharp
if (order == null)
    throw new HttpResponseException(HttpStatusCode.NotFound);
```

It was common in Web API 1 for actions that return a plain type. In Web API 2, returning `NotFound()` from an `IHttpActionResult` action is cleaner and does not use an exception. Throw `HttpResponseException` only from deep code that cannot return a result, and even there a domain exception plus a filter is often cleaner.

</details>

**Follow-ups:**
- When is throwing better than returning a result?
- What is `HttpError`? (the default error body class used by `CreateErrorResponse`)

**Avoid saying:** "Exception filters catch all exceptions." They skip `HttpResponseException` and errors outside the action.

### Q4. How do you return one consistent error format from the whole API?

**Say this first:** I define one error shape, like `errorId`, `message` and optional field errors. A validation action filter returns it for 400s. Exception filters return it for known errors. The global exception handler returns it for 500s. Angular then has one interceptor that reads every error the same way.

<details>
<summary>Deeper answer</summary>

Web API's `CreateErrorResponse` gives an `HttpError` body. For full control, return your own DTO with `CreateResponse`. Many teams now follow the **ProblemDetails** shape (RFC 7807, updated by RFC 9457), with `type`, `title`, `status` and `detail`. That makes moving to ASP.NET Core easier, because Core uses ProblemDetails by default. Document the shape in Swagger.

</details>

**Follow-ups:**
- How does the Angular `HttpInterceptor` handle errors? (`catchError` on the response)
- What is ProblemDetails?

**Avoid saying:** "Each action returns its own error message format." Clients then need special code per endpoint.

### Q5. How do you stop stack traces from going to clients?

**Say this first:** Set `config.IncludeErrorDetailPolicy` to `LocalOnly` or `Never`, and use a global `IExceptionHandler` that returns only a message and an error id. Log the full exception on the server, for example in Application Insights.

<details>
<summary>Deeper answer</summary>

`IncludeErrorDetailPolicy` has four values: `Default`, `LocalOnly`, `Always` and `Never`. With `Default`, a Web API hosted in ASP.NET follows the `customErrors` setting in `web.config`. So `customErrors mode="Off"` on a server can leak details. Setting the policy in code removes that risk. Never use `Always` in production. Also hide headers like `X-AspNet-Version`, which reveal versions.

</details>

**Follow-ups:**
- What does the `Default` policy do?
- What else should you not leak in error messages? (SQL text, connection strings, internal server names)

**Avoid saying:** "We send the stack trace so the front-end developer can debug." Logs are for that.

### Q6. Where would you put a try/catch, if you have global handling?

**Say this first:** Only where I can do something useful: retry a call, use a fallback, add context and rethrow, or clean up. I do not catch just to log and return a 500, because the global logger and handler already do that.

<details>
<summary>Deeper answer</summary>

Good uses:

- Catch a SQL Server deadlock (error 1205) or a timeout, and retry a few times.
- Catch `DbUpdateConcurrencyException` from EF and return 409 Conflict.
- Catch an exception from an external API and throw your own exception with a clear message, keeping the inner exception.

Rethrow with `throw;`, not `throw ex;`, so the original stack trace stays.

</details>

**Follow-ups:**
- What is the difference between `throw;` and `throw ex;`?
- How do you handle a timeout from a third-party API?

**Avoid saying:** "Every action has try/catch that returns 500." It repeats code and often hides the real error.

### Q7. How does this work in ASP.NET Core?

**Say this first:** In Core, the main tool is middleware. `UseExceptionHandler` at the top of the pipeline catches everything, and `AddProblemDetails()` from .NET 7 gives a standard error body. Since .NET 8, you write an `IExceptionHandler` class with `TryHandleAsync` and register it with `AddExceptionHandler<T>()`.

<details>
<summary>Deeper answer</summary>

```csharp
builder.Services.AddExceptionHandler<DomainExceptionHandler>(); // .NET 8 and later
builder.Services.AddProblemDetails();

var app = builder.Build();
app.UseExceptionHandler(); // early, so it wraps the rest of the pipeline
```

Each handler returns `true` when it handled the exception, and `false` to let the next one try. MVC exception filters still exist, but middleware also covers minimal APIs, other middleware and routing. With `[ApiController]`, invalid models get a ProblemDetails 400 automatically.

</details>

**Follow-ups:**
- Why put `UseExceptionHandler` first?
- Is Core's `IExceptionHandler` the same as Web API 2's? (same name, different interface)

**Avoid saying:** "Core uses Global.asax Application_Error." Core has no Global.asax.

## Mistakes in real projects

1. **Relying on `Application_Error` for API errors.** API exceptions are never logged. Fix: add an `IExceptionLogger`.
2. **Returning `ex.Message` for every 500.** Internal details, like SQL text, reach the client. Fix: return a fixed message and an error id; log the details.
3. **Logging the same error many times.** Each layer catches, logs and rethrows. Fix: log once, in the global logger.
4. **Returning 500 for business errors.** "Customer is blocked" is not a server bug. Fix: map domain exceptions to 400, 404 or 409 in a filter.
5. **`throw ex;` inside catch blocks.** The original stack trace is lost. Fix: use `throw;`, or wrap the exception with the original as `InnerException`.

## Compare with

| | Exception filter | `IExceptionLogger` | `IExceptionHandler` | MVC `[HandleError]` |
| --- | --- | --- | --- | --- |
| Framework | Web API | Web API 2.1 and later | Web API 2.1 and later | MVC only |
| How many | Many, any scope | Many, global | One, global | Many, any scope |
| Can set the response | Yes | No, log only | Yes | Yes, shows a view |
| Sees errors outside actions | No | Yes | Yes | No |

## Where I used this

- How did your Web API return errors to the Angular app, and what did the error body look like?
- Where did you log API errors, and could support find one from what the user saw?
- Did you map business exceptions to 400, 404 or 409? Which ones?
- Did you ever find an API error that was not logged anywhere? What was missing?

## Remember this

- Exception filter: known errors, any scope, only inside the action pipeline.
- `IExceptionLogger`: many, logs everything. `IExceptionHandler`: one, builds the final response. Both from Web API 2.1.
- `HttpResponseException` skips exception filters. Web API errors skip `Application_Error`.
- Set `IncludeErrorDetailPolicy`, return an error id, log the details.
- Core: `UseExceptionHandler`, ProblemDetails, and `IExceptionHandler` from .NET 8.
