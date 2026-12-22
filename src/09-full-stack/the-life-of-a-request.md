# The life of a request

> Type: A · Level: Mid · Asked in: full stack, backend, frontend · Checked on: 2026-12-22

## Why this exists

A user clicks "Save" on an Angular screen. Two seconds later a green message says "Saved". In those two seconds the request passes through about ten pieces of software. Each piece can be slow or can fail.

Interviewers love the question "What happens when the user clicks Save?" It shows if you know the whole stack or only one layer. It also shows how you debug. When a page is slow, you must know every stop on the road to find the slow one.

## The idea in plain words

Think of sending a courier parcel from Pune to a Bengaluru office.

- You pack the parcel and write the address. This is Angular building the HTTP request.
- The courier finds the route and the right city. This is DNS and the network.
- A security guard at the office gate checks your ID in a register. This is HTTPS, CORS and authentication.
- The reception desk sends the parcel to the right department. This is routing.
- The department opens it, checks it and files it in a cupboard. This is your controller, your service and SQL Server.
- A reply parcel comes back on the same road. This is the HTTP response.

**The life of a request** is the full path of one HTTP call. It starts at a click in the browser. It goes through the network and the .NET API to SQL Server. Then the answer comes back and Angular updates the screen.

## How it works

Take one example: the user clicks "Save" on an order form.

1. **Angular event.** The template has `(click)="save()"`. Angular calls the component method `save()`.
2. **Service call.** The component calls `orderService.create(order)`. The service uses `HttpClient.post()`. This returns an **Observable**, which is a stream that sends nothing until someone subscribes.
3. **Interceptors.** When the component subscribes, Angular runs the HTTP **interceptors**. An interceptor is a function that sees every request and response. It adds the `Authorization` header with the JWT and maybe a correlation ID.
4. **Browser network work.** The browser looks up the API host name with **DNS** (it turns a name into an IP address). It opens a TCP connection and does the **TLS handshake** for HTTPS. It reuses an open connection when it can.
5. **CORS preflight.** If the API is on another origin, the browser may first send an `OPTIONS` request. This is the **preflight**. It asks the API, "Can this site send a POST with these headers?" A JSON body or an `Authorization` header triggers it.
6. **Azure entry point.** The request reaches Azure. It may pass Azure Front Door or Application Gateway first. These can end TLS, block attacks and balance load. Then it reaches App Service, a VM or a container.
7. **Web server.** On Windows, IIS receives it and hands it to the app through the **ASP.NET Core Module**. On Linux, **Kestrel** (the web server built into ASP.NET Core) receives it, often behind a proxy.
8. **Middleware pipeline.** ASP.NET Core passes the request through **middleware**: code that runs on every request, in order. Typical order: exception handler, HTTPS redirect, static files, routing, CORS, authentication, authorization, then the endpoint.
9. **Routing and model binding.** Routing picks `OrdersController.Create`. **Model binding** reads the JSON body into a C# object. With `[ApiController]`, a failed validation returns `400 Bad Request` before your code runs.
10. **Filters and action.** Action filters run. Then your action calls a service. The service calls EF Core.
11. **EF Core to SQL Server.** EF Core turns LINQ into SQL. It takes a connection from the **connection pool**, a set of open connections that the app reuses. It sends a parameterized query, usually through `sp_executesql`.
12. **SQL Server work.** SQL Server checks its **plan cache** for a saved plan. If none exists, it builds one. It takes locks, writes to the log, changes the data and returns the result.
13. **Back up the stack.** EF Core reads the result. Your code maps the entity to a DTO. **System.Text.Json** turns the DTO into JSON. The middleware runs again in reverse order on the way out.
14. **Angular gets the answer.** `HttpClient` parses the JSON. Interceptors see the response. The Observable emits the value. Your component sets a signal or a property. **Change detection** updates the DOM, and the user sees "Saved".

```mermaid
sequenceDiagram
    participant U as User
    participant NG as Angular (component, service, interceptor)
    participant AZ as Azure Front Door / App Service
    participant API as ASP.NET Core (middleware, controller)
    participant EF as EF Core
    participant DB as SQL Server
    U->>NG: click Save
    NG->>AZ: OPTIONS (preflight, only if cross-origin)
    AZ-->>NG: 204 + CORS headers
    NG->>AZ: POST /api/orders + Bearer token
    AZ->>API: forward request
    API->>API: auth, routing, model binding, validation
    API->>EF: service.CreateAsync(dto)
    EF->>DB: INSERT via sp_executesql
    DB-->>EF: new Id
    EF-->>API: entity with Id
    API-->>NG: 201 Created + JSON
    NG-->>U: signal updates, screen shows "Saved"
```

## Code you would write at work

The Angular side, from click to HTTP call (Angular 17 and later, standalone):

```typescript
// order-form.component.ts
export class OrderFormComponent {
  private orders = inject(OrderService);
  saved = signal(false);

  save(order: OrderDto) {
    // Nothing is sent until subscribe. One subscribe means one request.
    this.orders.create(order).subscribe({
      next: () => this.saved.set(true),       // the signal updates the screen
      error: err => console.error(err)         // a global interceptor shows the message
    });
  }
}

// correlation.interceptor.ts (Angular 15 and later, functional interceptor)
export const correlationInterceptor: HttpInterceptorFn = (req, next) =>
  // The same ID shows in browser logs, API logs and Application Insights.
  next(req.clone({ setHeaders: { 'X-Correlation-Id': crypto.randomUUID() } }));
```

The API side. Middleware order decides what runs first (ASP.NET Core 8 and later):

```csharp
// Program.cs
var app = builder.Build();

app.UseExceptionHandler();   // first, so it catches errors from everything below
app.UseHttpsRedirection();
app.UseCors("SpaPolicy");    // must answer the preflight before auth rejects it
app.UseAuthentication();     // who are you? reads the JWT
app.UseAuthorization();      // are you allowed? checks [Authorize]
app.MapControllers();
app.Run();
```

The controller passes the cancellation token down to SQL Server:

```csharp
[ApiController]
[Route("api/orders")]
[Authorize]
public class OrdersController(IOrderService orders) : ControllerBase
{
    [HttpPost]
    public async Task<ActionResult<OrderDto>> Create(CreateOrderDto dto, CancellationToken ct)
    {
        // ct is cancelled if the browser drops the request, so SQL Server stops too.
        var created = await orders.CreateAsync(dto, ct);
        return CreatedAtAction(nameof(GetById), new { id = created.Id }, created);
    }

    [HttpGet("{id:int}")]
    public async Task<ActionResult<OrderDto>> GetById(int id, CancellationToken ct) =>
        await orders.GetAsync(id, ct) is { } order ? order : NotFound();
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS (1.x) | `$http` returns a promise. `$httpProvider.interceptors` adds headers. The digest cycle updates the screen. | "In AngularJS a promise came back, not an Observable, and the digest cycle updated the view." |
| Angular 2 to 14 | `HttpClient` (from Angular 4.3) returns an Observable. Interceptors are classes that implement `HttpInterceptor`. Zone.js triggers change detection. | "We had a class interceptor registered with `HTTP_INTERCEPTORS`." |
| Angular 15 and later | `provideHttpClient(withInterceptors([...]))` with functional interceptors. Signals and zoneless change detection arrive in later versions. | "Now interceptors are plain functions, and signals tell Angular what changed." |
| .NET Framework 4.x (MVC 5, Web API 2) | IIS runs the app inside the `w3wp.exe` worker process. The **integrated pipeline** runs HTTP modules, then MVC or Web API. Web API 2 adds message handlers and filters. `Global.asax` sets things up. | "In our 4.6.1 app, IIS modules and `Global.asax` events played the role that middleware plays in Core." |
| ASP.NET Core (all versions to .NET 10) | Kestrel serves the app. IIS can host it in-process or forward to Kestrel as a reverse proxy. The middleware pipeline handles every request. | "In Core, everything is middleware, and the order in `Program.cs` matters." |
| SQL Server (all versions) | Parse, find or build a plan, run it, return rows. The plan cache and connection pool work the same way across versions. | "The connection pool lives in the .NET app, not in SQL Server." |

## Interview questions

### Q1. What happens when a user clicks Save until the screen shows "Saved"?

**Say this first:** Angular calls the component method, which calls a service that uses `HttpClient`. Interceptors add the token, and the browser sends the request to the API in Azure. ASP.NET Core runs middleware, routing, model binding and the controller. EF Core writes to SQL Server, and the JSON answer comes back and updates the screen.

<details>
<summary>Deeper answer</summary>

Walk the layers in order, and name one thing that can go wrong at each:

1. Angular: the event binding calls `save()`. If nobody subscribes, no request is sent.
2. Interceptors: they add the JWT and a correlation ID.
3. Browser: DNS, TCP, TLS, and a CORS preflight if the API is on another origin.
4. Azure: Front Door or Application Gateway, then App Service.
5. ASP.NET Core: middleware in order, then routing, model binding, validation and filters.
6. Service and EF Core: LINQ to SQL, a pooled connection, a parameterized query.
7. SQL Server: plan cache, locks, write to the log, commit.
8. Back: entity to DTO, DTO to JSON, middleware in reverse, Angular parses JSON, change detection updates the DOM.

Keep it to about one minute. Then ask, "Shall I go deeper into any layer?"

</details>

**Follow-ups:**
- Where would you add logging to find a slow step?
- What changes if the API and Angular app are on the same domain?

**Avoid saying:** "Angular calls the database." Angular only calls the API. The browser never talks to SQL Server.

### Q2. What is a CORS preflight, and when does the browser send it?

**Say this first:** A preflight is an `OPTIONS` request the browser sends before the real request when the API is on another origin. It asks the API which methods and headers it allows. The browser sends it for requests that are not "simple", for example a JSON body or an `Authorization` header.

<details>
<summary>Deeper answer</summary>

An **origin** is the scheme, host and port together. `https://app.contoso.com` and `https://api.contoso.com` are different origins.

A simple request is a GET, HEAD or POST with only basic headers and a basic content type, like a form post. Anything else gets a preflight. The API must answer with headers such as `Access-Control-Allow-Origin` and `Access-Control-Allow-Headers`. The browser can cache this answer for a while, using `Access-Control-Max-Age`.

CORS is a browser rule. Postman and server-to-server calls ignore it. Put `UseCors` before `UseAuthentication`, because the preflight carries no token.

</details>

**Follow-ups:**
- How do you avoid CORS fully? (serve Angular and the API from the same origin, or use a proxy)
- What does `ng serve` proxy config do?

**Avoid saying:** "CORS protects the API from hackers." It protects users in the browser. It does not stop a script or Postman.

### Q3. In what order does middleware run, and why does the order matter?

**Say this first:** Middleware runs in the order you add it in `Program.cs` on the way in, and in reverse order on the way out. Order matters because each one can stop the request or depend on an earlier one. For example, authentication must run before authorization.

<details>
<summary>Deeper answer</summary>

A common safe order is: exception handler, HSTS and HTTPS redirect, static files, routing, CORS, authentication, authorization, then endpoints.

- The exception handler goes first so it can catch errors from everything after it.
- Static files go early so a CSS file does not pay for authentication.
- If `UseAuthorization` runs before `UseAuthentication`, the user always looks anonymous, so `[Authorize]` returns 401.

In .NET Framework, IIS modules and `Global.asax` events like `Application_BeginRequest` and `Application_AuthenticateRequest` did a similar job.

</details>

**Follow-ups:**
- What is the difference between `Use`, `Run` and `Map`?
- Where do you put custom logging middleware?

**Avoid saying:** "The order does not matter, ASP.NET Core sorts them." It runs them in your order.

### Q4. A page is slow. How do you find which layer is slow?

**Say this first:** I start in the browser Network tab and look at the timing of the API call. If the server time is high, I check Application Insights for that request and its dependency calls. If SQL Server is slow, I check the query plan and Query Store.

<details>
<summary>Deeper answer</summary>

1. **Browser:** the Network tab splits time into DNS, connection, TLS, waiting for the server, and download. A long "waiting" time means the server is slow. Many small calls in a row mean the front end needs to batch.
2. **Angular:** check for repeated calls, like two `async` pipes on one Observable.
3. **API:** Application Insights shows each request with its dependencies (SQL, HTTP) and their times. The correlation ID links browser and server logs.
4. **SQL Server:** look at the actual execution plan, missing indexes, and Query Store for regressed queries. Check for blocking.
5. **EF Core:** check for N+1 queries, tracking on read-only queries, or loading too many columns.

</details>

**Follow-ups:**
- What is an N+1 query?
- How do you log the SQL that EF Core sends?

**Avoid saying:** "I would add more servers." Find the slow layer first.

### Q5. What happens if the user leaves the page while the request is still running?

**Say this first:** If the component unsubscribes, `HttpClient` aborts the browser request. On the server, `HttpContext.RequestAborted` is cancelled. If I pass that `CancellationToken` down to EF Core, the SQL query is cancelled too.

<details>
<summary>Deeper answer</summary>

In Angular, the `async` pipe, `takeUntilDestroyed()` and `switchMap` all unsubscribe for you. Unsubscribing an HTTP call cancels it in the browser.

In ASP.NET Core, an action can take a `CancellationToken` parameter. It is bound to `HttpContext.RequestAborted`. Pass it to `ToListAsync(ct)` or `SaveChangesAsync(ct)`.

Be careful with writes. If the INSERT already committed, the data is saved even though the user left. So cancel only reads freely. For writes, make the operation idempotent, so a retry does not create a duplicate.

</details>

**Follow-ups:**
- What is an idempotency key?
- How does Web API 2 pass a cancellation token? (also as an action parameter)

**Avoid saying:** "The server stops by itself." It keeps working unless your code watches the token.

### Q6. How does a request reach your code under IIS, in .NET Framework and in ASP.NET Core?

**Say this first:** In .NET Framework, IIS runs the app inside its worker process, `w3wp.exe`. The integrated pipeline calls HTTP modules and then MVC or Web API. In ASP.NET Core, IIS uses the ASP.NET Core Module. It either runs the app in-process or forwards the request to Kestrel.

<details>
<summary>Deeper answer</summary>

- **.NET Framework:** `http.sys` (the Windows kernel HTTP listener) receives the request. IIS sends it to the app pool's `w3wp.exe`. The integrated pipeline runs modules such as authentication and session. Then the MVC or Web API handler runs your controller.
- **ASP.NET Core in-process:** the app runs inside `w3wp.exe` using an IIS server, not Kestrel. This is faster because there is no extra hop.
- **ASP.NET Core out-of-process:** IIS acts as a reverse proxy and forwards to Kestrel running in `dotnet.exe`.
- **Linux or containers:** Kestrel serves the app, often behind Nginx or an Azure load balancer.

</details>

**Follow-ups:**
- What is an app pool, and why recycle it?
- What does `web.config` still do in ASP.NET Core under IIS?

**Avoid saying:** "ASP.NET Core cannot run on IIS." It runs on IIS through the ASP.NET Core Module.

### Q7. What does it mean that HttpClient Observables are "cold"?

**Say this first:** A cold Observable starts its work only when someone subscribes. So `http.get()` sends nothing until you subscribe. If you subscribe twice, it sends two requests.

<details>
<summary>Deeper answer</summary>

This explains two common bugs:

- A method calls `http.post()` and never subscribes. No request is sent, and the save silently does nothing.
- A template uses `orders$ | async` in two places. That is two subscriptions, so the API is called twice. Fix it with one `@if (orders$ | async; as orders)` block, `shareReplay(1)`, or `toSignal()`.

The `HttpClient` Observable emits one value and then completes. So you do not need to unsubscribe to stop a memory leak after it finishes. You unsubscribe to cancel a call that is still running.

</details>

**Follow-ups:**
- What does `shareReplay(1)` do?
- How does `toSignal()` subscribe?

**Avoid saying:** "HttpClient sends the request when you call get." It sends on subscribe.

### Q8. Where does connection pooling fit in this flow?

**Say this first:** Opening a real SQL Server connection is slow. So ADO.NET keeps a pool of open connections inside the .NET process. EF Core takes one from the pool for the query and returns it when done.

<details>
<summary>Deeper answer</summary>

The pool is per connection string, per process. When you call `Open()`, ADO.NET gives you a free pooled connection. When you call `Close()` or `Dispose()`, it goes back to the pool, still open. The default maximum pool size is 100.

If code leaks connections, or many slow queries run at once, the pool runs out. Then requests wait and fail with a timeout saying the pool reached its max size. The fix is to dispose connections with `using`, keep queries fast, and use async calls.

</details>

**Follow-ups:**
- What happens if you change the connection string slightly in each request?
- Is the pool in SQL Server or in the app?

**Avoid saying:** "SQL Server keeps the pool." The pool is in the client app.

## Mistakes in real projects

1. **Forgetting to subscribe.** The service method returns an Observable, but the component never subscribes, so nothing is sent. Fix: subscribe, or use the `async` pipe or `toSignal()`.
2. **Calling the API twice by accident.** Two `async` pipes on one Observable send two requests. Fix: subscribe once, or use `shareReplay(1)`.
3. **Blocking on async code in the API.** Using `.Result` or `.Wait()` blocks a thread pool thread. Under load the app hangs. In .NET Framework it can deadlock. Fix: use `async` and `await` all the way.
4. **Wrong middleware order.** `UseCors` after `UseAuthentication`, or `UseAuthorization` before `UseAuthentication`. Fix: follow the standard order and test a cross-origin call.
5. **Returning EF entities as JSON.** Navigation properties cause loops or load huge graphs. Fix: map to DTOs that hold only what the screen needs.

## Compare with

| Step | .NET Framework 4.x (MVC 5, Web API 2) | ASP.NET Core |
| --- | --- | --- |
| Web server | IIS only | Kestrel, with or without IIS or Nginx |
| Code on every request | HTTP modules, `Global.asax` events, Web API message handlers | Middleware in `Program.cs` |
| Setup at start | `Global.asax` `Application_Start`, `WebApiConfig` | `Program.cs` with `WebApplication` |
| Configuration | `web.config` | `appsettings.json`, environment variables, Azure App Configuration |
| Data access | EF6 or ADO.NET | EF Core, Dapper or ADO.NET |
| JSON | Newtonsoft.Json by default in Web API 2 | System.Text.Json by default |

## Where I used this

- Pick one screen in your project. Can you name every layer its main API call passes through?
- Did you ever fix a slow page? Which layer was slow, and how did you find it?
- Did you ever see a CORS error in the browser? What was the cause and the fix?
- In your .NET Framework app, what did `Global.asax` or a custom HTTP module do on each request?

## Remember this

- Click, component, service, interceptor, browser, Azure, IIS or Kestrel, middleware, controller, EF Core, SQL Server, and back.
- `HttpClient` sends nothing until you subscribe. Two subscriptions mean two requests.
- Middleware runs in your order on the way in and in reverse on the way out.
- Pass `CancellationToken` from the action down to EF Core.
- To debug a slow page, measure each layer: Network tab, Application Insights, then the SQL plan.
