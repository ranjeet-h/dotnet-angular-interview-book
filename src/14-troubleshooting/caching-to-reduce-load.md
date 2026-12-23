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

### Distributed cache with Redis

```csharp
// Package Microsoft.Extensions.Caching.StackExchangeRedis
builder.Services.AddStackExchangeRedisCache(o =>
    o.Configuration = builder.Configuration.GetConnectionString("Redis"));

public async Task<ProductDto?> GetAsync(int id, CancellationToken ct)
{
    var key = $"product:v2:{id}";                  // v2: bump when the shape changes
    var json = await _cache.GetStringAsync(key, ct);
    if (json is not null) return JsonSerializer.Deserialize<ProductDto>(json);

    var dto = await LoadFromDbAsync(id, ct);
    if (dto is not null)
    {
        await _cache.SetStringAsync(key, JsonSerializer.Serialize(dto),
            new DistributedCacheEntryOptions
            {
                // Random extra seconds, so many keys do not expire together.
                AbsoluteExpirationRelativeToNow =
                    TimeSpan.FromSeconds(300 + Random.Shared.Next(60))
            }, ct);
    }
    return dto;
}
```

`Random.Shared` needs .NET 6 or later.

### One loader at a time

```csharp
private static readonly SemaphoreSlim Gate = new(1, 1);

public async Task<List<Category>> GetCategoriesAsync()
{
    if (_memory.TryGetValue("categories", out List<Category>? list)) return list!;

    await Gate.WaitAsync();
    try
    {
        // Check again: another request may have filled it while we waited.
        if (_memory.TryGetValue("categories", out list)) return list!;
        list = await _db.Categories.AsNoTracking().ToListAsync();
        _memory.Set("categories", list, TimeSpan.FromMinutes(10));
        return list;
    }
    finally { Gate.Release(); }
}
```

This guards one server only. Each server still loads once.

### Output caching and HTTP headers

```csharp
// ASP.NET Core 7 and later: cache the whole response on the server.
builder.Services.AddOutputCache();
app.UseOutputCache();
app.MapGet("/api/categories", GetCategories)
   .CacheOutput(p => p.Expire(TimeSpan.FromMinutes(5)).Tag("categories"));

// After a change, remove every response with this tag.
await store.EvictByTagAsync("categories", ct);   // store is IOutputCacheStore
```

In ASP.NET MVC 5 the matching feature is the `[OutputCache]` attribute. For browsers, set `Cache-Control`. Use `no-store` for private or sensitive data. An **ETag** is a version label. The browser sends it back, and the server can reply `304` with no body.

### Is the cache worth it?

Example numbers: 1,000 reads a second, and a query takes 20 ms. With 95% hits, the database sees 50 reads a second instead of 1,000. With 10% hits, the cache adds work and helps little. Measure the **hit rate**.

### Caching in a .NET Framework 4.6.1 app

```csharp
// System.Runtime.Caching: an in-process cache for any .NET Framework app.
var cache = MemoryCache.Default;
var rates = cache.Get("rates") as List<Rate>;
if (rates == null)
{
    rates = LoadRates();
    cache.Set("rates", rates, DateTimeOffset.UtcNow.AddMinutes(10));
}
```

IIS recycling empties this cache. A web farm has one copy per server. For shared data, the StackExchange.Redis library works on .NET Framework too.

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

## Interview questions

### Q1. When should you cache?

**Say this first:** When data is read far more than it changes, and a slightly old value is acceptable.

<details>
<summary>Deeper answer</summary>

Good examples are lookup lists and product details. Bad examples are stock at checkout and permissions that must change at once.

</details>

**Follow-ups:**
- How old may the data be?

### Q2. What is cache-aside?

**Say this first:** The app reads the cache first. On a miss it reads the database and puts the value in the cache.

<details>
<summary>Deeper answer</summary>

On update, write the database, then remove the key. Another pattern is write-through, where the app updates cache and database together.

</details>

**Follow-ups:**
- Why remove the key instead of updating it?

### Q3. How can a removed key still end up stale?

**Say this first:** A slow reader can load the old row and store it after the writer removed the key.

<details>
<summary>Deeper answer</summary>

A short expiry limits the damage. For strict data, use a version in the key, or do not cache it.

</details>

**Follow-ups:**
- What expiry would you choose?

### Q4. In-memory or Redis?

**Say this first:** In-memory for one server or small, stable data. Redis when many servers must share the same values.

<details>
<summary>Deeper answer</summary>

Redis adds a network call, serialisation and cost. Some systems use both levels. .NET has `HybridCache` for this. Check the docs for your version.

</details>

**Follow-ups:**
- How do the servers learn that a local value changed?

### Q5. What is a cache stampede?

**Say this first:** A popular key expires, and many requests hit the database at the same moment.

<details>
<summary>Deeper answer</summary>

Let one request reload, add random time to expiry, or refresh before expiry. A lock in one server does not stop other servers.

</details>

**Follow-ups:**
- How would you lock across servers?

### Q6. Redis is down. What happens?

**Say this first:** The app should still work from the database, with a short timeout and a log message.

<details>
<summary>Deeper answer</summary>

The database must survive the extra load. A circuit breaker avoids waiting on Redis for every request.

</details>

**Follow-ups:**
- Would you fail the request instead?

**Avoid saying:** "Redis never goes down." Plan for it.

### Q7. What goes into a cache key?

**Say this first:** Everything that changes the result: ID, tenant, user, language and page number.

<details>
<summary>Deeper answer</summary>

Missing the tenant or user is a data leak. Add a version part so a new release does not read old shapes.

</details>

**Follow-ups:**
- How do you clear all keys for one tenant?

### Q8. Users see old prices for some requests and new prices for others. Why?

**Say this first:** Each server probably has its own memory cache, and only one was cleared.

<details>
<summary>Deeper answer</summary>

Move the data to a shared cache, or tell every server to drop the key. Redis publish and subscribe can carry that message. A short expiry limits the gap. The browser cache and CDN can cause the same effect.

</details>

**Follow-ups:**
- How would you prove which layer is stale?

## Common mistakes

- Caching an EF entity that is still tracked.
- Changing an object from the memory cache, which changes it for everyone.
- Caching errors or empty results for a long time by accident.
- Having no metric for hit rate.

## Remember this

- Cache data that is read often and changes rarely.
- Choose expiry from how stale it may be.
- Remove the key when data changes.
- Watch for stampedes.
- Never share private data through a shared key.
