# Windows services and scheduled jobs

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An insurance app must send policy renewal emails every night at 2 AM. A developer puts a timer inside the web app. It works on some nights but not others. On quiet nights IIS stops the idle app, so the timer never fires. On busy nights, two web servers both send the same emails.

Work that runs on a schedule or all the time should not live inside a web request. It needs its own process. Interviewers ask how you ran background jobs, because almost every business app has them.

## The idea in plain words

Think of the security guard at a housing society gate.

- A **Windows service** is the guard on duty all the time. Nobody has to call him. He starts when the shift starts and keeps watching.
- A **scheduled job** is the cleaner who comes every morning at 7. She does one round and leaves.
- The **register** at the gate is your log. Every round must be written down, so you know if one was missed.

A **Windows service** is a program that runs in the background without a user logged in. Windows starts, stops and restarts it. A **scheduled job** is work that runs at set times, like every night or every 5 minutes.

## How it works

**A Windows service on .NET Framework:**

1. Your class inherits from `ServiceBase` in `System.ServiceProcess`.
2. You override `OnStart` and `OnStop`. The **Service Control Manager (SCM)**, the part of Windows that runs services, calls them.
3. `OnStart` must return fast. Start a timer or a thread there, then return. If it takes too long, by default about 30 seconds, Windows marks the start as failed.
4. You install the service with `sc.exe create`, PowerShell `New-Service`, or `InstallUtil.exe` with an installer class.
5. You choose the **account** it runs as. Options are LocalSystem, LocalService, NetworkService or a domain service account.
6. You set **recovery options**, so Windows restarts the service if it crashes.

**Ways to run scheduled jobs:**

| Option | Where it runs | Good for |
| --- | --- | --- |
| Windows Task Scheduler + console app | The server | Simple nightly jobs on one server |
| Windows service with a timer | The server, all the time | Polling a queue or folder every few minutes |
| SQL Server Agent job | SQL Server | Pure database work: index rebuilds, data cleanup |
| Hangfire | Inside your app or a service; jobs stored in SQL Server | Background jobs with retries and a dashboard |
| Quartz.NET | Inside your app or a service | Complex schedules with cron and calendars |
| Azure Functions timer trigger | Azure | Cloud jobs with no server to manage |
| Azure WebJobs | Azure App Service | Jobs next to an App Service web app |

```mermaid
flowchart LR
    T[Trigger: time or queue message] --> J[Job starts]
    J --> L{Got the lock?}
    L -->|No| X[Skip: another server is running it]
    L -->|Yes| W[Do the work in small batches]
    W --> G[Log result and duration]
    G --> R[Release the lock]
```

## Code you would write at work

A Windows service on .NET Framework 4.x that runs a job every 5 minutes:

```csharp
public class InvoiceService : ServiceBase
{
    private System.Timers.Timer _timer;
    private int _busy; // 0 = idle, 1 = running

    public InvoiceService() { ServiceName = "InvoiceService"; }

    protected override void OnStart(string[] args)
    {
        // Return fast. Real work happens on the timer thread.
        _timer = new System.Timers.Timer(TimeSpan.FromMinutes(5).TotalMilliseconds);
        _timer.Elapsed += (s, e) => RunOnce();
        _timer.Start();
    }

    private void RunOnce()
    {
        if (Interlocked.Exchange(ref _busy, 1) == 1) return; // last run still going: skip
        try { new InvoiceJob().Process(); }
        catch (Exception ex) { Log.Error(ex, "Invoice job failed"); } // Timers.Timer hides errors silently, so log here
        finally { Interlocked.Exchange(ref _busy, 0); }
    }

    protected override void OnStop() { _timer?.Stop(); _timer?.Dispose(); }
}
// Program.cs: ServiceBase.Run(new InvoiceService());
```

Install it and make Windows restart it after a crash (the space after each `=` is required by `sc.exe`):

```text
sc.exe create InvoiceService binPath= "C:\Services\Invoice\InvoiceService.exe" start= auto
sc.exe failure InvoiceService reset= 86400 actions= restart/60000
```

The same job as a modern Worker Service (.NET 8 and later, package `Microsoft.Extensions.Hosting.WindowsServices`):

```csharp
var builder = Host.CreateApplicationBuilder(args);
builder.Services.AddWindowsService(o => o.ServiceName = "InvoiceService");
builder.Services.AddHostedService<InvoiceWorker>();
builder.Build().Run();

public class InvoiceWorker(ILogger<InvoiceWorker> logger) : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromMinutes(5)); // waits for each run to end, so no overlap
        while (await timer.WaitForNextTickAsync(stoppingToken))
        {
            try { await new InvoiceJob().ProcessAsync(stoppingToken); }
            catch (Exception ex) { logger.LogError(ex, "Invoice run failed"); } // keep the loop alive
        }
    }
}
```

Make sure only one server runs a job, with a SQL Server application lock:

```sql
DECLARE @result int;
EXEC @result = sp_getapplock @Resource = 'NightlyInvoices', @LockMode = 'Exclusive',
                             @LockOwner = 'Session', @LockTimeout = 0;  -- do not wait
IF @result < 0 RETURN;  -- another server holds the lock, so skip this run
-- ... do the work ...
EXEC sp_releaseapplock @Resource = 'NightlyInvoices', @LockOwner = 'Session';
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 2.0 to 4.8 | `ServiceBase`, installer classes and `InstallUtil.exe`. Libraries like Topshelf made services easier to write and debug. | "Our services used ServiceBase with a timer, installed with sc.exe." |
| .NET Framework 4.5.2 to 4.8 | `HostingEnvironment.QueueBackgroundWorkItem` runs short background work inside ASP.NET. IIS waits a short time for it at shutdown. | "We used QueueBackgroundWorkItem only for short fire-and-forget work, never for scheduled jobs." |
| .NET Core 3.0 to .NET 7 | Worker Service template with `BackgroundService`. `UseWindowsService()` on the host builder turns it into a Windows service. | "The Worker Service template replaced ServiceBase for new services." |
| .NET 6 and later | `PeriodicTimer` for async loops. An unhandled exception in a `BackgroundService` stops the host by default. | "Since .NET 6, one unhandled exception in a worker stops the whole app, so we catch inside the loop." |
| .NET 8 to .NET 10 and later | `Host.CreateApplicationBuilder` with `AddWindowsService`. Azure Functions isolated worker for cloud timer jobs. | "In Azure we would use a Functions timer trigger instead of a VM service." |

## Interview questions

### Q1. What is a Windows service, and how is it different from a console app?

**Say this first:** A Windows service runs in the background with no user logged in. Windows starts it at boot, stops it and can restart it after a crash. A console app runs only while someone or something starts it, and it ends when its work is done.

<details>
<summary>Deeper answer</summary>

A service has no window and no console. It runs under a service account. The SCM talks to it through `OnStart`, `OnStop`, `OnPause` and `OnContinue`. Its working directory is `C:\Windows\System32`, not your app folder. So relative file paths break. Use `AppDomain.CurrentDomain.BaseDirectory` to build paths. To debug, many teams run the same code as a console app when `Environment.UserInteractive` is true.

</details>

**Follow-ups:**
- How do you debug a Windows service?
- Which account should a service run as?

**Avoid saying:** "A service is a console app that never closes." It has a different lifecycle and is managed by Windows.

### Q2. Why should you not run scheduled jobs inside an IIS web app?

**Say this first:** IIS can stop or recycle the app at any time: on idle time-out, on a schedule or after a config change. Then the timer dies with it. With many web servers, every server runs the job, so it runs many times.

<details>
<summary>Deeper answer</summary>

You can reduce the risk with `AlwaysRunning` and a recycle at a fixed time. But it is still fragile. Hangfire can run inside a web app, because it stores jobs in SQL Server and picks up missed ones on start. Its docs still suggest keeping the app always running, or running the Hangfire server in a separate service. For true schedules, use a Windows service, Task Scheduler, an Azure Function or a WebJob.

</details>

**Follow-ups:**
- What is `QueueBackgroundWorkItem` for?
- How does Hangfire avoid running the same job twice?

**Avoid saying:** "A static timer in Global.asax is fine." It stops when the app pool stops.

### Q3. How do you stop a job from running twice at the same time?

**Say this first:** On one server, I skip the run if the last one is still going, using a flag with `Interlocked` or `PeriodicTimer`. Across many servers, I take a lock in SQL Server with `sp_getapplock`. Only the server that gets the lock runs the job.

<details>
<summary>Deeper answer</summary>

Also make the job **idempotent**. Idempotent means running it twice gives the same result as running it once. For example, mark each email as sent in the database, and pick only unsent rows. Then a retry or a double run sends nothing twice. Hangfire and Quartz.NET with a shared database store also handle this for you.

</details>

**Follow-ups:**
- What does idempotent mean in a payment job?
- How would you do this with Azure Functions? (a singleton lock is built into timer triggers)

**Avoid saying:** "Just run it on one server." That server becomes a single point of failure.

### Q4. Have you used Hangfire or Quartz.NET? How do they differ?

**Say this first:** Hangfire is for background jobs with retries. It stores jobs in SQL Server and has a dashboard to see failed jobs. Quartz.NET is a scheduler with strong cron and calendar rules. I pick Hangfire when I need retries and visibility, and Quartz when schedules are complex.

<details>
<summary>Deeper answer</summary>

Hangfire job types: fire-and-forget, delayed, recurring and continuations. A recurring job looks like this:

```csharp
// .NET Framework with OWIN or ASP.NET Core; jobs are stored in SQL Server
RecurringJob.AddOrUpdate<IRenewalService>("renewal-emails", s => s.SendDue(), Cron.Daily(2));
```

Hangfire retries a failed job automatically several times by default. Quartz.NET uses jobs, triggers and a scheduler. Its cron format has a seconds field. Both need a shared database store to run on many servers safely.

</details>

**Follow-ups:**
- What happens to a Hangfire job if the server restarts in the middle?
- What time zone does a recurring job use?

**Avoid saying:** "Hangfire is a Windows service." It is a library that runs inside your process.

### Q5. How would you run the same nightly job on Azure?

**Say this first:** I would use an Azure Functions timer trigger. It uses a six-field cron expression that includes seconds. There is no server to patch, and it scales on its own.

<details>
<summary>Deeper answer</summary>

```csharp
// Azure Functions isolated worker model (.NET 8 and later)
[Function("NightlyRenewals")]
public async Task Run([TimerTrigger("0 30 20 * * *")] TimerInfo timer) // 20:30 UTC = 2:00 AM IST
{
    await _renewals.SendDueAsync();
}
```

Timer triggers use UTC by default. India is UTC+5:30, so 2 AM IST is 20:30 UTC on the day before. Some hosting plans let you set a time zone with an app setting. Check the docs for your plan. Long jobs may hit the plan's time limit on the Consumption plan. Then use a Premium plan, a WebJob or Azure Container Apps jobs.

</details>

**Follow-ups:**
- What is the difference between a WebJob and an Azure Function?
- How would you alert when the job fails? (Application Insights alerts)

**Avoid saying:** "Write `0 2 * * *` like Linux cron." Azure Functions needs six fields, with seconds first.

### Q6. What is the Worker Service template in modern .NET?

**Say this first:** It is a project template for long-running background apps. You write a class that inherits `BackgroundService` and put the loop in `ExecuteAsync`. With one extra package, the same app runs as a Windows service or a Linux systemd service.

<details>
<summary>Deeper answer</summary>

It uses the same host as ASP.NET Core. So you get dependency injection, `ILogger`, configuration from `appsettings.json` and graceful shutdown through the `CancellationToken`. Scoped services like `DbContext` need a scope per run. Create it with `IServiceScopeFactory`, because the worker itself is a singleton.

</details>

**Follow-ups:**
- Why can you not inject `DbContext` straight into a `BackgroundService`?
- What happens on an unhandled exception in `ExecuteAsync`?

**Avoid saying:** "BackgroundService runs a new thread for each tick." It runs your one loop; you decide the timing.

### Q7. Which account should a Windows service run as?

**Say this first:** The account with the least rights the job needs. I avoid LocalSystem because it has full control of the machine. For SQL Server or file shares on other machines, I use a domain service account or a group managed service account.

<details>
<summary>Deeper answer</summary>

- **LocalSystem:** full rights on the machine. Avoid.
- **LocalService:** low rights; shows as anonymous on the network.
- **NetworkService:** low rights; uses the computer account on the network.
- **Domain account or gMSA:** best for access to SQL Server and shares. A **gMSA** (group managed service account) is a domain account whose password Windows changes for you.

</details>

**Follow-ups:**
- How does the service log in to SQL Server with Windows authentication?
- Where do you keep the service's secrets?

**Avoid saying:** "LocalSystem, so we never get access errors." That is a security risk.

## Mistakes in real projects

1. **Long work in `OnStart`.** The service fails to start after 30 seconds. Fix: start a timer or task, then return.
2. **Relative file paths.** The service looks in `C:\Windows\System32`. Fix: build paths from `AppDomain.CurrentDomain.BaseDirectory`.
3. **Overlapping runs.** A slow run starts again before the last one ends. Fix: a busy flag, `PeriodicTimer` or a database lock.
4. **Swallowed errors.** `System.Timers.Timer` hides exceptions, so the job fails quietly for weeks. Fix: catch, log and alert on every run.
5. **Wrong time zone.** The job runs at 2 AM UTC, which is 7:30 AM IST. Fix: write schedules in UTC on purpose, and comment the IST time.

## Compare with

| | Windows service | Scheduled task (Task Scheduler) |
| --- | --- | --- |
| Runs | All the time | At set times, then exits |
| Code | `ServiceBase` or Worker Service | A normal console app |
| Best for | Polling queues, watching folders | One nightly or hourly job |
| Restart on crash | Recovery options in the service | Retry settings in the task |
| Debugging | Harder; run as console to debug | Easy; run the exe by hand |

## Where I used this

- What background jobs did your project have? Where did each one run?
- Did a job ever run twice or not run at all? How did you find and fix it?
- Did you use Hangfire, Quartz.NET, SQL Server Agent or Task Scheduler? Why that one?
- If you moved a job to Azure, what did you choose and why?

## Remember this

- Do not run schedules inside IIS; the app pool can stop at any time.
- `OnStart` must return fast; work goes on a timer or a task.
- Stop double runs: busy flag on one server, `sp_getapplock` across servers, and idempotent jobs.
- Modern .NET: Worker Service with `BackgroundService`, turned into a Windows service with one package.
- Azure: Functions timer trigger with six-field cron in UTC.
