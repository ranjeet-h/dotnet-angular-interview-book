# Error handling and custom error pages

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A customer clicks "Pay". The database times out. The browser shows a yellow page with a stack trace, the server path and part of the SQL query. The customer is scared, and an attacker learns about your server.

Another user types a wrong URL and sees the plain IIS 404 page. It looks broken. An app needs one plan for errors. It must log every error, show a friendly page and return the right status code.

## The idea in plain words

Think of a railway station during a delay. The control room records the cause in its log book. The passengers only hear a calm announcement: "The train is late. Please wait on platform 3." They do not see the engine repair report.

- The log book is your **error log**, like ELMAH, log4net, NLog or Application Insights.
- The announcement is the **custom error page**.
- The engine report is the **stack trace**. Only the team should see it.

**Error handling** in MVC 5 means catching unhandled exceptions, logging them, and showing a safe page with the correct HTTP status code. The default error page with the stack trace is called the **Yellow Screen of Death (YSOD)**.

## How it works

An exception can be caught at five levels. Each level catches what the one before missed.

1. **try/catch in your code.** Use it only where you can do something useful, like retry or show a message.
2. **Exception filters, like `[HandleError]`.** An exception filter is code that runs when an action or view throws. `HandleErrorAttribute` shows `Views/Shared/Error.cshtml`. It works only when `customErrors` is on.
3. **`Controller.OnException`.** You override this method in a base controller. The controller counts as an exception filter too, but it runs after the attribute filters. So check `filterContext.ExceptionHandled` first.
4. **`Application_Error` in `Global.asax`.** This event fires for any unhandled error in the ASP.NET pipeline. That includes errors outside MVC, like a route that does not match.
5. **`web.config` error pages.** Two settings choose the page the user sees:
   - **`<customErrors>`** in `<system.web>`. ASP.NET uses it for errors that reach ASP.NET.
   - **`<httpErrors>`** in `<system.webServer>`. IIS uses it for every request, including static files like `/logo.png`.

```mermaid
flowchart TD
    E[Exception in action or view] --> T{try/catch?}
    T -->|no| F[Exception filters: HandleError]
    F --> O[Controller.OnException, runs last]
    O -->|not handled| G[Application_Error in Global.asax]
    G --> C[customErrors page]
    S[Static file or 404 that ASP.NET does not handle] --> H[IIS httpErrors page]
    C --> H
```

`customErrors` has three modes:

- `Off`: everyone sees the yellow screen. Use only on a developer machine.
- `On`: everyone sees the custom page.
- `RemoteOnly`: local browsers see details, remote users see the custom page. This is the default.

## Code you would write at work

`web.config` for an MVC 5 app (.NET Framework 4.x). IIS shows the custom pages for all requests:

```xml
<system.web>
  <!-- Needed by [HandleError]; Off would show stack traces -->
  <customErrors mode="On" />
</system.web>
<system.webServer>
  <!-- Auto: keep the page the app wrote if it set TrySkipIisCustomErrors -->
  <httpErrors errorMode="Custom" existingResponse="Auto">
    <remove statusCode="404" />
    <error statusCode="404" path="/Error/NotFound" responseMode="ExecuteURL" />
    <remove statusCode="500" />
    <error statusCode="500" path="/Error/ServerError" responseMode="ExecuteURL" />
  </httpErrors>
</system.webServer>
```

An error controller that keeps the real status code. A 404 page that returns 200 confuses Google and monitoring tools:

```csharp
[AllowAnonymous]
public class ErrorController : Controller
{
    public ActionResult NotFound()
    {
        Response.StatusCode = 404;
        Response.TrySkipIisCustomErrors = true; // IIS must not swap this page
        return View();
    }

    public ActionResult ServerError()
    {
        Response.StatusCode = 500;
        Response.TrySkipIisCustomErrors = true;
        return View();
    }
}
```

Logging every unhandled error in `Global.asax.cs`:

```csharp
protected void Application_Error(object sender, EventArgs e)
{
    Exception ex = Server.GetLastError();
    var httpEx = ex as HttpException;
    if (httpEx != null && httpEx.GetHttpCode() == 404)
        return; // a missing page is not a server bug; IIS shows the 404 page

    // Log with a reference id, so support can find this exact error
    var errorId = Guid.NewGuid().ToString("N").Substring(0, 8);
    Log.Error(ex, "Unhandled error {ErrorId} on {Url}", errorId, Request.Url); // Serilog style
}
```

Returning a 404 from an action:

```csharp
public ActionResult Details(int id)
{
    var product = _repository.Find(id);
    if (product == null) return HttpNotFound(); // 404, not an exception
    return View(product);
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET WebForms, .NET Framework 2.0 to 4.x | `Page_Error`, `Application_Error` and `<customErrors>`. | "WebForms used Page_Error and Application_Error, the same Global.asax event MVC uses." |
| ASP.NET MVC 1 to 5 | `[HandleError]` filter, `Controller.OnException`, `Application_Error`, `<customErrors>`. IIS 7 and later adds `<httpErrors>`. | "In MVC 5 we logged in Application_Error and showed pages through httpErrors with the right status code." |
| ASP.NET Web API 2 | Separate system: exception filters, then `IExceptionLogger` and `IExceptionHandler` in Web API 2.1. | "Web API errors do not go through HandleError. Web API has its own handlers." |
| ASP.NET Core 1.0 to 10 and later | Middleware: `UseExceptionHandler("/Error")`, `UseStatusCodePagesWithReExecute("/Error/{0}")`. Developer exception page in Development. .NET 7 adds `AddProblemDetails`. .NET 8 adds the `IExceptionHandler` interface. No `web.config` error settings for the app itself. | "In Core, error handling is middleware at the top of the pipeline, plus ProblemDetails for APIs." |

## Interview questions

### Q1. How do you handle errors globally in ASP.NET MVC 5?

**Say this first:** I use a few layers. A global `[HandleError]` filter or a base controller `OnException` handles errors inside MVC. `Application_Error` in `Global.asax` logs everything else. `customErrors` and `httpErrors` in `web.config` show friendly pages with the right status codes.

<details>
<summary>Deeper answer</summary>

`HandleErrorAttribute` is added in `FilterConfig.RegisterGlobalFilters` by the template. It shows `Error.cshtml` with a `HandleErrorInfo` model. But it does not log, and it does not catch errors outside MVC. So we log in `Application_Error`, or with a custom exception filter, or with a tool like ELMAH or Application Insights. IIS `httpErrors` covers the rest, like missing static files.

</details>

**Follow-ups:**
- Which errors does `[HandleError]` miss?
- Where do you write logs in Azure? (Application Insights, or files in App Service logs)

**Avoid saying:** "We put try/catch in every action." It repeats code, and people forget it.

### Q2. What are the limits of `[HandleError]`?

**Say this first:** It works only when `customErrors` is `On` or `RemoteOnly` for remote users. It handles only errors that would give a 500. It does not log the error. It does not catch errors outside MVC actions and views, like routing 404s or errors in modules.

<details>
<summary>Deeper answer</summary>

`HandleErrorAttribute` checks the exception's HTTP code. An `HttpException` with 404 is skipped. You can set `ExceptionType` and `View` to show different pages for different exceptions, for example `[HandleError(ExceptionType = typeof(TimeoutException), View = "Timeout")]`. It also does not run for errors in `Application_Start`, because no request is in MVC yet.

</details>

**Follow-ups:**
- How do you show a different view for one exception type?
- How do you log from it? (write a custom exception filter that logs, or log in `Application_Error`)

**Avoid saying:** "HandleError catches everything." It catches only MVC errors with status 500.

### Q3. What is the difference between `customErrors` and `httpErrors`?

**Say this first:** `customErrors` is an ASP.NET setting in `<system.web>`. It covers only requests that reach ASP.NET. `httpErrors` is an IIS setting in `<system.webServer>`. It covers every request, including static files and requests ASP.NET never sees.

<details>
<summary>Deeper answer</summary>

By default, `customErrors` uses a **302 redirect** to the error page, and that page returns 200. This is bad for search engines and hides real errors in monitoring. `redirectMode="ResponseRewrite"` keeps the URL, but it works with static `.aspx` or `.html` pages, not MVC routes. With `httpErrors` and `responseMode="ExecuteURL"`, IIS runs the error URL in place and keeps the status code. `existingResponse` decides what IIS does when the app already wrote an error page: `Replace`, `PassThrough` or `Auto`.

</details>

**Follow-ups:**
- Why should a 404 page return status 404?
- What does `TrySkipIisCustomErrors` do?

**Avoid saying:** "They are the same setting in two places." They belong to different layers.

### Q4. How do you show a custom 404 page in MVC 5?

**Say this first:** I add a 404 entry in `httpErrors` that points to an `ErrorController.NotFound` action. That action sets `Response.StatusCode = 404` and `TrySkipIisCustomErrors = true`. This covers wrong routes, missing actions and missing static files.

<details>
<summary>Deeper answer</summary>

A 404 can come from four places. No route matches. The controller or action does not exist. Your code returns `HttpNotFound()`. Or a static file is missing. `[HandleError]` sees none of these. `httpErrors` sees all of them, because IIS checks the final status code. Some teams also add a catch-all route at the end, like `{*url}`, to a NotFound action. But a catch-all route does not catch missing static files.

</details>

**Follow-ups:**
- Why not only use a catch-all route?
- How do you return 404 from an action? (`return HttpNotFound();`)

**Avoid saying:** "We redirect to /Error and it is fine." The redirect returns 200 and loses the original URL.

### Q5. What does `Application_Error` do, and what must you be careful about?

**Say this first:** It is an event in `Global.asax` that fires for any unhandled exception in the ASP.NET pipeline. We use it for central logging. `Server.GetLastError()` gives the exception, and `Server.ClearError()` tells ASP.NET we handled it.

<details>
<summary>Deeper answer</summary>

Be careful with three things:

- If you call `Server.ClearError()`, `customErrors` will not run. You must then write the response yourself.
- Do not throw a new exception inside `Application_Error`. It can hide the first error.
- Web API 2 errors usually do not reach `Application_Error`. Web API turns them into a 500 response itself. Use Web API's `IExceptionLogger` for those.

</details>

**Follow-ups:**
- Does `Application_Error` catch errors in `Application_Start`?
- How do you add a reference number that the user can quote to support?

**Avoid saying:** "Application_Error catches Web API exceptions too." Usually it does not.

### Q6. How do you avoid showing stack traces to users?

**Say this first:** Set `customErrors mode="On"` or `RemoteOnly` on servers, and never `Off`. Use `httpErrors errorMode="Custom"`. Turn off debug with `<compilation debug="false">` in release builds. Show only a short message and a reference id.

<details>
<summary>Deeper answer</summary>

Use a `web.Release.config` transform to set these values, so the release build is always safe. In Azure DevOps release pipelines, the transform or a variable replacement step sets them per environment. Log the full stack trace in Application Insights or your log store. The user sees only "Something went wrong. Reference: 7f3a9c21."

</details>

**Follow-ups:**
- What is a config transform?
- What else can leak, other than stack traces? (version headers like `X-AspNet-Version`, detailed SQL errors)

**Avoid saying:** "Stack traces help users report bugs." They help attackers more.

### Q7. How is error handling different in ASP.NET Core?

**Say this first:** In Core, error handling is middleware. `UseExceptionHandler("/Error")` catches unhandled errors, and `UseStatusCodePagesWithReExecute` shows pages for 404 and others. APIs return ProblemDetails JSON. There is no `Global.asax` or `customErrors`.

<details>
<summary>Deeper answer</summary>

The developer exception page shows details only in the Development environment. `UseExceptionHandler` must come early in `Program.cs`, so it wraps the rest of the pipeline. Since .NET 7, `AddProblemDetails()` gives a standard error body. Since .NET 8, you can write an `IExceptionHandler` class and register it with `AddExceptionHandler<T>()`. MVC exception filters still exist in Core, but middleware is the usual global place.

</details>

**Follow-ups:**
- What is ProblemDetails? (a standard JSON shape for API errors, RFC 7807, updated by RFC 9457)
- Where do you put `UseExceptionHandler` in the pipeline?

**Avoid saying:** "Core still uses Application_Error." It does not have Global.asax.

## Mistakes in real projects

1. **Error page returns 200.** Monitoring shows no errors, and Google indexes error pages. Fix: set `Response.StatusCode` in the error action and use `ExecuteURL`.
2. **`customErrors mode="Off"` on production.** Users see stack traces. Fix: a release config transform that sets `On`.
3. **Swallowing exceptions.** `catch (Exception) { }` hides real bugs. Fix: catch only what you can handle, and log the rest.
4. **The error page itself throws.** The layout calls the database, and the database is down. Fix: keep error views simple, with their own small layout and no database calls.
5. **Logging 404s as errors.** Bots create thousands of log entries. Fix: skip or count 404s separately in `Application_Error`.

## Compare with

| | `[HandleError]` filter | `Application_Error` | `customErrors` | `httpErrors` |
| --- | --- | --- | --- | --- |
| Layer | MVC | ASP.NET pipeline | ASP.NET config | IIS config |
| Catches | Errors in actions and views (500) | Any unhandled ASP.NET error | Errors that reach ASP.NET | Every response with an error code |
| Logs by itself | No | Only if you write it | No | No |
| Best use | Friendly view for MVC errors | Central logging | Basic error page | 404 and 500 pages for the whole site |

## Where I used this

- How did your MVC 5 app log errors: ELMAH, log4net, NLog, Serilog or Application Insights?
- Did you ever find an error page that returned 200 or showed a stack trace? How did you fix it?
- How did you set error settings per environment in Azure DevOps (config transforms or variable replacement)?
- How did users report an error to support, and how did you find it in the logs?

## Remember this

- Layers: try/catch, `[HandleError]`, `OnException`, `Application_Error`, then `web.config` pages.
- `[HandleError]` needs `customErrors` on, handles only 500s and does not log.
- `customErrors` is ASP.NET. `httpErrors` is IIS and covers everything.
- Error pages must return the real status code. Use `TrySkipIisCustomErrors = true`.
- Never show stack traces on servers. Log them, and show a reference id.
