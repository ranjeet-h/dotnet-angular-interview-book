# Redis as a cache and data store

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your product API reads the same 500 products from SQL Server thousands of times a minute. The data changes maybe twice a day. SQL Server is busy, and pages are slow at sale time.

You add `IMemoryCache`, and it helps. Then the app runs on three servers in Azure App Service. Each server has its own cache, so users see different prices. When one server restarts, its cache is empty. You need one shared cache for all servers. That is the most common reason teams add **Redis**.

## The idea in plain words

Think of the token board at a bank. People keep asking which token is being served. The clerk does not open the main ledger each time. The answer is written on a board everyone can see. It is fast to read, and anyone can update it. But if the power goes, the board may go blank. The ledger is still the real record.

- The board is **Redis**. It lives in memory, so reads take well under a millisecond inside the same data centre.
- The ledger is **SQL Server**, the source of truth.
- Every counter in the bank looks at the same board. That is a **distributed cache**: one cache shared by many app servers.

**Redis** is an in-memory key-value data store. You save a value under a key, like `product:42`, and read it back by that key. It also has richer types, like lists, hashes and sorted sets. It can save data to disk, but its main strength is speed.

## How it works

1. Redis keeps all data in RAM. That is why it is fast.
2. Every value has a **key**, a string such as `shop:product:42`. Teams use `:` to group keys.
3. A key can have a **TTL** (time to live). After the TTL, Redis deletes the key by itself.
4. Redis runs commands one at a time on its main thread. So each command is **atomic**: it runs fully, with nothing in between. Atomic commands like `INCR` make counters safe without locks.
5. When memory is full, Redis follows its **eviction policy**. The default, `noeviction`, rejects new writes. For a cache, teams set `allkeys-lru`, which removes the least recently used keys.
6. Redis can save to disk in two ways. **RDB** takes snapshots now and then. **AOF** (append-only file) logs every write. Without persistence, a restart loses all data.
7. For high availability, a replica copies the primary. **Redis Sentinel** or a managed service switches to the replica if the primary fails. **Redis Cluster** splits keys across many nodes using 16,384 hash slots.

The main Redis data types:

| Type | What it holds | Example use |
| --- | --- | --- |
| String | Text, a number or bytes, up to 512 MB | Cached JSON, counters, flags |
| Hash | Field-value pairs under one key | A user profile with many fields |
| List | Ordered list, push and pop at both ends | Simple queues, recent items |
| Set | Unique values, no order | Online users, tags |
| Sorted set | Unique values, each with a score, kept in order | Leaderboards, top-selling products |
| Stream | An append-only log with consumer groups | Event processing with acknowledgements |

The most common caching pattern is **cache-aside**:

```mermaid
flowchart TD
    A[Request: get product 42] --> B{In Redis?}
    B -->|Yes: cache hit| C[Return cached value]
    B -->|No: cache miss| D[Read from SQL Server]
    D --> E[Save in Redis with a TTL]
    E --> C
    U[Admin updates product 42] --> F[Update SQL Server]
    F --> G[Delete key product:42 from Redis]
```

On update, you delete the key. The next read loads the fresh value. Deleting is safer than writing the new value into the cache, because two writes can arrive in the wrong order.

## Code you would write at work

**Basic commands** in `redis-cli`, to show you know Redis itself. The notes after `#` explain each line. Do not type them.

```text
SET shop:product:42 "{\"id\":42,\"price\":499}" EX 600   # store for 600 seconds
GET shop:product:42
TTL shop:product:42                                      # seconds left
INCR shop:visits:2026-12-22                              # atomic counter
ZINCRBY shop:bestsellers 1 "product:42"                  # sorted set: add 1 to its score
ZRANGE shop:bestsellers 0 9 REV WITHSCORES               # top 10 (Redis 6.2 and later)
```

**Redis as the distributed cache in ASP.NET Core** (package `Microsoft.Extensions.Caching.StackExchangeRedis`):

```csharp
// Program.cs
builder.Services.AddStackExchangeRedisCache(options =>
{
    options.Configuration = builder.Configuration.GetConnectionString("Redis");
    options.InstanceName = "shop:"; // prefix for every key, so apps can share one Redis
});
```

**Cache-aside with `IDistributedCache`:**

```csharp
public async Task<ProductDto?> GetProductAsync(int id)
{
    string key = $"product:{id}";
    string? cached = await _cache.GetStringAsync(key);
    if (cached is not null)
        return JsonSerializer.Deserialize<ProductDto>(cached); // hit: no SQL call

    var product = await _db.Products.AsNoTracking()
        .Where(p => p.Id == id)
        .Select(p => new ProductDto(p.Id, p.Name, p.Price))
        .FirstOrDefaultAsync();

    if (product is not null)
        await _cache.SetStringAsync(key, JsonSerializer.Serialize(product),
            new DistributedCacheEntryOptions
            {
                AbsoluteExpirationRelativeToNow = TimeSpan.FromMinutes(10) // stale data lives 10 min at most
            });
    return product;
}

public async Task UpdatePriceAsync(int id, decimal price)
{
    await _db.Products.Where(p => p.Id == id)
        .ExecuteUpdateAsync(s => s.SetProperty(p => p.Price, price)); // EF Core 7 and later
    await _cache.RemoveAsync($"product:{id}");                         // next read loads fresh data
}
```

**HybridCache** (.NET 9 and later, package `Microsoft.Extensions.Caching.Hybrid`). It keeps a local memory copy and uses Redis as the shared second level. It also lets only one caller load a missing key:

```csharp
builder.Services.AddHybridCache(); // uses the registered IDistributedCache (Redis) as level 2

public async Task<ProductDto?> GetProductAsync(int id, CancellationToken ct) =>
    await _hybridCache.GetOrCreateAsync($"product:{id}",
        async token => await LoadProductFromSqlAsync(id, token), cancellationToken: ct);
```

**StackExchange.Redis directly**, for data types beyond simple strings:

```csharp
// One ConnectionMultiplexer for the whole app. It is thread-safe and expensive to create.
builder.Services.AddSingleton<IConnectionMultiplexer>(
    ConnectionMultiplexer.Connect(builder.Configuration.GetConnectionString("Redis")!));

public async Task<long> CountLoginAttemptAsync(string user)
{
    IDatabase db = _redis.GetDatabase();
    string key = $"login-attempts:{user}";
    long count = await db.StringIncrementAsync(key);           // atomic, safe across servers
    if (count == 1) await db.KeyExpireAsync(key, TimeSpan.FromMinutes(15));
    return count;                                               // block the user above 5, for example
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET on .NET Framework 4.x | In-process caches: `HttpRuntime.Cache` and `MemoryCache` from `System.Runtime.Caching`. For Redis, use StackExchange.Redis, plus `RedisSessionStateProvider` and `RedisOutputCacheProvider` for session and output cache. | "In our .NET Framework app we moved session state to Redis, so the web farm did not need sticky sessions." |
| ASP.NET Core 1.0 to 6 | `IMemoryCache` and `IDistributedCache`. Redis through `AddStackExchangeRedisCache`. Older apps may use the package `Microsoft.Extensions.Caching.Redis`. | "IDistributedCache lets us switch between Redis and SQL Server cache with one line." |
| .NET 7 and 8 | .NET 7 added output caching middleware. .NET 8 added a Redis store for it (`AddStackExchangeRedisOutputCache`). | "Output cache can now live in Redis too, so all servers share it." |
| .NET 9 to 10 and later | `HybridCache`: local plus distributed cache, stampede protection, tags. | "On .NET 9 and later I use HybridCache instead of hand-written cache-aside." |
| Redis server 5 to 7 and later | 5: Streams. 6: users and ACLs, TLS, I/O threads. 7: functions. In 2024 Redis changed its licence, and the Linux Foundation started a fork called **Valkey**. Later Redis versions added an open source licence option again. Check the current terms. | "Redis and Valkey speak the same protocol, so our client code does not change." |
| Azure | Azure Cache for Redis (Basic, Standard, Premium, Enterprise tiers). Microsoft's newer service is **Azure Managed Redis**, and it has announced retirement dates for Azure Cache for Redis. Check the Azure docs for dates and tiers. | "We connect with TLS, or with Entra ID. Azure Cache for Redis uses port 6380. Azure Managed Redis uses port 10000." |

## Interview questions

### Q1. What is Redis, and why is it so fast?

**Say this first:** Redis is an in-memory key-value store. It is fast because all data is in RAM and the data structures are simple. Also, commands run one at a time, so there is no locking. Reads usually take well under a millisecond inside the same Azure region.

<details>
<summary>Deeper answer</summary>

Single-threaded command processing makes each command atomic. It also means one slow command blocks everyone. So in production:

- Never run `KEYS *`. It walks every key. Use `SCAN`, which walks in small steps.
- Avoid huge values, like a 50 MB list, that take long to read or delete.

Redis 6 added I/O threads for network work, but commands still run one at a time.

</details>

**Follow-ups:**
- What is the default Redis port? (6379. Azure Cache for Redis uses 6380 for TLS. Azure Managed Redis uses 10000.)
- Why is `KEYS` dangerous?

**Avoid saying:** "Redis is fast because it is multi-threaded." Command execution is single-threaded by design.

### Q2. When do you use IMemoryCache, and when Redis?

**Say this first:** `IMemoryCache` lives inside one app process. It is the fastest, but each server has its own copy, and a restart empties it. Redis is shared by all servers and survives app restarts. I use Redis when the app runs on more than one instance, or when cached data must be the same everywhere.

<details>
<summary>Deeper answer</summary>

| | IMemoryCache | Redis (IDistributedCache) |
| --- | --- | --- |
| Where | Inside the app process | A separate server |
| Speed | Fastest, no network | Very fast, one network hop |
| Shared by servers | No | Yes |
| Survives app restart | No | Yes |
| Stores | Any .NET object | Bytes or strings, so you serialize |

A two-level cache gives both: memory first, Redis second. `HybridCache` in .NET 9 does this for you.

</details>

**Follow-ups:**
- What happens to in-memory cache when App Service scales out to five instances?
- How do you clear the local caches on all servers? (Redis pub/sub, or HybridCache tags.)

**Avoid saying:** "Redis is always better than memory cache." For a small, rarely changing list on one server, memory cache is simpler and faster.

### Q3. What is the cache-aside pattern, and what other patterns are there?

**Say this first:** In cache-aside, the app first checks the cache. On a miss, it reads the database and saves the result in the cache with a TTL. On an update, it writes the database and deletes the cache key. It is the most common pattern with Redis.

<details>
<summary>Deeper answer</summary>

Other patterns:

- **Read-through:** the cache library itself loads from the database on a miss. `HybridCache.GetOrCreateAsync` works like this.
- **Write-through:** every write goes to the cache and the database together. Reads are always fresh, but writes are slower.
- **Write-behind (write-back):** writes go to the cache first. A background job saves them to the database later. Fast, but you can lose data if Redis fails.

For most business apps, cache-aside with a TTL is enough.

</details>

**Follow-ups:**
- Why delete the key on update instead of setting the new value?
- What TTL would you choose for product prices?

**Avoid saying:** "We update the cache first, then the database." If the database write fails, the cache shows data that does not exist.

### Q4. How do you keep Redis in sync with SQL Server?

**Say this first:** I use two things together. Every key has a TTL, so stale data cannot live forever. And when the app changes data, it deletes the related keys. For data changed outside the app, the TTL is the safety net.

<details>
<summary>Deeper answer</summary>

Harder cases:

- **Lists that depend on many rows,** like "top 10 products". Delete a known list key on any product change, or use tags in `HybridCache`.
- **Many servers with a local memory level.** Send a message through Redis pub/sub so each server clears its local copy.
- **Data changed by another system or a SQL job.** Use a short TTL, or listen to change events, like SQL Server change tracking or an Azure Service Bus message.

There is always a small window where the cache is stale. Ask the business how stale is acceptable. Prices may allow one minute. Account balances may allow none, so do not cache them.

</details>

**Follow-ups:**
- What data would you never cache?
- How do you clear all product keys at once? (Version the key prefix, like `v2:product:42`, or use tags.)

**Avoid saying:** "The cache is always in sync." There is always a short gap between the database write and the cache delete.

### Q5. What is a cache stampede, and how do you prevent it?

**Say this first:** A stampede happens when a hot key expires and hundreds of requests miss at the same moment. They all hit SQL Server together. I prevent it by letting only one request load the value, and by adding a little random time to TTLs.

<details>
<summary>Deeper answer</summary>

Ways to prevent it:

1. **One loader per key.** A lock, so others wait for the first load. `HybridCache` does this inside each app instance.
2. **Random jitter on TTL.** For example, 10 minutes plus up to 60 random seconds. Keys loaded together do not expire together.
3. **Refresh early.** A background job reloads hot keys before they expire.
4. **Serve stale while refreshing.** Return the old value and refresh in the background.

</details>

**Follow-ups:**
- What is cache penetration? (Requests for keys that never exist. Cache the "not found" result for a short time.)
- How would you lock across servers? (A Redis lock with `SET NX`.)

**Avoid saying:** "Use a very long TTL so it never expires." Then the data goes stale and memory fills up.

### Q6. What happens when Redis runs out of memory or goes down?

**Say this first:** When memory is full, Redis follows its eviction policy. The default rejects writes, so for a cache I set `allkeys-lru` to remove the least used keys. If Redis goes down, the app must still work. It should fall back to SQL Server, with a short timeout, and log the error.

<details>
<summary>Deeper answer</summary>

Eviction policies to know:

- `noeviction`: reject writes when full. The default on a plain Redis server. Azure services often default to `volatile-lru`, so check your setting.
- `allkeys-lru`: remove the least recently used key. The usual cache choice.
- `volatile-lru`: remove least recently used keys, but only keys that have a TTL.
- `allkeys-lfu`: remove the least frequently used key.

For outages:

- Wrap cache calls so a Redis error is a cache miss, not a 500 error.
- Use short connect and command timeouts.
- Use a tier with a replica for automatic failover, like Standard or Premium on Azure.
- Plan for the load: with no cache, can SQL Server handle the traffic?

</details>

**Follow-ups:**
- What is the difference between RDB and AOF?
- How do you monitor Redis on Azure? (Azure Monitor metrics: memory, CPU, cache hits and misses, connected clients.)

**Avoid saying:** "Redis never loses data." Without persistence and replicas, a restart loses everything.

### Q7. How do you build a distributed lock with Redis?

**Say this first:** I use `SET key token NX PX 30000`. `NX` sets the key only if it does not exist, so only one caller gets the lock. `PX` gives it an expiry, so a crashed caller does not hold it forever. To release, I delete the key only if it still holds my token.

<details>
<summary>Deeper answer</summary>

```csharp
string token = Guid.NewGuid().ToString();
bool got = await db.StringSetAsync("lock:invoice-run", token, TimeSpan.FromSeconds(30), When.NotExists);
if (!got) return; // another server is already running the job
try
{
    await RunInvoiceJobAsync();
}
finally
{
    await db.LockReleaseAsync("lock:invoice-run", token); // deletes only if the value is still my token
}
```

Checking the token matters. If my job ran longer than 30 seconds, the lock expired and someone else may hold it now. A plain `DEL` would remove their lock.

A single-node Redis lock is fine for "do not run this job twice" cases. For locks that protect money or must never fail, use the database, like a unique constraint or `sp_getapplock` in SQL Server.

</details>

**Follow-ups:**
- What is Redlock? (A lock spread over several independent Redis nodes. It is debated, so check its limits.)
- What happens if the job takes longer than the lock expiry?

**Avoid saying:** "Use `SETNX` and then `EXPIRE`." Two separate commands are not atomic. A crash between them leaves a lock that never expires.

### Q8. Where else is Redis used in ASP.NET Core apps, beyond caching?

**Say this first:** Common uses are session state for many servers, the SignalR backplane, output cache storage, Data Protection keys, rate-limit counters and simple queues. Each one needs data shared by all app instances.

<details>
<summary>Deeper answer</summary>

- **Session state:** `AddSession` stores session data in the registered `IDistributedCache`, so Redis can hold it.
- **SignalR backplane:** `AddSignalR().AddStackExchangeRedis(...)` sends messages to clients connected to other servers.
- **Data Protection keys:** `PersistKeysToStackExchangeRedis` shares the keys that protect auth cookies, so every server can read them.
- **Rate limiting across servers:** `INCR` and `EXPIRE` per user per minute. The built-in rate limiter works per instance only.
- **Leaderboards and "top N":** sorted sets.
- **Queues:** lists or Streams. For business messages that must not be lost, prefer Azure Service Bus.

Note that pub/sub is fire-and-forget. If a subscriber is offline, it misses the message.

</details>

**Follow-ups:**
- Why do auth cookies break when you scale out without shared Data Protection keys?
- Redis Streams or Azure Service Bus for order events? (Service Bus, for durability and dead-lettering.)

**Avoid saying:** "We use Redis pub/sub for payment events." Messages can be lost. Use a durable queue.

### Q9. Can Redis be the main database?

**Say this first:** It can, for some data, like sessions, counters, leaderboards or short-lived data. For business records like orders and payments, I keep SQL Server as the source of truth. Redis is limited by RAM, and its durability depends on how you set up persistence and replicas.

<details>
<summary>Deeper answer</summary>

Limits of Redis as a primary store:

- All data must fit in memory, and memory is costly.
- No joins, no ad hoc queries, no foreign keys.
- `MULTI` and `EXEC` group commands, but there is no rollback if one fails. Lua scripts run atomically, but they are harder to maintain.
- With AOF set to save every second, you can lose about one second of writes in a crash.

Enterprise tiers add modules and better durability. Check what your tier supports before you depend on it.

</details>

**Follow-ups:**
- What is the difference between Redis transactions and SQL transactions?
- How would you store a shopping cart? (A Redis hash per user with a TTL, saved to SQL Server at checkout.)

**Avoid saying:** "Redis is only a cache." It is a full data store with rich types. It is just not a replacement for a relational database.

## Mistakes in real projects

1. **A new `ConnectionMultiplexer` per request.** Connections pile up, and calls time out. Fix: one multiplexer for the app, registered as a singleton.
2. **No TTL on keys.** Memory fills with old keys, and Redis rejects writes under `noeviction`. Fix: always set a TTL and choose an eviction policy.
3. **Caching huge objects.** A 5 MB JSON per key makes every hit slow. Fix: cache only what the screen needs, or split it.
4. **App fails when Redis fails.** A cache timeout returns 500 to users. Fix: treat Redis errors as misses, with short timeouts.
5. **`KEYS *` in production code.** It blocks Redis for everyone. Fix: use `SCAN`, or track keys in a set, or use tags.

## Compare with

| | IMemoryCache | Redis | SQL Server |
| --- | --- | --- | --- |
| Where data lives | App process RAM | Redis server RAM, optional disk | Disk, with memory buffers |
| Shared by servers | No | Yes | Yes |
| Speed | Fastest | Very fast | Slower, but still fast with indexes |
| Durability | None | Depends on persistence and replicas | Full ACID |
| Queries | By key only | By key, plus data type commands | Full SQL |
| Use for | Small per-server data | Shared cache, sessions, counters, locks | Source of truth |

For cache types in ASP.NET Core in more detail, see [Caching in ASP.NET Core](../05-aspnet-core/caching-in-aspdotnet-core.md).

## Where I used this

- Does your app run on more than one server? Where is its session and cache stored?
- Name one thing you cached. What was the key, the TTL, and how did you clear it on change?
- Did you ever see stale data or a slow page because of caching? What was the fix?
- Have you used Azure Cache for Redis? Which tier, and why?

## Remember this

- Redis = in-memory key-value store, shared by all servers, very fast.
- Cache-aside: read cache, on miss read SQL and save with TTL; on update, delete the key.
- Always set a TTL. Use `allkeys-lru` for a cache. Never use `KEYS *` in production.
- One `ConnectionMultiplexer` per app. A Redis failure should be a cache miss, not an outage.
- .NET 9 and later: `HybridCache` gives memory plus Redis and stampede protection.
