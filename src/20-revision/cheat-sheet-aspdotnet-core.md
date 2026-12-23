# Cheat sheet: ASP.NET Core

> Type: Guide · Checked on: 2026-12-22

## Middleware order

1. Exception handling
2. HSTS and HTTPS redirection
3. Static files
4. Routing
5. CORS
6. Authentication
7. Authorization
8. Rate limiting and your own middleware
9. Endpoints

Order matters. Authentication must run before authorization. See [middleware](../05-aspnet-core/middleware-pipeline.md).

## DI lifetimes

| Lifetime | New object | Typical use |
| --- | --- | --- |
| Transient | Every time | Small stateless helpers |
| Scoped | Once per request | `DbContext`, unit of work |
| Singleton | Once per app | Caches, factories |

A singleton must not hold a scoped service. In a `BackgroundService`, create a scope with `IServiceScopeFactory`.

## Options

| Interface | Reads new values |
| --- | --- |
| `IOptions<T>` | No |
| `IOptionsSnapshot<T>` | Once per request |
| `IOptionsMonitor<T>` | At once, with a change event |

## Filters

Authorization, resource, action, result. Exception filters handle errors from actions.

Use middleware for every request. Use a filter when you need action details.

## Status codes

| Code | Meaning |
| --- | --- |
| 200 | OK |
| 201 | Created, with a `Location` header |
| 204 | Success, no body |
| 400 | Bad input |
| 401 | Not signed in |
| 403 | Signed in, but not allowed |
| 404 | Not found |
| 409 | Conflict |
| 429 | Too many requests |
| 500 | Server error |

## Quick answers

- `[ApiController]` returns 400 on invalid models for you.
- Return errors as `ProblemDetails`.
- `IExceptionHandler` (.NET 8 and later) gives one place for errors.
- Use `IHttpClientFactory`. It avoids running out of sockets.
- Kestrel is the built-in server. IIS, Nginx or Azure can sit in front.
- Put secrets in user secrets on your machine and Key Vault in Azure.

## Caching

| Tool | Where |
| --- | --- |
| `IMemoryCache` | One server |
| `IDistributedCache` | Shared, such as Redis |
| Output caching | Whole responses (.NET 7 and later) |
| `HybridCache` | Memory plus shared cache (.NET 9 and later) |

## JWT sign-in

- A JWT is signed, not hidden. Anyone can read it.
- Check issuer, audience, expiry and signature.
- Keep access tokens short-lived. Use a refresh token to get a new one.

## Program.cs shape

```csharp
var builder = WebApplication.CreateBuilder(args);
builder.Services.AddControllers();
builder.Services.AddScoped<IClaimService, ClaimService>();

var app = builder.Build();
app.UseExceptionHandler("/error");
app.UseHttpsRedirection();
app.UseAuthentication();
app.UseAuthorization();
app.MapControllers();
app.Run();
```

## Model binding sources

| Attribute | Reads from |
| --- | --- |
| `[FromRoute]` | URL path |
| `[FromQuery]` | Query string |
| `[FromBody]` | Request body, usually JSON |
| `[FromHeader]` | Header |
| `[FromServices]` | DI container |

## Routing and REST

- Use nouns: `GET /api/claims/{id}`.
- `POST` creates, `PUT` replaces, `PATCH` changes part, `DELETE` removes.
- `GET`, `PUT` and `DELETE` should be safe to repeat. `POST` is not.
- Route constraint example: `{id:int}`.

## Authorization

```csharp
builder.Services.AddAuthorization(o =>
    o.AddPolicy("Approver", p => p.RequireClaim("role", "approver")));

[Authorize(Policy = "Approver")]
public IActionResult Approve(int id) => Ok();
```

A policy is easier to change than role names spread over many actions. Check ownership of the record too.

## Background work

| Need | Tool |
| --- | --- |
| Small in-process loop | `BackgroundService` |
| Retries, schedule and history | Hangfire |
| Scale apart from the API | Queue and a worker or Azure Function |

Work kept only in memory is lost when the app restarts.

## Logging and health

- Use `ILogger<T>` with message templates: `"Claim {ClaimId} failed"`.
- Do not log passwords, tokens or personal data.
- `AddHealthChecks` and `MapHealthChecks` give a probe URL.
- Application Insights collects requests, dependencies and errors in Azure.

## Things interviewers probe

- Why does a singleton with a scoped dependency fail?
- Why is `new HttpClient()` per call bad?
- What is the difference between a filter and middleware?
- Where does CORS apply? The browser enforces it, not other servers.

## Ten-second answers

| Question | Answer |
| --- | --- |
| What is Kestrel? | The cross-platform web server built into ASP.NET Core. |
| `Use`, `Run`, `Map`? | `Use` can call next, `Run` ends, `Map` branches by path. |
| Minimal API or controller? | Same pipeline. Pick by size and shared rules. |
| What is `IHostedService`? | Code that starts and stops with the app. |
| How do you set the environment? | `ASPNETCORE_ENVIRONMENT`. |
| Which config wins? | Later sources override earlier ones, such as environment variables over `appsettings.json`. |
| How do you version an API? | In the URL, a header or a query value. |
| What is idempotent? | Repeating the call has the same effect. |
| Where is session state? | Off by default. Add the middleware and a store. |
| How do you stop slow calls? | Timeouts, cancellation tokens and a resilience handler. |
