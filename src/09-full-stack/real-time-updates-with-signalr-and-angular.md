# Real-time updates with SignalR and Angular

> Type: A · Level: Mid · Asked in: full stack, frontend, backend · Checked on: 2026-12-22

## Why this exists

An operations team watches an order dashboard all day. A warehouse worker marks an order as shipped. The dashboard still says "Packed" until someone presses F5.

The first fix is polling: Angular calls `/api/orders` every 5 seconds. With 500 users, that is 100 calls a second, and almost all of them return "nothing changed". The data is still up to 5 seconds late.

Real-time updates turn this around. The server tells the browser the moment something changes. This page shows how the ASP.NET Core side and the Angular side fit together, and what breaks in production.

For the server-side details of hubs, transports and scaling, see [SignalR](../05-aspnet-core/signalr.md).

## The idea in plain words

Think of a bank token number display. You do not walk to the counter every minute to ask, "Is it my turn?" You sit down. The display calls your number when it is your turn. If the display goes off for a minute, you look at the counter once to check what you missed.

- The display is the **SignalR connection**, kept open between browser and server.
- Calling your number is the server **pushing a message** to the client.
- Looking at the counter after the display comes back is **reloading data after a reconnect**.

**SignalR** is a Microsoft library for real-time, two-way messages between a server and its clients. In Angular you use its JavaScript client, the npm package `@microsoft/signalr`, inside an Angular service.

## How it works

1. **The hub.** A **hub** is a class on the server that clients connect to. It is like a controller for real-time messages. You map it to a URL such as `/hubs/orders`.
2. **Negotiate and connect.** The Angular client calls the hub URL. SignalR picks the best **transport**, which is the way messages travel. It tries WebSockets first, then Server-Sent Events, then long polling.
3. **Authenticate.** Browsers cannot add an `Authorization` header to a WebSocket. So the client sends the JWT as an `access_token` query string value. The server reads it in `JwtBearerEvents.OnMessageReceived`.
4. **Join groups.** A **group** is a named list of connections, like `order-42` or `warehouse-pune`. The client asks the hub to add it to the groups it cares about.
5. **Something changes.** A controller or a background job saves to SQL Server. Then it uses `IHubContext<OrderHub>` to send a message to a group.
6. **Angular receives it.** The service gets the message in a `connection.on(...)` handler. It updates a signal or pushes to an Observable. The component re-renders.
7. **The connection drops.** Wi-Fi changes, or the laptop sleeps. With automatic reconnect, the client tries again. After it reconnects, it has a **new connection ID**, so it must join its groups again and reload data it may have missed.

```mermaid
sequenceDiagram
    participant A as Angular (dashboard)
    participant H as OrderHub (ASP.NET Core)
    participant C as OrdersController
    participant DB as SQL Server
    A->>H: Connect /hubs/orders?access_token=...
    A->>H: invoke JoinWarehouse("pune")
    C->>DB: UPDATE Orders SET Status = 'Shipped'
    C->>H: Clients.Group("warehouse-pune").OrderStatusChanged(...)
    H-->>A: OrderStatusChanged { orderId: 42, status: "Shipped" }
    A->>A: Update the signal, screen refreshes
```

**SignalR does not guarantee delivery.** If the browser is offline when a message is sent, that message is lost. So the safe design is: SignalR tells Angular that something changed, and HTTP is still the source of truth.

## Code you would write at work

**1. The hub, with typed client methods.** ASP.NET Core 3.0 and later:

```csharp
// The methods the server can call on the client. The names must match connection.on(...) in Angular.
public interface IOrderClient
{
    Task OrderStatusChanged(OrderStatusDto update);
}

[Authorize]
public class OrderHub : Hub<IOrderClient>
{
    // Called by Angular with connection.invoke('JoinWarehouse', 'pune').
    // In real code, first check that this user may see this warehouse.
    public Task JoinWarehouse(string warehouse) =>
        Groups.AddToGroupAsync(Context.ConnectionId, $"warehouse-{warehouse}");
}
```

**2. Push from a controller after the save.** The controller does not need to be inside the hub:

```csharp
public class OrdersController(AppDbContext db, IHubContext<OrderHub, IOrderClient> hub) : ControllerBase
{
    [HttpPost("{id:int}/ship")]
    public async Task<IActionResult> Ship(int id)
    {
        var order = await db.Orders.FindAsync(id);
        if (order is null) return NotFound();
        order.Status = "Shipped";
        await db.SaveChangesAsync();                       // save first, then notify

        await hub.Clients.Group($"warehouse-{order.Warehouse}")
                 .OrderStatusChanged(new OrderStatusDto(order.Id, order.Status));
        return NoContent();
    }
}
```

**3. Program.cs: map the hub and read the token from the query string.**

```csharp
builder.Services.AddSignalR();
builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddJwtBearer(o =>
    {
        // ... the usual TokenValidationParameters ...
        o.Events = new JwtBearerEvents
        {
            OnMessageReceived = ctx =>
            {
                var token = ctx.Request.Query["access_token"];
                // Only for hub paths. Normal API calls keep using the Authorization header.
                if (!string.IsNullOrEmpty(token) && ctx.HttpContext.Request.Path.StartsWithSegments("/hubs"))
                    ctx.Token = token;
                return Task.CompletedTask;
            }
        };
    });

app.MapHub<OrderHub>("/hubs/orders");
```

**4. The Angular service.** It owns one connection and exposes state as signals. Angular 17+ with `@microsoft/signalr`:

```typescript
// order-hub.service.ts
@Injectable({ providedIn: 'root' })
export class OrderHubService {
  private readonly auth = inject(AuthService);
  private readonly connection = new signalR.HubConnectionBuilder()
    .withUrl('/hubs/orders', { accessTokenFactory: () => this.auth.accessToken() ?? '' }) // called on every connect
    .withAutomaticReconnect()  // default waits 0, 2, 10 and 30 seconds, then gives up
    .build();

  // State goes in a signal. Events go in a Subject, so two quick messages are never merged into one.
  readonly status = signal<'connecting' | 'connected' | 'reconnecting' | 'disconnected'>('disconnected');
  private readonly updates = new Subject<OrderStatus>();
  readonly updates$ = this.updates.asObservable();

  private warehouse = '';

  constructor() {
    // Register handlers once. start() may be called again when a component is created again.
    this.connection.on('OrderStatusChanged', (u: OrderStatus) => this.updates.next(u));
    this.connection.onreconnecting(() => this.status.set('reconnecting'));
    this.connection.onreconnected(async () => {
      this.status.set('connected');
      await this.connection.invoke('JoinWarehouse', this.warehouse); // new connection id, so join again
    });
    this.connection.onclose(() => this.status.set('disconnected'));
  }

  async start(warehouse: string): Promise<void> {
    this.warehouse = warehouse;
    if (this.connection.state !== signalR.HubConnectionState.Disconnected) return; // already running
    this.status.set('connecting');
    await this.connection.start();
    await this.connection.invoke('JoinWarehouse', warehouse);
    this.status.set('connected');
  }

  stop(): Promise<void> { return this.connection.stop(); }
}
```

**5. The component reloads from HTTP when it reconnects.** This covers messages lost while offline:

```typescript
export class DashboardComponent {
  private readonly hub = inject(OrderHubService);
  private readonly api = inject(OrdersApi);
  readonly orders = signal<Order[]>([]);

  constructor() {
    this.hub.start('pune');
    this.hub.updates$.pipe(takeUntilDestroyed()).subscribe(u =>
      this.orders.update(list => list.map(o => (o.id === u.orderId ? { ...o, status: u.status } : o))));
    // Runs on the first connect and after every reconnect, to catch up on lost messages.
    effect(() => { if (this.hub.status() === 'connected') this.reload(); });
  }

  private reload(): void { this.api.getOrders().subscribe(list => this.orders.set(list)); }
}
```

**6. The dev proxy must allow WebSockets.** In `proxy.conf.json` for `ng serve`:

```json
{
  "/api":  { "target": "https://localhost:5001", "secure": false },
  "/hubs": { "target": "https://localhost:5001", "secure": false, "ws": true }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: ASP.NET SignalR 2 | Package `Microsoft.AspNet.SignalR`. OWIN startup with `app.MapSignalR()`. The client is a jQuery plugin with a generated proxy at `/signalr/hubs`. | "On .NET Framework we used SignalR 2 with the jQuery client." |
| AngularJS 1.x with SignalR 2 | The jQuery client called our handlers outside AngularJS. We wrapped updates in `$scope.$apply()` so the view refreshed. | "We had to call $scope.$apply in the hub callbacks." |
| ASP.NET Core 2.1 to 6 | A new SignalR, not compatible with SignalR 2. The JS client was `@aspnet/signalr`, then renamed to `@microsoft/signalr`. Typed hubs with `Hub<T>`. | "Core SignalR is a rewrite. The old jQuery client cannot talk to it." |
| ASP.NET Core 7 | A hub can call a client and wait for a return value, called **client results**. | "The server can now ask a client a question and wait for the answer." |
| ASP.NET Core 8 to 10 and later | **Stateful reconnect** can buffer messages during a short drop. The server and the client must both turn it on (`withStatefulReconnect()` in the JS client). Check the docs for your version. | "For short drops, stateful reconnect helps. We still reload data after a reconnect." |
| Angular 2 to 15 | Handlers ran inside Zone.js because it patches WebSocket events. Teams pushed updates into a `Subject` or `BehaviorSubject`. | "We wrapped the connection in a service with a BehaviorSubject." |
| Angular 16 to 22 and later | Signals. Writing to a signal updates the view, with Zone.js or in a zoneless app. | "We write hub messages into signals, so it works even without Zone.js." |

## Interview questions

### Q1. How do you connect an Angular app to a SignalR hub?

**Say this first:** I install `@microsoft/signalr` and create one Angular service that owns the connection. It builds a `HubConnection` with the hub URL, the token factory and automatic reconnect. It registers handlers with `connection.on` and calls `start()`. Components read the data from the service through signals or Observables.

<details>
<summary>Deeper answer</summary>

Keep the connection in a root service, not in a component. If each component made its own connection, one page could open five WebSockets. Register handlers before `start()`, so you do not miss an early message. Call `stop()` on logout, so the old token is not reused.

Use a signal for state, like the connection status. Use a `Subject` for events, like "order changed". A signal keeps only its latest value. So two messages that arrive in the same moment could look like one.

The method name in `connection.on('OrderStatusChanged', ...)` must match the server's method name. Typed hubs (`Hub<IOrderClient>`) protect the server side from typos. The Angular side still uses strings, so keep the names in one constants file.

</details>

**Follow-ups:**
- When do you start the connection: at app start, or after login?
- How do you call a hub method from Angular and get a result? (`invoke` returns a Promise)

**Avoid saying:** "We create a new connection in ngOnInit of every component." It leaks connections and duplicates messages.

### Q2. How do you send a JWT to a SignalR hub?

**Say this first:** The browser cannot set headers on a WebSocket. So the JS client sends the token in the `access_token` query string. On the server, I read it in `JwtBearerEvents.OnMessageReceived`, only for paths under `/hubs`. Then `[Authorize]` on the hub works like on a controller.

<details>
<summary>Deeper answer</summary>

`accessTokenFactory` is called on each connect and reconnect. So it should return the current token from the auth service, not a copy taken at start time. If the token expires while the connection is open, the connection stays open. The next reconnect uses the new token.

A token in the query string can end up in server logs and IIS logs. Keep tokens short-lived. Do not log full query strings for hub paths. With cookie authentication, the browser sends the cookie on its own, so you do not need this step.

</details>

**Follow-ups:**
- What happens when the token expires during an open connection?
- How do you send a message to one user? (`Clients.User(userId)`, which uses the NameIdentifier claim by default)

**Avoid saying:** "We pass the token as a hub method parameter." The connection is then open without authentication.

### Q3. SignalR or polling? When would you choose each?

**Say this first:** Polling is fine when data changes slowly and a delay of a minute is OK. SignalR is better when users must see changes within a second, or when many users watch the same data. SignalR costs more to run, because every user holds an open connection.

<details>
<summary>Deeper answer</summary>

| Need | Choice |
| --- | --- |
| A report that refreshes every 5 minutes | Polling, or a refresh button |
| Live order status, chat, notifications | SignalR |
| Progress of a long job for one user | SignalR, or polling the job status |
| Server to server events | A message queue, like Azure Service Bus, not SignalR |

SignalR also needs WebSockets enabled on Azure App Service, and scale-out planning. A simple polling call works with no extra setup.

</details>

**Follow-ups:**
- What are Server-Sent Events, and how do they compare?
- How would you show a "live" indicator to the user?

**Avoid saying:** "SignalR is always better than polling." It adds connection cost, scale-out work and reconnect logic.

### Q4. What happens when the connection drops, and how do you handle it?

**Say this first:** With `withAutomaticReconnect()`, the client retries after 0, 2, 10 and 30 seconds, then stops. After it reconnects, it has a new connection ID, so it is in no groups. I join the groups again in `onreconnected` and reload the data over HTTP, because messages sent while offline are lost.

<details>
<summary>Deeper answer</summary>

Show the state to the user. A small "Reconnecting..." banner is better than a screen that quietly stops updating. In `onclose`, which fires after the retries give up, you can start your own retry loop with a longer delay.

You can pass your own delays: `withAutomaticReconnect([0, 2000, 5000, 10000, 30000])`. Stateful reconnect in .NET 8 and later can replay messages after a short drop. It does not help after a long drop or a server restart, so the HTTP reload is still needed.

</details>

**Follow-ups:**
- Why do you lose group membership on reconnect?
- How do you avoid 1,000 clients reconnecting at the same second after a deploy? (Random delays)

**Avoid saying:** "SignalR reconnects and resends missed messages." By default, it does not resend anything.

### Q5. Should the SignalR message carry the full data, or only say that something changed?

**Say this first:** For small, safe data like a status, I send it in the message. For large or permission-sensitive data, I send only a notice like "order 42 changed". Angular then calls the API, which checks permissions and returns fresh data from SQL Server.

<details>
<summary>Deeper answer</summary>

Full data in the message:

- Faster for the user, and no extra HTTP call.
- But every user in the group gets the same payload. You must be sure all of them may see it.
- Messages can arrive out of order across reconnects. An older message may overwrite newer data.

A notice, then fetch:

- Permissions and data shape stay in one place, the API.
- Always correct after a reconnect.
- Costs one HTTP call. If 500 users get the notice at once, that is 500 calls. A small random delay spreads them out.

Many teams send a version number or `rowversion` with the message. Angular ignores a message older than the data it has.

</details>

**Follow-ups:**
- How do you stop one user from seeing another branch's orders? (Groups by permission, plus API checks)
- How would you handle messages that arrive out of order?

**Avoid saying:** "We broadcast the full record to all clients." Some of them may not be allowed to see it.

### Q6. How do you scale SignalR when the API runs on many servers in Azure?

**Say this first:** On many servers, a message sent on server A does not reach a client connected to server B. On Azure, I use Azure SignalR Service, which holds the client connections for us. Another option is a Redis backplane, which passes messages between servers.

<details>
<summary>Deeper answer</summary>

- **Azure SignalR Service:** add `builder.Services.AddSignalR().AddAzureSignalR()` with its connection string. Clients connect to the service, not to your App Service. Your servers hold fewer connections.
- **Redis backplane:** `AddStackExchangeRedis(...)`. Every server publishes messages through Redis. You still need sticky sessions, unless all clients use WebSockets with negotiation skipped.
- **App Service settings:** turn on WebSockets. With your own servers and no Azure SignalR Service, keep ARR affinity (sticky sessions) on.

Group membership lives in memory or in the service, not in your database. Do not build features that depend on it after a restart.

</details>

**Follow-ups:**
- What are sticky sessions, and why does negotiation need them?
- How does an Azure Function send to clients? (Azure SignalR Service bindings)

**Avoid saying:** "Just add more App Service instances." Messages then reach only some of the users.

### Q7. How do you test or debug SignalR in an Angular app?

**Say this first:** In the browser, the Network tab shows the WebSocket under the WS filter. You can see each message frame. In code, I put the connection behind a service, so component tests use a fake service with signals I can set.

<details>
<summary>Deeper answer</summary>

Turn on client logging with `.configureLogging(signalR.LogLevel.Information)` in development. On the server, set the `Microsoft.AspNetCore.SignalR` and `Microsoft.AspNetCore.Http.Connections` log categories to Debug for a short time.

Common problems you will see:

- A 401 on negotiate: the token is missing, or the `OnMessageReceived` path check is wrong.
- A CORS error on negotiate: the API must allow the Angular origin with credentials. You cannot use `AllowAnyOrigin` with `AllowCredentials`.
- It falls back to long polling: WebSockets are off on App Service, or a proxy blocks them.

</details>

**Follow-ups:**
- How would you write an integration test for a hub? (A .NET `HubConnection` client against `WebApplicationFactory`)
- What does it mean if the transport is long polling in production?

**Avoid saying:** "We cannot test real-time code." Wrap it, fake it in unit tests and test the hub with a real client.

## Mistakes in real projects

1. **Not joining groups again after reconnect.** The banner says "Connected", but no updates arrive. Fix: join groups in `onreconnected`.
2. **Trusting SignalR as the only source of data.** Users miss changes during a drop. Fix: reload over HTTP after connect and reconnect.
3. **Sending before saving.** The hub message goes out, then `SaveChangesAsync` fails. Users see a change that never happened. Fix: save first, then notify.
4. **WebSockets off on Azure App Service.** SignalR falls back to long polling, which is slower and heavier. Fix: turn on WebSockets in the App Service configuration.
5. **One connection per component.** Several connections per tab, and handlers run twice. Fix: one connection in a root service, and remove handlers you no longer need with `connection.off`.

## Compare with

| | SignalR | Polling with HttpClient | Server-Sent Events |
| --- | --- | --- | --- |
| Direction | Both ways | Client asks, server answers | Server to client only |
| Delay | Under a second | Up to the polling interval | Under a second |
| Server cost | One open connection per user | One request per interval per user | One open connection per user |
| Reconnect | Built into the client, configurable | Not needed | Built into the browser `EventSource` |
| Best for | Dashboards, chat, notifications | Slow-changing data | One-way live feeds |

## Where I used this

- Which screen in your project would get the most value from live updates? What do users do today to see changes?
- Did you use SignalR 2 with jQuery on .NET Framework? How did you refresh the Angular or AngularJS view?
- How did you handle a dropped connection? Did users ever see stale data?
- Where did the API run, and how did you scale the hub: Azure SignalR Service, Redis, or one server?

## Remember this

- One root Angular service owns the connection. Components read signals or Observables from it.
- JWT goes in `access_token` on the query string. Read it in `OnMessageReceived` for `/hubs` paths.
- No delivery guarantee: after a reconnect, join groups again and reload over HTTP.
- Save to SQL Server first, then notify with `IHubContext`.
- Many servers on Azure: Azure SignalR Service, or a Redis backplane with sticky sessions.
