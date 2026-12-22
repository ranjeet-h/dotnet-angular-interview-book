# Background work: BackgroundService, Hangfire, queues

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A user clicks "Export report". Building the Excel file takes two minutes. The HTTP request times out, and the user clicks again. Now two reports run, and the server slows down for everyone.

Other jobs have no user at all. Send reminder emails every morning at 8. Clean old rows from SQL Server every night. Retry failed payment webhooks.

These jobs must run outside the request. They must survive restarts, run on time, and not run twice by mistake. Interviewers ask which tool you pick and why.

## The idea in plain words

Think of a restaurant.

- The waiter takes your order and gives you a token number at once. That is the API returning `202 Accepted` with a job id.
- The order slip goes on the kitchen rail. That is a **queue**.
- The cooks take slips from the rail one by one. They are **workers**.
- If the order is written in a register, a new shift can continue after a power cut. That is a **persistent** (durable) queue, like Hangfire on SQL Server or Azure Service Bus.
- If the slip is only in the waiter's head, it is lost when he goes home. That is an **in-memory** queue.

**Background work** means running a task outside the HTTP request, so the user does not wait and the request does not time out.

## How it works

ASP.NET Core gives you **hosted services**. A hosted service is a class that starts with the app and stops with it.

1. You write a class that extends `BackgroundService` and override `ExecuteAsync(CancellationToken stoppingToken)`.
2. You register it with `AddHostedService<T>()`. The host creates it once, as a singleton.
3. When the app starts, the host calls `ExecuteAsync`. Your loop runs until `stoppingToken` is cancelled.
4. On shutdown, the host cancels the token and waits a set time, the **shutdown timeout**, for your code to finish.
5. A hosted service is a singleton, so it must not take a scoped service like `DbContext` in its constructor. It creates a **scope** for each unit of work instead.

The options, from simple to strong:

| Option | Survives restart? | Runs on many servers? | Good for |
| --- | --- | --- | --- |
| `BackgroundService` with a timer | No state to lose | Runs on every instance | Small periodic tasks |
| `BackgroundService` + `Channel<T>` | No, jobs in memory are lost | Each server has its own queue | Quick fire-and-forget work |
| Hangfire | Yes, jobs stored in SQL Server | Yes, servers share the job table | Scheduled, delayed and retried jobs |
| Azure Service Bus + worker | Yes | Yes, many consumers | High volume, many services |
| Azure Functions | Yes, with triggers | Scales out by itself | Timers and queue triggers without a server |

```mermaid
flowchart LR
    A[Angular: Export report] --> API[POST /reports]
    API -->|save job, return 202 + jobId| Q[(Queue: Hangfire table or Service Bus)]
    Q --> W1[Worker 1]
    Q --> W2[Worker 2]
    W1 --> DB[(SQL Server)]
    W1 --> B[Azure Blob: report.xlsx]
    A -->|poll GET /reports/jobId or SignalR| API
```

## Code you would write at work

A periodic job with `BackgroundService` and `PeriodicTimer` (.NET 6 and later):

```csharp
public class CleanupWorker(IServiceScopeFactory scopeFactory, ILogger<CleanupWorker> logger)
    : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromHours(1));
        while (await timer.WaitForNextTickAsync(stoppingToken))
        {
            try
            {
                using var scope = scopeFactory.CreateScope(); // fresh DbContext each run
                var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
                var cutoff = DateTime.UtcNow.AddDays(-30);
                await db.AuditLogs.Where(a => a.CreatedAt < cutoff)
                    .ExecuteDeleteAsync(stoppingToken); // EF Core 7 and later
            }
            catch (Exception ex) when (ex is not OperationCanceledException)
            {
                logger.LogError(ex, "Cleanup failed"); // log and keep the loop alive
            }
        }
    }
}
// Program.cs: builder.Services.AddHostedService<CleanupWorker>();
```

An in-memory queue with `Channel<T>` (.NET Core 3.0 and later):

```csharp
public class EmailQueue
{
    private readonly Channel<EmailJob> _channel =
        Channel.CreateBounded<EmailJob>(1000); // bounded: writers wait if 1000 jobs are waiting

    public ValueTask EnqueueAsync(EmailJob job, CancellationToken ct) =>
        _channel.Writer.WriteAsync(job, ct);

    public IAsyncEnumerable<EmailJob> ReadAllAsync(CancellationToken ct) =>
        _channel.Reader.ReadAllAsync(ct);
}

public class EmailWorker(EmailQueue queue, IServiceScopeFactory scopes) : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        await foreach (var job in queue.ReadAllAsync(stoppingToken))
        {
            using var scope = scopes.CreateScope();
            await scope.ServiceProvider.GetRequiredService<IEmailSender>().SendAsync(job);
        }
    }
}
// Program.cs: AddSingleton<EmailQueue>() and AddHostedService<EmailWorker>()
```

Hangfire with SQL Server storage (packages `Hangfire.AspNetCore` and `Hangfire.SqlServer`):

```csharp
builder.Services.AddHangfire(c => c.UseSqlServerStorage(
    builder.Configuration.GetConnectionString("Default"))); // creates its own tables
builder.Services.AddHangfireServer(); // the worker that picks up jobs

var app = builder.Build();
app.UseHangfireDashboard("/jobs", new DashboardOptions
{
    Authorization = [new AdminOnlyDashboardFilter()] // dashboard is local-only by default
});

// Anywhere in your code (inject IBackgroundJobClient or use the static API):
BackgroundJob.Enqueue<IReportService>(s => s.BuildAsync(reportId));       // run soon
BackgroundJob.Schedule<IEmailSender>(s => s.SendReminderAsync(userId),
    TimeSpan.FromDays(1));                                                  // run later
RecurringJob.AddOrUpdate<IReminderService>("daily-reminders",
    s => s.SendAllAsync(), Cron.Daily(8));                                  // every day at 8:00
```

Hangfire saves the method name and its arguments, not the object. So pass small values like ids, not big objects. Recurring jobs use UTC by default. Hangfire also works on .NET Framework 4.x with OWIN.

Sending and receiving with Azure Service Bus (package `Azure.Messaging.ServiceBus`):

```csharp
// Producer, in the API
await using var sender = client.CreateSender("report-requests");
await sender.SendMessageAsync(new ServiceBusMessage(JsonSerializer.Serialize(request)));

// Consumer, in a worker service
var processor = client.CreateProcessor("report-requests",
    new ServiceBusProcessorOptions { AutoCompleteMessages = false }); // we complete it ourselves
processor.ProcessMessageAsync += async args =>
{
    var request = JsonSerializer.Deserialize<ReportRequest>(args.Message.Body.ToString());
    await BuildReportAsync(request!);
    await args.CompleteMessageAsync(args.Message); // only now is it removed from the queue
};
processor.ProcessErrorAsync += args => { /* log args.Exception */ return Task.CompletedTask; };
await processor.StartProcessingAsync();
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | Windows Services, console apps run by Windows Task Scheduler, Hangfire or Quartz.NET with OWIN. `HostingEnvironment.QueueBackgroundWorkItem` (4.5.2 and later) for short in-process work under IIS. | "Our .NET Framework jobs ran as a Windows Service, plus Hangfire for scheduled emails." |
| ASP.NET Core 2.0 | `IHostedService` with `StartAsync` and `StopAsync`. | "Core added hosted services, so background work became part of the host." |
| ASP.NET Core 2.1 and later | `BackgroundService` base class with `ExecuteAsync`. Generic Host. | "BackgroundService gives a simple loop with a stopping token." |
| .NET Core 3.0 and later | Worker Service template (`dotnet new worker`). `UseWindowsService()` and `UseSystemd()` to run as a Windows Service or Linux service. | "We moved Windows Services to the worker template." |
| .NET 6 | `PeriodicTimer`. An unhandled exception in `ExecuteAsync` now stops the host by default. Before, it failed silently. Default shutdown timeout became 30 seconds. | "Since .NET 6, a crashing BackgroundService stops the app, so we catch and log inside the loop." |
| .NET 8 and later | `IHostedLifecycleService` adds hooks such as `StartingAsync` and `StoppedAsync`. Options to start and stop hosted services in parallel. | "In .NET 8 we got more lifecycle hooks for hosted services." |

## Interview questions

### Q1. How do you run background tasks in ASP.NET Core?

**Say this first:** I write a class that extends `BackgroundService`, override `ExecuteAsync`, and register it with `AddHostedService`. It runs with the app and stops when the app stops. For jobs that must survive restarts, or need scheduling and retries, I use Hangfire or a queue like Azure Service Bus.

<details>
<summary>Deeper answer</summary>

`BackgroundService` implements `IHostedService`. The host calls `StartAsync`, which starts `ExecuteAsync`, and calls `StopAsync` on shutdown. That cancels the `stoppingToken`. Inside, use a loop with `PeriodicTimer` or read from a queue. Always pass the token to async calls, so shutdown is fast.

For a separate process, use the Worker Service template. It is the same host without the web server.

</details>

**Follow-ups:**
- What is the difference between `IHostedService` and `BackgroundService`?
- Where would you host a worker on Azure? (App Service WebJob, a container, or Azure Functions.)

**Avoid saying:** "I use `Task.Run` in the controller and return." The task is not tracked and is lost on restart.

### Q2. How do you use DbContext inside a BackgroundService?

**Say this first:** A hosted service is a singleton, and `DbContext` is scoped. So I inject `IServiceScopeFactory`, and for each unit of work I create a scope and get the `DbContext` from it. The scope is disposed at the end, so the context does not grow forever.

<details>
<summary>Deeper answer</summary>

If you inject `DbContext` in the constructor, the app fails at startup with a scope error in Development. Or worse, one context lives forever, tracks every entity and breaks under parallel use. Another choice is `IDbContextFactory<AppDbContext>` with `AddDbContextFactory`, then `await using var db = await factory.CreateDbContextAsync()`. See [Dependency injection](dependency-injection.md) for captive dependencies.

</details>

**Follow-ups:**
- What is a captive dependency?
- Why one scope per job and not one per worker?

**Avoid saying:** "Register the DbContext as singleton." It is not thread-safe.

### Q3. What happens if ExecuteAsync throws an exception?

**Say this first:** Since .NET 6, an unhandled exception in `ExecuteAsync` stops the whole host by default, and it is logged. Before .NET 6, the service stopped silently and the app kept running without it. So I catch and log exceptions inside the loop, so one bad run does not kill the worker.

<details>
<summary>Deeper answer</summary>

The setting is `HostOptions.BackgroundServiceExceptionBehavior`. It is `StopHost` by default; `Ignore` gives the old behaviour. Catch exceptions per item or per run, log them, and continue. Do not catch `OperationCanceledException` during shutdown as an error. It is the normal way the loop ends.

</details>

**Follow-ups:**
- How do you know a worker stopped working? (Health check or a heartbeat metric.)
- How do you add retries? (Polly, or Hangfire's automatic retry.)

**Avoid saying:** "Exceptions in background services are ignored." Not since .NET 6.

### Q4. BackgroundService, Hangfire or a message queue: how do you choose?

**Say this first:** For a small periodic task where losing one run is fine, `BackgroundService`. For jobs that must survive restarts, run on a schedule, retry, and have a dashboard, Hangfire with SQL Server. For high volume, or work shared between services, Azure Service Bus with separate workers.

<details>
<summary>Deeper answer</summary>

Questions I ask:

- Can I lose a job on restart? If not, I need persistent storage.
- Does the app run on several instances? A plain timer runs on each one, so the job runs three times. Hangfire uses SQL Server locks, so only one server takes each job.
- Do I need a schedule (cron), delays or retries? Hangfire or Quartz.NET.
- Do other services produce or consume the work? Then use a queue, like Service Bus.
- Do I want no server to manage? Azure Functions with a timer or Service Bus trigger.

</details>

**Follow-ups:**
- Your timer job runs on three App Service instances. How do you make it run once?
- What is Quartz.NET, and when is it better than Hangfire?

**Avoid saying:** "Hangfire for everything." It adds SQL Server load and is not built for very high message volume.

### Q5. What is Hangfire, and how does it work?

**Say this first:** Hangfire is a library for background jobs in .NET. It stores jobs in SQL Server or Redis, so they survive restarts. It supports fire-and-forget, delayed and recurring jobs with cron, and retries failed jobs automatically. It has a dashboard to see and retry jobs.

<details>
<summary>Deeper answer</summary>

When you call `BackgroundJob.Enqueue(...)`, Hangfire saves the method and arguments as JSON in its tables. A Hangfire server, inside your app or a separate process, polls the storage, picks a job, and runs it. Several servers can share the same storage.

A failed job is retried 10 times by default, with growing delays. Change it with `[AutomaticRetry(Attempts = 3)]`. Jobs can run more than once, for example after a crash mid-job. So make them **idempotent**: running twice gives the same result as running once.

The dashboard is open only for local requests by default. For remote access, add an authorization filter.

</details>

**Follow-ups:**
- Why should job arguments be small?
- How do you protect the Hangfire dashboard?

**Avoid saying:** "Hangfire runs each job exactly once." It promises at least once, so design for repeats.

### Q6. Why is fire-and-forget with Task.Run risky in a web app?

**Say this first:** The work is not tracked by the host. If the app restarts, recycles or scales down, the work is lost with no error. Exceptions are not observed, so failures are silent. And it may use a scoped service, like `DbContext`, after the request has disposed it.

<details>
<summary>Deeper answer</summary>

A common bug:

```csharp
[HttpPost]
public IActionResult Register(UserDto dto)
{
    _ = Task.Run(() => _emailService.SendWelcomeAsync(dto.Email)); // risky
    return Ok();
}
```

If `_emailService` uses the request's `DbContext`, it fails after the request ends with "Cannot access a disposed object". Fix: write the job to a `Channel<T>` read by a `BackgroundService`, or to Hangfire or Service Bus.

</details>

**Follow-ups:**
- What does `HostingEnvironment.QueueBackgroundWorkItem` do in .NET Framework?
- How would you return a job id to the client?

**Avoid saying:** "Task.Run is fine because it runs on another thread." The thread is not the problem; tracking is.

### Q7. How does the API tell the Angular app that a long job is done?

**Say this first:** The API returns `202 Accepted` with a job id at once. The Angular app then polls `GET /jobs/{id}` every few seconds, or listens on SignalR. When the worker finishes, it updates the job status, and the app shows a download link.

<details>
<summary>Deeper answer</summary>

Store the job status in SQL Server: `Queued`, `Running`, `Done` or `Failed`, plus a result URL. For files, the worker uploads to Azure Blob Storage and saves a short-lived SAS link. Polling is simple and works everywhere. **SignalR** pushes the update with no polling, which is better for many users. In Angular, polling is easy with RxJS: `timer(0, 3000)` plus `switchMap` to the status call, and `takeWhile` until done.

</details>

**Follow-ups:**
- Why `202` and not `200`?
- How would you stop polling when the user leaves the page?

**Avoid saying:** "We increase the HTTP timeout to 10 minutes." Gateways and browsers will still cut it, and users click again.

### Q8. What happens to background jobs on shutdown or in IIS?

**Say this first:** On shutdown, the host cancels the stopping token and waits for the shutdown timeout, 30 seconds by default since .NET 6. Work still running after that is cut off. In IIS, the app pool can recycle or stop when idle, so background work stops too. For reliable jobs, I use durable storage and keep the process alive.

<details>
<summary>Deeper answer</summary>

- Increase `HostOptions.ShutdownTimeout` if jobs need more time to finish cleanly.
- In IIS, set the app pool **Start Mode** to `AlwaysRunning` and **Idle Time-out** to 0, and turn on Application Initialization.
- On Azure App Service, turn on **Always On**, or the app unloads when idle.
- With durable queues, an unfinished message is not completed. So it comes back and another worker processes it.

</details>

**Follow-ups:**
- What does Always On do in Azure App Service?
- How does Service Bus handle a worker that crashes mid-message? (The lock expires and the message is delivered again.)

**Avoid saying:** "Background services run forever in IIS." IIS recycles app pools.

## Mistakes in real projects

1. **Injecting `DbContext` into a hosted service.** Captive dependency and thread errors. Fix: `IServiceScopeFactory` or `IDbContextFactory`.
2. **A timer job on a scaled-out app.** Three instances send three copies of each email. Fix: Hangfire, a distributed lock, or a single worker process.
3. **No `try`/`catch` in the loop.** One bad record stops the worker, or the whole app since .NET 6. Fix: catch, log and continue per item.
4. **Jobs that are not idempotent.** A retry charges a customer twice. Fix: check a "processed" flag or use an idempotency key before acting.
5. **Hangfire dashboard open to everyone.** Anyone can see and trigger jobs. Fix: add an authorization filter for admins.

## Compare with

| | BackgroundService | Hangfire | Azure Service Bus |
| --- | --- | --- | --- |
| What it is | Built-in hosted service | Job library with storage | Cloud message broker |
| Where jobs live | In memory | SQL Server or Redis | Azure |
| Survives restart | No | Yes | Yes |
| Scheduling and retries | Write it yourself | Built in, with dashboard | Retries and dead-letter queue; scheduled messages |
| Best for | Simple periodic work | Business jobs in one app | Many services, high volume |

## Where I used this

- How did your .NET Framework project run nightly jobs? Windows Service, Task Scheduler, Hangfire or SQL Server Agent?
- Name one long task you moved out of the HTTP request. What tool did you pick, and why?
- Did a background job ever run twice or get lost? What was the fix?
- Did you use Azure Service Bus, Storage Queues or Azure Functions? For what?

## Remember this

- `BackgroundService` + `AddHostedService` for work that runs with the app.
- Hosted services are singletons. Create a scope for `DbContext`.
- Catch and log inside the loop. Since .NET 6, an unhandled exception stops the host.
- Need retries, schedules and restart safety? Hangfire. Need volume and many services? Service Bus.
- Jobs can run twice, so make them idempotent. Never use bare `Task.Run` in a controller.
