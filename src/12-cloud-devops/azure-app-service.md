# Azure App Service

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Your team runs a Web API on its own Windows server. Someone must patch Windows, set up IIS, renew the certificate and watch the disk. On a sale day the traffic grows five times, and one server is not enough. A new release also means a few minutes of downtime at night.

Azure App Service takes this work away. You give it your app. Azure runs the servers, adds more when needed, and lets you release without downtime.

## The idea in plain words

Think of a shop inside a mall. You bring your goods and your staff. The mall gives you power, security, cleaning and parking. If you need more space, you rent a bigger shop or a second one.

- Your app is the shop.
- The mall staff is Azure, which looks after the servers.
- The rent is the **App Service plan**. You pay for the space, even if few customers come.
- A trial shop at the back, where you set things up before opening day, is a **deployment slot**.

**Azure App Service** is a managed service that hosts web apps and APIs. You bring the code or a container, and Azure looks after the machines, the operating system and the web server.

This model is called **PaaS** (Platform as a Service). You manage the app, and the cloud manages the platform below it.

## How it works

1. **Create a plan.** An App Service plan is a set of virtual machines with a size, a region and an operating system. You pay for the plan, not for each app.
2. **Create a web app inside the plan.** Several apps can share one plan. They then share its CPU and memory.
3. **Deploy your code.** Azure DevOps sends a zip file or a container image to the app.
4. **A front end receives each request.** It ends the HTTPS connection and picks one healthy instance. An **instance** is one virtual machine that runs your app.
5. **The app runs.** Windows plans use IIS. Linux plans run your app in a container.
6. **Scale when busy.** You add instances, or you move to a bigger machine size.

```mermaid
flowchart LR
    U[Browser: Angular app] --> F[App Service front end]
    F --> I1[Instance 1]
    F --> I2[Instance 2]
    I1 --> DB[(Azure SQL)]
    I2 --> DB
    P[Azure Pipelines] -->|deploy| S[Staging slot]
    S -->|swap| F
```

The plan tier decides which features you get:

| Tier | What it is for | Key features |
| --- | --- | --- |
| Free, Shared | Learning and demos | Shared machines, daily CPU limits, no slots |
| Basic | Dev and test | Own machines, Always On, manual scale only |
| Standard | Small production apps | Autoscale, 5 deployment slots |
| Premium | Most production apps | Faster machines, more instances, 20 slots |
| Isolated | Strict network rules | Runs in your own private network (App Service Environment) |

## Code you would write at work

An Azure Pipelines deploy job. It deploys to the staging slot, then swaps it into production:

```yaml
# azure-pipelines.yml (deploy steps only)
steps:
  - task: AzureWebApp@1
    inputs:
      azureSubscription: 'sc-shop-prod'     # name of the service connection
      appType: 'webApp'
      appName: 'shop-api'
      deployToSlotOrASE: true
      resourceGroupName: 'rg-shop-prod'
      slotName: 'staging'                   # never deploy straight to production
      package: '$(Pipeline.Workspace)/drop/*.zip'

  - task: AzureAppServiceManage@0
    inputs:
      azureSubscription: 'sc-shop-prod'
      Action: 'Swap Slots'
      WebAppName: 'shop-api'
      ResourceGroupName: 'rg-shop-prod'
      SourceSlot: 'staging'                 # target is production by default
```

App settings reach your code as normal configuration. You do not need Azure code for this:

```csharp
// Program.cs, ASP.NET Core 6 and later
var builder = WebApplication.CreateBuilder(args);

// App Service passes settings as environment variables.
// The setting "Payment__BaseUrl" becomes the key "Payment:BaseUrl".
var baseUrl = builder.Configuration["Payment:BaseUrl"];

builder.Services.AddHealthChecks();
var app = builder.Build();

app.MapHealthChecks("/health"); // set this path in App Service > Health check
app.Run();
```

In classic ASP.NET on .NET Framework 4.x, App Service replaces values at run time:

```csharp
// The value set in the Azure portal wins over the one in web.config.
// The file itself does not change.
var baseUrl = ConfigurationManager.AppSettings["PaymentBaseUrl"];
var conn = ConfigurationManager.ConnectionStrings["Default"].ConnectionString;
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x (MVC 5, Web API 2, WebForms) | Runs on Windows plans only. The machines have .NET Framework 4.8 or later, so an app built for 4.6.1 also runs. Settings replace `appSettings` and `connectionStrings`. | "We could move our 4.6.1 app to a Windows plan with few code changes. We first checked for GAC, registry and local file use." |
| ASP.NET Core 2.x to 10 and later | Runs on Windows or Linux. Settings come in as environment variables. | "Linux plans often cost less, and .NET Core apps run well there." |
| A .NET version not on the platform yet | Publish as self-contained, or deploy a container. | "Self-contained means we ship the .NET runtime with the app." |
| Angular | Host the built files on Static Web Apps, on App Service, or in Blob Storage. | "Angular builds to static files, so it does not need a full server unless we use SSR." |

## Interview questions

### Q1. What is Azure App Service, and why use it instead of a virtual machine?

**Say this first:** App Service is a managed platform for web apps and APIs. Azure handles the operating system, patches, load balancing and scaling. With a virtual machine, my team must do all of that.

<details>
<summary>Deeper answer</summary>

App Service also gives HTTPS, custom domains, deployment slots, autoscale and login support. Choose a virtual machine when you need full control. Examples are a Windows service, special software, or a driver that needs admin rights. App Service runs your app in a **sandbox**, a locked area. So you cannot install into the GAC or write to the registry.

</details>

**Follow-ups:**
- What is the difference between IaaS, PaaS and SaaS?
- When would you choose Azure Container Apps or AKS instead?

**Avoid saying:** "App Service is serverless, so I pay only per request." You pay for the plan while it exists.

### Q2. What is an App Service plan?

**Say this first:** The plan is the set of machines that run my apps. It fixes the region, the operating system, the size and the number of instances. I pay for the plan, and many apps can share it.

<details>
<summary>Deeper answer</summary>

Apps in one plan share CPU and memory. One busy app can slow down the others. Every app also runs on every instance by default. For an important API, use its own plan. Put small internal tools together in one plan to save money. Stopping an app does not stop the bill, because the plan still exists.

</details>

**Follow-ups:**
- Do deployment slots cost extra? (No, but they use the same plan's CPU and memory.)
- Does stopping the app save money?

**Avoid saying:** "Each web app has its own bill." The plan has the bill.

### Q3. What is the difference between scale up and scale out?

**Say this first:** Scale up means a bigger machine. Scale out means more machines. I scale out for more traffic, and scale up when one request needs more memory or CPU.

<details>
<summary>Deeper answer</summary>

Autoscale adds and removes instances by rules, such as "CPU above 70% for 10 minutes". It needs the Standard tier or higher. Always write a scale-in rule too, or the app never shrinks. Set a minimum of two instances in production.

Scale out works only if the app is **stateless**. That means it keeps no user data in the memory of one instance. Move sessions and cache to Redis or SQL Server.

</details>

**Follow-ups:**
- What is ARR affinity? (a cookie that sends a user to the same instance)
- What if the database is the slow part?

**Avoid saying:** "Scaling out always makes the app faster." If the database is the limit, more instances make it worse.

### Q4. What are deployment slots, and how does a swap work?

**Say this first:** A slot is a second live copy of the app with its own URL. I deploy to the staging slot, test it, then swap it with production. Users see no downtime, and I can swap back if something breaks.

<details>
<summary>Deeper answer</summary>

During a swap, Azure does this:

1. It applies the production slot settings to the staging slot.
2. It restarts the staging app and waits until it warms up.
3. It switches the routing, so staging now receives production traffic.
4. The old version moves to the staging slot.

The target slot stays online the whole time. Slots need the Standard tier or higher.

A swap does not touch your database. So the schema must work with both the old and the new code.

</details>

**Follow-ups:**
- What is "swap with preview"?
- How do you send 10% of traffic to a slot?

**Avoid saying:** "Swap copies the files to production." It switches routing between two running slots.

### Q5. What is a slot setting, also called a sticky setting?

**Say this first:** Normally app settings move with the code in a swap. A setting marked as "deployment slot setting" stays with its slot. I use it for things like the staging database connection string.

<details>
<summary>Deeper answer</summary>

Say staging uses `ShopDb-Staging` and production uses `ShopDb`. If the connection string is not sticky, a swap sends production to the staging database. That is a serious bug. Mark it as a slot setting in both slots.

</details>

**Follow-ups:**
- Which settings should move with the code?
- Does changing an app setting restart the app? (Yes.)

**Avoid saying:** "Settings never move in a swap." They do, unless you mark them.

### Q6. The first request is slow after some idle time. Why, and how do you fix it?

**Say this first:** App Service unloads an idle app after about 20 minutes. The next request has to start it again. I turn on **Always On**, which keeps the app loaded.

<details>
<summary>Deeper answer</summary>

Always On needs the Basic tier or higher. It matters for background work too, because an unloaded app runs no jobs. For slow starts after a release, use slots with warm-up. For slow starts after scale out, set a health check path, and keep start-up code small.

</details>

**Follow-ups:**
- How do you warm up a page before a swap?
- What does the Health check feature do? (It stops sending traffic to a bad instance.)

**Avoid saying:** "It is a network problem in Azure." Check idle unload first.

### Q7. How do you find the cause of a 500 error or high CPU in App Service?

**Say this first:** I start with Application Insights to see the failing request and the exception. Then I check the log stream and "Diagnose and solve problems" in the portal. For high CPU or memory, I take a dump or a profile from Kudu.

<details>
<summary>Deeper answer</summary>

**Kudu** is the admin site of your app, at `https://<app-name>.scm.azurewebsites.net`. New apps may have extra text in this address. It has a console, a file browser and a process list.

If the app does not start, look at the event log or the container log. Common causes are a wrong .NET version, a missing setting, or a failed Key Vault reference.

A request that runs longer than about 230 seconds gets cut by the Azure load balancer. Move long work to a queue and a background worker.

</details>

**Follow-ups:**
- Your app shows many outbound connection errors. What is SNAT port exhaustion?
- How do you see live logs?

**Avoid saying:** "I remote desktop into the server." App Service does not give you that.

### Q8. How do you secure an App Service app?

**Say this first:** I force HTTPS and use a managed identity instead of passwords. I keep secrets in Key Vault. I put the database behind a private endpoint, and limit who can reach the app and the Kudu site.

<details>
<summary>Deeper answer</summary>

- **VNet integration** is for outgoing calls. It lets the app reach private resources.
- **Private endpoint** is for incoming calls. It gives the app a private IP address.
- **Access restrictions** allow only some IP ranges, or only your Front Door or Application Gateway.
- Turn off FTP and basic auth for deployment.
- Set the minimum TLS version to 1.2 or later.

</details>

**Follow-ups:**
- What is the difference between VNet integration and a private endpoint?
- What is App Service Authentication, also called Easy Auth?

**Avoid saying:** "VNet integration makes my app private." It covers outgoing calls only.

## Mistakes in real projects

1. **Saving uploads on the local disk of the app.** Files can be lost, or can fill the shared quota. Fix: save files in Blob Storage.
2. **Forgetting to mark the connection string as a slot setting.** Production then talks to the staging database after a swap. Fix: mark it in both slots.
3. **Creating a new `HttpClient` for each call.** The app runs out of outbound ports under load. Fix: use `IHttpClientFactory`, or one shared client in .NET Framework.
4. **Keeping session in memory with two instances.** Users get logged out at random. Fix: store the session in Redis or SQL Server.
5. **A background thread inside the web app with Always On off.** The job stops when the app goes idle. Fix: use Azure Functions or a WebJob.

## Compare with

| | App Service | Azure Functions | Virtual machine | AKS (Kubernetes) |
| --- | --- | --- | --- | --- |
| Best for | Web apps and APIs | Small event-driven jobs | Old apps that need full control | Many containers and services |
| You manage | Code and settings | Code and triggers | Everything from the OS up | Containers and cluster settings |
| You pay for | The plan | Runs, or a plan | The machine | The node machines |
| Scale | Rules or manual | Automatic by events | You set it up | Pod and node scaling |

## Where I used this

- Which app did you host on App Service, or which on-premises IIS app would you move first?
- Which tier did you choose, and what made you choose it?
- How did your release reach production? Did you use slots and a swap?
- What went wrong once, such as a slow start or a wrong setting? How did you find it?

## Remember this

- App Service is PaaS: you bring the app, Azure runs the servers.
- You pay for the plan, not per app. Apps in one plan share CPU and memory.
- Scale up = bigger machine. Scale out = more machines, so keep the app stateless.
- Deploy to staging, test, swap. Mark environment values as slot settings.
- Always On stops the idle slow start. Long work goes to a queue, not a web request.
