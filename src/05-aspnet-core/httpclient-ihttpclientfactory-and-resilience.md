# HttpClient, IHttpClientFactory and resilience

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your API calls a payment gateway. A developer writes `using (var client = new HttpClient())` inside the method, so it is "cleaned up" each time. In testing, all is fine. During a sale, the server starts failing with "Only one usage of each socket address is normally permitted". The machine has run out of free ports, because each closed connection still holds its port for a while.

Another team keeps one static `HttpClient` forever. That fixes the ports. But when the payment gateway moves to a new IP address, the app keeps calling the old one until it restarts. And when the gateway has a 2-second hiccup, every order fails, because nothing retries.

`IHttpClientFactory` fixes the first two problems. **Resilience** policies, like retry and circuit breaker, fix the third.

## The idea in plain words

Think of a company car pool. Employees do not buy a new car for every trip, and they do not keep one car for ten years either. The transport desk keeps a pool of cars. It hands one out per trip, and it replaces old cars on a schedule.

- A trip is one HTTP call.
- The car is the **HttpMessageHandler**, which holds the real network connections.
- The transport desk is **IHttpClientFactory**.
- Replacing old cars on a schedule is the **handler lifetime**, which also picks up DNS changes.

**HttpClient** is the .NET class that sends HTTP requests. **IHttpClientFactory** is a service that creates `HttpClient` objects for you and reuses the expensive handlers underneath. **Resilience** means your calls survive short failures, using retries, timeouts and circuit breakers.

## How it works

1. You register a client in `Program.cs` with `AddHttpClient`. You give it a base address, headers and policies.
2. A class asks for `HttpClient` (typed client) or `IHttpClientFactory` (named client) in its constructor.
3. The factory gives you a new, light `HttpClient` object. Underneath, it reuses a pooled handler. A **handler** is the object that owns the TCP connections.
4. Each handler lives for 2 minutes by default. After that, the factory makes a new one for new clients. New handlers look up DNS again, so IP changes are picked up.
5. You can add **delegating handlers** to the chain. A delegating handler is a small class that runs on every request, like middleware for outgoing calls. Use it for auth tokens, logging or a correlation ID.
6. Resilience handlers sit in the same chain. They retry failed calls, stop calls that take too long, and stop calling a service that keeps failing.

```mermaid
flowchart LR
    S[Your service] --> C[HttpClient]
    C --> A[Auth token handler]
    A --> R[Resilience handler: timeout, retry, circuit breaker]
    R --> P[Pooled primary handler: real connections]
    P --> G[Payment gateway]
```

The three main resilience ideas:

- **Retry:** if a call fails with a short-term error (a 5xx, a 408 or a network error), try again after a small, growing wait. The growing wait is called **exponential backoff**. Adding a small random amount to it is called **jitter**.
- **Timeout:** stop waiting after N seconds, so threads are not stuck.
- **Circuit breaker:** after many failures, stop calling the service for a while and fail fast. It has three states. **Closed** means calls go through. **Open** means calls fail at once. **Half-open** means one test call is allowed to see if the service is back.

## Code you would write at work

A typed client with the standard resilience handler (.NET 8 and later, package `Microsoft.Extensions.Http.Resilience`):

```csharp
// Program.cs
builder.Services.AddHttpClient<IPaymentClient, PaymentClient>(client =>
{
    client.BaseAddress = new Uri(builder.Configuration["Payment:BaseUrl"]!);
})
.AddHttpMessageHandler<CorrelationIdHandler>()  // runs on every outgoing call
.AddStandardResilienceHandler(o =>                // timeout + retry + circuit breaker
    o.Retry.DisableForUnsafeHttpMethods());       // never retry POST, PUT, PATCH or DELETE blindly

builder.Services.AddTransient<CorrelationIdHandler>(); // handlers must be registered too
```

```csharp
public class PaymentClient : IPaymentClient
{
    private readonly HttpClient _http;
    public PaymentClient(HttpClient http) => _http = http; // the factory passes a configured client

    public async Task<PaymentResult?> GetStatusAsync(string paymentId, CancellationToken ct)
    {
        // Pass the token so a cancelled request also cancels the outgoing call
        return await _http.GetFromJsonAsync<PaymentResult>($"payments/{paymentId}", ct);
    }
}
```

A delegating handler that adds a header to every call:

```csharp
public class CorrelationIdHandler : DelegatingHandler
{
    protected override Task<HttpResponseMessage> SendAsync(
        HttpRequestMessage request, CancellationToken ct)
    {
        request.Headers.TryAddWithoutValidation("x-correlation-id", Guid.NewGuid().ToString());
        return base.SendAsync(request, ct); // pass the call to the next handler
    }
}
```

The older style with Polly v7 (`Microsoft.Extensions.Http.Polly`, from ASP.NET Core 2.1). You will still see it in many projects.

```csharp
services.AddHttpClient<CatalogClient>()
    // retry 3 times on 5xx, 408 or network errors: wait 2s, 4s, 8s
    .AddTransientHttpErrorPolicy(p =>
        p.WaitAndRetryAsync(3, attempt => TimeSpan.FromSeconds(Math.Pow(2, attempt))))
    // after 5 failures in a row, stop calling for 30 seconds
    .AddTransientHttpErrorPolicy(p =>
        p.CircuitBreakerAsync(5, TimeSpan.FromSeconds(30)));
```

On .NET Framework 4.x, the usual safe pattern is one shared `HttpClient` for the whole app:

```csharp
// .NET Framework 4.x: reuse one client; never create one per request
public static class PaymentApi
{
    public static readonly HttpClient Client = new HttpClient
    {
        BaseAddress = new Uri(ConfigurationManager.AppSettings["PaymentBaseUrl"]),
        Timeout = TimeSpan.FromSeconds(30) // the default is 100 seconds, too long for a web request
    };
}
```

On .NET Core 2.1 and later, a long-lived client can also handle DNS changes by itself:

```csharp
// Without the factory: one static client, connections recycled every 2 minutes
private static readonly HttpClient Client = new HttpClient(new SocketsHttpHandler
{
    PooledConnectionLifetime = TimeSpan.FromMinutes(2)
});
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | `HttpClient` exists (since 4.5). No factory built in. Best practice: one static client per base address. DNS and connection limits are tuned through `ServicePointManager`, for example `ConnectionLeaseTimeout` and `DefaultConnectionLimit`. Retries with Polly. | "On .NET Framework we kept one static HttpClient and used Polly for retries." |
| .NET Framework 4.6.2 and later | You can use `Microsoft.Extensions.Http` with a `ServiceCollection` to get the factory. Newer package versions need 4.6.2 or later; check the package page for your version. | "The factory can be used on Framework too, through the Microsoft.Extensions packages." |
| ASP.NET Core 2.1 | `IHttpClientFactory` added. `SocketsHttpHandler` became the default handler. Polly integration through `Microsoft.Extensions.Http.Polly`. | "The factory came in 2.1 to fix socket exhaustion and DNS issues." |
| ASP.NET Core 3.0 to 7 | Same factory. `GetFromJsonAsync` and `PostAsJsonAsync` helpers came in .NET 5 (`System.Net.Http.Json`). | "We used typed clients with Polly policies." |
| .NET 8 to 10 and later | `Microsoft.Extensions.Http.Resilience`, built on Polly v8. `AddStandardResilienceHandler()` gives rate limiter, total timeout, retry, circuit breaker and attempt timeout in one call. `AddResilienceHandler` for custom pipelines. | "Since .NET 8 we use AddStandardResilienceHandler instead of writing Polly policies by hand." |

## Interview questions

### Q1. Why should you not create a new HttpClient for every request?

**Say this first:** Each new `HttpClient` opens new connections. When you dispose it, the sockets stay in a TIME_WAIT state for a while. Under load, the server runs out of ports. This is called **socket exhaustion**.

<details>
<summary>Deeper answer</summary>

`HttpClient` implements `IDisposable`, so developers wrap it in `using`. That is the trap. The connection cleanup at the operating system level does not end when `Dispose` runs. Each closed connection keeps its local port for a few minutes. Thousands of requests per minute can use up all ports. The error often says "Only one usage of each socket address is normally permitted".

The fix is to reuse handlers. Use `IHttpClientFactory`, or one long-lived client.

</details>

**Follow-ups:**
- Then why not keep one static HttpClient forever?
- Is it okay to dispose an HttpClient that came from the factory?

**Avoid saying:** "HttpClient is disposable, so always wrap it in using." That is the cause of the bug.

### Q2. What problem does IHttpClientFactory solve?

**Say this first:** It solves two problems. It reuses the expensive handlers, so there is no socket exhaustion. And it recycles each handler after 2 minutes by default, so DNS changes are picked up. It also gives one place to set base address, headers and policies.

<details>
<summary>Deeper answer</summary>

A static `HttpClient` fixes sockets but never looks up DNS again. In Azure, this matters during a slot swap, a failover or a Traffic Manager change. The factory keeps a pool of handlers. Each `CreateClient` call returns a new light `HttpClient` that uses a pooled handler. Old handlers are disposed once no client uses them. You can change the lifetime with `.SetHandlerLifetime(TimeSpan.FromMinutes(5))`.

The factory also adds logging for each outgoing call, and it works with DI.

</details>

**Follow-ups:**
- How else can you fix the DNS problem without the factory? (`PooledConnectionLifetime`)
- How long does a handler live by default?

**Avoid saying:** "The factory makes HttpClient a singleton." It hands out new clients; only the handlers are pooled.

### Q3. What are named clients and typed clients?

**Say this first:** A named client is registered with a name, and you get it with `factory.CreateClient("payments")`. A typed client is a class that takes `HttpClient` in its constructor. The factory sets it up and injects it. I prefer typed clients, because the API calls live in one class and are easy to mock.

<details>
<summary>Deeper answer</summary>

```csharp
// Named
builder.Services.AddHttpClient("github", c => c.BaseAddress = new Uri("https://api.github.com/"));
var client = _factory.CreateClient("github");

// Typed
builder.Services.AddHttpClient<GitHubClient>(c => c.BaseAddress = new Uri("https://api.github.com/"));
public class GitHubClient(HttpClient http) { /* methods that call GitHub */ }
```

A typed client is registered as **transient**. Do not inject a typed client into a singleton. The singleton would keep one handler forever, which brings back the DNS problem.

There is also a basic way: inject `IHttpClientFactory` and call `CreateClient()` with no name.

</details>

**Follow-ups:**
- Why should you not inject a typed client into a singleton?
- How do you unit test code that uses a typed client?

**Avoid saying:** "Typed clients are singletons." They are transient.

### Q4. What is a circuit breaker, and how is it different from retry?

**Say this first:** Retry tries the same call again after a short wait. It helps with short glitches. A circuit breaker stops calling a service that keeps failing, so you fail fast and give it time to recover. Retry is for a 2-second blip; a circuit breaker is for a 5-minute outage.

<details>
<summary>Deeper answer</summary>

Without a breaker, every request waits for a timeout during an outage. Threads pile up and your own API goes down too. This is a **cascading failure**.

The breaker has three states:

1. **Closed:** calls flow. It counts failures.
2. **Open:** after too many failures, calls fail at once for a break time, for example 30 seconds.
3. **Half-open:** after the break, one test call goes through. Success closes the circuit. Failure opens it again.

Put the retry outside the breaker. Then retries stop at once when the circuit is open.

</details>

**Follow-ups:**
- What should the user see when the circuit is open?
- How do you choose the number of failures and the break time?

**Avoid saying:** "We retry 10 times so the call always works." Many retries make an outage worse for the other service.

### Q5. Which calls is it safe to retry?

**Say this first:** Calls that are idempotent, which means running them twice has the same effect as once. GET, PUT and DELETE are usually safe. A POST that creates an order or takes money is not safe unless the API supports an idempotency key.

<details>
<summary>Deeper answer</summary>

Picture this. The payment POST reached the gateway and charged the card. Then the network dropped before the answer came back. A blind retry charges the card again.

The fix is an **idempotency key**. The client sends a unique ID in a header with the request. The server saves the result per key, and a retry with the same key returns the saved result. Many payment gateways support this.

Also retry only short-term errors: 5xx, 408, 429 and network errors. Never retry 400 or 401. Those fail the same way every time.

</details>

**Follow-ups:**
- How would you build idempotency on your own API?
- Should you retry a 429? (Yes, after the `Retry-After` time.)

**Avoid saying:** "Retry every failed call." That can duplicate payments and orders.

### Q6. What does AddStandardResilienceHandler do?

**Say this first:** It is a .NET 8 helper that adds a ready-made resilience pipeline to an `HttpClient`. It includes a rate limiter, a total timeout, retry, a circuit breaker and a per-attempt timeout. It is built on Polly v8, and you can change each setting with options.

<details>
<summary>Deeper answer</summary>

The handlers run in this order, from outside to inside:

1. Rate limiter.
2. Total request timeout (30 seconds by default).
3. Retry (3 retries by default, with backoff and jitter).
4. Circuit breaker.
5. Attempt timeout (10 seconds by default).

Check the docs for your package version, because defaults can change.

One trap: the standard retry applies to every HTTP method, including POST. Turn it off for unsafe methods with `o.Retry.DisableForUnsafeHttpMethods()`. Newer package versions have this method. PUT and DELETE are idempotent by HTTP rules. Turn retry back on for them only if your API really behaves that way.

Change the defaults like this:

```csharp
.AddStandardResilienceHandler(o =>
{
    o.Retry.MaxRetryAttempts = 2;
    o.AttemptTimeout.Timeout = TimeSpan.FromSeconds(5);
});
```

For a custom pipeline, use `AddResilienceHandler("name", builder => builder.AddRetry(...).AddTimeout(...))`.

</details>

**Follow-ups:**
- How does this relate to the older `AddTransientHttpErrorPolicy`?
- How does `HttpClient.Timeout` interact with the resilience timeouts?

**Avoid saying:** "It replaces the need for timeouts." It adds timeouts; you still need to set sensible values.

### Q7. How did you call external APIs safely in .NET Framework?

**Say this first:** We kept one static `HttpClient` per base address for the whole app, set a shorter timeout, and used Polly for retries. We tuned `ServicePointManager` settings like `DefaultConnectionLimit` when we had many parallel calls.

<details>
<summary>Deeper answer</summary>

On .NET Framework, `HttpClient` uses `HttpWebRequest` underneath. Connections per host are controlled by `ServicePointManager.DefaultConnectionLimit`. ASP.NET sets this based on CPU count when `autoConfig` is on; a console app or Windows service often gets a low default of 2. For DNS changes, you could set `ConnectionLeaseTimeout` on the `ServicePoint` for that host.

Polly v7 works on .NET Framework:

```csharp
var policy = Policy.Handle<HttpRequestException>()
    .WaitAndRetryAsync(3, i => TimeSpan.FromSeconds(Math.Pow(2, i)));
var response = await policy.ExecuteAsync(() => PaymentApi.Client.GetAsync("status"));
```

</details>

**Follow-ups:**
- What does `ConfigureAwait(false)` have to do with HttpClient calls in ASP.NET MVC 5?
- What changed when you moved to .NET Core?

**Avoid saying:** "We used WebClient for everything." `WebClient` is old and has no async-first design or factory support.

### Q8. Why should you pass a CancellationToken to HttpClient calls?

**Say this first:** If the user closes the page, ASP.NET Core cancels `HttpContext.RequestAborted`. When I pass that token down to `HttpClient`, the outgoing call stops too. Without it, the server keeps waiting for an answer nobody needs.

<details>
<summary>Deeper answer</summary>

In a controller, add a `CancellationToken ct` parameter. ASP.NET Core binds it to the request's abort token. Pass `ct` to `GetAsync`, `SendAsync` and EF Core calls. A timeout also shows up as a `TaskCanceledException`, so log the difference between "user left" and "call timed out".

</details>

**Follow-ups:**
- How do you tell a timeout from a user cancel?
- What happens to a retry when the token is cancelled?

**Avoid saying:** "Cancellation tokens are only for background jobs." They matter for every web request.

## Mistakes in real projects

1. **`new HttpClient()` inside a `using` per call.** Ports run out under load. Fix: use `IHttpClientFactory` or one long-lived client.
2. **Static client with no connection lifetime.** DNS changes are never seen after a failover. Fix: the factory, or `PooledConnectionLifetime` on .NET Core.
3. **Retrying non-idempotent POSTs.** Customers get charged twice. Fix: retry only safe methods, or use idempotency keys.
4. **The 100-second default timeout.** One slow partner holds request threads for over a minute. Fix: set a short timeout or attempt timeout per client.
5. **Typed client inside a singleton.** The handler is never recycled. Fix: inject `IHttpClientFactory` into the singleton and create clients when needed.

## Compare with

| | Static HttpClient | IHttpClientFactory | new HttpClient per call |
| --- | --- | --- | --- |
| Socket exhaustion | No | No | Yes, under load |
| Picks up DNS changes | Only with `PooledConnectionLifetime` (.NET Core 2.1+) | Yes, handler recycled every 2 minutes | Yes, but at a high cost |
| Config in one place | Manual | Yes, in `Program.cs` | No |
| Policies and handlers | Manual | `AddHttpMessageHandler`, resilience handlers | No |
| Works on .NET Framework | Yes | With the Microsoft.Extensions packages | Yes, but do not do it |

## Where I used this

- Which external APIs does your app call: payment, SMS, email, a partner system?
- How is `HttpClient` created today in your .NET Framework code? Is it static or per call?
- Did you ever see a timeout or socket error in production from an outgoing call? What did you change?
- Which calls in your app would be unsafe to retry, and how would you protect them?

## Remember this

- Never `new HttpClient()` per request: it causes socket exhaustion.
- `IHttpClientFactory` (.NET Core 2.1+) pools handlers and recycles them every 2 minutes by default.
- Prefer typed clients. They are transient; do not keep them in a singleton.
- Retry short errors with backoff; use a circuit breaker for longer outages; set timeouts.
- .NET 8+: `AddStandardResilienceHandler()`. Retry only idempotent calls.
