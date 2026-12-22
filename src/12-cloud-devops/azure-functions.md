# Azure Functions

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A user uploads a photo, and you must make a small copy of it. This happens 50 times on one day and 50,000 times on another. A server that waits all day for photos wastes money. A small server also falls over on the busy day.

You want code that wakes up when a photo comes, does its job, and goes away. Azure Functions gives you that.

## The idea in plain words

Think of an auto-rickshaw with a meter. You do not buy it and park it at home. You call it when you need it. You pay for the ride. When many people need a ride, many autos come.

- The ride is one run of your function.
- The person who waves is the **trigger**.
- The meter is the pay-per-use bill.
- If no auto is near, you wait a little. That wait is the **cold start**.

**Azure Functions** is a service that runs a small piece of code when an event happens. Azure adds and removes the machines for you.

This style is called **serverless**. Servers still exist, but you do not manage them.

## How it works

1. **An event happens.** A message lands in a queue, a timer fires, or an HTTP request comes in.
2. **The trigger starts your function.** Every function has exactly one trigger.
3. **Bindings bring data in and send data out.** A **binding** is a ready connection to a service. It saves you from writing client code.
4. **Your code runs.** It should be short and keep no state in memory.
5. **The platform scales.** It adds more instances if many events wait. On some plans it goes down to zero when nothing happens.

```mermaid
flowchart LR
    Q[Service Bus queue] -->|trigger| F[Function: ProcessOrder]
    T[Timer] -->|trigger| G[Function: NightlyReport]
    F -->|output| B[(Blob Storage)]
    F --> S[(Azure SQL)]
    G --> S
```

A **function app** is the unit you deploy. It can hold many functions. They scale, deploy and share settings together.

The hosting plan decides the cost, the speed and the time limit:

| Plan | How you pay | Cold start | Longest run |
| --- | --- | --- | --- |
| Flex Consumption | Per use, with optional always-ready instances | Low if you keep instances ready | No fixed upper limit (default 30 minutes) |
| Consumption (older) | Per run and memory used | Yes | 10 minutes (default 5) |
| Premium | For warm instances, all the time | No, instances stay warm | No fixed upper limit (default 30 minutes) |
| Dedicated (App Service plan) | For the plan | No, with Always On | No fixed upper limit (default 30 minutes) |

An HTTP function must reply in about 230 seconds on every plan. The Azure load balancer sets this limit.

## Code you would write at work

A function app in the **isolated worker model**. In this model your code runs in its own process, away from the Functions host:

```csharp
// Program.cs, .NET 8 and later, isolated worker
var builder = FunctionsApplication.CreateBuilder(args);
builder.ConfigureFunctionsWebApplication();          // allows HttpRequest and IActionResult

builder.Services.AddDbContext<ShopDbContext>(o =>
    o.UseSqlServer(builder.Configuration["ShopDb"])); // same DI as ASP.NET Core

builder.Build().Run();
```

A function that handles one order message:

```csharp
public class ProcessOrder(ShopDbContext db, ILogger<ProcessOrder> logger)
{
    [Function(nameof(ProcessOrder))]
    public async Task Run(
        [ServiceBusTrigger("orders", Connection = "ServiceBusConnection")] OrderPlaced message,
        CancellationToken cancellationToken)
    {
        // The same message can arrive twice, so check first.
        var done = await db.Invoices.AnyAsync(i => i.OrderId == message.OrderId, cancellationToken);
        if (done)
        {
            logger.LogInformation("Order {OrderId} already handled", message.OrderId);
            return;
        }

        db.Invoices.Add(new Invoice { OrderId = message.OrderId, Amount = message.Amount });
        await db.SaveChangesAsync(cancellationToken); // an error here makes Service Bus retry
    }
}
```

Two messages can still pass the check at the same moment. So add a unique index on `OrderId` in the database too.

A timer function. The schedule has six parts, and the first part is seconds:

```csharp
public class NightlyReport(ILogger<NightlyReport> logger)
{
    // second minute hour day month weekday. This is 20:30 UTC, which is 2:00 AM in India.
    [Function(nameof(NightlyReport))]
    public void Run([TimerTrigger("0 30 20 * * *")] TimerInfo timer)
        => logger.LogInformation("Report started, late: {Late}", timer.IsPastDue);
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| Before Functions (.NET Framework) | Teams used Windows services, Task Scheduler, or WebJobs inside App Service. | "We ran nightly jobs as a Windows service. Today I would use a timer function." |
| Functions runtime 1.x | Ran on .NET Framework. Its support ended in September 2026. | "Version 1 was for .NET Framework. It must move to version 4." |
| Runtime 4.x, in-process model | Your code ran inside the host process, so it had to use the host's .NET version. Attribute: `[FunctionName]`. Support ended on 10 November 2026. | "In-process is out of support, so we move to isolated." |
| Runtime 4.x, isolated worker model | Your code runs in its own process. Attribute: `[Function]`. Works with .NET 8, .NET 10 and .NET Framework 4.8. | "Isolated is the model for all new work. We control DI, middleware and the .NET version." |

## Interview questions

### Q1. What is Azure Functions, and when would you use it?

**Say this first:** It runs small pieces of code when an event happens, without me managing servers. I use it for queue processing, scheduled jobs, file processing and small webhooks. For a full API with steady traffic, I prefer App Service.

<details>
<summary>Deeper answer</summary>

Good fits have short work, uneven load, and a clear event. Poor fits need fast replies every time, long CPU work, or a lot of shared state. Cost also matters. With heavy load all day, a fixed plan can be cheaper than paying per run.

</details>

**Follow-ups:**
- What is the difference between Functions and WebJobs?
- When would you choose Logic Apps? (for low-code flows with ready connectors)

**Avoid saying:** "Serverless means there is no server." There is one. You do not manage it.

### Q2. What is the difference between a trigger and a binding?

**Say this first:** A trigger starts the function, and each function has exactly one. A binding connects to data, either as input or output. A function can have many bindings, or none.

<details>
<summary>Deeper answer</summary>

Common triggers are HTTP, Timer, Service Bus, Queue Storage, Blob, Event Grid, Event Hubs and Cosmos DB. An output binding can write a return value to a queue or a blob with no client code. For anything complex, inject the SDK client instead. You then get better control over errors and settings.

</details>

**Follow-ups:**
- Can a function have two triggers? (No. Write two functions that call one shared class.)
- Where do connection strings go?

**Avoid saying:** "Bindings are required." They are optional.

### Q3. What is a cold start, and how do you reduce it?

**Say this first:** On a pay-per-use plan, Azure removes idle instances. The next event must wait while a new instance starts and loads the app. I use the Premium plan or always-ready instances in Flex Consumption when that wait is a problem.

<details>
<summary>Deeper answer</summary>

Other ways to help:

- Keep the app small, with fewer packages.
- Do little work at start-up. Load data only when needed.
- Reuse clients as singletons.
- Use a ReadyToRun build, which compiles code ahead of time.

A queue job rarely cares about a few extra seconds. A payment API does.

</details>

**Follow-ups:**
- Is a timer that calls the function every five minutes a good fix?
- Which plans have no cold start?

**Avoid saying:** "Functions are always slow." Only the first call on a new instance is slow.

### Q4. What is the difference between the in-process and isolated worker models?

**Say this first:** In-process code ran inside the Functions host, so it was tied to the host's .NET version. Isolated code runs in its own process with its own .NET version. In-process support ended in November 2026, so new work uses isolated.

<details>
<summary>Deeper answer</summary>

Isolated gives a normal `Program.cs`, normal DI and middleware. There are fewer version clashes with the host. The move changes these things:

- `[FunctionName]` becomes `[Function]`.
- `Microsoft.Azure.WebJobs.*` packages become `Microsoft.Azure.Functions.Worker.*` packages.
- `ILogger` comes from the constructor, not a method parameter.
- The setting `FUNCTIONS_WORKER_RUNTIME` changes from `dotnet` to `dotnet-isolated`.

</details>

**Follow-ups:**
- How do you add middleware in the isolated model?
- Can a .NET Framework 4.8 app use the isolated model? (Yes, on Windows.)

**Avoid saying:** "Isolated means it runs in a private network." It means a separate process.

### Q5. What happens when a queue-triggered function throws an exception?

**Say this first:** The message goes back to the queue and gets tried again. After too many failures it moves to a separate place. For Service Bus that is the dead-letter queue. For Queue Storage it is a queue named with `-poison`.

<details>
<summary>Deeper answer</summary>

Service Bus counts each delivery. The default limit is 10. Queue Storage triggers try 5 times by default. So your function must be **idempotent**, which means a second run does no extra harm. Set an alert on the dead-letter count, or nobody will notice failed orders.

Do not catch an exception and swallow it. The platform then thinks the work succeeded and removes the message.

</details>

**Follow-ups:**
- How do you make a payment function idempotent?
- How do you process messages from the dead-letter queue again?

**Avoid saying:** "The message is lost." It is lost only if you hide the error.

### Q6. What are Durable Functions?

**Say this first:** Durable Functions let me write a long workflow in code. An orchestrator function calls activity functions step by step. The framework saves the progress, so the flow survives a restart.

<details>
<summary>Deeper answer</summary>

```csharp
[Function(nameof(OrderFlow))]
public static async Task OrderFlow([OrchestrationTrigger] TaskOrchestrationContext context)
{
    var orderId = context.GetInput<int>();
    await context.CallActivityAsync("ReserveStock", orderId); // result is saved
    await context.CallActivityAsync("TakePayment", orderId);
    await context.CallActivityAsync("SendEmail", orderId);
}
```

After each step, the orchestrator may run again from the top. It reads old results from its history. This is called **replay**. So orchestrator code must give the same result each time. Do not call `DateTime.UtcNow`, `Guid.NewGuid()`, a database or an API inside it. Use `context.CurrentUtcDateTime` and activities.

Common patterns are chaining, fan-out and fan-in, waiting for human approval, and polling.

</details>

**Follow-ups:**
- What is fan-out and fan-in? (Run many activities in parallel, then wait for all.)
- How do you wait two days for a manager's approval?

**Avoid saying:** "An orchestrator can call the database directly." That breaks replay.

### Q7. How do you secure an HTTP-triggered function?

**Say this first:** Function keys are only a basic lock. For real users, I validate a token from Microsoft Entra ID. I also put API Management in front for public APIs.

<details>
<summary>Deeper answer</summary>

There are three levels: `Anonymous`, `Function` and `Admin`. A `Function` key is a shared secret sent in the query string or the `x-functions-key` header. It does not tell you who the user is. Keys in a URL can also end up in logs. Use App Service Authentication, or JWT checks, for user identity. Use a managed identity for calls to SQL, Storage and Key Vault.

</details>

**Follow-ups:**
- Can you call a function from Angular with a function key? (You can, but any user can read the key in the browser.)
- How do you set CORS?

**Avoid saying:** "The function key authenticates the user." It only shows that the caller knows the key.

### Q8. A function floods the database during a peak. What do you do?

**Say this first:** Functions scale faster than SQL Server can handle. I limit how many messages run at once, and I limit the number of instances. Then I tune the query.

<details>
<summary>Deeper answer</summary>

- Set `maxConcurrentCalls` for Service Bus in `host.json`. This limit is per instance.
- Set a maximum instance count for the app.
- Save in batches, not one row at a time.
- Let the queue hold the extra work. That is its job.

</details>

**Follow-ups:**
- What does `host.json` hold, and how is it different from `local.settings.json`?
- What is the right maximum for your database?

**Avoid saying:** "I would let it scale more." More instances make the database worse.

## Mistakes in real projects

1. **New `HttpClient` or SDK client on every run.** Outbound ports run out. Fix: register clients as singletons, or use `IHttpClientFactory`.
2. **Long work in an HTTP function.** The caller gets a timeout after about 230 seconds. Fix: return 202, put the work on a queue, and let the client check the status.
3. **Assuming one message means one run.** Duplicate invoices appear. Fix: check a unique key before you write.
4. **Timer set in Indian time.** Timers use UTC by default, so the job runs 5 hours 30 minutes late. Fix: convert the time to UTC.
5. **Secrets in `local.settings.json` pushed to Git.** This file is for your machine only. Fix: keep it in `.gitignore`, and use Key Vault in Azure.

## Compare with

| | Azure Functions | App Service | BackgroundService | Logic Apps |
| --- | --- | --- | --- | --- |
| Starts by | An event | HTTP request | App start | An event or a schedule |
| Scale to zero | Yes, on pay-per-use plans | No | No | Yes, on the pay-per-use plan |
| You write | Small functions | A full app | A class in your app | A visual flow, little code |
| Best for | Queue, timer and file jobs | APIs and sites | Small jobs near the app | Linking services together |

## Where I used this

- Which job in your project runs on a schedule or from a queue? Could it be a function?
- Which plan did you choose, and was cold start a problem?
- How did you stop the same message from being handled twice?
- Did you move an app from in-process to isolated? What broke?

## Remember this

- One trigger per function. Bindings are optional.
- Use the isolated worker model. In-process support ended in November 2026.
- Pay-per-use plans have cold starts. Premium and always-ready instances avoid them.
- Messages can arrive twice, so make functions idempotent.
- Orchestrator code in Durable Functions must give the same result on replay.
