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

### Likely follow-up questions

- **"Which log levels do you use?"** Error for failures, Warning for odd but handled cases, Information for key events. Debug is off in production.
- **"Would you attach a debugger to production?"** No. A breakpoint stops the app for every user.
- **"What should never be logged?"** Passwords, tokens, card numbers and other personal data.
- **"Metrics, logs, traces: what is the difference?"** Metrics are numbers over time. Logs are events. Traces follow one request.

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

## Remember this

- Metrics, then logs and traces, then dumps.
- Use structured logs and a correlation ID.
- Know one tool each for CPU, memory, SQL and browser.
- Never log secrets.
- Dumps are sensitive files.
