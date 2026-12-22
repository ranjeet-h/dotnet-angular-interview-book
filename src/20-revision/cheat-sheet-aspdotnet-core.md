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
