# Global error handling

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An API calls SQL Server and the database is down. The code throws an exception. Nobody catches it. The Angular app gets a 500 error with an HTML stack trace, or an empty body.

Now the user sees a broken screen. An attacker sees your table names and file paths. Your team has no log to find the cause.

You could put `try`/`catch` in every action. But you will forget some, and each one will return a different shape. **Global error handling** catches every unhandled error in one place, logs it, and returns one safe, standard response.

## The idea in plain words

Think of a railway station with one enquiry counter. Any passenger with a problem goes to that one counter. The clerk writes it in a register, then gives a printed slip with a standard format and a complaint number. Passengers never go into the control room.

- The enquiry counter is the global exception handler.
- The register is your log.
- The printed slip is a **ProblemDetails** JSON response.
- The complaint number is the **trace id**, so support can find the log line.

**Global error handling** means one central piece of code catches every exception that nobody else handled. It logs the full error and sends the client a short, safe message.

## How it works

1. A request enters the **middleware pipeline**. Middleware is code that runs on every request, before and after your controller.
2. The exception handler middleware sits near the top. It wraps everything after it in a `try`/`catch`.
3. Your controller or service throws an exception. Nothing catches it, so it bubbles up.
4. The exception handler middleware catches it. It logs the error.
5. It then builds the response. In .NET 8 and later, it first asks your `IExceptionHandler` classes. If none handles it, it can write a ProblemDetails response.
6. The client gets a status code like 500, and a JSON body with a title and a trace id. It never gets a stack trace in production.

```mermaid
flowchart TD
    R[Request] --> EH[Exception handler middleware]
    EH --> M[Other middleware: auth, routing]
    M --> C[Controller / minimal API]
    C -->|throws| EH
    EH --> L[Log the full error]
    EH --> H{IExceptionHandler handled it?}
    H -->|yes| A[Custom response, for example 404 or 409]
    H -->|no| P[Default ProblemDetails 500]
```

**ProblemDetails** is a standard JSON shape for HTTP errors. It comes from RFC 7807, which RFC 9457 later updated. It has fields like `type`, `title`, `status`, `detail` and `instance`. You can add your own fields, like `traceId`.

## Code you would write at work

A global handler with `IExceptionHandler` (ASP.NET Core 8 and later):

```csharp
// Maps known exceptions to the right status code. Hides details of unknown ones.
public class GlobalExceptionHandler(ILogger<GlobalExceptionHandler> logger,
    IProblemDetailsService problemDetails) : IExceptionHandler
{
    public async ValueTask<bool> TryHandleAsync(HttpContext context,
        Exception exception, CancellationToken cancellationToken)
    {
        var (status, title) = exception switch
        {
            NotFoundException => (StatusCodes.Status404NotFound, "Not found"),
            ConflictException => (StatusCodes.Status409Conflict, "Conflict"),
            _ => (StatusCodes.Status500InternalServerError, "Something went wrong")
        };
        if (status == 500) logger.LogError(exception, "Unhandled error"); // .NET 10 does not log it for you

        context.Response.StatusCode = status;
        return await problemDetails.TryWriteAsync(new ProblemDetailsContext
        {
            HttpContext = context,
            ProblemDetails = { Title = title, Status = status } // no stack trace
        });
    }
}
```

Register it in `Program.cs`:

```csharp
builder.Services.AddProblemDetails(options =>
    options.CustomizeProblemDetails = ctx =>
        ctx.ProblemDetails.Extensions["traceId"] = ctx.HttpContext.TraceIdentifier); // support can search logs
builder.Services.AddExceptionHandler<GlobalExceptionHandler>();

var app = builder.Build();
app.UseExceptionHandler();   // first, so it wraps everything after it
app.UseStatusCodePages();    // gives a body to empty 404s and 405s too
```

Before .NET 8, teams wrote a small custom middleware. The pattern works in every Core version. This code uses .NET 8 syntax:

```csharp
public class ErrorMiddleware(RequestDelegate next, ILogger<ErrorMiddleware> logger)
{
    public async Task InvokeAsync(HttpContext context)
    {
        try { await next(context); }
        catch (Exception ex)
        {
            logger.LogError(ex, "Unhandled error on {Path}", context.Request.Path);
            if (context.Response.HasStarted) throw; // too late to change status or body
            context.Response.StatusCode = 500;
            await context.Response.WriteAsJsonAsync(new { title = "Something went wrong",
                traceId = context.TraceIdentifier });
        }
    }
}
// Program.cs: app.UseMiddleware<ErrorMiddleware>(); as the first middleware
```

The same idea in ASP.NET Web API 2 on .NET Framework 4.x:

```csharp
// WebApiConfig.Register (Web API 2.1 and later)
config.Services.Replace(typeof(IExceptionHandler), new GlobalApiExceptionHandler());
config.Services.Add(typeof(IExceptionLogger), new Log4NetExceptionLogger()); // logs every error

public class GlobalApiExceptionHandler : ExceptionHandler
{
    public override void Handle(ExceptionHandlerContext context)
    {
        // Safe message for the client; the logger already wrote the details.
        context.Result = new InternalServerErrorResult(context.Request);
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: MVC 5 | `HandleErrorAttribute` as a global filter, `Application_Error` in `Global.asax`, and `<customErrors>` plus IIS `<httpErrors>` in `web.config`. | "In MVC 5 we used a global HandleError filter for views and Application_Error to log everything else." |
| .NET Framework 4.x: Web API 2 | Exception filters (`ExceptionFilterAttribute`). From Web API 2.1, global `IExceptionHandler` and `IExceptionLogger` services. | "Web API 2.1 added a global ExceptionHandler and ExceptionLogger. Filters miss some errors, the handler does not." |
| ASP.NET Core 1.0 to 7 | `UseDeveloperExceptionPage` in Development, `UseExceptionHandler("/error")` in production, or custom middleware. Exception filters only cover MVC actions. .NET 7 added `AddProblemDetails` and `IProblemDetailsService`. | "We used UseExceptionHandler or our own middleware, and returned ProblemDetails." |
| ASP.NET Core 6 and later | With `WebApplication`, the developer exception page turns on by itself in Development. | "In Development we see the full error page without adding code." |
| ASP.NET Core 8 | `IExceptionHandler` interface. Register with `AddExceptionHandler<T>()`. Handlers run in the order you register them. | "Since .NET 8, I write an IExceptionHandler class. It is testable and uses DI." |
| ASP.NET Core 9 and later | `ExceptionHandlerOptions.StatusCodeSelector` lets you pick the status code from the exception type. | "In newer versions we can map exception types to status codes with an option." |
| ASP.NET Core 10 | By default, the middleware no longer logs or counts an exception that your `IExceptionHandler` handles. | "From .NET 10, I log inside my handler, because the middleware stays quiet for handled errors." |

## Interview questions

### Q1. How do you handle exceptions globally in ASP.NET Core?

**Say this first:** I put the exception handler middleware first in the pipeline, so it wraps everything. In .NET 8 and later I write an `IExceptionHandler` class that logs the error and returns a ProblemDetails response. In older versions I used `UseExceptionHandler` with an error endpoint, or a small custom middleware.

<details>
<summary>Deeper answer</summary>

There are three common ways:

- `app.UseExceptionHandler("/error")`. It catches the exception and runs the `/error` endpoint. That endpoint reads the error from `HttpContext.Features.Get<IExceptionHandlerFeature>()`.
- A custom middleware with `try`/`catch` around `await next(context)`.
- .NET 8 and later: `IExceptionHandler` registered with `AddExceptionHandler<T>()`, plus `AddProblemDetails()` and `app.UseExceptionHandler()`.

In all three, I log the full exception on the server. I send the client only a title, a status code and a trace id.

</details>

**Follow-ups:**
- Where in the pipeline do you put it, and why?
- How does the error endpoint know which exception happened?

**Avoid saying:** "I put try/catch in every controller action." It repeats code and misses errors from middleware.

### Q2. What is the difference between an exception filter and exception handling middleware?

**Say this first:** An exception filter is part of MVC. It only catches errors from controllers, model binding, action filters and actions. Middleware wraps the whole pipeline, so it also catches errors from routing, authentication and other middleware.

<details>
<summary>Deeper answer</summary>

An exception filter implements `IExceptionFilter` or `IAsyncExceptionFilter`. It knows the action and the model state, so it is good for action-specific handling. It does not catch errors thrown while the result runs, like during view rendering. It also misses errors outside MVC. Minimal APIs do not run MVC filters at all.

Middleware is the safety net for everything. Most teams use middleware or `IExceptionHandler` for the global case. They use filters only when they need action context.

</details>

**Follow-ups:**
- Do exception filters run for minimal APIs? (No.)
- How was this done in MVC 5? (`HandleErrorAttribute` and `Application_Error`.)

**Avoid saying:** "Filters and middleware are the same thing." Filters run inside MVC; middleware runs around everything.

### Q3. What is ProblemDetails, and why use it?

**Say this first:** ProblemDetails is a standard JSON format for HTTP API errors. It has fields like `type`, `title`, `status` and `detail`. Using one shape for every error means the Angular app can handle all errors in one interceptor.

<details>
<summary>Deeper answer</summary>

It comes from RFC 7807, which RFC 9457 updated. The content type is `application/problem+json`. For validation errors, ASP.NET Core returns `ValidationProblemDetails`, which adds an `errors` dictionary. Controllers with `[ApiController]` return it on bad model state.

Since .NET 7, `AddProblemDetails()` makes the framework use ProblemDetails for many error responses. You can add fields with `CustomizeProblemDetails`, for example a `traceId`.

</details>

**Follow-ups:**
- What is `ValidationProblemDetails`?
- How does your Angular app read these errors?

**Avoid saying:** "Each API can return its own error format." Clients then need special code for each one.

### Q4. Should the API show the exception message and stack trace to the client?

**Say this first:** Not in production. A stack trace shows file paths, class names and sometimes SQL. I log the full detail on the server and send the client a safe title and a trace id. In Development, the developer exception page shows the full error.

<details>
<summary>Deeper answer</summary>

Exception messages can hold sensitive data, like a connection string or a user's email. So the response should use your own words, like "Something went wrong". The trace id links the response to the log line in Application Insights or Seq.

For known business errors, like "order not found", you can show a clear message. Those are messages you wrote, not raw exception text.

</details>

**Follow-ups:**
- How does support find the error for a given trace id?
- How do you show detail only in Development?

**Avoid saying:** "We return `ex.ToString()` so the frontend team can debug." It leaks internals to attackers.

### Q5. How do you return different status codes for different exceptions?

**Say this first:** I create my own exception types, like `NotFoundException` and `ConflictException`. The global handler maps each type to a status code, like 404 or 409. Unknown exceptions become 500 with a generic message.

<details>
<summary>Deeper answer</summary>

In .NET 8 and later, you can register several `IExceptionHandler` classes. They run in the order you register them. The first one that returns `true` wins. So you can have one handler for business errors and one fallback handler for everything else.

Many teams avoid exceptions for expected cases. For "not found", the service returns `null` or a result object, and the controller returns `NotFound()`. Exceptions are slower and harder to follow, so keep them for real failures.

</details>

**Follow-ups:**
- What is the result pattern?
- Which status code do you use for a validation error? (400 or 422, by team rule.)

**Avoid saying:** "Every error is 500." The client cannot tell a bad request from a server bug.

### Q6. What happens if the response has already started when the exception is thrown?

**Say this first:** Then you cannot change the status code or headers, because they are already sent. The middleware can only log the error and stop. You check this with `context.Response.HasStarted`.

<details>
<summary>Deeper answer</summary>

This happens when you stream a large file or a long JSON array and the error comes halfway. The client gets a cut-off response. The built-in exception handler middleware also skips writing when the response has started, and it rethrows. For streams, design the client to detect a broken response.

</details>

**Follow-ups:**
- How do you handle errors in a streaming endpoint?
- What does the server do with the connection then?

**Avoid saying:** "The handler always sends a 500." Not after the headers are sent.

### Q7. How did you handle errors globally in .NET Framework?

**Say this first:** In MVC 5, we added `HandleErrorAttribute` as a global filter and logged in `Application_Error` in `Global.asax`. In `web.config` we set `customErrors` to show friendly pages. In Web API 2.1 and later, we replaced the `IExceptionHandler` service and added an `IExceptionLogger`.

<details>
<summary>Deeper answer</summary>

`HandleErrorAttribute` shows the `Error` view, but only when `customErrors` is `On` or `RemoteOnly`. It does not catch 404s or errors outside MVC. So `Application_Error` with `Server.GetLastError()` was the final catch-all.

In Web API 2, exception filters miss errors from message handlers, routing and response serialization. That is why Web API 2.1 added `ExceptionHandler` and `ExceptionLogger`. Many teams used log4net, NLog or ELMAH for logging.

</details>

**Follow-ups:**
- What is the difference between `customErrors` and `httpErrors`?
- How would you move this to ASP.NET Core?

**Avoid saying:** "We only used try/catch." Interviewers expect a central place.

### Q8. Exceptions or result objects for business errors?

**Say this first:** I use exceptions for things that should not happen, like a database outage. For expected cases, like "user not found" or "not enough stock", I prefer returning a result. It is faster and the code shows clearly what can go wrong.

<details>
<summary>Deeper answer</summary>

Throwing an exception has a real cost, and a flow full of throws is hard to read. A result type, like `Result<T>` with `IsSuccess` and `Error`, makes callers handle failure. The global handler stays as the safety net for real bugs. Teams differ here. Say what your team chose and why.

</details>

**Follow-ups:**
- Did your team use a library for results?
- How do you test the global handler?

**Avoid saying:** "Exceptions are always bad." They are right for real failures.

## Mistakes in real projects

1. **Exception handler placed late in the pipeline.** It does not catch errors from middleware before it. Fix: call `UseExceptionHandler` first.
2. **Returning `ex.Message` or stack traces in production.** This leaks internals. Fix: log the details and return a safe title with a trace id.
3. **Catching and swallowing exceptions.** `catch { }` hides real bugs and the API returns 200 with bad data. Fix: catch only what you can handle, and let the rest reach the global handler.
4. **Logging the same error many times.** Each layer logs and rethrows, so one error becomes five log lines. Fix: log once, in the global handler.
5. **Different error shapes from different APIs.** The Angular interceptor needs special cases. Fix: return ProblemDetails everywhere.

## Compare with

| | Exception filter | Exception middleware / IExceptionHandler |
| --- | --- | --- |
| What it covers | MVC actions and filters only | The whole pipeline |
| Works with minimal APIs | No | Yes |
| Knows the action and model state | Yes | No |
| Typical use | Action-specific handling | Global safety net |

## Where I used this

- Which logger did your .NET Framework project use for unhandled errors? log4net, NLog, ELMAH or Application Insights?
- What did your API return on error before and after you added a global handler?
- Did your Angular app have an HTTP interceptor that showed a message for 500 errors? What did it show?
- Think of one bug you found fast because the log had the trace id and the full stack trace.

## Remember this

- One central place catches unhandled errors, logs them and returns a safe response.
- Put `UseExceptionHandler` first in the pipeline.
- .NET 8 and later: `IExceptionHandler` plus `AddProblemDetails()`.
- Return ProblemDetails with a trace id. Never send stack traces in production.
- Filters only cover MVC. Middleware covers everything.
