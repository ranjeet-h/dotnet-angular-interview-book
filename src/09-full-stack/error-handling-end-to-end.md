# Error handling end to end

> Type: A · Level: Mid · Asked in: full stack, backend, frontend · Checked on: 2026-12-22

## Why this exists

A user saves a customer with an email that already exists. SQL Server rejects the row. The API returns a 500 with a stack trace. Angular shows "Http failure response for /api/customers: 500 Internal Server Error". The user has no idea what to fix.

The developer looks at the logs. There are 300 errors from that hour, and nothing links this one to the user's click. Each layer handled the error in its own way, or not at all.

Error handling end to end means every layer has one clear job. Then the user sees a useful message, and you can find the matching log in one search.

## The idea in plain words

Think of a courier parcel that cannot be delivered. The delivery person does not throw the parcel away. They write a reason code on a standard slip, like "address not found". The hub reads the code and sends you an SMS in plain words. The slip also has a tracking number, so the call centre can find the full story.

- The reason code on the slip is the **HTTP status code**.
- The standard slip is **ProblemDetails**, a fixed JSON shape for errors.
- The hub that turns codes into SMS text is the **Angular HTTP interceptor**.
- The tracking number is the **trace ID** that links the user's error to the server log.

**End-to-end error handling** means each layer catches only what it can handle, turns the error into a standard shape, and passes it on. The user gets a clear message. The developer gets a full log with the same ID.

## How it works

Follow one failed save from the database to the screen.

1. **SQL Server** rejects the insert. A unique index on `Email` raises error 2601. A unique constraint raises error 2627. A foreign key or check constraint raises error 547.
2. **EF Core** wraps the database error. You get a `DbUpdateException`, and the `SqlException` is in its `InnerException`. A `SqlException` has a `Number` property that holds the SQL Server error number.
3. **The service layer** catches only errors it understands. It turns "duplicate email" into a business error, such as a `ConflictException`. It does not catch everything.
4. **The global exception handler** in ASP.NET Core catches anything that reaches it. It maps known exceptions to status codes, like 404, 409 or 422. Everything else becomes 500. It logs the full exception once.
5. **ProblemDetails** is the body of the error response. It is JSON with `type`, `title`, `status`, `detail` and `instance`. ASP.NET Core also adds a `traceId`. The content type is `application/problem+json`. The standard is RFC 7807, now replaced by RFC 9457.
6. **The Angular interceptor** sees every failed HTTP call. An **interceptor** is a function that runs on every request and response, like middleware in the browser. It shows a general message for network errors, 401, 403 and 500. It leaves form errors to the component.
7. **The component** handles errors only it understands. It puts field errors from a 400 response next to the right form fields.
8. **Angular's global `ErrorHandler`** catches errors in your own TypeScript code, like a null reference in a template. It logs them, for example to Application Insights.

```mermaid
flowchart LR
    DB[SQL Server error 2601] --> EF[EF Core DbUpdateException]
    EF --> SVC[Service: ConflictException]
    SVC --> GH[Global handler: logs once, maps to 409]
    GH --> PD[ProblemDetails JSON with traceId]
    PD --> INT[Angular interceptor]
    INT -->|general errors| TOAST[Toast message]
    INT -->|400 and 409| CMP[Component shows field error]
```

Two status codes need special care in Angular:

- **Status 0** means the request never got a real HTTP response. The cause is often no network, a CORS block, or the server being down. There is no ProblemDetails body.
- **Status 401** usually means the token expired. The auth interceptor tries a refresh or sends the user to login. The error interceptor should not show a red toast for it.

## Code you would write at work

**1. Turn known SQL Server errors into business errors.** This is EF Core with `Microsoft.Data.SqlClient`:

```csharp
// CustomerService.cs (EF Core 6 and later)
public async Task<int> CreateAsync(CustomerDto dto)
{
    var customer = new Customer { Name = dto.Name, Email = dto.Email };
    _db.Customers.Add(customer);
    try
    {
        await _db.SaveChangesAsync();
    }
    catch (DbUpdateException ex) when (ex.InnerException is SqlException { Number: 2601 or 2627 })
    {
        // Duplicate key. This is a user mistake, not a server bug, so it becomes a 409.
        throw new ConflictException($"A customer with email {dto.Email} already exists.");
    }
    return customer.Id;
}
```

**2. One global handler that writes ProblemDetails.** `IExceptionHandler` is in ASP.NET Core 8 and later:

```csharp
// AppExceptionHandler.cs (ASP.NET Core 8 and later)
public class AppExceptionHandler(IProblemDetailsService problemDetails, ILogger<AppExceptionHandler> logger)
    : IExceptionHandler
{
    public async ValueTask<bool> TryHandleAsync(HttpContext context, Exception ex, CancellationToken ct)
    {
        var (status, title) = ex switch
        {
            NotFoundException => (StatusCodes.Status404NotFound, "Not found"),
            ConflictException => (StatusCodes.Status409Conflict, "Conflict"),
            _ => (StatusCodes.Status500InternalServerError, "Something went wrong")
        };
        if (status == 500) logger.LogError(ex, "Unhandled error"); // log the full exception once, here

        context.Response.StatusCode = status;
        return await problemDetails.TryWriteAsync(new ProblemDetailsContext
        {
            HttpContext = context,
            Exception = ex,
            // Show our own message for known errors. Never show the real message for a 500.
            ProblemDetails = { Status = status, Title = title, Detail = status == 500 ? null : ex.Message }
        });
    }
}

// Program.cs
builder.Services.AddProblemDetails();                 // adds traceId and the standard shape
builder.Services.AddExceptionHandler<AppExceptionHandler>();
app.UseExceptionHandler();                            // early in the pipeline, before other middleware
```

On .NET 8 and 9, the middleware also logs the exception itself, so you may see it twice. From .NET 10, it stays quiet by default when your handler returns `true`. Check your logs for your version.

With `[ApiController]`, a model that fails validation already returns a 400 with `ValidationProblemDetails`. Its `errors` property maps each field name to a list of messages.

**3. The Angular error interceptor.** Functional interceptors are in Angular 15 and later:

```typescript
// error.interceptor.ts (Angular 15+)
export const SKIP_ERROR_TOAST = new HttpContextToken<boolean>(() => false);

export const errorInterceptor: HttpInterceptorFn = (req, next) => {
  const toast = inject(ToastService);
  return next(req).pipe(
    catchError((err: HttpErrorResponse) => {
      if (!req.context.get(SKIP_ERROR_TOAST)) {
        if (err.status === 0) toast.error('Cannot reach the server. Check your connection.');
        else if (err.status === 403) toast.error('You do not have access to this.');
        else if (err.status >= 500) toast.error(`Something went wrong. Reference: ${err.error?.traceId ?? 'none'}`);
        // 400, 404 and 409 are left to the component, which knows the form.
      }
      return throwError(() => err); // rethrow so the caller can still react
    })
  );
};

// app.config.ts. Responses pass back in reverse order, so the auth interceptor sees a 401 first.
provideHttpClient(withInterceptors([errorInterceptor, authInterceptor]));
```

**4. Show server field errors on the form.** The keys in `errors` are field names. Check the casing your API sends:

```typescript
save(): void {
  this.api.createCustomer(this.form.getRawValue()).subscribe({
    next: () => this.router.navigate(['/customers']),
    error: (err: HttpErrorResponse) => {
      if (err.status === 400 && err.error?.errors) {
        for (const [field, messages] of Object.entries(err.error.errors as Record<string, string[]>)) {
          const control = this.form.get(field.charAt(0).toLowerCase() + field.slice(1)); // "Email" -> "email"
          control?.setErrors({ server: messages[0] });
        }
      } else if (err.status === 409) {
        this.message.set(err.error?.detail ?? 'This record already exists.');
      }
    }
  });
}
```

**5. The same idea in Web API 2 on .NET Framework 4.x.** You replace the global exception handler service:

```csharp
// WebApiConfig.cs (ASP.NET Web API 2)
config.Services.Replace(typeof(IExceptionHandler), new AppWebApiExceptionHandler());
config.Services.Add(typeof(IExceptionLogger), new Log4NetExceptionLogger()); // logging is a separate service

public class AppWebApiExceptionHandler : ExceptionHandler
{
    public override void Handle(ExceptionHandlerContext context)
    {
        var status = context.Exception is ConflictException ? HttpStatusCode.Conflict : HttpStatusCode.InternalServerError;
        var body = new { title = status == HttpStatusCode.Conflict ? context.Exception.Message : "Something went wrong" };
        context.Result = new ResponseMessageResult(context.Request.CreateResponse(status, body));
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: MVC 5 | `HandleErrorAttribute`, `Application_Error` in Global.asax and `customErrors` in web.config. Errors usually show an HTML error page. | "For MVC pages we used customErrors and Application_Error. For JSON calls we returned our own error object." |
| .NET Framework 4.x: Web API 2 | `ExceptionFilterAttribute` for some controllers. The global `IExceptionHandler` and `IExceptionLogger` services for the whole API. The error body is `HttpError` or your own class. No ProblemDetails. | "We replaced IExceptionHandler and returned one error shape for every endpoint." |
| ASP.NET Core 2.1 to 6 | `UseExceptionHandler` with a lambda or an error controller. The `ProblemDetails` class came in 2.1. `[ApiController]` returns `ValidationProblemDetails` for a bad model. | "We had one exception handling middleware that wrote ProblemDetails." |
| ASP.NET Core 7 | `AddProblemDetails()` and `IProblemDetailsService` give one standard way to write ProblemDetails. | "AddProblemDetails made every error, even a plain 404, use the same shape." |
| ASP.NET Core 8 to 10 and later | `IExceptionHandler` classes registered with `AddExceptionHandler<T>()`. You can register several; they run in order. | "Since .NET 8 we write an IExceptionHandler class. It is easy to test and keeps Program.cs clean." |
| AngularJS 1.x | `$httpProvider.interceptors` with a `responseError` function. `$exceptionHandler` catches code errors. | "In AngularJS we had a responseError interceptor that showed a toast." |
| Angular 4.3 to 14 | `HttpClient` with class-based `HttpInterceptor`, registered with `HTTP_INTERCEPTORS`. Global `ErrorHandler` class. | "A class interceptor with catchError, registered with multi: true." |
| Angular 15 to 22 and later | Functional `HttpInterceptorFn` with `withInterceptors()`. `HttpContextToken` to switch behaviour per request. Class interceptors still work through `withInterceptorsFromDi()`. | "We use functional interceptors. A context token lets one call skip the global toast." |

## Interview questions

### Q1. Walk me through how an error travels from SQL Server to the user's screen.

**Say this first:** SQL Server raises an error, and EF Core wraps it in a `DbUpdateException`. The service turns known cases, like a duplicate key, into a business exception. A global handler maps it to a status code and returns ProblemDetails. The Angular interceptor or the component turns that into a message for the user.

<details>
<summary>Deeper answer</summary>

Each layer has one job:

- **Database:** enforce the rule with a constraint. Never trust only the UI check.
- **Data layer:** do not hide errors. Let them go up.
- **Service:** catch only errors you can name, like error 2601 or a concurrency conflict. Turn them into business errors.
- **Global handler:** log once, choose the status code, hide internal details for 500, add the trace ID.
- **Interceptor:** handle the general cases once for the whole app: no network, 403, 500.
- **Component:** handle errors that need context, like field errors on a form.

The trace ID in the response is the bridge. The user quotes it, and you search the logs for it.

</details>

**Follow-ups:**
- Where exactly do you log the exception, and why only there?
- What does the user see if the API is down?

**Avoid saying:** "We put try-catch in every controller action." That repeats code and gives different error shapes.

### Q2. What is ProblemDetails, and why should Angular care?

**Say this first:** ProblemDetails is a standard JSON shape for API errors, defined in RFC 7807 and now RFC 9457. It has `type`, `title`, `status`, `detail` and `instance`. When every endpoint uses it, Angular can write one interceptor that reads every error the same way.

<details>
<summary>Deeper answer</summary>

Without a standard, one endpoint returns `{ message }`, another `{ error }`, and a third returns plain text. Then every component needs its own parsing code. With ProblemDetails:

- `status` and `title` give a short reason.
- `detail` gives a safe message for the user, for known errors.
- `errors` (in `ValidationProblemDetails`) gives field errors.
- `traceId` (added by ASP.NET Core) links to the server log.

You can add your own fields, called extensions, such as an `errorCode` like `CUSTOMER_EMAIL_TAKEN`. Angular can then show a translated message for that code.

</details>

**Follow-ups:**
- What content type does a ProblemDetails response use? (`application/problem+json`)
- How would you add an error code for the frontend?

**Avoid saying:** "ProblemDetails is a .NET class." It is an open standard. .NET has a class for it.

### Q3. Which status codes do you return for which errors?

**Say this first:** 400 for bad input. 401 when the user is not logged in, and 403 when they have no permission. 404 when the item does not exist. 409 for a conflict, like a duplicate or a concurrency clash. 500 for bugs and unknown errors.

<details>
<summary>Deeper answer</summary>

Some teams use 422 (Unprocessable Content) for business rule failures, like "the order is already shipped". Others use 400 for those. Pick one and use it everywhere.

Use 503 when a dependency is down and the client may retry later. Use 429 for rate limiting. For a concurrency clash, EF Core throws `DbUpdateConcurrencyException` when a `rowversion` value does not match. Map that to 409, so Angular can say "Someone else changed this record. Reload and try again."

Never return 200 with `{ success: false }`. Monitoring, retries and the interceptor all depend on the real status code.

</details>

**Follow-ups:**
- What is the difference between 401 and 403?
- Would you retry a 409? (No. A 503 or a network error, maybe.)

**Avoid saying:** "We return 200 for everything and put the error in the body." It breaks every tool that reads status codes.

### Q4. How do you show server validation errors next to the right form field in Angular?

**Say this first:** With `[ApiController]`, a bad model returns 400 with `ValidationProblemDetails`. Its `errors` object maps each field name to messages. In the component, I loop over it, find the matching form control and call `setErrors`. The template then shows the message under the field.

<details>
<summary>Deeper answer</summary>

Points that trip people up:

- The field name casing may not match. The API may send `Email` while the form control is `email`. Map it in one helper.
- Nested fields may come as `Address.City`. `form.get('address.city')` accepts a dotted path, so convert the casing of each part.
- A server error stays on the control until the value changes and validators run again. That is the right behaviour.
- Client validation is for speed. Server validation is for safety. You need both, and the server is the source of truth.

</details>

**Follow-ups:**
- How do you keep client and server rules the same? (Generated clients, or shared rule metadata)
- What if the error is for the whole form, not one field?

**Avoid saying:** "Client-side validation is enough." Anyone can call the API without the UI.

### Q5. What should the user see for a 500 error, and what should the developer see?

**Say this first:** The user sees a short, calm message and a reference number. The developer sees the full exception and stack trace in the logs, found by that same reference. The API never sends the stack trace or the SQL error text to the browser.

<details>
<summary>Deeper answer</summary>

A stack trace in the response leaks table names, file paths and library versions. Attackers use these. So the global handler sets `Detail` to null for 500 and logs the real exception.

The reference is the `traceId` that ProblemDetails includes. In Azure Application Insights it matches the operation ID. Support can search `exceptions | where operation_Id == "<the trace id part>"`. In Development, you can show the exception page. `UseDeveloperExceptionPage` is on by default in Development from ASP.NET Core 6.

</details>

**Follow-ups:**
- How do you link a frontend error report to the backend log?
- Where do you turn on detailed errors only for Development?

**Avoid saying:** "We return ex.Message to the client so they know what happened." The message may hold SQL or internal details.

### Q6. Should the interceptor handle every error, or should components handle them?

**Say this first:** Both, with a clear split. The interceptor handles errors that look the same everywhere: no network, 403, 500 and 401 refresh. Components handle errors that need context, like a 400 on a form or a 409 on save. The interceptor rethrows, so the component can still react.

<details>
<summary>Deeper answer</summary>

If the interceptor swallows every error, components cannot stop a spinner or show a field error. If every component handles everything, you get 50 copies of the same toast code.

Use an `HttpContextToken` for exceptions. A background polling call can set `SKIP_ERROR_TOAST` so the user does not get a toast every 10 seconds. Order matters too. Requests pass through interceptors in the order you list them. Responses come back through them in reverse order. So list the error interceptor first and the auth interceptor after it. Then the auth interceptor sees a 401 first and can refresh the token. The error interceptor sees only the final result.

</details>

**Follow-ups:**
- How do you stop a loading spinner when a call fails? (`finalize` in the pipe)
- How do you retry only network errors? (`retry({ count: 2, delay: ... })` with a check on the error)

**Avoid saying:** "We catch errors in the interceptor and return EMPTY." The component's `error` callback never runs, so spinners spin forever.

### Q7. What is the difference between Angular's ErrorHandler and an HTTP interceptor?

**Say this first:** An HTTP interceptor sees only HTTP calls. The global `ErrorHandler` sees uncaught errors in your own code, like a null reference in a component. I use the interceptor for API errors and the ErrorHandler to log code errors to Application Insights.

<details>
<summary>Deeper answer</summary>

You replace the default handler with your own class:

```typescript
@Injectable()
export class GlobalErrorHandler implements ErrorHandler {
  private readonly logger = inject(LoggingService);
  handleError(error: unknown): void {
    this.logger.logException(error); // send to the backend or Application Insights
    console.error(error);            // keep the default console output
  }
}
// app.config.ts
{ provide: ErrorHandler, useClass: GlobalErrorHandler }
```

An HTTP error that a component catches in `subscribe` never reaches `ErrorHandler`. An HTTP error that nobody catches does reach it.

</details>

**Follow-ups:**
- How would you avoid sending the same error 1,000 times from one broken page?
- What would you never send in a frontend error log? (Tokens, passwords, personal data)

**Avoid saying:** "ErrorHandler catches HTTP errors so we do not need interceptors." It sees only the ones nobody handled.

### Q8. How did you do this in .NET Framework Web API 2 and AngularJS?

**Say this first:** In Web API 2 we replaced the global `IExceptionHandler` service and added an `IExceptionLogger`. Every error came back in one JSON shape that we designed. In AngularJS, a `responseError` interceptor on `$httpProvider` showed the toast.

<details>
<summary>Deeper answer</summary>

Web API 2 has two separate services. `IExceptionLogger` logs every exception, and you can register several. `IExceptionHandler` decides the response, and there is only one. Exception filters run first, for exceptions thrown in a controller action. The global handler also catches errors from other places, such as message handlers.

MVC 5 pages are different. `HandleErrorAttribute` and `customErrors` return an HTML error view. For AJAX calls from MVC pages, teams return JSON with a status code instead.

When moving to ASP.NET Core, keep the same error shape at first so the Angular code does not break. Then move to ProblemDetails in one planned change.

</details>

**Follow-ups:**
- What is the difference between an exception filter and the global handler in Web API 2?
- How did you return errors from an MVC 5 action called by AJAX?

**Avoid saying:** "Web API 2 has no global error handling." It has `IExceptionHandler` since version 2.1.

## Mistakes in real projects

1. **Logging the same exception in every layer.** One error shows up five times in the logs. Fix: let it go up and log once in the global handler.
2. **Returning the exception message for 500.** The browser gets SQL text and table names. Fix: a fixed message plus the trace ID.
3. **The interceptor swallows errors.** It returns `EMPTY` or `of(null)`, so components never know. Fix: show the toast, then `throwError(() => err)`.
4. **A toast for 401 during token refresh.** The user sees "Unauthorized" for half a second, then the page works. Fix: let the auth interceptor handle 401 before the error interceptor sees it.
5. **No database constraint, only a UI check.** Two users save the same email at the same time, and both succeed. Fix: a unique index in SQL Server, and map error 2601 or 2627 to 409.

## Compare with

| | Global exception handler (API) | Angular error interceptor | Angular `ErrorHandler` |
| --- | --- | --- | --- |
| What it catches | Unhandled exceptions in the request | Failed HTTP calls | Uncaught errors in Angular code |
| Where it runs | Server, once per request | Browser, on every HTTP response | Browser, on uncaught errors |
| Main job | Log once, choose status, write ProblemDetails | Show general messages, rethrow | Log code errors to monitoring |
| Should it hide details? | Yes, for 500 | Shows only safe text | Never shows raw errors to the user |

## Where I used this

- In your current project, what does the user see when the API returns 500? Is there a reference number?
- Which SQL Server errors did you map to a friendly message? Duplicate key, foreign key, or a deadlock?
- Did your Web API 2 project have one error shape for all endpoints? If not, what broke in the Angular code?
- Did you ever find an error that was swallowed by a `catch` or by `EMPTY`? How did you find it?

## Remember this

- Each layer has one job: database enforces, service names the error, global handler logs once and maps.
- Use ProblemDetails for every error. Include the `traceId` and hide details for 500.
- 2601 and 2627 are duplicate keys, 547 is a foreign key or check conflict. Map them to 409 or 400.
- Angular interceptor: general errors once, then rethrow. Components: form and context errors.
- Status 0 means no real response: network, CORS or server down.
