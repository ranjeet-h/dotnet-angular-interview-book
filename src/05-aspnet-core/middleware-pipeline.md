# Middleware pipeline

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Every request needs the same jobs done. Log it. Catch errors. Check the login. Add a correlation ID. Compress the response. You do not want to repeat this code in every controller.

In .NET Framework, IIS raised events and HTTP modules did these jobs. That tied the app to IIS. ASP.NET Core puts these jobs in a chain of small steps called the **middleware pipeline**. You decide the steps and their order in `Program.cs`.

Interviewers love this topic. Order bugs here are common, and they break login, CORS and error handling.

## The idea in plain words

Think of the security at an airport. You pass a ticket check, then a bag scan, then a body scan, then the boarding gate. Each counter can stop you and send you back. When you pass, you move to the next counter.

Now imagine you must walk back out the same way, through every counter in reverse. Each counter can look at you again on the way out. That is how middleware works.

**Middleware** is code that runs on every request. Each piece can do work before the next piece, call the next piece, and do work after it returns. The chain of all pieces is the **request pipeline**.

## How it works

1. A request arrives at Kestrel. ASP.NET Core wraps it in an `HttpContext` object. This holds the request, the response, the user and more.
2. The first middleware runs. It can read or change the request.
3. It calls `next(context)` to pass control to the next middleware.
4. This repeats until an endpoint, like a controller action, writes the response.
5. Control comes back in reverse order. Each middleware can run code after `next` returns.
6. If a middleware does not call `next`, the request stops there. This is called **short-circuiting**. Static files and auth failures work this way.

```mermaid
flowchart LR
    Req[Request] --> M1[Exception handler]
    M1 --> M2[HTTPS redirect]
    M2 --> M3[Routing]
    M3 --> M4[Authentication]
    M4 --> M5[Authorization]
    M5 --> E[Endpoint: controller]
    E -.response.-> M5
    M5 -.-> M4
    M4 -.-> M3
    M3 -.-> M2
    M2 -.-> M1
    M1 -.-> Res[Response]
```

There are four ways to add middleware:

| Method | What it does |
| --- | --- |
| `app.Use(...)` | Adds a step that can call the next step. |
| `app.Run(...)` | Adds a **terminal** step. It never calls next. Anything after it never runs. |
| `app.Map("/path", ...)` | Makes a branch for requests whose path starts with `/path`. The branch does not join back. |
| `app.UseWhen(condition, ...)` | Makes a branch for requests that match a condition. The branch joins back to the main pipeline. |

`app.MapWhen` is like `Map`, but uses a condition instead of a path. Like `Map`, it does not join back.

## Code you would write at work

A small example to see the order (ASP.NET Core 6 and later):

```csharp
var app = WebApplication.Create(args);

app.Use(async (context, next) =>
{
    Console.WriteLine("A before");
    await next(context);              // pass to the next middleware
    Console.WriteLine("A after");     // runs on the way back
});

app.Use(async (context, next) =>
{
    Console.WriteLine("B before");
    await next(context);
    Console.WriteLine("B after");
});

app.Run(async context =>
{
    Console.WriteLine("Terminal");
    await context.Response.WriteAsync("Hello"); // terminal: no next
});

app.Run();
// Output for one request: A before, B before, Terminal, B after, A after
```

A real custom middleware class: add a correlation ID to every request and response.

```csharp
public class CorrelationIdMiddleware
{
    private const string Header = "X-Correlation-ID";
    private readonly RequestDelegate _next;

    public CorrelationIdMiddleware(RequestDelegate next) => _next = next; // created once for the app

    // Scoped services go here as parameters, not in the constructor
    public async Task InvokeAsync(HttpContext context, ILogger<CorrelationIdMiddleware> logger)
    {
        var id = context.Request.Headers[Header].FirstOrDefault() ?? Guid.NewGuid().ToString();
        context.Response.OnStarting(() =>
        {
            context.Response.Headers[Header] = id; // set before headers are sent
            return Task.CompletedTask;
        });

        using (logger.BeginScope(new Dictionary<string, object> { ["CorrelationId"] = id }))
        {
            await _next(context); // every log line in this request now has the ID
        }
    }
}

// Program.cs
app.UseMiddleware<CorrelationIdMiddleware>();
```

The usual order in `Program.cs`, as the docs suggest:

```csharp
app.UseExceptionHandler("/error"); // first: catches errors from everything after it
app.UseMiddleware<CorrelationIdMiddleware>(); // early, so later logs carry the ID
app.UseHsts();
app.UseHttpsRedirection();
app.UseStaticFiles();              // short-circuits for files, so auth does not run for them
app.UseRouting();                  // picks the endpoint
app.UseCors("SpaPolicy");          // after routing, before auth
app.UseAuthentication();           // sets context.User
app.UseAuthorization();            // checks context.User against the endpoint's policy
app.MapControllers();
```

The same idea in .NET Framework 4.x is an **HTTP module**. It hooks IIS events:

```csharp
// .NET Framework 4.x, registered in web.config under <system.webServer><modules>
public class CorrelationModule : IHttpModule
{
    public void Init(HttpApplication app)
    {
        app.BeginRequest += (s, e) =>
            HttpContext.Current.Items["CorrelationId"] = Guid.NewGuid().ToString(); // runs on every request
    }
    public void Dispose() { }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: WebForms, MVC 5, Web API 2 on IIS | No middleware. **HTTP modules** subscribe to IIS events such as `BeginRequest`, `AuthenticateRequest` and `EndRequest`. **HTTP handlers** produce the response. Registered in `web.config`. | "In our .NET Framework app, cross-cutting work was in HTTP modules or Global.asax events." |
| .NET Framework 4.x with OWIN (Katana) | Real middleware with `app.Use(...)` in an OWIN `Startup` class. Used for Web API self-host, SignalR 2 and OAuth bearer tokens. | "OWIN brought the middleware idea to .NET Framework. Core took it further." |
| ASP.NET Core 1.0 to 2.2 | Middleware pipeline in `Startup.Configure`. MVC was one big middleware at the end. | "The pipeline was there from the start." |
| ASP.NET Core 3.0 to 5 | **Endpoint routing**: `UseRouting` picks the endpoint early, `UseEndpoints` runs it. Middleware in between, like auth and CORS, can read the chosen endpoint. | "From 3.0, routing is split in two, so auth can see the endpoint's attributes." |
| ASP.NET Core 6 to 10 and later | Same pipeline, written in `Program.cs`. `WebApplication` adds `UseRouting` and `UseEndpoints` for you. A new `app.Use` overload passes `next` as a `RequestDelegate`, so you call `next(context)`. | "Same idea. Minimal hosting just adds routing for me, and I call next(context)." |

## Interview questions

### Q1. What is middleware in ASP.NET Core?

**Say this first:** Middleware is code that runs on every HTTP request in a chain. Each piece can work before and after the next piece, or stop the request. Together they form the request pipeline, which you set up in `Program.cs`.

<details>
<summary>Deeper answer</summary>

Each middleware gets the `HttpContext` and a delegate to the next middleware. A **delegate** is a reference to a method. Built-in examples are the exception handler, HTTPS redirection, static files, routing, CORS, authentication and authorization.

You add middleware with `Use`, `Run`, `Map`, `MapWhen` and `UseWhen`. Or you write a class and add it with `UseMiddleware<T>()`. The order you add them is the order they run.

</details>

**Follow-ups:**
- What is the difference between middleware and an HTTP module?
- What is a request delegate?

**Avoid saying:** "Middleware runs only before the controller." It runs before and after.

### Q2. What is the difference between Use, Run and Map?

**Say this first:** `Use` adds middleware that can call the next one. `Run` adds terminal middleware that never calls next, so the pipeline ends there. `Map` creates a separate branch for one path prefix.

<details>
<summary>Deeper answer</summary>

```csharp
app.Map("/ping", branch =>
    branch.Run(ctx => ctx.Response.WriteAsync("pong"))); // only for /ping
```

Inside a `Map` branch, the matched part moves from `Request.Path` to `Request.PathBase`. `MapWhen` branches on any condition, like a header. `UseWhen` also branches on a condition, but rejoins the main pipeline unless the branch short-circuits. Any middleware added after `app.Run(...)` never runs.

</details>

**Follow-ups:**
- When would you use `UseWhen` instead of `MapWhen`?
- What happens to middleware added after `Run`?

**Avoid saying:** "`Map` is the same as `MapGet`." `MapGet` maps an endpoint for one HTTP verb. `Map` on `IApplicationBuilder` makes a pipeline branch.

### Q3. Why does middleware order matter? Give an example.

**Say this first:** Each middleware only sees what earlier middleware did. For example, `UseAuthentication` must come before `UseAuthorization`. Authorization checks `context.User`, and authentication is what sets it. If the order is wrong, every user looks anonymous and gets a 401.

<details>
<summary>Deeper answer</summary>

More examples:

- `UseExceptionHandler` goes first. It can only catch errors from middleware that runs after it.
- `UseCors` goes after `UseRouting` and before `UseAuthentication`. A browser preflight (`OPTIONS`) request has no token. If auth runs first, the preflight fails.
- `UseStaticFiles` goes early. It serves the file and short-circuits, so auth and MVC do not run for images and scripts.
- `UseRouting` must come before middleware that reads the chosen endpoint, like authorization.

</details>

**Follow-ups:**
- Where would you put response compression?
- Where would you put a custom logging middleware?

**Avoid saying:** "ASP.NET Core sorts middleware for you." It runs them in the order you add them.

### Q4. How do you write custom middleware?

**Say this first:** I write a class with a constructor that takes `RequestDelegate next`, and an `InvokeAsync(HttpContext context)` method. Inside I do my work and call `await _next(context)`. Then I add it with `app.UseMiddleware<MyMiddleware>()`, often through an extension method like `app.UseCorrelationId()`.

<details>
<summary>Deeper answer</summary>

There are two styles:

- **Convention-based** (the common one). ASP.NET Core creates the class **once** for the whole app. So it acts like a singleton. Put scoped services, like a `DbContext`, as extra parameters of `InvokeAsync`, not in the constructor.
- **Factory-based.** The class implements `IMiddleware`. You register it in DI, for example `AddTransient<MyMiddleware>()`. It is created per request from the container, so constructor injection of scoped services is fine.

</details>

**Follow-ups:**
- Why can you not inject a `DbContext` into a convention-based middleware constructor?
- How do you unit test a middleware? (Create a `DefaultHttpContext` and a fake `next`.)

**Avoid saying:** "I inject the DbContext in the constructor." That causes a captive dependency, because the middleware lives for the whole app.

### Q5. What is short-circuiting?

**Say this first:** Short-circuiting means a middleware writes the response and does not call `next`. The rest of the pipeline does not run. Static files, CORS preflight answers and a failed auth check work like this.

<details>
<summary>Deeper answer</summary>

```csharp
app.Use(async (context, next) =>
{
    if (!context.Request.Headers.ContainsKey("X-Api-Key"))
    {
        context.Response.StatusCode = StatusCodes.Status401Unauthorized;
        return;                    // stop here, do not call next
    }
    await next(context);
});
```

This saves work. One rule: once the response has started, you cannot change the status code or headers. Check `context.Response.HasStarted` if you are not sure. To add headers late, use `Response.OnStarting`.

</details>

**Follow-ups:**
- What error do you get if you set a header after the body started?
- Would you build API key checks as middleware or as an authentication handler?

**Avoid saying:** "Short-circuiting throws an exception to stop the request." It just returns without calling next.

### Q6. What do UseRouting and UseEndpoints do?

**Say this first:** `UseRouting` looks at the URL and picks the matching endpoint. `UseEndpoints` runs that endpoint. Middleware between them, like CORS and authorization, can see which endpoint was picked and read its attributes, like `[Authorize]`.

<details>
<summary>Deeper answer</summary>

This split is called **endpoint routing**, added in ASP.NET Core 3.0. Your own middleware can read the chosen endpoint too:

```csharp
var endpoint = context.GetEndpoint();
var skip = endpoint?.Metadata.GetMetadata<SkipAuditAttribute>() != null;
```

In .NET 6 and later, `WebApplication` adds `UseRouting` at the start and `UseEndpoints` at the end for you. You call `UseRouting` yourself only when you need it at a specific place.

</details>

**Follow-ups:**
- What happens if you call `UseAuthorization` before `UseRouting`?
- What is endpoint metadata?

**Avoid saying:** "UseRouting runs the controller." It only selects the endpoint.

### Q7. How is middleware different from an HTTP module in .NET Framework?

**Say this first:** HTTP modules hook into fixed IIS events, like `BeginRequest` and `AuthenticateRequest`, and they need IIS and `System.Web`. Middleware is a plain chain of delegates that you order yourself in code. It runs on Kestrel, on Linux and in tests.

<details>
<summary>Deeper answer</summary>

When moving a module to Core:

- Code in `BeginRequest` becomes code before `await next(context)`.
- Code in `EndRequest` becomes code after it.
- Settings in `web.config` move to the options pattern.

HTTP handlers, which produce a response for a file type or path, become endpoints or terminal middleware.

</details>

**Follow-ups:**
- Have you moved a module to middleware? What was hard?
- What was OWIN?

**Avoid saying:** "Middleware is just a new name for modules." The event model is gone. Order is now in your hands.

## Mistakes in real projects

1. **Auth before routing, or authorization before authentication.** Every request gets 401 or `[AllowAnonymous]` is ignored. Fix: routing, then CORS, then authentication, then authorization.
2. **Exception handler added late.** Errors in earlier middleware return a raw 500 with no logging. Fix: add `UseExceptionHandler` first.
3. **Scoped service in a middleware constructor.** One `DbContext` is shared by all requests and fails under load. Fix: take it as an `InvokeAsync` parameter, or use `IMiddleware`.
4. **Writing headers after the body has started.** You get "Headers are read-only, response has already started". Fix: set headers before `next`, or in `Response.OnStarting`.
5. **Reading the request body in middleware and leaving the stream at the end.** The controller then sees an empty body. Fix: call `context.Request.EnableBuffering()`, read, then set `Body.Position = 0`.

## Compare with

| | Middleware (Core) | HTTP module (.NET Framework) | Filter (MVC) |
| --- | --- | --- | --- |
| Runs for | Every request, including static files | Every request through IIS | Only MVC actions |
| Order set by | Order in `Program.cs` | IIS event order and `web.config` | Filter type, scope and `Order` |
| Knows about | `HttpContext` and the chosen endpoint | `HttpContext` | Action, arguments, `ModelState`, result |
| Needs IIS | No | Yes | No |
| Good for | Logging, errors, CORS, auth, headers | Same jobs in old apps | Validation, audit per action |

## Where I used this

- Which custom middleware or HTTP module have you written? Correlation ID, request logging, tenant lookup?
- Did you ever fix a bug caused by middleware order? What was wrong?
- How does your app catch and log unhandled errors, and where is that in the pipeline?
- Did you move an HTTP module to middleware during a migration?

## Remember this

- Middleware runs in the order you add it, then in reverse on the way back.
- `Use` can call next. `Run` ends the pipeline. `Map` branches by path.
- Exception handler first. Then HTTPS, static files, routing, CORS, authentication, authorization, endpoints.
- Convention middleware lives for the whole app: put scoped services in `InvokeAsync`.
- .NET Framework used HTTP modules and IIS events; OWIN was the bridge.
