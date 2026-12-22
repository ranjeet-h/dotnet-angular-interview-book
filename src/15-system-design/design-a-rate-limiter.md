# Design a rate limiter

> Type: D · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

A rate limiter caps how many requests a caller may send in a period. It protects the system from overload and abuse.

## Ask first

- What do we limit by: user, API key, IP address, or tenant?
- What is the limit, for example 100 requests per minute?
- Are there different plans with different limits?
- How many servers run the API?
- What happens to extra requests: reject or wait?
- Is a small over-count acceptable?

## The key decision

Which counting method do you use?

| Method | How it works | Weak point |
|---|---|---|
| Fixed window | Count per minute block | Double burst at the block edge |
| Sliding window | Count the last 60 seconds | More memory or more work |
| Token bucket | Tokens refill at a steady rate; each call takes one | Two settings to tune |
| Leaky bucket | Requests leave a queue at a steady rate | Adds waiting |

**Token bucket** is a good default. It allows short bursts but keeps the average under control.

## Big picture diagram

```mermaid
flowchart LR
    C[Client] --> G[Gateway or API]
    G --> L{Limit left?}
    L <--> R[(Redis counters)]
    L -->|yes| S[Service]
    L -->|no| X[429 Too Many Requests]
```

## Choices and trade-offs

- **In each server's memory:** very fast, no network call. With 4 servers, a user can get 4 times the limit.
- **In Redis:** one shared count. It adds a network call and a dependency.
- **At the gateway:** Azure API Management has rate limit policies. Services behind it need no code.
- **In the app:** you can use business rules, such as the user's plan.

A common mix: rough limits at the gateway, business limits in the app.

## Deep dive

ASP.NET Core 7 and later has built-in rate limiting. It counts in memory, per server.

```csharp
builder.Services.AddRateLimiter(options =>
{
    options.RejectionStatusCode = StatusCodes.Status429TooManyRequests;
    options.AddPolicy("per-user", context =>
        RateLimitPartition.GetTokenBucketLimiter(
            context.User.Identity?.Name ?? context.Connection.RemoteIpAddress?.ToString() ?? "unknown",
            _ => new TokenBucketRateLimiterOptions
            {
                TokenLimit = 100,          // largest burst
                TokensPerPeriod = 100,     // refill amount
                ReplenishmentPeriod = TimeSpan.FromMinutes(1),
                QueueLimit = 0             // reject at once
            }));
});

app.UseRateLimiter(); // after UseAuthentication, so the user is known
app.MapGet("/api/orders", () => Results.Ok()).RequireRateLimiting("per-user");
```

For many servers, keep the count in Redis. Adding one and setting the expiry must happen together. A Lua script runs as one step inside Redis.

```csharp
// StackExchange.Redis: fixed window shared by all servers
const string Script = @"
local n = redis.call('INCR', KEYS[1])
if n == 1 then redis.call('EXPIRE', KEYS[1], ARGV[1]) end
return n";

public async Task<bool> AllowAsync(IDatabase db, string user, int limit)
{
    var minute = DateTimeOffset.UtcNow.ToUnixTimeSeconds() / 60;
    var key = (RedisKey)$"rate:{user}:{minute}";
    var result = await db.ScriptEvaluateAsync(Script,
        new[] { key }, new RedisValue[] { 60 });
    return (long)result <= limit;
}
```

Reply to a blocked caller with status `429`. Add a `Retry-After` header with the seconds to wait.

The Angular client should respect it. Show a clear message, and do not retry in a tight loop.

## What can fail

- **Redis is down:** decide ahead. "Fail open" lets requests through. "Fail closed" blocks them. Login endpoints often fail closed.
- **Shared IP addresses:** an office may share one IP. Prefer user id or API key.
- **Spoofed headers:** trust `X-Forwarded-For` only from your own proxies.
- **Clock differences:** use Redis time or one source.
- **Hot keys:** one huge caller loads one Redis key. Watch for it.

## Good vs average answer

| Average | Good |
|---|---|
| A counter in a static variable | Explains the many-server problem |
| One method only | Compares methods and picks one |
| Returns 500 | Returns 429 with `Retry-After` |
| No failure plan | Chooses fail open or closed |

## Remember this

- Token bucket allows bursts and controls the average.
- In-memory limits are per server.
- Make count and expiry one atomic step.
- Return 429 and `Retry-After`.
- Decide what happens when the store is down.
