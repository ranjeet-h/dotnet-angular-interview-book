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

### Sizing the store

Example numbers: 100,000 active users, one counter each, about 100 bytes a key. That is about 10 MB. The load is the issue, not the memory. 5,000 requests a second means 5,000 Redis calls a second.

### Token bucket in Redis

```csharp
// Two values per user: tokens left and the last refill time. Redis's own clock is used.
const string Bucket = @"
local capacity, rate = tonumber(ARGV[1]), tonumber(ARGV[2])   -- rate: tokens per second
local t = redis.call('TIME')
local now = tonumber(t[1]) + tonumber(t[2]) / 1000000
local data = redis.call('HMGET', KEYS[1], 'tokens', 'ts')
local tokens = tonumber(data[1]) or capacity
local ts = tonumber(data[2]) or now
tokens = math.min(capacity, tokens + (now - ts) * rate)
local allowed = 0
if tokens >= 1 then tokens = tokens - 1; allowed = 1 end
redis.call('HSET', KEYS[1], 'tokens', tokens, 'ts', now)
redis.call('EXPIRE', KEYS[1], math.ceil(capacity / rate) * 2)
return allowed";
```

The whole script runs as one step, so two servers cannot spend the same token.

### A worked trace

Capacity 5, refill 1 token a second.

| Time | Action | Tokens after |
|---|---|---|
| 0 s | 5 calls at once | 0 |
| 0.5 s | 1 call | rejected, 0.5 |
| 2 s | 1 call | 1 left |
| 30 s | idle | back to 5, not 30 |

### Telling the client

```csharp
options.OnRejected = async (context, ct) =>
{
    if (context.Lease.TryGetMetadata(MetadataName.RetryAfter, out var wait))
        context.HttpContext.Response.Headers.RetryAfter =
            ((int)wait.TotalSeconds).ToString();

    await context.HttpContext.Response.WriteAsync("Too many requests", ct);
};
```

Not every limiter gives a retry time, so the check matters.

### In Angular

```typescript
export const tooManyRequests: HttpInterceptorFn = (req, next) => {
  const notices = inject(NoticeService);
  return next(req).pipe(
    catchError((error: HttpErrorResponse) => {
      if (error.status === 429) {
        notices.show('Too many requests. Please wait a moment.');
      }
      return throwError(() => error);
    }),
  );
};
```

### Older and edge options

.NET Framework 4.6.1 has no built-in limiter. Use a message handler or a library, or limit at IIS or the gateway. Azure API Management has `rate-limit` and `rate-limit-by-key` policies.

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

## Interview questions

### Q1. Which algorithm would you use?

**Say this first:** Token bucket: it allows short bursts and holds the average rate.

<details>
<summary>Deeper answer</summary>

Fixed window is simplest but allows a double burst at the edge. Sliding window is smoother and costs more.

</details>

**Follow-ups:**
- Show the edge problem with numbers.

### Q2. What is the edge problem in a fixed window?

**Say this first:** A caller can spend the whole limit at 10:00:59 and again at 10:01:00.

<details>
<summary>Deeper answer</summary>

With 100 a minute, that is 200 calls in two seconds. A sliding window or token bucket avoids it.

</details>

**Follow-ups:**
- Is that always a problem?

### Q3. How do you limit across 10 servers?

**Say this first:** Keep the count in a shared store such as Redis and update it in one atomic step.

<details>
<summary>Deeper answer</summary>

Read then write from the app has a race. To save calls, each server can take a small batch of tokens, at the cost of accuracy.

</details>

**Follow-ups:**
- What does atomic mean?

**Avoid saying:** "Each server has a counter, so it is fine."

### Q4. Where should the limiter sit?

**Say this first:** Rough limits at the edge, business limits in the app.

<details>
<summary>Deeper answer</summary>

The edge stops floods before they use app resources. The app knows the user, plan and cost of an action.

</details>

**Follow-ups:**
- Is this enough against a large attack?

### Q5. Redis is down. Allow or block?

**Say this first:** It depends on the endpoint. Allow for reads; block or limit locally for login.

<details>
<summary>Deeper answer</summary>

Set a short timeout on Redis calls, so the limiter does not slow every request. Alert at once.

</details>

**Follow-ups:**
- What is a local fallback?

### Q6. What do you limit by?

**Say this first:** User or API key when known, IP address when not.

<details>
<summary>Deeper answer</summary>

Login needs two limits: per account and per IP. Otherwise one of the two attacks gets through.

</details>

**Follow-ups:**
- How can a limit lock out a real user?

### Q7. How is rate limiting different from throttling and quotas?

**Say this first:** Rate limiting caps calls per short period. A quota caps a long period. Throttling slows callers down.

<details>
<summary>Deeper answer</summary>

People mix these words, so say what you mean. A monthly API plan is a quota and needs durable counting.

</details>

**Follow-ups:**
- Where would you store a monthly quota?

### Q8. A customer says they are blocked although they are under the limit. How do you check?

**Say this first:** I log the key, the policy and the count for each rejection, then look at theirs.

<details>
<summary>Deeper answer</summary>

Common causes are a shared IP key, a proxy that hides the real address, and retries that count twice. Another is that all servers share a limit the customer thinks is per server.

</details>

**Follow-ups:**
- How do you get the real client IP behind a proxy?

## Common mistakes

- Returning 500 or 403 instead of 429.
- A client that retries at once after 429.
- Keys that never expire, so Redis grows.
- One global limit, so one heavy user blocks everyone.

## Remember this

- Token bucket allows bursts and controls the average.
- In-memory limits are per server.
- Make count and expiry one atomic step.
- Return 429 and `Retry-After`.
- Decide what happens when the store is down.
