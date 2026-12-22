# Logging and correlation IDs across the stack

> Type: A · Level: Mid · Asked in: full stack, backend, lead · Checked on: 2026-12-22

## Why this exists

A user calls support: "I clicked Save at 3:40 and got an error." The Angular app made the call. The API called a pricing service. The pricing service ran a stored procedure in SQL Server that timed out. Each part wrote its own logs.

The developer opens the logs. There are 4,000 lines from 3:40, from 20 users. Nothing says which API line, which pricing line and which SQL timeout belong to this user's click.

A **correlation ID** fixes this. One ID travels with the request through every layer, and every log line carries it. Then one search shows the whole story of one click.

For log levels, structured logging and health checks, see [Logging, monitoring and health checks](../05-aspnet-core/logging-monitoring-and-health-checks.md). This page is about joining the logs across Angular, the API, other services and SQL Server.

## The idea in plain words

Think of a dabbawala tiffin. Each tiffin has a code painted on the lid. It is picked up at home, moves through two train stations, and reaches an office. At each step, the code tells every handler where it came from and where it goes. If a tiffin goes missing, you follow the code.

- The tiffin is one user action, like clicking Save.
- The painted code is the **correlation ID**.
- Each station is a layer: Angular, the API, the pricing service, SQL Server.
- Each handler writing the code in a register is a **log line with the ID**.

A **correlation ID** is a unique value that is created at the start of a request and passed to every service it touches. Every log line for that request includes it. **Distributed tracing** is the standard version of this idea. Each request has a **trace ID**, and each step inside it has a **span ID**.

## How it works

1. **The ID is created.** Either Angular creates it for each call, or the API creates it when a request arrives without one. In modern .NET, ASP.NET Core already starts an `Activity` for each request. An **Activity** is .NET's object for one step of a trace, and it has a `TraceId`.
2. **The ID travels in a header.** The W3C standard header is `traceparent`. It holds a version, the trace ID, the parent span ID and flags, like `00-<trace id>-<span id>-01`. Many teams also send their own `X-Correlation-ID` header.
3. **The API adds it to every log line.** Middleware puts the ID into a **logging scope**, a set of values that is added to every log written inside it. Serilog, NLog and Application Insights all record scope values.
4. **The API passes it on.** When the API calls another service with `HttpClient`, .NET adds the `traceparent` header for you when an Activity is running. A custom header like `X-Correlation-ID` needs a small `DelegatingHandler`.
5. **SQL Server gets it too, when needed.** You can store the ID in `SESSION_CONTEXT` for audit tables and triggers. Application Insights also records each SQL call as a **dependency**, under the same operation.
6. **The API returns it.** The ID goes back in a response header and in the ProblemDetails `traceId`. Angular can show it to the user as a reference number.
7. **Search by it.** In Azure Application Insights, all telemetry of one request shares one `operation_Id`, which is the trace ID. One query shows requests, dependencies, exceptions and traces together.

```mermaid
sequenceDiagram
    participant A as Angular
    participant API as Orders API
    participant P as Pricing API
    participant DB as SQL Server
    participant AI as Application Insights
    A->>API: POST /api/orders (traceparent: 00-abc...-01)
    API->>AI: log "Creating order" TraceId=abc...
    API->>P: GET /api/prices (traceparent: 00-abc...-02)
    P->>DB: EXEC usp_GetPrices
    P->>AI: dependency SQL, timed out, TraceId=abc...
    API-->>A: 500 ProblemDetails { traceId: "00-abc..." }
    A->>A: Show "Reference: abc..."
```

## Code you would write at work

**1. API middleware for a custom correlation ID.** ASP.NET Core 6 and later:

```csharp
public class CorrelationIdMiddleware(RequestDelegate next, ILogger<CorrelationIdMiddleware> logger)
{
    public const string HeaderName = "X-Correlation-ID";

    public async Task InvokeAsync(HttpContext context)
    {
        // Trust the incoming value only if it looks safe. It is user input and goes into logs.
        var incoming = context.Request.Headers[HeaderName].ToString();
        var id = IsSafe(incoming) ? incoming : Activity.Current?.TraceId.ToString() ?? Guid.NewGuid().ToString();

        context.Items[HeaderName] = id;
        context.Response.OnStarting(() => { context.Response.Headers[HeaderName] = id; return Task.CompletedTask; });

        using (logger.BeginScope(new Dictionary<string, object> { ["CorrelationId"] = id }))
        {
            await next(context); // every log line inside the request now has CorrelationId
        }
    }

    private static bool IsSafe(string v) =>
        v.Length is > 0 and <= 64 && v.All(c => char.IsLetterOrDigit(c) || c == '-');
}

// Program.cs: early, so logs from later middleware also get the ID
app.UseMiddleware<CorrelationIdMiddleware>();
```

**2. Pass the ID to the next service.** A `DelegatingHandler` adds the header to outgoing calls:

```csharp
public class CorrelationIdHandler(IHttpContextAccessor accessor) : DelegatingHandler
{
    protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken ct)
    {
        if (accessor.HttpContext?.Items[CorrelationIdMiddleware.HeaderName] is string id)
            request.Headers.TryAddWithoutValidation(CorrelationIdMiddleware.HeaderName, id);
        return base.SendAsync(request, ct); // traceparent is added by .NET itself
    }
}

// Program.cs
builder.Services.AddHttpContextAccessor();
builder.Services.AddTransient<CorrelationIdHandler>();
builder.Services.AddHttpClient<PricingClient>().AddHttpMessageHandler<CorrelationIdHandler>();
```

**3. Store the ID in SQL Server for audit.** `SESSION_CONTEXT` is in SQL Server 2016 and later:

```sql
-- Run on the same connection, before the work. The value lasts for the session.
EXEC sys.sp_set_session_context @key = N'CorrelationId', @value = @CorrelationId;

-- Inside a trigger or procedure that writes the audit row:
INSERT INTO dbo.OrderAudit (OrderId, ChangedOn, CorrelationId)
SELECT i.OrderId, SYSUTCDATETIME(), CAST(SESSION_CONTEXT(N'CorrelationId') AS varchar(64))
FROM inserted AS i;
```

Session context belongs to one database session. So the `EXEC` and the work must run on the same connection. With EF Core, open the connection or start a transaction first, then run both. Set the value again for each unit of work, because pooled connections are reused.

**4. Angular: send an ID with every API call.** A functional interceptor, Angular 15 and later:

```typescript
// correlation.interceptor.ts
export const correlationInterceptor: HttpInterceptorFn = (req, next) => {
  if (!req.url.startsWith(inject(AppConfigService).value.apiUrl)) {
    return next(req); // do not leak our header to third-party URLs
  }
  // crypto.randomUUID() works only on HTTPS pages and localhost.
  const id = crypto.randomUUID();
  return next(req.clone({ setHeaders: { 'X-Correlation-ID': id } }));
};
```

**5. CORS must allow and expose the header.** Otherwise the browser blocks it or hides it from Angular:

```csharp
builder.Services.AddCors(o => o.AddPolicy("spa", p => p
    .WithOrigins("https://orders.contoso.com")
    .AllowAnyMethod()
    .WithHeaders("Authorization", "Content-Type", "X-Correlation-ID")   // let Angular send it
    .WithExposedHeaders("X-Correlation-ID")));                           // let Angular read it
```

**6. Find one request in Application Insights.** A KQL query in the Logs blade:

```kusto
union requests, dependencies, exceptions, traces
| where operation_Id == "4bf92f3577b34da6a3ce929d0e0e4736"   // the trace id part of traceparent
| project timestamp, itemType, name, resultCode, message, duration
| order by timestamp asc
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: MVC 5, Web API 2 | No built-in correlation. Teams read or create an ID in an `HttpModule`, `Application_BeginRequest` or a Web API `DelegatingHandler`. They store it in `HttpContext.Items` and in log4net or NLog context properties. The Application Insights SDK for ASP.NET adds its own operation ID. | "On our 4.6.1 app, a message handler created the ID and pushed it into the NLog context." |
| ASP.NET Core 1.0 to 3.1 | `ILogger` scopes and `HttpContext.TraceIdentifier`. `Activity` exists, but its default ID format was the older hierarchical one. | "We used logging scopes and a correlation middleware." |
| .NET 5 to 10 and later | `Activity` uses the W3C `traceparent` format by default. `HttpClient` passes trace headers on. ProblemDetails includes a `traceId`. OpenTelemetry and the Azure Monitor OpenTelemetry distro are the newer way to send traces. | "Since .NET 5 the trace ID is W3C, so it works across services and with Application Insights." |
| AngularJS 1.x | An `$httpProvider.interceptors` entry with a `request` function adds the header. | "An AngularJS request interceptor added X-Correlation-ID." |
| Angular 4.3 to 14 | Class-based `HttpInterceptor` registered with `HTTP_INTERCEPTORS`. | "A class interceptor cloned the request and set the header." |
| Angular 15 to 22 and later | Functional `HttpInterceptorFn` with `withInterceptors()`. The Application Insights JavaScript SDK can also add trace headers to API calls. Check its docs for the settings. | "A functional interceptor, or the App Insights SDK, sends the trace header." |

## Interview questions

### Q1. What is a correlation ID, and why do you need one?

**Say this first:** A correlation ID is a unique value that follows one request through every layer. Each log line includes it. When a user reports an error, I search for that one ID. Then I see the Angular call, the API logs, other service calls and SQL errors together.

<details>
<summary>Deeper answer</summary>

Without it, you match logs by time and user. That fails with many users, and across servers whose clocks differ a little.

The ID must be:

- **Created once,** at the edge: in Angular or the first API.
- **Passed on** in a header to every service it calls.
- **Added to every log line,** through a logging scope, not by hand in each log call.
- **Returned** to the client, so the user can quote it.

In modern .NET, the W3C trace ID from `Activity` already does most of this. A custom header is useful when other systems, like a message queue or an old service, do not understand `traceparent`.

</details>

**Follow-ups:**
- What is the difference between a correlation ID and a trace ID?
- Who should create the ID, the client or the server?

**Avoid saying:** "We add the user ID to logs, so we do not need a correlation ID." One user makes many requests.

### Q2. How does the ID travel from Angular to the API and on to other services?

**Say this first:** Angular adds it as a header in an HTTP interceptor. The API middleware reads it, or creates one, and adds it to the logging scope. When the API calls another service, `HttpClient` sends `traceparent` on its own. A `DelegatingHandler` adds any custom header.

<details>
<summary>Deeper answer</summary>

Step by step:

1. The interceptor adds `X-Correlation-ID`, or the Application Insights JS SDK adds `traceparent`.
2. CORS must list the header in allowed headers. Otherwise the preflight fails.
3. Middleware reads and validates the header. It then puts it into a scope with `BeginScope`.
4. A `DelegatingHandler` on `IHttpClientFactory` clients copies it to outgoing requests.
5. For a queue, like Azure Service Bus, put the ID into the message properties. The consumer starts a new scope with it.

Background work started from a request, like a fire-and-forget task, loses `HttpContext`. Pass the ID in explicitly.

</details>

**Follow-ups:**
- How do you pass the ID through Azure Service Bus?
- Why does `IHttpContextAccessor` return null in a background job?

**Avoid saying:** "We pass the correlation ID as a parameter to every method." A logging scope does this once.

### Q3. What is W3C trace context, and how does .NET use it?

**Say this first:** W3C trace context is a standard for passing trace IDs between services, in the `traceparent` header. It holds a version, a 32-character trace ID, a 16-character parent span ID and flags. Since .NET 5, `Activity` uses this format by default, so ASP.NET Core, `HttpClient` and Application Insights all share the same trace ID.

<details>
<summary>Deeper answer</summary>

An example value: `00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01`.

- `00` is the version.
- The next part is the **trace ID**. It is the same for the whole user action.
- The next part is the **span ID** of the caller. Each step makes a new span.
- `01` means the trace is sampled.

ASP.NET Core reads `traceparent` from the request and starts a child Activity. `HttpClient` writes a new `traceparent` for outgoing calls. Application Insights uses the trace ID as `operation_Id`. OpenTelemetry uses the same standard, so tools from different vendors can join the traces.

</details>

**Follow-ups:**
- What is the `tracestate` header for?
- What is sampling, and why can a trace be missing in Application Insights?

**Avoid saying:** "traceparent is a Microsoft header." It is a W3C standard used by many vendors.

### Q4. How do you link a frontend error to the backend logs?

**Say this first:** The API puts the trace ID in the ProblemDetails `traceId` and in a response header. Angular shows it as a reference number in the error message. Angular also logs its own errors to Application Insights with the same ID. Support searches that one ID.

<details>
<summary>Deeper answer</summary>

Two parts:

1. **API errors:** read `error.traceId` in the error interceptor. Show it to the user and include it in the frontend log.
2. **Pure frontend errors,** like a broken template: the global `ErrorHandler` sends them to Application Insights. Use the JavaScript SDK `@microsoft/applicationinsights-web`. Add the current page and the last API correlation ID.

To read a custom response header in Angular, the API must expose it with `WithExposedHeaders`. Without that, `response.headers.get('X-Correlation-ID')` returns null, even though the Network tab shows the header.

</details>

**Follow-ups:**
- How do you avoid logging personal data from the browser?
- How do you stop one broken page from sending thousands of errors? (Limit or sample them)

**Avoid saying:** "Frontend errors only appear in the browser console." Nobody sees the console in production.

### Q5. How do you include the correlation ID in every log line without writing it in each log call?

**Say this first:** I use a logging scope. Middleware calls `logger.BeginScope` with the ID at the start of the request. Every log written inside that request then includes it. With Serilog, `LogContext.PushProperty` and `Enrich.FromLogContext()` do the same thing.

<details>
<summary>Deeper answer</summary>

Scopes flow with async calls, because .NET stores them in an `AsyncLocal` value. So a log line in a repository, five calls deep, still has the ID.

Check that your logging provider writes scopes:

- Console logging shows them only when `IncludeScopes` is on.
- Serilog needs `Enrich.FromLogContext()` in its setup.
- Application Insights stores scope values as custom properties.

On .NET Framework, log4net has `LogicalThreadContext.Properties`. NLog has its own context classes for the same job. Set them in a `DelegatingHandler` or `Application_BeginRequest`, and clear them at the end of the request.

</details>

**Follow-ups:**
- What is structured logging, and why does it help here?
- What happens to scopes in code that starts a new thread with `new Thread(...)`? (The values do not flow there)

**Avoid saying:** "We use a static variable for the correlation ID." All requests share it, so logs get the wrong ID.

### Q6. How would you trace a slow request down to the SQL query?

**Say this first:** In Application Insights, I open the slow request and look at its dependencies. Each SQL call and HTTP call shows its duration under the same operation ID. That tells me which query was slow. Then I check that query in SQL Server with Query Store or its execution plan.

<details>
<summary>Deeper answer</summary>

If you need the link inside SQL Server itself:

- Set `Application Name` in the connection string, so you can see which app ran a query.
- Use `sp_set_session_context` to store the correlation ID for audit rows and triggers.
- EF Core's `TagWith("Orders: GetOpenOrders")` adds a comment to the SQL text, so you can find the query in Query Store.

Do not put the per-request correlation ID inside `TagWith`. The comment changes the SQL text. SQL Server then caches a new plan for every request, which fills the plan cache. Keep tags fixed, like the feature name.

</details>

**Follow-ups:**
- What is Query Store, and how does it help here?
- How do you see the SQL that EF Core sends? (Logging category `Microsoft.EntityFrameworkCore.Database.Command`)

**Avoid saying:** "We log every SQL query with its parameters in production." It costs a lot and can leak personal data.

### Q7. What should you never log, and how do you keep logs safe?

**Say this first:** Never log passwords, tokens, full card numbers or connection strings. Avoid personal data like phone numbers and addresses unless it is needed and masked. Also, treat incoming header values like the correlation ID as user input. Validate them before they go into logs.

<details>
<summary>Deeper answer</summary>

- **Log injection:** a header with new lines can fake extra log lines. So check the ID's length and characters, like the `IsSafe` check above.
- **Query strings:** SignalR tokens and some old APIs put secrets in the URL. Do not log full URLs for those paths.
- **Request bodies:** log them only in Development, or with fields masked.
- **Access:** limit who can read Application Insights and log storage. Logs often hold more than people expect.
- **Retention:** keep logs only as long as needed. Personal data rules may apply.

</details>

**Follow-ups:**
- How do you mask fields in Serilog? (Destructuring policies or a masking enricher)
- Who in your team can read production logs?

**Avoid saying:** "Logs are internal, so anything is fine." Logs leak through support tickets, exports and wide access.

## Mistakes in real projects

1. **The ID stops at the first API.** The pricing service logs have no ID. Fix: a `DelegatingHandler`, or rely on `traceparent` and Application Insights.
2. **CORS blocks the custom header.** Every API call fails the preflight after the interceptor is added. Fix: add the header to `WithHeaders`, and to `WithExposedHeaders` if Angular reads it.
3. **Trusting the incoming header.** A caller sends a 10,000-character value with new lines. Fix: check length and characters, or create a new ID.
4. **A different ID in every layer.** Angular sends one, the API creates another, and Application Insights uses a third. Fix: pick one source. In modern .NET, use the W3C trace ID and log the custom ID only as an extra property.
5. **Per-request values in SQL comments.** `TagWith($"Corr {id}")` fills the plan cache. Fix: fixed tags only, and `SESSION_CONTEXT` for the ID.

## Compare with

| | Custom correlation ID (`X-Correlation-ID`) | W3C trace context (`traceparent`) |
| --- | --- | --- |
| Who defines it | Your team | W3C standard |
| What it holds | One ID | Trace ID, span ID and flags |
| Passed on by .NET | Only with your own handler | Yes, by `HttpClient` |
| Understood by Application Insights and OpenTelemetry | Only as a custom property | Yes, it is the operation ID |
| Good for | Old systems, queues, a simple user reference | Modern services and full traces |

## Where I used this

- In your 4.6.1 project, how do you find the logs for one failed user action today?
- Which logging library does your project use: log4net, NLog or Serilog? Does it write a request ID on every line?
- Did you ever follow one request across two services? What joined the logs?
- Does your Angular app show a reference number on errors? How would you add one?

## Remember this

- One ID per user action, created once, passed in a header, added to every log through a scope.
- Since .NET 5, `Activity` uses W3C `traceparent`. `HttpClient` passes it on. Application Insights calls it `operation_Id`.
- Return the ID in ProblemDetails `traceId`. Angular shows it as a reference.
- CORS: allow the header to send it, expose it to read it.
- Validate incoming IDs. Never put per-request IDs in SQL text.
