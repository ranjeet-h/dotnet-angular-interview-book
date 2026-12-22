# HttpClient and CORS in Web API 2

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Two problems show up in almost every .NET Framework project that has an Angular front end.

First, your Web API 2 service must call other APIs, like a payment gateway or a GST service. A developer writes `using (var client = new HttpClient())` inside each call. Under load the server runs out of sockets, and calls start to fail.

Second, the Angular app on `http://localhost:4200` calls the API on `https://localhost:44300`. Postman works fine, but the browser shows a red "blocked by CORS policy" error. Both problems are common interview questions, so this page covers them together.

## The idea in plain words

**HttpClient** is like a company cab service. Booking a new cab and a new driver for every short trip is slow and wasteful. You keep a few cabs ready and reuse them. A TCP connection is the cab. Reusing one `HttpClient` reuses its connections.

**CORS** is like a society guard who calls a flat before letting a visitor in. The visitor is the Angular page, and it comes from outside. The guard is the browser. The guard calls the flat, which is the API, to ask if visitors from 4200 are allowed. Only if the flat says yes does the guard let the visitor in.

- **HttpClient** is the .NET class for sending HTTP requests and reading responses. It lives in `System.Net.Http`, since .NET Framework 4.5.
- **CORS (Cross-Origin Resource Sharing)** is a set of HTTP headers. With them, a server tells the browser which other origins may call it. An **origin** is the scheme, host and port together, like `http://localhost:4200`.

## How it works

**HttpClient on .NET Framework:**

1. `HttpClient` sends requests through a handler, `HttpClientHandler`. The handler keeps a pool of open TCP connections.
2. When you dispose an `HttpClient`, its connections close. But Windows keeps each closed socket in a `TIME_WAIT` state for a few minutes.
3. If you create and dispose a client on every call, thousands of sockets pile up in `TIME_WAIT`. This is called **socket exhaustion**.
4. So you create one `HttpClient` and share it. It is safe to use from many threads for `SendAsync`, `GetAsync` and `PostAsync`.
5. A shared client has one side effect. It keeps connections open and may not notice a DNS change, for example after an Azure slot swap or failover. On .NET Framework you fix this with `ServicePoint.ConnectionLeaseTimeout`, which closes connections after a set time.

**CORS in the browser:**

1. Angular calls an API on another origin. The browser checks if this is a "simple" request (GET, HEAD or POST with simple headers).
2. If not simple, the browser first sends a **preflight** request. A preflight is an `OPTIONS` request that asks, "May I send PUT with an Authorization header?" Adding `Authorization` or `Content-Type: application/json` always makes a preflight.
3. The API answers with headers like `Access-Control-Allow-Origin` and `Access-Control-Allow-Methods`.
4. If the answer allows it, the browser sends the real request. If not, the browser blocks the response and shows a CORS error in the console.

```mermaid
sequenceDiagram
    participant A as Angular app (localhost:4200)
    participant B as Browser
    participant S as Web API 2 (localhost:44300)
    A->>B: PUT /api/orders/5 with Authorization header
    B->>S: OPTIONS /api/orders/5 (preflight)
    S-->>B: 200, Access-Control-Allow-Origin: http://localhost:4200
    B->>S: PUT /api/orders/5
    S-->>B: 200 with data and CORS headers
    B-->>A: Response
```

CORS is checked by the **browser**, not the server. Postman, a console app or another server ignore it. That is why Postman works and the browser does not.

## Code you would write at work

**One shared HttpClient** (Web API 2 on .NET Framework 4.6.1, with the `Microsoft.AspNet.WebApi.Client` package for `ReadAsAsync`):

```csharp
public class GstApiClient
{
    // One client for the whole app: connections are reused, sockets are not wasted
    private static readonly HttpClient Client = CreateClient();

    private static HttpClient CreateClient()
    {
        var baseUri = new Uri("https://gst-api.example.com/");
        // Close pooled connections every 60 seconds so DNS changes are picked up
        ServicePointManager.FindServicePoint(baseUri).ConnectionLeaseTimeout = 60 * 1000;
        return new HttpClient { BaseAddress = baseUri, Timeout = TimeSpan.FromSeconds(30) };
    }

    public async Task<GstDetails> GetAsync(string gstin, CancellationToken token)
    {
        // Headers that change per call go on the request, not on the shared client
        var request = new HttpRequestMessage(HttpMethod.Get, "v1/gstin/" + gstin);
        request.Headers.Add("X-Api-Key", ConfigurationManager.AppSettings["GstApiKey"]);

        using (var response = await Client.SendAsync(request, token).ConfigureAwait(false))
        {
            response.EnsureSuccessStatusCode(); // throws for 4xx and 5xx
            return await response.Content.ReadAsAsync<GstDetails>().ConfigureAwait(false);
        }
    }
}
```

**Enable CORS in Web API 2** with the `Microsoft.AspNet.WebApi.Cors` package:

```csharp
public static class WebApiConfig
{
    public static void Register(HttpConfiguration config)
    {
        // Global policy: only our Angular sites, any header, any method
        var cors = new EnableCorsAttribute(
            origins: "http://localhost:4200,https://payroll.contoso.com",
            headers: "*",
            methods: "*");
        config.EnableCors(cors);

        config.MapHttpAttributeRoutes();
    }
}
```

**Per-controller rules** override the global one:

```csharp
[EnableCors(origins: "https://partner.example.com", headers: "*", methods: "GET")]
public class RatesController : ApiController { /* read-only for the partner */ }

[DisableCors] // this controller is for server-to-server calls only
public class InternalJobsController : ApiController { }
```

**Angular dev proxy** avoids CORS during local development. The browser calls `localhost:4200` only, and the Angular dev server forwards to the API:

```json
{
  "/api": {
    "target": "https://localhost:44300",
    "secure": false,
    "changeOrigin": true
  }
}
```

Save it as `proxy.conf.json`, then run `ng serve --proxy-config proxy.conf.json`.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.0 and older | `WebClient` and `HttpWebRequest`. No `HttpClient` in the box. | "Old code used WebClient or HttpWebRequest, which are synchronous-first." |
| .NET Framework 4.5 to 4.8.x, Web API 2 | `HttpClient` in `System.Net.Http`. Share one instance. Tune DNS with `ServicePointManager` and `ConnectionLeaseTimeout`. CORS through `Microsoft.AspNet.WebApi.Cors` (Web API 2 and later) or `Microsoft.Owin.Cors`. | "We used a static HttpClient and EnableCors with a list of allowed origins." |
| .NET Core 2.1 and later | `IHttpClientFactory` with `services.AddHttpClient`. It pools and recycles handlers, so DNS and sockets are both handled. Typed clients and Polly for retries. | "In Core, I use typed clients from IHttpClientFactory instead of a static client." |
| ASP.NET Core 6 to 10 and later | `builder.Services.AddHttpClient<T>()`. CORS with `builder.Services.AddCors(...)` and `app.UseCors("PolicyName")`. .NET 8 added `Microsoft.Extensions.Http.Resilience` for retry and circuit breaker. | "CORS is built in. UseCors must come after UseRouting and before UseAuthorization." |

`IHttpClientFactory` comes from the `Microsoft.Extensions.Http` package. That package targets .NET Standard 2.0, so a .NET Framework app can use it too. Check the package docs for your Framework version.

## Interview questions

### Q1. Why should we not create a new HttpClient for every request?

**Say this first:** Each disposed `HttpClient` leaves its sockets in `TIME_WAIT` for a few minutes. Under load, the server runs out of sockets and calls fail. So we create one client and reuse it, or use `IHttpClientFactory` in .NET Core.

<details>
<summary>Deeper answer</summary>

`HttpClient` implements `IDisposable`, so many developers wrap it in `using`. But the costly part is the handler and its connection pool, not the client object. A shared client reuses warm connections, which also saves the TLS handshake time.

A static client has one problem: it can keep using an old IP after a DNS change. On .NET Framework, set `ConnectionLeaseTimeout` on the `ServicePoint`. In .NET Core 2.1 and later, `IHttpClientFactory` recycles handlers, by default every 2 minutes. `SocketsHttpHandler.PooledConnectionLifetime` is another option in .NET Core.

</details>

**Follow-ups:**
- Is `HttpClient` thread-safe?
- What is a typed client in `IHttpClientFactory`?

**Avoid saying:** "HttpClient must always be in a using block because it is IDisposable." That is the cause of socket exhaustion.

### Q2. Is HttpClient thread-safe? What should not be changed on a shared client?

**Say this first:** The send methods, like `GetAsync`, `PostAsync` and `SendAsync`, are safe to call from many threads at once. But changing properties such as `BaseAddress`, `Timeout` or `DefaultRequestHeaders` while requests are running is not safe.

<details>
<summary>Deeper answer</summary>

Set the shared client up once, at start. For data that changes per call, like a user token or a correlation ID, create an `HttpRequestMessage` and add headers to it. If you put a user's token in `DefaultRequestHeaders` on a shared client, another user's call may send it. That is a security bug, not only a thread bug.

</details>

**Follow-ups:**
- How do you send a different bearer token per user?
- What is the default `Timeout`? (100 seconds)

**Avoid saying:** "HttpClient is fully thread-safe, so I set headers on it anywhere."

### Q3. What is a deadlock with HttpClient in classic ASP.NET, and how do you avoid it?

**Say this first:** In classic ASP.NET, if you call `.Result` or `.Wait()` on an async HttpClient call, the request thread blocks. The `await` inside wants to come back to that same request context, so both wait forever. The fix is async all the way, and `ConfigureAwait(false)` in library code.

<details>
<summary>Deeper answer</summary>

Classic ASP.NET has a `SynchronizationContext`. It lets only one thread run code for a request at a time. `.Result` holds that context while it waits. The continuation after `await` needs the same context, so it never runs.

```csharp
// Bad in MVC 5 or Web API 2 on .NET Framework: can hang the request
public string Get() => _client.GetStringAsync("rates").Result;

// Good: async action, awaits all the way up
public async Task<string> Get() => await _client.GetStringAsync("rates");
```

ASP.NET Core has no `SynchronizationContext`, so this exact deadlock does not happen there. Blocking is still bad there, because it wastes thread-pool threads.

</details>

**Follow-ups:**
- What does `ConfigureAwait(false)` do?
- Why is `async void` dangerous in Web API?

**Avoid saying:** "Use `Task.Run(...).Result` to fix it." It hides the problem and wastes a thread.

### Q4. What is CORS, and why does Postman work when the browser fails?

**Say this first:** CORS lets a server tell the browser which other origins may read its responses. The browser enforces the same-origin policy, so it blocks cross-origin calls unless the server sends the right headers. Postman is not a browser, so it does not apply CORS at all.

<details>
<summary>Deeper answer</summary>

The **same-origin policy** is a browser rule. A page from one origin cannot read responses from another origin. Origin means scheme, host and port. So `http://localhost:4200` and `https://localhost:44300` are different origins.

CORS is not a security wall for your API. Any non-browser client can still call it. CORS only protects users' browsers from other sites reading data with their login. Real API security still needs authentication.

</details>

**Follow-ups:**
- What makes two URLs the same origin?
- Is CORS a replacement for authentication? (No)

**Avoid saying:** "CORS protects my API from hackers." It only controls what browsers allow.

### Q5. What is a preflight request?

**Say this first:** A preflight is an `OPTIONS` request the browser sends before the real call. It asks the server if the method and headers are allowed. The browser sends it for methods like PUT and DELETE, and for headers like `Authorization` or `Content-Type: application/json`.

<details>
<summary>Deeper answer</summary>

The preflight carries `Origin`, `Access-Control-Request-Method` and `Access-Control-Request-Headers`. The server replies with `Access-Control-Allow-Origin`, `Access-Control-Allow-Methods` and `Access-Control-Allow-Headers`. It can also send `Access-Control-Max-Age`, so the browser caches the answer and skips preflights for a while.

On IIS, a common bug is that `OPTIONS` never reaches Web API. An IIS handler such as `OPTIONSVerbHandler` answers it first, with no CORS headers. The fix is to remove that handler in web.config, so the Web API handler gets `OPTIONS`.

</details>

**Follow-ups:**
- How do you reduce the number of preflight calls? (`Access-Control-Max-Age`, or the same origin through a proxy)
- Does a simple GET need a preflight?

**Avoid saying:** "The preflight is sent by Angular." The browser sends it. Angular code never sees it.

### Q6. How do you enable CORS in Web API 2? Can you use "*"?

**Say this first:** Install `Microsoft.AspNet.WebApi.Cors`, call `config.EnableCors()`, and add `[EnableCors]` globally or on controllers with the allowed origins. A `*` origin is fine for public, read-only data. For anything with logins, list the exact origins.

<details>
<summary>Deeper answer</summary>

If the API needs cookies or Windows auth from the browser, set `SupportsCredentials = true` on the attribute. Then the origin cannot be `*`. The CORS rules say a wildcard origin is not allowed with credentials, and browsers enforce that.

Keep the origins list in config, so dev, QA and production can differ. On Azure App Service, there is also a platform CORS setting. Use either that or your code, not both, or you get duplicate headers.

</details>

**Follow-ups:**
- What does `[DisableCors]` do?
- What is the difference between `Microsoft.Owin.Cors` and `Microsoft.AspNet.WebApi.Cors`?

**Avoid saying:** "Add `Access-Control-Allow-Origin: *` in web.config custom headers." It does not handle preflights well and often duplicates headers.

### Q7. You get "The 'Access-Control-Allow-Origin' header contains multiple values". What happened?

**Say this first:** Two places add the CORS header. Usually OWIN CORS and Web API CORS are both on, or web.config custom headers add one more. The fix is to keep only one CORS setup.

<details>
<summary>Deeper answer</summary>

Look in four places:

- `app.UseCors(...)` in the OWIN `Startup` class.
- `config.EnableCors(...)` in `WebApiConfig`.
- `<customHeaders>` in web.config under `system.webServer`.
- The CORS blade in Azure App Service or a CORS policy in Azure API Management.

Pick one. If the app uses OWIN token middleware, OWIN CORS (`Microsoft.Owin.Cors`) is the better choice. It also covers the `/Token` endpoint, which Web API CORS cannot see.

</details>

**Follow-ups:**
- How do you debug CORS? (browser Network tab, check the preflight response headers)
- Why does the `/Token` endpoint fail CORS when controllers work?

**Avoid saying:** "Turn off CORS in the browser." It only hides the issue on your machine.

## Mistakes in real projects

1. **`new HttpClient()` in a `using` block per call.** Sockets run out under load. Fix: one static client, or `IHttpClientFactory`.
2. **Per-user token in `DefaultRequestHeaders` of a shared client.** One user's token leaks into another user's call. Fix: set it on each `HttpRequestMessage`.
3. **`.Result` on async calls inside MVC 5 or Web API 2 actions.** Requests hang. Fix: make the action `async` and `await` all the way.
4. **CORS set in two places.** The browser rejects duplicate headers. Fix: one setup only, either OWIN, Web API or Azure.
5. **TLS errors when calling Azure or bank APIs** ("Could not create SSL/TLS secure channel"). Old targets may not use TLS 1.2 by default. Fix: target 4.7 or later, or set `ServicePointManager.SecurityProtocol` to include TLS 1.2.

## Compare with

| | CORS | JSONP (old trick) | Same-origin proxy |
| --- | --- | --- | --- |
| How it works | Server sends allow headers | Loads data as a script tag | Front end and API share one origin |
| HTTP methods | All | GET only | All |
| Security | Good, with exact origins | Poor, runs remote script | Good |
| When to use | Normal choice for SPAs | Never in new code | Dev proxy, or Azure Front Door and gateways |

## Where I used this

- Which outside APIs did your Web API 2 service call, and how did you share the `HttpClient`?
- Did you ever see socket errors or hanging requests under load? What was the fix?
- How did your Angular app reach the API in dev and in production: CORS or a proxy?
- Did you ever debug a CORS error? Which header was wrong?

## Remember this

- Share one `HttpClient`. In .NET Core, use `IHttpClientFactory`.
- Never `.Result` or `.Wait()` on async calls in classic ASP.NET; it can deadlock.
- CORS is enforced by the browser. Postman ignores it.
- Preflight = browser `OPTIONS` call before PUT, DELETE, or custom headers.
- Enable CORS in one place only, with exact origins when logins are involved.
