# Application Insights and Azure Monitor

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A user calls and says, "The payment page is slow." You open the log file on server one. Nothing is there. The request went to server two, and then to another service. You spend half a day joining log lines by time.

You need one place that shows each request, every call it made, and where the time went. Application Insights gives you that. Azure Monitor does the same for all your Azure resources.

## The idea in plain words

Think of a hospital.

- **Azure Monitor** is the whole monitoring system of the hospital. It watches the power, the lifts and the patients.
- **Application Insights** is the patient's bedside monitor. It watches one app closely.
- The **Log Analytics workspace** is the records room, where all reports are kept.
- An **alert** is the alarm that calls the nurse.

**Azure Monitor** collects numbers and logs from Azure resources, and can alert you.

**Application Insights** is the part of Azure Monitor for apps. It records requests, calls to other systems, errors and page views. This kind of data is called **telemetry**. This kind of tool is called **APM** (application performance monitoring).

## How it works

1. **Add the SDK, or turn it on in the portal.** App Service can add it without a code change.
2. **The app collects telemetry.** Each web request, SQL call, HTTP call and exception becomes one record.
3. **Each record gets an operation id.** All records of one user action share this id, even across services. This is **distributed tracing**.
4. **The data goes to a Log Analytics workspace.**
5. **You look at it.** Use the ready screens, or write queries in **KQL** (Kusto Query Language).
6. **Alerts watch the data** and send an email, an SMS or a webhook call.

```mermaid
flowchart LR
    NG[Angular app] --> AI[Application Insights]
    API[ASP.NET Core API] --> AI
    FN[Azure Function] --> AI
    R[Azure SQL, App Service, Service Bus] --> M[Azure Monitor metrics and logs]
    AI --> W[(Log Analytics workspace)]
    M --> W
    W --> K[KQL queries and dashboards]
    W --> AL[Alerts]
```

The main tables in Application Insights:

| Table | What one row is |
| --- | --- |
| `requests` | One incoming HTTP request or function run |
| `dependencies` | One outgoing call: SQL, HTTP, Service Bus |
| `exceptions` | One error, with its stack trace |
| `traces` | One log line from `ILogger` |
| `customEvents` | One business event that you send |
| `pageViews` | One page opened in the browser |

In the Log Analytics workspace, the same tables have names like `AppRequests` and `AppDependencies`.

## Code you would write at work

New ASP.NET Core apps use **OpenTelemetry**. This is an open standard for logs, metrics and traces. Package: `Azure.Monitor.OpenTelemetry.AspNetCore`.

```csharp
// Program.cs, .NET 8 and later
var builder = WebApplication.CreateBuilder(args);

// Reads APPLICATIONINSIGHTS_CONNECTION_STRING from the app settings.
builder.Services.AddOpenTelemetry().UseAzureMonitor();

builder.Services.AddControllers();
var app = builder.Build();
app.MapControllers();
app.Run();
```

Many running apps use the classic SDK. Package: `Microsoft.ApplicationInsights.AspNetCore`.

```csharp
builder.Services.AddApplicationInsightsTelemetry(); // use this OR OpenTelemetry, not both
```

Write logs with named values. You can then search by them:

```csharp
public class PaymentService(ILogger<PaymentService> logger)
{
    public void Fail(int orderId, string reason)
    {
        // OrderId becomes its own field. String interpolation ($"...") would lose it.
        logger.LogWarning("Payment failed for order {OrderId}: {Reason}", orderId, reason);
    }
}
```

KQL to find the slowest APIs of the last day:

```text
requests
| where timestamp > ago(1d)
| summarize total = sum(itemCount),
            p95   = percentile(duration, 95)
          by name
| order by p95 desc
| take 10
```

All records of one failed action, in time order:

```text
union requests, dependencies, exceptions, traces
| where operation_Id == "paste-the-id-here"
| project timestamp, itemType, name, message, duration, success
| order by timestamp asc
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x (MVC 5, Web API 2, WebForms) | `Microsoft.ApplicationInsights.Web` package with an `ApplicationInsights.config` file and HTTP modules. App Service can also add it with no code change. | "We turned it on for our Framework app from the portal first, then added the SDK for custom events." |
| ASP.NET Core, classic SDK | `AddApplicationInsightsTelemetry()`. Adaptive sampling is on by default in SDK 2.x. SDK 3.x uses OpenTelemetry inside and needs a connection string. | "One line in Program.cs gave us requests, SQL calls and exceptions." |
| .NET 6 to 10 and later, OpenTelemetry | `UseAzureMonitor()`. Uses the standard `Activity` and `Meter` classes of .NET. | "New services use OpenTelemetry, so we are not tied to one vendor." |
| Instrumentation key | The old way to connect. Now replaced by the **connection string**. | "We moved from the instrumentation key to the connection string." |
| Angular | `@microsoft/applicationinsights-web` package for page views, browser errors and API calls. | "The browser SDK shares the operation id with the API, so we see the full path." |

## Interview questions

### Q1. What is Application Insights, and how is it different from Azure Monitor?

**Say this first:** Azure Monitor is the full monitoring platform for Azure. Application Insights is the part that watches my application code. It shows requests, SQL calls, errors and slow pages. Both keep their logs in Log Analytics.

<details>
<summary>Deeper answer</summary>

Azure Monitor has two main kinds of data. **Metrics** are numbers over time, such as CPU percent. They are cheap and fast. **Logs** are detailed records that you query with KQL. Alerts can use both.

Example: the CPU metric of the App Service plan is in Azure Monitor. The stack trace of the failed request is in Application Insights.

</details>

**Follow-ups:**
- What is a Log Analytics workspace?
- What are diagnostic settings? (They send a resource's logs to a workspace.)

**Avoid saying:** "Application Insights replaced Azure Monitor." It is part of it.

### Q2. A page is slow in production. How do you find the cause?

**Say this first:** I open the Performance view and find the slow request. Then I open one sample and look at the end-to-end view. It shows each SQL and API call with its time, so I see which one is slow.

<details>
<summary>Deeper answer</summary>

Steps to say in order:

1. Ask when it started, and if it is slow for everyone.
2. Check the 95th percentile, not only the average.
3. Compare with the time of the last release.
4. Open a slow sample. Is the time in SQL, in another API, or in our own code?
5. If it is SQL, look at the query plan and indexes.
6. If the time is in our code, use the Profiler.

Look for many small SQL calls in one request. That is the N+1 problem.

</details>

**Follow-ups:**
- What does the 95th percentile mean? (95 of 100 requests are faster than this value.)
- Why is the average a poor measure?

**Avoid saying:** "I add more logs and wait." First use the data you already have.

### Q3. How do you trace one request across many services?

**Say this first:** Each request gets an operation id. The SDK passes it to the next service in an HTTP header named `traceparent`. So I can search one id and see the full path.

<details>
<summary>Deeper answer</summary>

`traceparent` is part of the W3C Trace Context standard. .NET sends it by itself with `HttpClient`. The Azure Service Bus SDK also carries the trace data in message properties. The **Application Map** screen uses this data to draw your services and the failing links between them.

For Angular, turn on `enableCorsCorrelation` in the browser SDK if the API is on another domain. The API must allow these headers in its CORS policy.

Return the id to the user in the error response. Support can then find the exact request.

</details>

**Follow-ups:**
- What is the difference between a trace and a span?
- How do you do this without Azure? (OpenTelemetry with a tool such as Jaeger)

**Avoid saying:** "I match the logs by time." With many users at once, that does not work.

### Q4. What is sampling, and why do my numbers look wrong?

**Say this first:** Sampling keeps only a part of the telemetry to save cost. Related records are kept or dropped together. In KQL, I use `sum(itemCount)` and not `count()`, because one kept row can stand for many.

<details>
<summary>Deeper answer</summary>

**Adaptive sampling** in the classic SDK changes the rate with the traffic. **Fixed-rate sampling** keeps a set percentage. **Ingestion sampling** drops data when it reaches Azure.

The risk is that the one failed request you need was dropped. You can keep all exceptions, or lower the sampling for them. The exact settings depend on the SDK.

Never use Application Insights as an audit log or for billing. Use a SQL table for that.

</details>

**Follow-ups:**
- How else can you cut the cost? (fewer logs, a daily cap, shorter keep time)
- What is the risk of a daily cap? (After the cap, you are blind for the rest of the day.)

**Avoid saying:** "Azure lost my data." Check sampling first.

### Q5. My ILogger information logs do not show in Application Insights. Why?

**Say this first:** The classic SDK sends only `Warning` and above by default. I add a log level for Application Insights in `appsettings.json`.

<details>
<summary>Deeper answer</summary>

```json
{
  "Logging": {
    "LogLevel": { "Default": "Information", "Microsoft.AspNetCore": "Warning" },
    "ApplicationInsights": {
      "LogLevel": { "Default": "Information" }
    }
  }
}
```

Other reasons are a missing connection string, sampling, or a delay of a few minutes. For a quick check, open **Live Metrics**, which shows data in about one second.

</details>

**Follow-ups:**
- Which log level do you use for what?
- What is structured logging?

**Avoid saying:** "ILogger does not work with Azure." It does. It is a filter setting.

### Q6. Which alerts do you set for a production API?

**Say this first:** I alert on what users feel: failed requests, slow responses, and the site being down. Then I add a few for resources, like high SQL usage and dead-letter messages.

<details>
<summary>Deeper answer</summary>

An alert rule has a condition and an **action group**. The action group says who gets the message and how. A good starting set:

- Failed request rate above 2% for 5 minutes.
- 95th percentile above 2 seconds for 10 minutes.
- Availability test fails from several places.
- Azure SQL CPU above 80% for 15 minutes.
- Dead-letter count above zero.

An **availability test** calls your URL from many regions on a schedule. Every alert should need an action. If people ignore an alert, fix it or remove it.

</details>

**Follow-ups:**
- What is alert fatigue? (So many alerts come that people stop reading them.)
- What are SLI, SLO and SLA?

**Avoid saying:** "We alert on every exception." People will soon stop reading them.

### Q7. How do you track business events, such as "coupon used"?

**Say this first:** In the classic SDK, I inject `TelemetryClient` and call `TrackEvent` with some properties. Then I can count these events in KQL. I never put personal data in them.

<details>
<summary>Deeper answer</summary>

```csharp
public class CouponService(TelemetryClient telemetry)
{
    public void Used(string code) =>
        telemetry.TrackEvent("CouponUsed",
            new Dictionary<string, string> { ["Code"] = code });
}
```

With OpenTelemetry, use a `Meter` counter for numbers and an `Activity` for timed steps. To add the same field to all records, classic SDK 2.x uses an `ITelemetryInitializer`. SDK 3.x removed it. In 3.x and in OpenTelemetry, you use an OpenTelemetry processor.

</details>

**Follow-ups:**
- How do you hide phone numbers and tokens in telemetry?
- Custom event or custom metric: which one, and when?

**Avoid saying:** "I log the full request body." It can hold passwords and personal data.

### Q8. Why did the industry move to OpenTelemetry?

**Say this first:** It is an open standard that many tools support. My code uses the standard .NET classes. I can send the data to Azure Monitor today and to another tool later, with only a small change.

<details>
<summary>Deeper answer</summary>

OpenTelemetry covers three signals: traces, metrics and logs. .NET supports it through `ActivitySource`, `Meter` and `ILogger`. The **exporter** is the part that sends data to one tool. To change the tool, you change the exporter. The classic SDK still runs in many apps, so know both.

</details>

**Follow-ups:**
- Can you use both SDKs in one app? (Avoid it. You get double data.)
- What is an exporter?

**Avoid saying:** "OpenTelemetry is a monitoring tool with screens." It only collects and sends the data.

## Mistakes in real projects

1. **String interpolation in log calls.** You cannot search by order id. Fix: use named values, such as `{OrderId}`.
2. **Personal data in the logs.** Phone numbers and tokens stay there for months. Fix: remove or mask them before you log.
3. **`Debug` level on in production.** The bill grows fast. Fix: use `Information` or `Warning`, and set a budget alert.
4. **One Application Insights resource for dev, test and production.** Test errors hide the real ones. Fix: use one per environment.
5. **No role name for each service.** The Application Map shows one box for all. Fix: set the cloud role name for each app.

## Compare with

| | Application Insights | Azure Monitor metrics | Serilog with files | Audit table in SQL |
| --- | --- | --- | --- | --- |
| Shows | Requests, calls, errors | CPU, memory, counts | Log lines | Who changed what |
| Across services | Yes | No | No, by itself | No |
| Can drop data | Yes, by sampling | No | No | No |
| Use it for | Finding causes | Alerts and scaling | Local logs, old servers | Legal proof |

Serilog can also send its logs to Application Insights.

## Where I used this

- Tell a story about a slow page. Which screen or query showed the cause?
- Which alerts did your team have, and who got them?
- Before Application Insights, how did you read logs on your .NET Framework servers?
- Did the monitoring bill ever surprise you? What did you cut?

## Remember this

- Azure Monitor watches Azure. Application Insights watches your app.
- One operation id joins all records of one request across services.
- Look at the 95th percentile, not only the average.
- Sampling drops rows. Count with `sum(itemCount)`.
- New apps: OpenTelemetry. Old apps: the classic SDK. Use one, not both.
