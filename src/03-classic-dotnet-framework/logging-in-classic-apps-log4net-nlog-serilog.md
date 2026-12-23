# Logging in classic apps: log4net, NLog, Serilog

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A customer says, "My payment failed at 11:40 yesterday." You open the server. The only log line says "Error occurred". There is no order ID, no user, no stack trace. You cannot tell which of 4,000 payments it was.

Good logs answer three questions fast: what happened, to whom, and why. In .NET Framework apps, teams use a library like log4net, NLog or Serilog for this. Interviewers ask which one you used, how you set it up, and how you find a problem in production.

## The idea in plain words

Think of the register at a society gate. A good guard writes the time, flat number, visitor name and reason for every entry. A bad guard writes "someone came".

- Each line in the register is a **log event**.
- How serious the entry is, like "delivery" or "fight at gate", is the **log level**.
- The register book, the CCTV and the WhatsApp group are different **targets** (also called **appenders** or **sinks**). One event can go to all of them.

**Logging** means writing a record of what your app does, so you can find and fix problems later. A **logging library** decides the format, the level and where each record goes.

## How it works

1. **You create a logger.** Usually one per class, so each line shows which class wrote it.
2. **You write events with a level.** Common levels, from least to most serious: Trace or Verbose, Debug, Information, Warning, Error, Fatal.
3. **Config sets a minimum level.** In production you often log Information and above. Debug lines are skipped, so they cost very little.
4. **Rules send events to targets.** For example, all events to a rolling file, and Error and above to SQL Server or Application Insights. A **rolling file** starts a new file each day or at a size limit.
5. **Layout or format.** Each library adds the time, level, logger name and message. You can add more fields, like a request ID.
6. **Structured logging.** Serilog, and NLog 4.5 and later, keep named values as separate fields, not only as text. Then you can search "all logs where OrderId = 5012".

The three libraries side by side:

| | log4net | NLog | Serilog |
| --- | --- | --- | --- |
| Config | XML in `web.config` or a file | `NLog.config` XML, or code | Mostly code; also config files |
| Outputs are called | Appenders | Targets | Sinks |
| Levels | DEBUG, INFO, WARN, ERROR, FATAL | Trace, Debug, Info, Warn, Error, Fatal | Verbose, Debug, Information, Warning, Error, Fatal |
| Structured logging | Weak | Yes, from NLog 4.5 | Yes, the main idea |
| Get a logger | `LogManager.GetLogger(typeof(T))` | `LogManager.GetCurrentClassLogger()` | `Log.ForContext<T>()` or static `Log` |

```mermaid
flowchart LR
    C[Your code: log event] --> F{Level >= minimum?}
    F -->|No| D[Dropped, very cheap]
    F -->|Yes| R[Rules]
    R --> T1[Rolling file]
    R --> T2[SQL Server table]
    R --> T3[Application Insights]
```

## Code you would write at work

**log4net** in an MVC 5 app on .NET Framework 4.x:

```csharp
// AssemblyInfo.cs: read config from web.config and watch it for changes
[assembly: log4net.Config.XmlConfigurator(Watch = true)]

public class PaymentService
{
    private static readonly ILog Log = LogManager.GetLogger(typeof(PaymentService));

    public void Pay(int orderId, decimal amount)
    {
        Log.InfoFormat("Paying order {0}, amount {1}", orderId, amount);
        try { _gateway.Charge(orderId, amount); }
        catch (Exception ex)
        {
            Log.Error($"Payment failed for order {orderId}", ex); // pass ex so the stack trace is logged
            throw;
        }
    }
}
```

**NLog** with a structured message (NLog 4.5 and later):

```csharp
private static readonly Logger Logger = LogManager.GetCurrentClassLogger();

Logger.Info("Order {OrderId} paid by {UserId}", orderId, userId); // names become fields
Logger.Error(ex, "Payment failed for order {OrderId}", orderId);   // exception first
```

**Serilog** set up once at startup, in `Global.asax.cs` for .NET Framework:

```csharp
protected void Application_Start()
{
    Log.Logger = new LoggerConfiguration()
        .MinimumLevel.Information()
        .Enrich.FromLogContext()  // adds properties pushed with LogContext, like a request ID
        .WriteTo.File(@"D:\Logs\orders-.txt", rollingInterval: RollingInterval.Day,
                      retainedFileCountLimit: 30) // keep 30 days, so the disk never fills
        .CreateLogger();
}

protected void Application_End() => Log.CloseAndFlush(); // write buffered events before exit

// Anywhere in the app. Do not build the string yourself; keep {OrderId} as a field.
Log.Information("Order {OrderId} paid in {ElapsedMs} ms", orderId, sw.ElapsedMilliseconds);
```

Log every unhandled error in one place (MVC 5, `Global.asax.cs`):

```csharp
protected void Application_Error()
{
    var ex = Server.GetLastError();
    Log.Error(ex, "Unhandled error on {Url}", Request.RawUrl); // one place catches what others miss
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 2.0 to 4.x | No standard logging abstraction. Teams pick log4net, NLog, Enterprise Library or ELMAH. `System.Diagnostics.Trace` is built in but basic. | "Our 4.6.1 app used log4net with a rolling file appender and ELMAH for unhandled errors." |
| .NET Framework 4.6.1 and later | Can use `netstandard2.0` packages, like Serilog and `Microsoft.Extensions.Logging`. 4.7.2 and later is smoother for these packages. | "We added Serilog for structured logs without moving off .NET Framework." |
| .NET Framework with Azure | Application Insights SDK for ASP.NET (`Microsoft.ApplicationInsights.Web`) collects requests, dependencies and exceptions. | "We sent errors to Application Insights and set alerts there." |
| ASP.NET Core 1.0 to .NET 10 and later | `ILogger<T>` is built in. log4net, NLog and Serilog plug in as providers. OpenTelemetry is the modern standard for logs, traces and metrics. | "In Core we inject `ILogger<T>` and plug Serilog in, so code does not depend on the library." |

## Interview questions

### Q1. Which logging library did you use, and why?

**Say this first:** Our .NET Framework app used log4net, because it was already there and the team knew it. For new work, I prefer Serilog, because it does structured logging. Structured logs let us search by fields like OrderId in Application Insights or Seq.

<details>
<summary>Deeper answer</summary>

All three are mature and fast. Choose by:

- **log4net:** old and stable, XML config, many appenders. Weak on structured data.
- **NLog:** strong config files, many targets, async wrappers. Structured logging since 4.5.
- **Serilog:** structured logging first, rich sinks (Seq, Application Insights, SQL Server, Elasticsearch), config mostly in code.

Whichever you pick, keep it behind one wrapper or `ILogger`. Then you can change the library later without touching every class.

</details>

**Follow-ups:**
- What is Seq?
- Did you ever move from one library to another?

**Avoid saying:** "We used Console.WriteLine." There is no console in IIS.

### Q2. What is structured logging?

**Say this first:** Structured logging keeps values as named fields, not only as text. For example, `Log.Information("Order {OrderId} paid", id)` stores OrderId as its own field. Then you can filter and count by it, like a database column.

<details>
<summary>Deeper answer</summary>

Plain text logs need you to search with text patterns, which is slow and breaks easily. With structure, a query like "all errors for OrderId 5012 in the last hour" is fast. The message template stays the same for every event of that kind. So you can also group by the template and see which error happens most.

The trap is string interpolation. `Log.Information($"Order {id} paid")` makes plain text. The field is lost.

</details>

**Follow-ups:**
- Where do you store structured logs? (Seq, Application Insights, Elasticsearch)
- What is an enricher in Serilog?

**Avoid saying:** "Structured logging means logging JSON to a file." JSON is one format; the idea is named fields.

### Q3. What are log levels, and what do you log at each?

**Say this first:** Levels show how serious an event is. Debug is for developer detail. Information is for normal business events, like "order placed". Warning is for something odd but handled. Error is for a failed operation. Fatal is for when the app cannot go on.

<details>
<summary>Deeper answer</summary>

In production we set the minimum to Information or Warning. During an incident we lower it to Debug for a short time, often by changing config without a restart. log4net with `Watch = true` and NLog with `autoReload="true"` reload config files on change. Keep these settings in a separate file, because editing `web.config` restarts the app. Do not log every loop step at Information level. It fills the disk and hides real problems.

</details>

**Follow-ups:**
- How do you change the level in production without a deploy?
- What is the cost of a Debug log line when Debug is off?

**Avoid saying:** "Log everything at Error level, so we see it." Then nothing stands out.

### Q4. How do you trace one request across many log lines?

**Say this first:** I add a correlation ID to every log line for that request. A module or filter creates it at the start of the request, or reads it from a header. With Serilog, I push it with `LogContext.PushProperty`, so every line gets it.

<details>
<summary>Deeper answer</summary>

```csharp
// In an HTTP module's BeginRequest, or a base controller (Serilog)
var id = Request.Headers["X-Correlation-ID"] ?? Guid.NewGuid().ToString();
using (LogContext.PushProperty("CorrelationId", id))
{
    // every log line written inside this block carries CorrelationId
}
```

`LogContext` flows across `async` and `await`. Pass the same ID to downstream APIs in a header. Then you can follow one user action from Angular through Web API to SQL Server. In log4net, `ThreadContext.Properties` or `LogicalThreadContext.Properties` does a similar job. In Application Insights, the operation ID does this for you.

</details>

**Follow-ups:**
- How would Angular send the correlation ID? (an HTTP interceptor)
- What is distributed tracing?

**Avoid saying:** "Use the thread ID." In async code, one request moves between threads.

### Q5. What should you never write to logs?

**Say this first:** Never log passwords, tokens, full card numbers, Aadhaar or PAN numbers, or full health records. Logs are read by many people and kept for a long time. Mask sensitive values or leave them out.

<details>
<summary>Deeper answer</summary>

Be careful when you log whole objects or request bodies. They often contain secrets. Log IDs instead, like UserId or OrderId. In Serilog, `{@Order}` writes the full object, so only use it for safe types. Indian law, the Digital Personal Data Protection Act, also adds rules about personal data. Your company's security team decides what counts as sensitive.

</details>

**Follow-ups:**
- How would you mask a card number in a log?
- How long should logs be kept?

**Avoid saying:** "Logs are internal, so anything is fine." Leaked logs are a common cause of data breaches.

### Q6. How do you log unhandled exceptions in an MVC 5 or Web API 2 app?

**Say this first:** In MVC 5, I log in `Application_Error` in `Global.asax`, and in a global exception filter. In Web API 2, I add an `IExceptionLogger` to the services. That catches errors that never reach a try-catch.

<details>
<summary>Deeper answer</summary>

- **MVC 5:** `HandleErrorAttribute` only shows an error view. It does not log, so add your own filter or log in `Application_Error`.
- **Web API 2:** `config.Services.Add(typeof(IExceptionLogger), new MyExceptionLogger())`. Use `IExceptionHandler` to shape the error response.
- **ELMAH** is a classic library that records unhandled errors with full details and shows them on a web page. Protect that page.

</details>

**Follow-ups:**
- What is the difference between `IExceptionLogger` and `IExceptionHandler`?
- How does ASP.NET Core do the same? (exception handling middleware)

**Avoid saying:** "Put try-catch in every action." It repeats code and still misses errors.

### Q7. Can logging slow down the app?

**Say this first:** Yes. Writing to files or a database on every request adds time, and disk or network can block threads. To keep it cheap, set a sensible minimum level, use async or buffered writes, and avoid building big strings for lines that are filtered out.

<details>
<summary>Deeper answer</summary>

- NLog has an `AsyncWrapper` target. Serilog has `Serilog.Sinks.Async`. They write on a background thread.
- Async writing can lose the last events if the app crashes. So call `Log.CloseAndFlush()` or `LogManager.Shutdown()` on exit.
- Message templates are cheap when the level is off, because the string is never built. Interpolated strings are built every time.
- Do not write logs straight to the main SQL Server database at high volume. Use a separate store or Application Insights.

</details>

**Follow-ups:**
- How would you find that logging is the bottleneck?
- What is sampling in Application Insights?

**Avoid saying:** "Logging is free." It costs CPU, disk and money in the cloud.

## Mistakes in real projects

1. **Logging `ex.Message` only.** The stack trace is lost. Fix: pass the exception object itself to the logger.
2. **String interpolation in message templates.** Fields are lost, and the string is built even when the level is off. Fix: use `{Name}` placeholders and pass values.
3. **No retention limit.** Log files fill the disk and the site stops. Fix: rolling files with a file count limit, or ship logs to a central store.
4. **App pool identity cannot write to the log folder.** Logging fails without any error. Fix: grant write rights on that folder to `IIS AppPool\PoolName`.
5. **Sensitive data in logs.** Passwords or tokens appear in plain text. Fix: log IDs only, and mask the rest.

## Compare with

| | Logging (log4net, NLog, Serilog) | Monitoring (Application Insights, Azure Monitor) |
| --- | --- | --- |
| What it records | Events your code chooses to write | Requests, dependencies, errors, metrics, and your logs |
| Who decides content | The developer | Mostly automatic, plus your custom events |
| Best for | Detail about one operation | Trends, alerts and dashboards |
| Works together | Yes: a sink or target sends logs to Application Insights | Yes |

## Where I used this

- Which library did your 4.6.1 app use? Where did the logs go: files, SQL Server or Application Insights?
- Tell about a production bug you found from the logs. Which field helped most?
- Did you ever add a correlation ID, or move to structured logging?
- Did logs ever fill the disk or leak something sensitive? What did you change?

## Remember this

- log4net: appenders, XML config. NLog: targets and rules. Serilog: sinks, structured first.
- Use templates with `{Name}`, not string interpolation.
- Always pass the exception object, not only its message.
- Add a correlation ID to follow one request across services.
- Never log passwords, tokens, card numbers, Aadhaar or PAN.
