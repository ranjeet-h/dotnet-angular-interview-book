# Caching to reduce load

> Type: D · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

A **cache** is a fast copy of data kept close to where you need it. Interviewers ask when to use one and how to keep it correct.

## Ask first

- Is the data read far more often than it changes?
- How old can the data be and still be acceptable?
- Is it the same for all users, or different per user?
- How many servers run the app?

## The key decision

**Decide how stale the data may be.** That choice sets the expiry time and how you clear the cache.

A shop keeps popular items on the counter. It does not walk to the store room each time. But the counter must be refilled when prices change.

## Big picture diagram

```mermaid
flowchart LR
    U[User] --> B[Browser cache]
    B --> C[CDN]
    C --> A[API]
    A --> R{In Redis?}
    R -->|Hit| A
    R -->|Miss| D[(SQL Server)]
    D --> R
```

## Choices and trade-offs

| Cache | Good for | Trade-off |
|---|---|---|
| In-memory (`IMemoryCache`) | One server, small data | Each server has its own copy; lost on restart |
| Distributed (Azure Redis) | Many servers | A network call and extra cost |
| Response or output caching | Same response for many users | Risky for private data |
| CDN | Static files and images | Takes time to clear |
| Browser cache headers | Files and safe GET responses | You cannot force a clear |

## Deep dive

### Cache-aside

This is the most common pattern. Read the cache. On a miss, read the database and save the result.

```csharp
// .NET 6 and later, with IMemoryCache.
var product = await _cache.GetOrCreateAsync($"product:{id}", entry =>
{
    // Expiry limits how long users can see old data.
    entry.AbsoluteExpirationRelativeToNow = TimeSpan.FromMinutes(5);
    return _db.Products.AsNoTracking().SingleOrDefaultAsync(p => p.Id == id);
});
```

When you update a product, save to the database, then remove the cache key.

```csharp
await _db.SaveChangesAsync();
_cache.Remove($"product:{id}");   // the next read loads fresh data
```

### Cache stampede

A popular key expires. A thousand requests miss at once and all hit the database. This is a **stampede**.

Ways to stop it:

- Let only one request reload the key.
- Add a small random time to each expiry.
- Refresh popular keys before they expire.

.NET 9 added `HybridCache`. It joins memory and distributed caching and protects against stampedes. Check the docs for your version.

On .NET Framework 4.x, use `MemoryCache` from `System.Runtime.Caching` or `HttpRuntime.Cache`.

See [Caching in ASP.NET Core](../05-aspnet-core/caching-in-aspdotnet-core.md) and [Redis](../06-data/redis-as-a-cache-and-data-store.md).

### Likely follow-up questions

- **"Absolute or sliding expiry?"** Absolute ends at a fixed time. Sliding restarts on each read, so busy data may never refresh.
- **"What if Redis is down?"** Read from the database and log a warning. Protect the database from a flood.
- **"What should you not cache?"** Data that must be exact, such as a bank balance at payment time.

## What can fail

- One user sees another user's data because the key has no user ID.
- No size limit, so memory grows.
- Two servers hold different values in local memory.
- You cache a slow query and never fix it.

## Good vs average answer

| Average answer | Good answer |
|---|---|
| "I use Redis." | "First I ask how old the data can be." |
| Sets a long expiry | Sets expiry and removes the key on update |
| Ignores failure | Says what happens on a miss or a Redis outage |

## Remember this

- Cache data that is read often and changes rarely.
- Choose expiry from how stale it may be.
- Remove the key when data changes.
- Watch for stampedes.
- Never share private data through a shared key.
