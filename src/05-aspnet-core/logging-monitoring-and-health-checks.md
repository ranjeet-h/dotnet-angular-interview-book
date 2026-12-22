# Logging, monitoring and health checks

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A user calls support at 11 pm. "My payment failed." The API runs on three Azure App Service instances. Nobody can log in to a server and look. Without good logs, the team cannot tell what happened.

Another night, SQL Server runs out of connections. The API is up but every call fails. Azure keeps sending traffic to it, because nobody told Azure the app is sick.

Logging tells you what happened. Monitoring tells you how the system is doing right now. Health checks tell the platform whether to send traffic to an instance.

## The idea in plain words

Think of a hospital ward.

- Nurses write notes in each patient's file: time, what happened, the medicine given. These are **logs**.
- Machines show heart rate and blood pressure on a screen all the time. These are **metrics**.
- The file follows the patient from emergency to X-ray to the ward, with one patient number. That is a **trace**, and the number is the **trace id**.
- A nurse checks each patient every hour: "awake and stable?" That is a **health check**.

**Logging** writes events from your code. **Monitoring** collects logs, metrics and traces in one place and alerts you. A **health check** is an endpoint that reports whether the app and its key dependencies work.

## How it works

**Logging in ASP.NET Core:**

1. Your class asks for `ILogger<T>` through DI. `T` becomes the **category**, usually the class name.
2. You write with a level: `Trace`, `Debug`, `Information`, `Warning`, `Error` or `Critical`.
3. **Providers** send logs to places: console, debug window, Azure, or Serilog sinks such as files or Seq.
4. `appsettings.json` sets the minimum level per category. In production, you usually keep `Information` for your code and `Warning` for Microsoft libraries.
5. **Structured logging** keeps values as named fields, not just text. `"Order {OrderId} failed"` stores `OrderId = 42` as a field. You can then search "all logs where OrderId = 42".

**Monitoring with OpenTelemetry and Azure Monitor:**

1. **OpenTelemetry** is an open standard for logs, metrics and traces. ASP.NET Core and `HttpClient` already produce this data.
2. Each request gets a **trace id**. The W3C `traceparent` header carries it to the next service, so one id follows the call across services.
3. An **exporter** sends the data to a backend. On Azure, that is **Application Insights**, part of Azure Monitor.
4. In Application Insights you search logs with **KQL** (Kusto Query Language), view request times, and set alerts.

**Health checks:**

1. You register checks, like "can I open a SQL Server connection?".
2. You map an endpoint, like `/health`.
3. The endpoint returns `Healthy`, `Degraded` or `Unhealthy`, with status 200 or 503.
4. Azure App Service, Kubernetes or a load balancer calls it often. They stop sending traffic to unhealthy instances, or restart them.

```mermaid
flowchart LR
    App[ASP.NET Core API] -->|ILogger, metrics, traces| OT[OpenTelemetry SDK]
    OT -->|exporter| AI[Azure Monitor / Application Insights]
    AI --> D[Dashboards, KQL search]
    AI --> AL[Alerts to email or Teams]
    LB[Azure App Service health check] -->|GET /health/ready| App
    App -->|checks| DB[(SQL Server)]
    App -->|checks| R[(Redis)]
```

## Code you would write at work

Structured logging with `ILogger<T>` (all ASP.NET Core versions):

```csharp
public class PaymentService(ILogger<PaymentService> logger, IPaymentGateway gateway)
{
    public async Task<bool> PayAsync(int orderId, decimal amount)
    {
        // Named placeholders, not $"..." — values are stored as searchable fields.
        logger.LogInformation("Paying order {OrderId} amount {Amount}", orderId, amount);
        try
        {
            return await gateway.ChargeAsync(orderId, amount);
        }
        catch (GatewayTimeoutException ex)
        {
            logger.LogError(ex, "Payment timed out for order {OrderId}", orderId); // pass ex first
            return false;
        }
    }
}
```

Log levels in `appsettings.json`:

```json
{
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft.AspNetCore": "Warning",
      "Microsoft.EntityFrameworkCore.Database.Command": "Warning"
    }
  }
}
```

Serilog with one log line per request (package `Serilog.AspNetCore`):

```csharp
builder.Host.UseSerilog((context, config) => config
    .ReadFrom.Configuration(context.Configuration) // sinks and levels from appsettings
    .Enrich.FromLogContext());                     // adds scope values to every line

var app = builder.Build();
app.UseSerilogRequestLogging(); // one summary line per request: path, status, time
```

OpenTelemetry to Application Insights (package `Azure.Monitor.OpenTelemetry.AspNetCore`, .NET 6 and later):

```csharp
builder.Services.AddOpenTelemetry().UseAzureMonitor(); // reads APPLICATIONINSIGHTS_CONNECTION_STRING
// Requests, dependencies (SQL, HttpClient), exceptions and ILogger logs all go to App Insights.
```

Health checks with liveness and readiness (ASP.NET Core 2.2 and later):

```csharp
builder.Services.AddHealthChecks()
    .AddCheck("self", () => HealthCheckResult.Healthy())          // liveness: process is up
    .AddDbContextCheck<AppDbContext>(tags: ["ready"])             // can reach SQL Server
    .AddCheck<PaymentGatewayCheck>("payment-gateway", tags: ["ready"]);

var app = builder.Build();
app.MapHealthChecks("/health/live", new HealthCheckOptions { Predicate = c => c.Name == "self" });
app.MapHealthChecks("/health/ready", new HealthCheckOptions { Predicate = c => c.Tags.Contains("ready") });

public class PaymentGatewayCheck(IPaymentGateway gateway) : IHealthCheck
{
    public async Task<HealthCheckResult> CheckHealthAsync(HealthCheckContext context,
        CancellationToken cancellationToken = default) =>
        await gateway.PingAsync(cancellationToken)
            ? HealthCheckResult.Healthy()
            : HealthCheckResult.Degraded("Gateway slow or down"); // app still works, with less
}
```

`AddDbContextCheck` comes from the `Microsoft.Extensions.Diagnostics.HealthChecks.EntityFrameworkCore` package. The community package `AspNetCore.HealthChecks.SqlServer` adds `.AddSqlServer(connectionString)` without EF.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | No built-in logging API. Teams used log4net, NLog, Serilog, ELMAH for errors, or `System.Diagnostics.Trace`. Application Insights SDK for ASP.NET (`Microsoft.ApplicationInsights.Web`). Health checks were custom `/ping` actions. | "Our .NET Framework app used log4net with a rolling file, and Application Insights for requests." |
| ASP.NET Core 1.0 and later | `ILogger<T>` and logging providers built in. Third-party loggers plug in as providers. | "In Core, the code always uses ILogger. Serilog or NLog only changes where logs go." |
| ASP.NET Core 2.2 and later | Health checks: `AddHealthChecks`, `MapHealthChecks` (or `UseHealthChecks` in 2.2), tags and predicates. | "We split health into live and ready endpoints." |
| .NET 6 and later | `LoggerMessage` source generator (`[LoggerMessage]` attribute) for fast, typed log methods. HTTP logging middleware (`AddHttpLogging`). | "For hot paths we used the LoggerMessage source generator." |
| .NET 8 and later | Built-in ASP.NET Core metrics through `System.Diagnostics.Metrics`, ready for OpenTelemetry. | "Since .NET 8, ASP.NET Core publishes request metrics we can export with OpenTelemetry." |
| Azure today | Microsoft recommends the Azure Monitor OpenTelemetry Distro for new apps. The classic Application Insights SDK still works. | "For new apps we use OpenTelemetry with UseAzureMonitor." |

## Interview questions

### Q1. What are the log levels, and which do you use in production?

**Say this first:** Trace, Debug, Information, Warning, Error and Critical, from most detail to most serious. In production I keep Information for our code and Warning for Microsoft and EF Core logs. Debug and Trace are for local work, because they are noisy and can cost a lot in Application Insights.

<details>
<summary>Deeper answer</summary>

- **Information:** normal business events, like "Order 42 placed".
- **Warning:** something odd that the app handled, like a retry.
- **Error:** an operation failed, like a payment that threw.
- **Critical:** the app cannot continue, like a missing database.

You can change levels in `appsettings.json` per category without a code change. On Azure App Service, you can change app settings and restart, to turn on more detail for a short time.

</details>

**Follow-ups:**
- How do you turn on Debug logs in production for one class only?
- What does logging cost in Application Insights? (You pay for data ingested.)

**Avoid saying:** "We log everything at Information in production." It hides important lines and costs money.

### Q2. What is structured logging, and why is it better?

**Say this first:** Structured logging saves values as named fields, not only as text. I write `LogInformation("Order {OrderId} placed", id)`, not a string with `$""`. Then I can search or filter on `OrderId` in Seq or Application Insights.

<details>
<summary>Deeper answer</summary>

With string interpolation, the log is only text. You cannot filter on the value. Each message is also different, so tools cannot group them. The message template stays the same, so tools can count "how many Order placed events". Interpolation also builds the string even when the level is turned off. Templates avoid that work.

Use **scopes** to add a value to every line in a block: `using (logger.BeginScope("Order {OrderId}", id)) { ... }`.

</details>

**Follow-ups:**
- What is a logging scope?
- What is the `LoggerMessage` source generator?

**Avoid saying:** "Interpolation is the same and easier to read." It loses the fields.

### Q3. Why use Serilog or NLog if ASP.NET Core has ILogger?

**Say this first:** `ILogger` is the API our code uses. Serilog or NLog is the engine behind it. They add many sinks, like rolling files, Seq and Elasticsearch, plus enrichers and rich config. Our code still depends only on `ILogger<T>`, so we can change the engine later.

<details>
<summary>Deeper answer</summary>

Serilog plugs in with `UseSerilog`. Its `UseSerilogRequestLogging()` writes one clean line per request, with method, path, status and time. It replaces many noisy framework lines. **Enrichers** add fields to every line, like machine name, environment or user id. On Azure, Serilog can also write to Application Insights through a sink. Many teams now send logs through OpenTelemetry instead.

</details>

**Follow-ups:**
- What is a sink?
- How do you avoid logging the same line twice when you have two providers?

**Avoid saying:** "We call Serilog's Log.Information directly in every class." It ties all code to one library.

### Q4. What is distributed tracing and correlation?

**Say this first:** One user action can call several services. Distributed tracing gives the whole flow one trace id. Each service adds its part, called a span. The W3C `traceparent` header carries the id between services, so in Application Insights I can see the full chain for one request.

<details>
<summary>Deeper answer</summary>

In .NET, `System.Diagnostics.Activity` represents a span. ASP.NET Core starts one for each incoming request. `HttpClient` passes the `traceparent` header on outgoing calls. OpenTelemetry collects these and exports them. Put the trace id in your ProblemDetails error responses. Then support can find the exact logs from the id the user sees.

</details>

**Follow-ups:**
- How does the trace id cross a message queue? (Put it in the message properties.)
- What is the difference between a trace and a span?

**Avoid saying:** "We use a custom header with a GUID." It works, but W3C trace context is the standard now.

### Q5. What is OpenTelemetry, and how does it work with Azure?

**Say this first:** OpenTelemetry is an open standard and set of SDKs for logs, metrics and traces. It does not tie you to one vendor. In .NET, I add the Azure Monitor distro with `AddOpenTelemetry().UseAzureMonitor()`. Requests, SQL calls, HTTP calls and logs then go to Application Insights.

<details>
<summary>Deeper answer</summary>

The three signals:

- **Logs:** events, from `ILogger`.
- **Metrics:** numbers over time, like requests per second or error rate.
- **Traces:** the path of one request through services.

If the company moves from Application Insights to another tool, you change the exporter, not your code. You can also add custom spans with `ActivitySource` and custom metrics with `Meter`.

</details>

**Follow-ups:**
- What is the difference between metrics and logs?
- How do you add a custom metric, like orders per minute?

**Avoid saying:** "OpenTelemetry is a Microsoft product." It is a vendor-neutral standard (a CNCF project).

### Q6. What are health checks, and what is liveness vs readiness?

**Say this first:** A health check is an endpoint that says whether the app works. Liveness asks "is the process alive?", and if not, restart it. Readiness asks "can it serve traffic now?", for example "can it reach SQL Server?". If not, stop sending requests but do not restart.

<details>
<summary>Deeper answer</summary>

Keep liveness simple. If liveness checks SQL Server and the database is down, the platform restarts every instance in a loop. That does not fix the database. Readiness checks dependencies. A check can return **Degraded** when the app still works with less, like when an optional service is slow.

On **Azure App Service**, you set a health check path in the portal. App Service pings it on each instance and removes unhealthy instances from the load balancer. Kubernetes uses liveness and readiness probes. Keep health endpoints fast and do not show internal details publicly.

</details>

**Follow-ups:**
- What would you include in a readiness check?
- Should the health endpoint need authentication? (Usually not for the platform probe. Keep its output small.)

**Avoid saying:** "The health check returns 200 if the controller runs." It must check real dependencies.

### Q7. What should you never log?

**Say this first:** Passwords, tokens, API keys, connection strings, full card numbers, and personal data like Aadhaar or PAN numbers. Health data and other private user data too, unless rules allow it. Logs are read by many people and kept for a long time, so treat them as less secure than the database.

<details>
<summary>Deeper answer</summary>

Common leaks: logging the whole request body, logging headers with `Authorization`, and logging exceptions that include a connection string. HTTP logging middleware has options to choose which headers and fields to log. Mask values, like the last four digits only. Laws like India's DPDP Act and GDPR also apply to logs.

</details>

**Follow-ups:**
- How do you mask a field in Serilog? (A destructuring policy or an enricher.)
- How long do you keep logs?

**Avoid saying:** "We log full requests so debugging is easy." It leaks user data.

### Q8. How would you find why one API is slow in production?

**Say this first:** I open Application Insights and look at that endpoint's performance. I check which dependency takes the time: SQL, HTTP or Redis. Then I open slow sample traces to see each step, and read the logs with that trace id. If SQL is slow, I take the query to SQL Server and check its plan.

<details>
<summary>Deeper answer</summary>

Steps:

1. Compare the endpoint's average time and slowest cases (p95, p99) over time. Did it start after a deployment?
2. Use the dependency view or a KQL query on the `dependencies` table to find the slow call.
3. Look for N+1 queries: many small SQL calls in one request.
4. Check server metrics: CPU, memory, thread pool, SQL Server DTU or CPU.
5. Add a custom span around suspect code if needed, and deploy.

</details>

**Follow-ups:**
- What is p95 latency?
- How do you set an alert for a high error rate?

**Avoid saying:** "I would add Console.WriteLine and redeploy." Use the telemetry you already have first.

## Mistakes in real projects

1. **String interpolation in log calls.** Fields are lost and the string is built even when the level is off. Fix: message templates with named placeholders.
2. **Logging secrets or personal data.** Tokens and PAN numbers end up in shared logs. Fix: never log headers or bodies blindly; mask values.
3. **Debug level on in production.** Huge log bills and slow apps. Fix: Information for your code, Warning for frameworks.
4. **Liveness check that depends on SQL Server.** A database outage causes restart loops. Fix: keep liveness simple; check SQL Server in readiness.
5. **No alerts.** Logs exist but nobody looks until users complain. Fix: Azure Monitor alerts on error rate, response time and failed health checks.

## Compare with

| | Logs | Metrics | Traces |
| --- | --- | --- | --- |
| What it is | Events with details | Numbers over time | The path of one request |
| Example | "Payment failed for order 42" | 120 requests/sec, 2% errors | API → SQL → payment service, 850 ms |
| Best for | Finding why one thing failed | Dashboards and alerts | Finding where time goes |
| .NET API | `ILogger` | `Meter` | `Activity` / `ActivitySource` |

## Where I used this

- Which logger did your .NET Framework app use, and where did logs go: files, database, or Application Insights?
- Did you ever find a production bug from logs alone? What did the log show?
- Did your app have a health endpoint? What did it check, and who called it?
- Did your team have alerts in Azure Monitor? What triggered them?

## Remember this

- Use `ILogger<T>` with message templates: `"Order {OrderId}"`, never `$""`.
- Production levels: Information for your code, Warning for frameworks.
- Logs, metrics and traces. OpenTelemetry collects all three; Application Insights shows them on Azure.
- Liveness = process alive. Readiness = dependencies work.
- Never log passwords, tokens, connection strings or personal data.
