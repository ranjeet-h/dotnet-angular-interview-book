# Rate limiting

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your login API is public. One night a bot sends 5,000 password guesses per minute. Your SQL Server CPU goes to 100 percent, and real users cannot log in. In another case, one partner runs a buggy script that calls `GET /products` in a loop. Every other partner gets slow answers.

You need a rule like "each client can make only 100 calls per minute". Calls above that get a polite "slow down" answer, and the server stays healthy. That rule is **rate limiting**.

## The idea in plain words

Think of a toll plaza on a highway. Only a fixed number of cars can pass each minute. When too many cars come, the extra cars wait in a short queue. When the queue is full, new cars are turned away to another road.

- The toll booth is the **rate limiter**.
- The cars per minute is the **permit limit**.
- The short queue is the **queue limit**.
- Turning a car away is the **429 Too Many Requests** response.

**Rate limiting** means you control how many requests a client can make in a period of time. Requests above the limit are rejected or made to wait.

## How it works

1. A request comes in. The rate limiting middleware runs early in the pipeline. **Middleware** is code that runs on every request, before and after your endpoint.
2. The middleware picks a **partition key**. This is the "who is this?" value, such as the user ID, the API key or the IP address. Each key gets its own counter.
3. It asks the limiter for a **permit** (a permission to run). If a permit is free, the request goes on.
4. If no permit is free and the queue has space, the request waits in the queue.
5. If the queue is full, the request is rejected. You set the status to 429 and can add a `Retry-After` header. It tells the client how many seconds to wait.

ASP.NET Core 7 and later has four built-in algorithms:

| Algorithm | How it counts | Good for |
| --- | --- | --- |
| Fixed window | N requests per fixed time block, for example 100 per minute starting at :00 | Simple API limits |
| Sliding window | The window is split into segments, and old segments roll off one by one | Smoother limits with no burst at the window edge |
| Token bucket | A bucket holds tokens. Each request uses one. Tokens refill at a steady rate | Allowing short bursts but a steady average |
| Concurrency | At most N requests running at the same moment | Protecting a slow resource, like a report endpoint |

```mermaid
flowchart LR
    R[Request] --> K[Find partition key: user or IP]
    K --> L{Permit free?}
    L -->|Yes| E[Run endpoint]
    L -->|No| Q{Queue has space?}
    Q -->|Yes| W[Wait in queue] --> E
    Q -->|No| X[Reject: 429 + Retry-After]
```

**Fixed window edge problem:** with "100 per minute", a client can send 100 calls at 10:00:59 and 100 more at 10:01:00. That is 200 calls in 2 seconds. Sliding window and token bucket smooth this out.

## Code you would write at work

Built-in rate limiting in ASP.NET Core 7 and later. The types live in `Microsoft.AspNetCore.RateLimiting` and `System.Threading.RateLimiting`.

```csharp
// Program.cs
builder.Services.AddRateLimiter(options =>
{
    options.RejectionStatusCode = StatusCodes.Status429TooManyRequests; // the default is 503

    // A named policy: 100 calls per minute per user, or per IP if not logged in
    options.AddPolicy("per-user", httpContext =>
        RateLimitPartition.GetFixedWindowLimiter(
            partitionKey: httpContext.User.Identity?.Name
                          ?? httpContext.Connection.RemoteIpAddress?.ToString() ?? "unknown",
            factory: _ => new FixedWindowRateLimiterOptions
            {
                PermitLimit = 100,
                Window = TimeSpan.FromMinutes(1),
                QueueLimit = 0 // reject at once; do not hold requests in memory
            }));

    // A strict policy for login, to slow down password guessing
    options.AddSlidingWindowLimiter("login", o =>
    {
        o.PermitLimit = 5;
        o.Window = TimeSpan.FromMinutes(1);
        o.SegmentsPerWindow = 6; // the window moves forward every 10 seconds
    });
});

var app = builder.Build();
app.UseAuthentication();  // before the limiter, so User.Identity is known
app.UseRateLimiter();
app.MapControllers();
```

Note that the "login" policy above has one shared counter for all callers. In real code, partition it by IP like the first policy.

Attach policies to endpoints:

```csharp
[EnableRateLimiting("per-user")]          // every action in this controller
public class OrdersController : ControllerBase
{
    [HttpGet("health-ping")]
    [DisableRateLimiting]                 // monitoring should never be limited
    public IActionResult Ping() => Ok();
}

app.MapPost("/api/login", LoginHandler).RequireRateLimiting("login"); // minimal API
```

Tell the client when to try again:

```csharp
options.OnRejected = (context, token) =>
{
    if (context.Lease.TryGetMetadata(MetadataName.RetryAfter, out var retryAfter))
    {
        context.HttpContext.Response.Headers.RetryAfter =
            ((int)retryAfter.TotalSeconds).ToString(); // client waits this many seconds
    }
    return ValueTask.CompletedTask;
};
```

On .NET Framework 4.x Web API 2 there is no built-in limiter. A small action filter with `MemoryCache` was a common home-made fix:

```csharp
// Web API 2: very simple fixed window per IP (one server only)
public class ThrottleAttribute : ActionFilterAttribute
{
    public override void OnActionExecuting(HttpActionContext ctx)
    {
        var ip = HttpContext.Current.Request.UserHostAddress;
        var key = "throttle_" + ip + "_" + DateTime.UtcNow.ToString("yyyyMMddHHmm");
        var count = (int?)MemoryCache.Default.Get(key) ?? 0;
        // Not thread-safe; good enough for a rough guard, not for exact counting
        MemoryCache.Default.Set(key, count + 1, DateTimeOffset.UtcNow.AddMinutes(2));
        if (count >= 100)
            ctx.Response = ctx.Request.CreateResponse((HttpStatusCode)429, "Too many requests");
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: MVC 5, Web API 2 | Nothing built in. Teams used a custom `DelegatingHandler` or action filter, a library such as WebApiThrottle, or the IIS Dynamic IP Restrictions module. | "On .NET Framework we limited calls at IIS or in a custom handler, and later moved it to API Management." |
| ASP.NET Core 1.0 to 6 | Nothing built in. The common library was `AspNetCoreRateLimit`, set up in `appsettings.json`. | "Before .NET 7 we used AspNetCoreRateLimit." |
| ASP.NET Core 7 | Built-in rate limiting middleware: `AddRateLimiter`, `UseRateLimiter`, four algorithms, `[EnableRateLimiting]`. | "Since .NET 7 it is built in. We define named policies and attach them to endpoints." |
| ASP.NET Core 8 to 10 and later | Same middleware, with small improvements. The core API did not change. | "Same API. The main design choice is the partition key and where the limit lives." |
| Azure (any version) | Azure API Management has `rate-limit`, `rate-limit-by-key`, `quota` and `quota-by-key` policies. Azure Front Door WAF also has rate limit rules. | "For a global limit across many servers, we set it in API Management." |

## Interview questions

### Q1. What is rate limiting, and why do we need it?

**Say this first:** Rate limiting controls how many requests a client can make in a time period. It protects the API and the database from bots, abuse and buggy clients. It also keeps one noisy client from slowing down everyone else.

<details>
<summary>Deeper answer</summary>

Common reasons:

- **Security:** slow down password guessing on login and OTP endpoints.
- **Fair use:** each partner gets a fair share of the server.
- **Cost:** stop runaway scripts that would scale up your Azure bill.
- **Protection:** keep a slow resource, like a heavy report, from taking all threads.

The server answers rejected calls with **429 Too Many Requests** and often a `Retry-After` header.

</details>

**Follow-ups:**
- Which status code do you return, and what header?
- Where do you apply it: in the app, at the gateway, or both?

**Avoid saying:** "Rate limiting stops DDoS attacks." A large DDoS attack needs network-level protection, such as Azure DDoS Protection. App-level limits help only with smaller abuse.

### Q2. Explain fixed window, sliding window, token bucket and concurrency limiters.

**Say this first:** Fixed window allows N calls per fixed time block. Sliding window splits the block into segments to avoid bursts at the edge. Token bucket refills tokens at a steady rate and allows short bursts. Concurrency limits how many requests run at the same moment.

<details>
<summary>Deeper answer</summary>

- **Fixed window:** easy, but a client can double its rate at the window boundary.
- **Sliding window:** with `SegmentsPerWindow = 6` and a 1-minute window, the count moves forward every 10 seconds. This smooths the edge problem.
- **Token bucket:** `TokenLimit` is the bucket size (the biggest burst). `TokensPerPeriod` and `ReplenishmentPeriod` set the refill rate. Good when users click in bursts but the average must stay low.
- **Concurrency:** it does not care about time. It cares about how many requests are running now. Good for a CPU-heavy PDF export.

</details>

**Follow-ups:**
- Which one would you pick for a login endpoint?
- Which one would you pick for a file export endpoint?

**Avoid saying:** "They are all the same, just different names." Each counts in a different way.

### Q3. What is a partition key in rate limiting?

**Say this first:** The partition key decides who shares a counter. If the key is the user ID, each user gets their own limit. If the key is a fixed string, all callers share one limit.

<details>
<summary>Deeper answer</summary>

Common keys are the user ID, a client ID from the JWT, an API key header, or the IP address. IP is weak in India because many users share one public IP. Office networks and mobile carriers often put many people behind one IP, through NAT. One limit per IP can then block a whole office.

Behind Azure App Service, Front Door or a load balancer, `RemoteIpAddress` may be the proxy's IP. You need the forwarded headers middleware to read the real client IP from `X-Forwarded-For`.

</details>

**Follow-ups:**
- Why is IP a poor key for logged-in users?
- How do you get the real client IP behind a proxy?

**Avoid saying:** "We just limit by IP." It blocks offices that share one IP and is easy to get around with many IPs.

### Q4. Your API runs on 4 instances in Azure App Service. Does the built-in limiter still work?

**Say this first:** It works, but each instance counts on its own, in memory. So "100 per minute" really becomes about 400 per minute across 4 instances. For one global limit, I use Azure API Management in front, or a shared store like Redis.

<details>
<summary>Deeper answer</summary>

The built-in limiter keeps counters in the process memory. Counts are not shared, and they reset when the app restarts. That is fine for "protect this server" limits. It is not exact for business limits like "a partner may make 10,000 calls a day".

For business limits, put the rule at the gateway. Azure API Management has `rate-limit-by-key` for short windows and `quota-by-key` for daily or monthly totals. The key can be the subscription key or a JWT claim. Some teams write a custom limiter backed by Azure Cache for Redis instead.

</details>

**Follow-ups:**
- What is the difference between a rate limit and a quota?
- What happens to the counts when an instance restarts?

**Avoid saying:** "The limit is shared across all servers." The built-in one is in memory, per process.

### Q5. Why is the default rejection status 503, and what should you set?

**Say this first:** The built-in middleware returns 503 Service Unavailable by default. I set `RejectionStatusCode` to 429, because 429 tells the client it sent too many calls. A 503 suggests the server is broken.

<details>
<summary>Deeper answer</summary>

Clients and monitoring treat the two codes differently. Polly and similar retry tools may retry a 503 at once, which makes the load worse. A 429 with `Retry-After` tells a well-written client how long to wait. Also, 503 alerts in Application Insights can wake up the on-call person for no real outage.

</details>

**Follow-ups:**
- How do you add the Retry-After header?
- How should an Angular client react to a 429?

**Avoid saying:** "We return 400 Bad Request." The request is valid; there are just too many of them.

### Q6. Where should UseRateLimiter go in the pipeline?

**Say this first:** After authentication if the policy uses the user identity. If you call `UseRouting` yourself, put the limiter after it, so endpoint policies like `[EnableRateLimiting]` are seen. It should come before the endpoints so rejected calls do no real work.

<details>
<summary>Deeper answer</summary>

Order matters because each middleware sees only what earlier ones have set. If the limiter runs before authentication, `HttpContext.User` is empty. Then every caller falls into the IP or "unknown" partition. A global limiter (`options.GlobalLimiter`) applies to every request, with no attribute needed. You can combine a global limiter with named policies.

</details>

**Follow-ups:**
- What is the difference between `GlobalLimiter` and a named policy?
- How do you skip limits for health checks?

**Avoid saying:** "Order does not matter for middleware." Order is one of the most common pipeline bugs.

### Q7. How did you do rate limiting in .NET Framework?

**Say this first:** There was no built-in option. We used IIS Dynamic IP Restrictions for simple IP limits, or a custom Web API message handler or filter with `MemoryCache`. For partner APIs, we put the limit in a gateway like Azure API Management.

<details>
<summary>Deeper answer</summary>

A `DelegatingHandler` in Web API 2 sees every request before the controller, so it is a good place for a limiter. Libraries like WebApiThrottle did this with config for IP, client key and endpoint. Home-made counters in `MemoryCache` work on one server only. They are also not exact under heavy parallel load.

</details>

**Follow-ups:**
- How is a DelegatingHandler different from an action filter?
- Why move the limit to the gateway?

**Avoid saying:** "We could not limit calls in .NET Framework." IIS and custom handlers did the job.

## Mistakes in real projects

1. **Leaving the status at 503.** Clients retry at once and make the load worse. Fix: set `RejectionStatusCode = 429` and add `Retry-After`.
2. **Partition by IP only.** A whole office shares one IP and gets blocked. Fix: use the user or client ID when logged in, and IP only for anonymous calls.
3. **Expecting one limit across instances.** Each App Service instance counts on its own. Fix: put global or business limits in API Management.
4. **A large queue limit.** Waiting requests hold memory and threads, and users wait a long time. Fix: keep `QueueLimit` small or zero for APIs.
5. **Limiting health checks.** Azure health probes get 429 and the instance is marked unhealthy. Fix: `[DisableRateLimiting]` on health endpoints.

## Compare with

| | Rate limiting | Throttling (gateway quota) | Circuit breaker |
| --- | --- | --- | --- |
| Who it protects | Your server, from callers | Your business plan, across all servers | Your app, from a failing service it calls |
| Where it runs | In your API | In the gateway, like API Management | In the calling client, like HttpClient with Polly |
| Typical rule | 100 calls per minute per user | 10,000 calls per day per partner | Stop calling after 5 failures for 30 seconds |
| Response | 429 Too Many Requests | 429 or 403 | Fails fast, no call made |

## Where I used this

- Which endpoint in your app is most open to abuse: login, OTP, search or export?
- Did your project use API Management, Front Door or IIS rules to limit calls?
- What key did you limit by, and did it ever block real users?
- How did your Angular app handle a 429? Did it show a message or retry?

## Remember this

- Built-in since .NET 7: `AddRateLimiter`, `UseRateLimiter`, `[EnableRateLimiting]`.
- Four algorithms: fixed window, sliding window, token bucket, concurrency.
- Set `RejectionStatusCode` to 429; the default is 503. Add `Retry-After`.
- The built-in limiter is in memory, per instance. Use API Management for global limits.
- Partition by user or client ID; IP alone is weak.
</content>
</invoke>
<invoke name="Bash">
<parameter name="command">cd /mnt/project-files/dotnet-angular-interview-book; python3 tools/check/check_pages.py src/05-aspnet-core/rate-limiting.md