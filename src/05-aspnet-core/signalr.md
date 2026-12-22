# SignalR

> Type: A · Level: Mid · Asked in: backend, frontend, full stack · Checked on: 2026-12-22

## Why this exists

Your hospital dashboard shows the status of lab reports. Doctors want to see "Report ready" the moment the lab uploads it. Today the Angular app calls `GET /reports/status` every 5 seconds. With 2,000 doctors online, that is 400 calls per second, and almost every answer is "no change". The database works hard for nothing, and the update still comes up to 5 seconds late.

What you want is the opposite direction. The server should tell the browser when something changes. **SignalR** gives you that, with very little code.

## The idea in plain words

Think of a bank token system. In the old way, you walk to the counter every few minutes and ask, "Is it my turn?" That is **polling**. In the new way, you sit down, and the display board calls your token number when it is your turn. That is **push**.

- The display board is the **SignalR hub** on the server.
- Your token number is your **connection ID**.
- "All tokens for the loans counter" is a **group**.
- The board calling a number is the server calling a method on the client.

**SignalR** is a .NET library for real-time web features. It keeps a connection open between server and client, so the server can push messages to the browser the moment something happens. It picks the best transport the browser and server support, and it falls back if needed.

## How it works

1. You create a **hub**. A hub is a server class that clients connect to. It has methods clients can call, and it can call methods on clients.
2. The client starts a connection. First it sends a **negotiate** request. The server answers with a connection ID and the transports it supports.
3. The client picks the best **transport**, meaning the way messages travel. ASP.NET Core SignalR tries WebSockets first, then Server-Sent Events, then Long Polling.
4. Now both sides can send messages at any time. The server calls client methods by name, like `"ReportReady"`. The client calls hub methods by name, like `"JoinWard"`.
5. Messages use a **hub protocol** to describe the method name and arguments. JSON is the default. MessagePack is a smaller binary option.
6. If the connection drops, the client can reconnect. It gets a new connection ID, so it must join its groups again.

```mermaid
sequenceDiagram
    participant A as Angular app
    participant H as ReportsHub
    participant L as Lab service
    A->>H: negotiate, then open WebSocket
    A->>H: JoinWard("ward-3")
    H-->>A: connected, added to group
    L->>H: report 101 is ready (through IHubContext)
    H-->>A: ReportReady(101) to group "ward-3"
```

The three transports:

| Transport | How it works | When it is used |
| --- | --- | --- |
| WebSockets | One open, two-way connection | The best choice; used when the browser, server and proxies allow it |
| Server-Sent Events | Server streams to client over HTTP; client sends with normal requests | When WebSockets are blocked |
| Long Polling | Client sends a request; server holds it until there is a message | The last fallback |

## Code you would write at work

Server side (ASP.NET Core 6 and later). The hub is strongly typed, so the compiler checks client method names.

```csharp
public interface IReportClient
{
    Task ReportReady(int reportId, string patientName); // methods the server can call on clients
}

[Authorize] // only logged-in users can connect
public class ReportsHub : Hub<IReportClient>
{
    public Task JoinWard(string wardId) =>
        Groups.AddToGroupAsync(Context.ConnectionId, $"ward-{wardId}");

    public override async Task OnConnectedAsync()
    {
        // Hubs are created per call, so never keep state in fields. Use groups or a store.
        await Groups.AddToGroupAsync(Context.ConnectionId, "all-doctors");
        await base.OnConnectedAsync();
    }
}

// Program.cs
builder.Services.AddSignalR();
app.MapHub<ReportsHub>("/hubs/reports");
```

Push from outside the hub, for example from a controller or a background service:

```csharp
public class LabResultsController : ControllerBase
{
    private readonly IHubContext<ReportsHub, IReportClient> _hub;
    public LabResultsController(IHubContext<ReportsHub, IReportClient> hub) => _hub = hub;

    [HttpPost("{id}/complete")]
    public async Task<IActionResult> Complete(int id, string wardId, string patientName)
    {
        // ... save to SQL Server first, so the data is safe even if no one is online ...
        await _hub.Clients.Group($"ward-{wardId}").ReportReady(id, patientName);
        return NoContent();
    }
}
```

Angular client (package `@microsoft/signalr`):

```typescript
// report-hub.service.ts
import { Injectable } from '@angular/core';
import { Subject } from 'rxjs';
import * as signalR from '@microsoft/signalr';

@Injectable({ providedIn: 'root' })
export class ReportHubService {
  private connection = new signalR.HubConnectionBuilder()
    .withUrl('/hubs/reports', { accessTokenFactory: () => this.auth.token() }) // JWT for the hub
    .withAutomaticReconnect() // retries after 0, 2, 10 and 30 seconds by default
    .build();

  readonly reportReady$ = new Subject<{ id: number; patient: string }>();

  constructor(private auth: AuthService) {
    this.connection.on('ReportReady', (id: number, patient: string) =>
      this.reportReady$.next({ id, patient }));
    // After a reconnect the connection ID is new, so join the groups again
    this.connection.onreconnected(() => this.connection.invoke('JoinWard', '3'));
  }

  start(): Promise<void> { return this.connection.start(); }
}
```

Browsers cannot add an `Authorization` header to a WebSocket. So the client sends the token in the `access_token` query string, and the server must read it there:

```csharp
builder.Services.AddAuthentication().AddJwtBearer(options =>
{
    options.Events = new JwtBearerEvents
    {
        OnMessageReceived = context =>
        {
            var token = context.Request.Query["access_token"];
            if (!string.IsNullOrEmpty(token) && context.HttpContext.Request.Path.StartsWithSegments("/hubs"))
                context.Token = token; // use the query token only for hub requests
            return Task.CompletedTask;
        }
    };
});
```

The old ASP.NET SignalR 2 on .NET Framework 4.x looks like this. It is not compatible with the Core version.

```csharp
// ASP.NET SignalR 2.x (Microsoft.AspNet.SignalR), OWIN Startup class
public class Startup
{
    public void Configuration(IAppBuilder app) => app.MapSignalR(); // serves /signalr
}

public class ReportsHub : Hub
{
    public void JoinWard(string wardId) => Groups.Add(Context.ConnectionId, "ward-" + wardId);
}

// Push from outside the hub in SignalR 2
var hub = GlobalHost.ConnectionManager.GetHubContext<ReportsHub>();
hub.Clients.Group("ward-3").reportReady(101, "Asha"); // dynamic call, no compile check
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: ASP.NET SignalR 1.x and 2.x | Package `Microsoft.AspNet.SignalR`. Runs on OWIN with `app.MapSignalR()`. JavaScript client needs jQuery (`$.connection`). Transports include WebSockets, Server-Sent Events, Forever Frame and Long Polling. Scale-out with SQL Server, Redis or Azure Service Bus backplanes. Auto reconnect built in. | "Our .NET Framework app used SignalR 2 with the jQuery client. It is a different library from Core SignalR." |
| ASP.NET Core 2.1 | ASP.NET Core SignalR released, rewritten. New `@microsoft/signalr` client with no jQuery. No automatic reconnect yet. Not wire-compatible with SignalR 2. | "Core SignalR is a rewrite. Old clients cannot talk to new servers." |
| ASP.NET Core 3.0 | `withAutomaticReconnect()` added to the JavaScript client. | "Since 3.0 the client can reconnect by itself." |
| .NET 5 to 7 | Small improvements. .NET 7 added client results: the server can call a client and wait for a return value. | "Since .NET 7 the server can ask one client for a result." |
| .NET 8 to 10 and later | Same model. .NET 8 added stateful reconnect, which can resend messages lost during a short drop. Check the docs for your version. | "The hub model is the same; reconnect got smarter." |
| Azure | Azure SignalR Service takes over all client connections. Your app only talks to the service. Use `AddSignalR().AddAzureSignalR()`. | "To scale, we use Azure SignalR Service so our App Service instances hold no connections." |

## Interview questions

### Q1. What is SignalR, and when would you use it?

**Say this first:** SignalR is a .NET library for real-time features. It keeps a connection open, so the server can push messages to clients when data changes. I use it for live dashboards, notifications, chat, and progress bars for long jobs.

<details>
<summary>Deeper answer</summary>

Without SignalR you would poll, which wastes calls and adds delay. Or you would write raw WebSocket code yourself and handle reconnects, fallbacks and groups. SignalR handles transport choice, reconnection, groups, users and message format for you.

Do not use it when data changes rarely and a delay of a minute is fine. Normal HTTP polling or caching is simpler then.

</details>

**Follow-ups:**
- What transports does SignalR use?
- How is it different from plain WebSockets?

**Avoid saying:** "SignalR is a WebSocket." WebSocket is one transport SignalR can use.

### Q2. What transports does SignalR support, and how does it choose?

**Say this first:** ASP.NET Core SignalR supports WebSockets, Server-Sent Events and Long Polling. It tries them in that order during negotiation. It uses the first one that both the client and the server, and everything in between, support.

<details>
<summary>Deeper answer</summary>

Corporate proxies and some load balancers block WebSockets. SignalR then falls back to Server-Sent Events or Long Polling with no code change. You can force WebSockets only and skip negotiation:

```typescript
.withUrl('/hubs/reports', { transport: signalR.HttpTransportType.WebSockets, skipNegotiation: true })
```

This needs WebSockets to be enabled end to end. In Azure App Service you turn WebSockets on in the configuration.

</details>

**Follow-ups:**
- Why might your app fall back to Long Polling in production?
- What does skipNegotiation do?

**Avoid saying:** "SignalR needs WebSockets to work." It works without them, just less efficiently.

### Q3. How do you send a message to one user, a group, or everyone?

**Say this first:** Inside a hub I use `Clients.All`, `Clients.Caller`, `Clients.Others`, `Clients.Group(name)` and `Clients.User(userId)`. Outside a hub, I inject `IHubContext<THub>` and use the same `Clients` property.

<details>
<summary>Deeper answer</summary>

- **Connection:** one browser tab. `Clients.Client(connectionId)`.
- **User:** all connections of one logged-in user, across tabs and devices. `Clients.User(userId)`. The user ID comes from the `NameIdentifier` claim by default. You can change it with a custom `IUserIdProvider`.
- **Group:** a named set of connections you manage, like "ward-3". Add with `Groups.AddToGroupAsync`.

Groups are not saved. When a connection drops and comes back, it is a new connection, so it must join its groups again.

</details>

**Follow-ups:**
- Where does SignalR get the user ID from?
- Do groups survive a reconnect or a server restart?

**Avoid saying:** "We store connection IDs in a static list." That breaks with more than one server and leaks memory.

### Q4. How do you scale SignalR to many servers?

**Say this first:** Each server knows only its own connections. So a message sent on server A does not reach a user on server B. To fix this, I use Azure SignalR Service, or a Redis backplane. A **backplane** is a shared message bus that copies each message to every server.

<details>
<summary>Deeper answer</summary>

**Azure SignalR Service:** clients connect to the Azure service, not your app. Your App Service instances keep a few connections to the service. It scales to many clients and removes the need for sticky sessions. This is the usual choice on Azure.

**Redis backplane:** `AddSignalR().AddStackExchangeRedis(connectionString)`. Each server publishes messages to Redis, and every server receives them. You still need **sticky sessions** (ARR affinity on App Service), unless all clients use WebSockets with skipNegotiation. Sticky sessions mean one client always goes to the same server.

</details>

**Follow-ups:**
- Why are sticky sessions needed with a Redis backplane?
- What are the limits of a backplane?

**Avoid saying:** "SignalR scales by itself when you add instances." Without a backplane or Azure SignalR Service, messages get lost between servers.

### Q5. How do you secure a SignalR hub?

**Say this first:** I put `[Authorize]` on the hub or on hub methods. For JWT, the browser sends the token in the `access_token` query string, because WebSocket requests cannot carry custom headers. On the server I read it in `JwtBearerEvents.OnMessageReceived` for hub paths only.

<details>
<summary>Deeper answer</summary>

With cookie authentication, the browser sends the cookie on its own, so it works with no extra code. With JWT, the client uses `accessTokenFactory`. The token in the query string can end up in server logs, so keep tokens short-lived. Also check permissions inside hub methods. For example, check that the user may join "ward-3" before adding them to the group. Policies work too: `[Authorize(Policy = "Doctor")]`.

</details>

**Follow-ups:**
- Why is the token in the query string, and what is the risk?
- How do you stop a user from joining a group they should not see?

**Avoid saying:** "Hubs are safe because only our Angular app knows the URL." Anyone can open a WebSocket to a public URL.

### Q6. Does SignalR guarantee message delivery?

**Say this first:** No. If the client is offline when the server sends, the message is lost. I treat SignalR as a "something changed" signal. The real data stays in SQL Server, and the client reloads it after it reconnects.

<details>
<summary>Deeper answer</summary>

SignalR does not store messages for offline clients. Stateful reconnect in .NET 8 can resend messages during a short drop, but it is not a durable queue. For important events, save them to the database first. Then send a small push with only an ID. When the client reconnects, it calls an API to fetch anything it missed. For guaranteed processing between services, use Azure Service Bus, not SignalR.

</details>

**Follow-ups:**
- How does the client catch up after being offline?
- When would you use Azure Service Bus instead?

**Avoid saying:** "SignalR is a message queue." It is a real-time channel, not a durable store.

### Q7. How is ASP.NET Core SignalR different from ASP.NET SignalR 2?

**Say this first:** Core SignalR is a full rewrite. The old jQuery client cannot talk to a Core server, and the new client cannot talk to an old server. Core SignalR has no jQuery, supports MessagePack, and has fewer transports. It also needs a backplane or Azure SignalR Service to scale.

<details>
<summary>Deeper answer</summary>

Differences you can mention:

- Old: `Microsoft.AspNet.SignalR`, OWIN, `$.connection`, dynamic `Clients.All.someMethod()`. New: `@microsoft/signalr`, `SendAsync("Method")` or strongly typed hubs.
- Old reconnects by itself and keeps the same connection ID. New gets a new connection ID after reconnect.
- Old had Forever Frame for old Internet Explorer. New dropped it.
- Old had a SQL Server backplane. New supports Redis and Azure SignalR Service.

So a migration must update the server and every client at the same time.

</details>

**Follow-ups:**
- How would you migrate a SignalR 2 app to .NET 8?
- Can Azure SignalR Service work with ASP.NET SignalR 2? (Yes, it supports both.)

**Avoid saying:** "We just upgrade the NuGet package." The server and client both change.

### Q8. Why should you not store state in hub fields?

**Say this first:** A new hub instance is created for every method call and disposed after it. So any field you set is gone on the next call. Store state in a database, a cache like Redis, or in groups.

<details>
<summary>Deeper answer</summary>

This is also why you do not use `async void` or start background work that uses `this` inside a hub. The hub may be disposed before the work ends. For background pushes, use `IHubContext` from a `BackgroundService`. `Context.Items` holds data for one connection, but it lives only on one server and only for that connection.

</details>

**Follow-ups:**
- How do you send messages from a background job?
- What is `Context.Items` for?

**Avoid saying:** "Hubs are singletons." They are transient, one per call.

## Mistakes in real projects

1. **No backplane with many instances.** Some users get messages and others do not. Fix: Azure SignalR Service or a Redis backplane.
2. **Not joining groups again after reconnect.** Users stop getting updates after a network blip. Fix: rejoin in `onreconnected`, or add them in `OnConnectedAsync`.
3. **Sending big data through the hub.** Large payloads slow every client. Fix: send a small "changed" message with an ID, and let the client fetch details over HTTP.
4. **WebSockets off in Azure App Service.** Everything falls back to Long Polling and the CPU rises. Fix: turn on WebSockets in the App Service configuration.
5. **Starting the connection in every component.** Each screen opens its own connection. Fix: one Angular service in root that owns the connection.

## Compare with

| | Polling | SignalR | Plain WebSockets | Server-Sent Events |
| --- | --- | --- | --- | --- |
| Direction | Client asks | Both ways | Both ways | Server to client |
| Delay | Up to the poll interval | Near instant | Near instant | Near instant |
| Reconnect and fallback | Not needed | Built in | You write it | Browser reconnects |
| Groups and users | No | Built in | You write it | You write it |
| Effort | Lowest | Low | High | Medium |

## Where I used this

- Is there a screen in your app that polls today? Could a push replace it?
- Did your .NET Framework app use SignalR 2 for notifications or progress bars?
- How many servers run your app, and how would messages reach every user?
- What happens in your app if a user is offline when an update is pushed?

## Remember this

- SignalR pushes from server to client in real time. A hub is the server class.
- Transports: WebSockets, then Server-Sent Events, then Long Polling.
- Use `IHubContext` to push from controllers and background services.
- Scale with Azure SignalR Service or a Redis backplane. Groups do not survive reconnects.
- Core SignalR and SignalR 2 are not compatible. Delivery is not guaranteed; keep data in SQL Server.
</content>
</invoke>
<invoke name="Bash">
<parameter name="command">cd /mnt/project-files/dotnet-angular-interview-book; python3 tools/check/check_pages.py src/05-aspnet-core/signalr.md