# Diagnostic tools

> Type: D · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

Interviewers ask, "Which tools do you use to debug production?" Name a few and say what question each one answers.

## Ask first

- Can you connect to the server, or do you only have logs?
- Is it .NET Framework or modern .NET?
- Is it on IIS, Azure App Service or containers?
- Are you allowed to take a memory dump? It may hold user data.

## The key decision

**Pick the tool by the question, not by habit.** Start with the lightest tool: metrics and logs. Use dumps and traces only when those are not enough.

A doctor checks temperature before ordering a scan. Work the same way.

## Big picture diagram

```mermaid
flowchart TD
    A[Something is wrong] --> B[Metrics: what and since when]
    B --> C[Logs and traces: which request, which step]
    C --> D{Still unclear?}
    D -->|CPU| E[Profiler or dotnet-trace]
    D -->|Memory or hang| F[Dump]
    D -->|Database| G[Query Store and execution plans]
    D -->|Browser| H[DevTools]
```

## Choices and trade-offs

| Question | Modern .NET | .NET Framework 4.x | Cost |
|---|---|---|---|
| What is slow and since when? | Application Insights | Application Insights, IIS logs | Low |
| Live CPU, memory, threads? | `dotnet-counters` | Performance Monitor | Low |
| Which method uses CPU? | `dotnet-trace` | PerfView | Medium |
| What is in memory? | `dotnet-gcdump`, `dotnet-dump` | ProcDump plus WinDbg | Medium to high |
| Which query is slow? | Query Store | Query Store | Low |
| What did the browser do? | DevTools, Angular DevTools | DevTools | Low |
| What went over the network? | DevTools, Fiddler, Postman | Same | Low |

## Deep dive

### Logs that help you

Write **structured logs**. That means each value is a named field, so you can search it.

```csharp
// The names OrderId and UserId become searchable fields.
_logger.LogWarning("Payment failed for order {OrderId}, user {UserId}", orderId, userId);
```

Give each request a **correlation ID**: one value that appears in every log line for that request. It lets you follow one call across services.

### Searching in Application Insights

It uses a query language called **KQL**.

```text
requests
| where timestamp > ago(1h) and success == false
| summarize count() by name, resultCode
| order by count_ desc
```

See [Application Insights and Azure Monitor](../12-cloud-devops/application-insights-and-azure-monitor.md) and [Logging, monitoring and health checks](../05-aspnet-core/logging-monitoring-and-health-checks.md).

### Install and use the .NET tools

```text
dotnet tool install --global dotnet-counters
dotnet tool install --global dotnet-trace
dotnet tool install --global dotnet-dump

dotnet-counters ps                                  # list .NET processes
dotnet-counters monitor -p 1234 System.Runtime      # live numbers
```

On Azure App Service, start with **Diagnose and solve problems** in the portal. The Kudu site of the app also gives a process list and can collect dumps.

### Follow one request

```text
// All telemetry for one operation, in time order
union requests, dependencies, traces, exceptions
| where operation_Id == "<operation id>"
| order by timestamp asc
| project timestamp, itemType, name, message, duration
```

### Sending telemetry

```csharp
// ASP.NET Core, package Azure.Monitor.OpenTelemetry.AspNetCore
builder.Services.AddOpenTelemetry().UseAzureMonitor();
```

**OpenTelemetry** is an open standard for logs, metrics and traces. Older apps often use the Application Insights SDK, which .NET Framework supports.

### Health checks

```csharp
builder.Services.AddHealthChecks()
    .AddCheck<DatabaseHealthCheck>("database");   // your own IHealthCheck

app.MapHealthChecks("/health");
```

A health check says whether an instance can serve traffic. It is not a full monitoring system.

### A symptom-to-tool example

| Symptom | First look | Next step |
|---|---|---|
| 500 errors after release | Exceptions view | Compare with the release time |
| One slow endpoint | End-to-end trace | SQL plan in Query Store |
| Memory climbing | Memory chart | Two GC dumps |
| Button does nothing | Browser console and network tab | API logs with the same operation id |
| Requests hang, CPU low | Thread counters | Dump and thread stacks |

### Tools for a .NET Framework 4.6.1 app on IIS

| Tool | Use it for |
|---|---|
| IIS logs | Slow or failing URLs, by time taken |
| Failed Request Tracing | The IIS steps of one bad request |
| Event Viewer | Crashes and app pool recycles |
| Performance Monitor | CPU, memory, request queue, exceptions |
| PerfView | CPU time and allocations |
| ProcDump | A dump on high CPU or a crash |

```text
procdump -ma -c 90 -s 10 1234    # full dump when CPU stays over 90% for 10 seconds
procdump -ma -e 1234             # full dump on an unhandled exception
```

## What can fail

- Logging too much costs money and hides the useful lines.
- Logging nothing useful leaves you guessing.
- Taking a large dump on a busy server pauses it.
- Sharing a dump or log file that holds private data.

## Good vs average answer

| Average answer | Good answer |
|---|---|
| "I check the logs." | "I check metrics, then follow one failed request by its correlation ID." |
| Lists ten tools | Names three and when each helps |
| "I debug in production." | "I reproduce it in a test environment with the same data shape." |

## Interview questions

### Q1. How do you debug a problem you cannot reproduce?

**Say this first:** I use production evidence: metrics, logs and one trace of a failed request. Then I copy the conditions in test.

<details>
<summary>Deeper answer</summary>

I compare failing and working requests: user, data, server and time. If evidence is missing, I add logging and release it.

</details>

**Follow-ups:**
- What would you log?

### Q2. What is structured logging?

**Say this first:** Each value is stored as a named field, not only as text. I can search and group by it.

<details>
<summary>Deeper answer</summary>

Pass a message template and arguments. String interpolation loses the field names and builds the string even when the level is off.

</details>

**Follow-ups:**
- Which libraries do this on .NET Framework?

### Q3. What is a correlation ID?

**Say this first:** One ID that travels with a request through every service and log line.

<details>
<summary>Deeper answer</summary>

Modern .NET passes the W3C `traceparent` header on `HttpClient` calls. For queues, put the ID in the message properties.

</details>

**Follow-ups:**
- How does the user give you the ID?

### Q4. When do you take a dump?

**Say this first:** For a hang, a crash or a memory problem that logs cannot explain.

<details>
<summary>Deeper answer</summary>

A dump is a copy of process memory. It pauses the app for a short time and holds secrets, so limit who can read it.

</details>

**Follow-ups:**
- GC dump or full dump?

**Avoid saying:** "I email the dump to the team."

### Q5. Metrics, logs and traces: how do they differ?

**Say this first:** Metrics show that something is wrong. Traces show where. Logs show why.

<details>
<summary>Deeper answer</summary>

Metrics are cheap numbers over time. Traces cost more, so teams often sample them. Sampling means keeping only part of the data.

</details>

**Follow-ups:**
- What can sampling hide?

### Q6. What would you alert on?

**Say this first:** Things users feel: error rate, response time and failed jobs. Each alert needs a clear action.

<details>
<summary>Deeper answer</summary>

Too many alerts get ignored. Add a queue length or disk space alert when it warns before users are hurt.

</details>

**Follow-ups:**
- Who gets woken at night?

### Q7. The app pool keeps recycling in production. How do you find why?

**Say this first:** I read the Event Viewer entries first, then capture a crash dump if it is an exception.

<details>
<summary>Deeper answer</summary>

Recycles can come from a memory limit, a schedule, a config file change or a crash. The event text usually says which. An unhandled exception on a background thread ends the process, so I check background work.

</details>

**Follow-ups:**
- What happens to in-memory session on a recycle?

## Common mistakes

- Using `Console.WriteLine` as production logging.
- Catching an exception and logging only its message, not the exception object.
- Turning on debug logging everywhere and leaving it on.
- Health checks that always return healthy.

## Remember this

- Metrics, then logs and traces, then dumps.
- Use structured logs and a correlation ID.
- Know one tool each for CPU, memory, SQL and browser.
- Never log secrets.
- Dumps are sensitive files.
