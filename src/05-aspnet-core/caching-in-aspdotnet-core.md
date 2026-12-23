# Caching in ASP.NET Core

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

The home page of a shopping app shows the product categories. Every visitor causes the same SQL Server query. The list changes once a week. At 2,000 users a minute, the database spends most of its time answering the same question.

A **cache** keeps a copy of the answer close by, so most requests skip the database. But caching brings new questions. Where do you keep the copy? When does it go stale? What if the app runs on three servers in Azure? Interviewers ask all of these.

## The idea in plain words

Think of a tea stall near a railway station. The owner does not boil fresh tea for each cup. He makes a big kettle every 20 minutes and pours from it. When the kettle is empty, or 20 minutes pass, he makes a fresh one.

- The kettle is the **cache**.
- 20 minutes is the **expiry**, also called **TTL** (time to live).
- Pouring from the kettle is a **cache hit**. Making fresh tea is a **cache miss**.
- If three stalls share one big kettle in the middle, that is a **distributed cache**, like Redis.

**Caching** means saving the result of slow work, so the next request gets it fast. The cost is that the copy can be a little out of date.

## How it works

ASP.NET Core has five kinds of caching. They sit at different places.

1. **In-memory cache (`IMemoryCache`).** Data lives in the web server's own memory. Very fast. Each server has its own copy, and it is lost on restart.
2. **Distributed cache (`IDistributedCache`).** Data lives in a shared store, usually **Redis**, sometimes SQL Server. All servers see the same copy. It survives app restarts. It is slower than memory, because it is a network call, and you store bytes or strings.
3. **HybridCache** (.NET 9 and later). It combines both: a fast memory layer (L1) and a shared layer (L2). It also stops a **cache stampede**. A stampede happens when a hot key expires and 500 requests all hit the database at once.
4. **Output caching** (.NET 7 and later). The server saves the whole HTTP response and returns it for the next matching request, without running your action.
5. **Response caching.** The server sends `Cache-Control` headers, so the browser or a proxy keeps the response.

The most common pattern is **cache-aside**:

```mermaid
flowchart TD
    R[Request: get product 42] --> C{In cache?}
    C -->|hit| A[Return cached product]
    C -->|miss| DB[(SQL Server)]
    DB --> S[Save in cache with expiry]
    S --> A
    U[Product updated] --> X[Remove cache key product:42]
```

Two ways to expire an entry:

- **Absolute expiry:** removed at a fixed time, like "5 minutes from now".
- **Sliding expiry:** removed if nobody reads it for a while. Each read resets the timer. Use it with an absolute expiry too, or a popular item never refreshes.

## Code you would write at work

In-memory cache-aside (ASP.NET Core 2.0 and later):

```csharp
// Program.cs: builder.Services.AddMemoryCache();
public class CategoryService(IMemoryCache cache, AppDbContext db)
{
    public async Task<List<Category>> GetAllAsync()
    {
        var result = await cache.GetOrCreateAsync("categories:all", async entry =>
        {
            entry.AbsoluteExpirationRelativeToNow = TimeSpan.FromMinutes(30); // changes rarely
            return await db.Categories.AsNoTracking().ToListAsync();
        });
        return result!;
    }
}
```

Distributed cache with Azure Cache for Redis (package `Microsoft.Extensions.Caching.StackExchangeRedis`):

```csharp
builder.Services.AddStackExchangeRedisCache(o =>
{
    o.Configuration = builder.Configuration.GetConnectionString("Redis");
    o.InstanceName = "shop:"; // prefix, so apps sharing one Redis do not clash
});

public async Task<ProductDto?> GetProductAsync(int id)
{
    var key = $"product:{id}";
    var json = await _cache.GetStringAsync(key);
    if (json is not null) return JsonSerializer.Deserialize<ProductDto>(json); // hit

    var product = await _db.Products.Where(p => p.Id == id)
        .Select(p => new ProductDto(p.Id, p.Name, p.Price)).FirstOrDefaultAsync();
    if (product is not null)
        await _cache.SetStringAsync(key, JsonSerializer.Serialize(product),
            new DistributedCacheEntryOptions { AbsoluteExpirationRelativeToNow = TimeSpan.FromMinutes(10) });
    return product;
}
// On update: await _cache.RemoveAsync($"product:{id}");
```

HybridCache does the same in fewer lines (.NET 9 and later, package `Microsoft.Extensions.Caching.Hybrid`):

```csharp
// Program.cs: builder.Services.AddHybridCache(); // uses Redis as L2 if IDistributedCache is registered
public async Task<ProductDto?> GetProductAsync(int id, CancellationToken ct) =>
    await _hybridCache.GetOrCreateAsync($"product:{id}",
        async token => await LoadFromDbAsync(id, token), // runs once even if 500 requests miss together
        cancellationToken: ct);
// On update: await _hybridCache.RemoveAsync($"product:{id}");
```

Output caching for a whole endpoint (.NET 7 and later):

```csharp
builder.Services.AddOutputCache(o =>
    o.AddPolicy("Products", p => p.Expire(TimeSpan.FromMinutes(5))
                                  .SetVaryByQuery("page", "category")
                                  .Tag("products"))); // tag lets you clear a group

app.UseOutputCache(); // after UseCors and UseRouting

app.MapGet("/api/products", GetProducts).CacheOutput("Products");

// After an admin edits a product:
await outputCacheStore.EvictByTagAsync("products", ct);
```

In .NET Framework 4.x, MVC 5 had `[OutputCache(Duration = 60, VaryByParam = "id")]`. For data, teams used `System.Runtime.Caching.MemoryCache.Default` or `HttpRuntime.Cache`.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: WebForms, MVC 5 | `HttpRuntime.Cache` / `HttpContext.Cache`, and `System.Runtime.Caching.MemoryCache` from .NET 4.0. `[OutputCache]` on MVC actions and `<%@ OutputCache %>` in WebForms. | "We used MemoryCache and the OutputCache attribute in MVC 5." |
| .NET Framework 4.x: Web API 2 | No built-in output cache. Teams used community packages or caching in the service layer. | "In Web API 2 we cached in the service layer with MemoryCache." |
| ASP.NET Core 1.0 to 6 | `IMemoryCache`, `IDistributedCache` (Redis, SQL Server), and response caching middleware with `[ResponseCache]`. No output cache. | "Core gave us IMemoryCache and IDistributedCache. Response caching only follows HTTP headers." |
| ASP.NET Core 7 | Output caching middleware: `AddOutputCache`, `UseOutputCache`, policies, tags, eviction. | "Output caching came back in .NET 7, with tag-based eviction." |
| ASP.NET Core 8 | Redis store for output caching (`AddStackExchangeRedisOutputCache`), so all servers share cached responses. | "Since .NET 8, output cache can live in Redis." |
| .NET 9 and later | `HybridCache`: L1 memory plus L2 distributed, stampede protection, tags. The package also works on older targets, down to .NET Framework 4.7.2. | "For new code I use HybridCache. It handles stampedes for me." |

On Azure, the usual Redis choice is Azure Cache for Redis, or the newer **Azure Managed Redis**. Check which one your company uses.

## Interview questions

### Q1. What types of caching are there in ASP.NET Core?

**Say this first:** In-memory cache with `IMemoryCache`, distributed cache with `IDistributedCache` and Redis, and HybridCache in .NET 9, which combines both. For whole responses, there is output caching on the server from .NET 7, and response caching with HTTP headers for browsers and proxies.

<details>
<summary>Deeper answer</summary>

- **Data caching** (memory, distributed, hybrid) caches objects inside your code. You decide the key and the expiry.
- **Output caching** caches the full HTTP response on the server. Your action does not run on a hit.
- **Response caching** only sets `Cache-Control` headers. The browser or a CDN decides. The response caching middleware follows these headers strictly, so a request with `Cache-Control: no-cache` skips it.

</details>

**Follow-ups:**
- Which one would you use for a product list page?
- What is the difference between output caching and response caching?

**Avoid saying:** "Caching means Redis." Redis is one store; there are many layers.

### Q2. When do you use in-memory cache and when distributed cache?

**Say this first:** In-memory is fastest, but each server has its own copy, and it is lost on restart. That is fine for one server, or for data that can differ a little between servers. When the app runs on several instances in Azure App Service, I use Redis, so all instances share one copy.

<details>
<summary>Deeper answer</summary>

With three servers and in-memory cache, an update clears the cache on one server only. The other two show old data until expiry. With Redis, one `RemoveAsync` clears it for everyone.

Redis costs a network call and serialization, so it is slower than memory. That is why HybridCache uses both: memory first, then Redis. Store small, ready-to-use objects (DTOs), not EF entities with navigation properties.

</details>

**Follow-ups:**
- What happens to in-memory cache when the app pool recycles or the container restarts?
- Why not cache EF entities directly?

**Avoid saying:** "In-memory cache is shared across servers." It is per process.

### Q3. How do you keep the cache in sync with the database?

**Say this first:** I use cache-aside with an expiry. When data changes, the code that saves it also removes the cache key. The next read loads fresh data. The expiry is a safety net, in case a removal is missed.

<details>
<summary>Deeper answer</summary>

Options from simple to strong:

1. **Expiry only.** Accept data up to N minutes old. Good for reference data.
2. **Remove on write.** After `SaveChanges`, remove `product:{id}` and any list keys.
3. **Tags.** Output cache and HybridCache let you tag entries and clear a whole group, like all product pages.
4. **Events.** On many servers, publish a message, for example with Redis pub/sub or Azure Service Bus, so each server clears its memory cache.

Prefer removing the key over writing the new value. Two updates racing can leave an old value in the cache.

</details>

**Follow-ups:**
- What happens if the database update succeeds but the cache removal fails?
- How do you clear many related keys?

**Avoid saying:** "We never expire the cache." Data drifts and memory grows.

### Q4. What is a cache stampede, and how do you prevent it?

**Say this first:** A stampede is when a popular key expires and many requests miss at the same time. They all hit the database together, which can bring it down. HybridCache prevents this, because only one request runs the factory and the others wait for its result.

<details>
<summary>Deeper answer</summary>

`IMemoryCache.GetOrCreateAsync` does not prevent stampedes. Two threads can both run the factory. Without HybridCache, you can add a `SemaphoreSlim` per key, or use a library like FusionCache. Other tricks: add a small random jitter to expiry times, so many keys do not expire together. Or refresh hot keys in the background before they expire.

</details>

**Follow-ups:**
- Does `GetOrCreateAsync` on `IMemoryCache` lock? (No.)
- What is cache jitter?

**Avoid saying:** "A stampede is when the cache is full." That is eviction.

### Q5. What is the difference between absolute and sliding expiration?

**Say this first:** Absolute expiration removes the entry at a fixed time, no matter how often it is read. Sliding expiration removes it only if nobody reads it for the given time. Each read resets the timer. I use both together for popular data, so it still refreshes in the end.

<details>
<summary>Deeper answer</summary>

With sliding expiry alone, a key read every minute with a 5-minute window never expires. It shows old data forever. So set `SlidingExpiration = 5 minutes` and `AbsoluteExpirationRelativeToNow = 1 hour`. Then idle data leaves early, and busy data refreshes at least every hour.

</details>

**Follow-ups:**
- What is eviction, and when does it happen? (When memory is short, or a size limit is reached.)
- How do you limit memory cache size? (`SizeLimit` plus a `Size` on each entry.)

**Avoid saying:** "Sliding means it refreshes the data automatically." It only extends the life.

### Q6. What is output caching, and what does it not cache by default?

**Say this first:** Output caching, added in .NET 7, saves the whole response on the server. The next matching request gets it without running the action. By default, it caches only GET and HEAD requests that return 200. It skips requests from logged-in users and responses that set cookies.

<details>
<summary>Deeper answer</summary>

The defaults protect you from showing one user's data to another. You can change them with a custom policy, but be careful. You can vary by query string, header or route value, and tag entries for eviction. Unlike response caching, it does not depend on client headers, and you can clear it from code. The store is in memory by default, or Redis since .NET 8.

</details>

**Follow-ups:**
- How do you clear cached pages after data changes? (Tags and `EvictByTagAsync`.)
- Why is caching a response for a logged-in user risky?

**Avoid saying:** "Output caching works like [ResponseCache]." `[ResponseCache]` only sets headers.

### Q7. What should you never cache, or cache with care?

**Say this first:** Never cache one user's private data under a shared key. Be careful with prices, stock levels and balances, where old data costs money. Do not cache large objects that use a lot of memory, or EF entities with tracking. Never cache secrets in plain text in a shared Redis.

<details>
<summary>Deeper answer</summary>

Include the user or tenant id in the key for user data, like `cart:{userId}`. For multi-tenant apps, always prefix with the tenant id. For stock, show a cached value on the list page, but check the database at checkout. Secure Redis with TLS and Microsoft Entra authentication or access keys stored in Key Vault.

</details>

**Follow-ups:**
- How would you design cache keys for a multi-tenant app?
- What happens if Redis goes down? (The app should fall back to the database, not fail.)

**Avoid saying:** "Cache everything for 24 hours to be fast." It breaks correctness.

### Q8. How did you cache in .NET Framework apps?

**Say this first:** In MVC 5 we used `[OutputCache]` on actions, with `VaryByParam`. For data, we used `MemoryCache.Default` from `System.Runtime.Caching`, or `HttpRuntime.Cache`. When the app ran on a web farm, each server had its own cache. Some teams added Redis with the StackExchange.Redis client.

<details>
<summary>Deeper answer</summary>

`HttpRuntime.Cache` supported dependencies, like `SqlCacheDependency` for SQL Server, which cleared the cache when a table changed. That is not in ASP.NET Core. In Core, you remove keys in code, or use tags. When moving to Core, `MemoryCache.Default` code becomes `IMemoryCache` injected by DI.

</details>

**Follow-ups:**
- What was `SqlCacheDependency`?
- How would you move `[OutputCache]` to ASP.NET Core?

**Avoid saying:** "We had no caching in .NET Framework." It had rich caching.

## Mistakes in real projects

1. **No expiry at all.** Data never refreshes, and memory grows until the app restarts. Fix: always set an absolute expiry.
2. **Same key for every user.** User A sees user B's cart. Fix: put the user or tenant id in the key.
3. **In-memory cache on several servers.** Users see different data on each refresh. Fix: Redis or HybridCache with Redis as L2.
4. **App fails when Redis is down.** Every request throws. Fix: catch cache errors, log them, and read from the database.
5. **Caching EF entities with tracking.** Big objects, and errors when they are attached to another context. Fix: cache small DTOs read with `AsNoTracking`.

## Compare with

| | IMemoryCache | IDistributedCache (Redis) | HybridCache | Output cache |
| --- | --- | --- | --- | --- |
| Where data lives | Web server memory | Shared Redis or SQL Server | Memory + Redis | Memory or Redis |
| Shared across servers | No | Yes | Yes (L2) | Yes with Redis store |
| What you store | Any object | Bytes or strings | Any object, serialized for you | Whole HTTP responses |
| Stampede protection | No | No | Yes | Yes |
| Since | Core 1.0 | Core 1.0 | .NET 9 | .NET 7 |

## Where I used this

- What data did you cache in your .NET Framework app? Which cache did you use?
- Did your app run on more than one server? How did you keep caches in sync?
- Did you use Redis or Azure Cache for Redis? What did you store, and with what expiry?
- Think of one bug caused by stale cache. How did you find it and fix it?

## Remember this

- Memory = fastest, per server. Redis = shared, survives restarts. HybridCache = both, with stampede protection.
- Cache-aside: read cache, else read database and save. Remove the key on update.
- Always set an expiry. Sliding alone can keep old data forever.
- Output cache (.NET 7+) caches whole responses. `[ResponseCache]` only sets headers.
- Put user or tenant id in keys. The app must work if Redis is down.
