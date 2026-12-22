# Building blocks: caches and queues

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Reading the same data from the database again and again is wasteful. Slow work, like sending email, keeps the user waiting. A sudden rush of requests can overload the database. Caches and queues handle these three problems.

## The idea in plain words

A tea seller keeps a flask of ready tea. Most people get tea at once, and fresh tea is made only sometimes. That is a **cache**: a fast copy of data that you read often.

A bank token line lets people wait in order while clerks work at a steady speed. That is a **queue**: a list of messages that workers handle later.

## How it works

The most common cache pattern is **cache-aside**.

```mermaid
flowchart LR
    A[API] -->|1 look in cache| R[(Redis)]
    A -->|2 on miss, query| D[(SQL Server)]
    A -->|3 save copy with expiry| R
```

1. The API looks in the cache.
2. A **hit** means the data is there. Return it.
3. A **miss** means it is not there. Read the database.
4. Save a copy with an expiry time.
5. After a write, delete the cached copy.

A queue works like this.

1. The API saves the order and sends a message to the queue.
2. The API replies to the user at once.
3. A **worker**, a background program, reads the message.
4. The worker does the slow task, then marks the message as done.
5. If it fails, the message comes back. After several tries it goes to a **dead-letter queue**, a holding place for bad messages.

Most queues give **at-least-once** delivery. So the same message can arrive twice. Your worker must be **idempotent**: doing the work twice has the same result as once.

## Code you would write at work

Cache-aside with `IDistributedCache`, which can use Redis behind it.

```csharp
// ASP.NET Core; needs a registered IDistributedCache
public async Task<Product?> GetProductAsync(int id, CancellationToken ct)
{
    var key = $"product:{id}";
    var json = await _cache.GetStringAsync(key, ct);
    if (json is not null)
        return JsonSerializer.Deserialize<Product>(json);

    var product = await _db.Products.FindAsync(new object[] { id }, ct);
    if (product is null) return null;

    // Expiry limits how old the copy can get.
    var options = new DistributedCacheEntryOptions
    {
        AbsoluteExpirationRelativeToNow = TimeSpan.FromMinutes(5)
    };
    await _cache.SetStringAsync(key, JsonSerializer.Serialize(product), options, ct);
    return product;
}
```

Sending a message with Azure Service Bus:

```csharp
// Azure.Messaging.ServiceBus; keep one client for the whole app
await using var client = new ServiceBusClient(connectionString);
ServiceBusSender sender = client.CreateSender("order-emails");

var message = new ServiceBusMessage(JsonSerializer.Serialize(new { OrderId = 981 }))
{
    MessageId = "order-981-email" // helps duplicate detection
};
await sender.SendMessageAsync(message);
```

## Version notes

| Version | How it works there | What to say in the interview |
|---|---|---|
| .NET Framework 4.x | `MemoryCache`, output caching, MSMQ for queues | Memory cache is per server |
| ASP.NET Core | `IMemoryCache`, `IDistributedCache`, hosted services | Use a shared cache with many servers |
| .NET 9 and later | `HybridCache` joins memory and distributed cache | It also guards against many misses at once |

In Azure, the newer Redis service is Azure Managed Redis. Check the Azure docs for the retirement dates of the older Redis service.

## Interview questions

### Q1. What data should you cache?

**Say this first:** Data that is read often, changes rarely, and is costly to get. It must also be acceptable if it is slightly old.

<details>
<summary>Deeper answer</summary>

Good examples are product lists, settings and country lists. Bad examples are account balances or stock counts used to make a sale. Measure the hit rate after you add a cache.

</details>

**Follow-ups:**
- What is a good expiry time?
- How big can the cache grow?

**Avoid saying:** "Cache everything." Old data and memory limits will hurt you.

### Q2. In-memory cache or Redis?

**Say this first:** In-memory is fastest but lives in one server. Redis is shared by all servers and survives an app restart. With more than one server, I usually need Redis.

<details>
<summary>Deeper answer</summary>

Redis costs a network call and serialisation. A two-level cache uses memory first, then Redis. `HybridCache` does this in modern .NET.

</details>

**Follow-ups:**
- What happens if Redis is down?
- How do servers learn that their memory copy is old?

**Avoid saying:** "Redis is a database replacement." Treat a cache as data you can lose.

### Q3. How do you keep the cache and database in step?

**Say this first:** I delete the cache key after a successful write. I also set an expiry as a safety net.

<details>
<summary>Deeper answer</summary>

A small window of old data can still happen. A read can load the old row just before the delete. Short expiry limits the damage. For data that must be exact, do not cache it.

</details>

**Follow-ups:**
- Delete or update the key?
- What if the delete fails?

**Avoid saying:** "It is always consistent." It is not.

### Q4. What is a cache stampede?

**Say this first:** A popular key expires, and many requests miss at the same time. They all hit the database together. I let only one request rebuild the value.

<details>
<summary>Deeper answer</summary>

Use a lock per key, or `HybridCache`, which joins callers for the same key. You can also add a random number of seconds to each expiry. Then keys do not all expire together.

</details>

**Follow-ups:**
- How would a lock work across servers?
- What is cache warming?

**Avoid saying:** "Just use a longer expiry." The stampede still happens later.

### Q5. When do you use a queue?

**Say this first:** When work is slow, can happen later, or must survive a failure. Email, reports and image resizing are good examples.

<details>
<summary>Deeper answer</summary>

A queue also flattens spikes. The API accepts requests fast. Workers process at a safe speed. The cost is that the user does not get the result at once.

</details>

**Follow-ups:**
- How does the user learn the result?
- Queue or topic?

**Avoid saying:** "Use `Task.Run` and return." That work is lost if the app restarts.

### Q6. A message is processed twice. What do you do?

**Say this first:** I expect it and make the handler idempotent. I store the message id with the result, and skip ids I already handled.

<details>
<summary>Deeper answer</summary>

Save the id and the business change in one database transaction. Put a unique key on the id. Then a second try fails safely.

</details>

**Follow-ups:**
- Why not exactly-once delivery?
- What goes to the dead-letter queue?

**Avoid saying:** "The queue guarantees once only." Plan for repeats.

## Mistakes in real projects

- **No expiry:** old data stays forever. Fix: always set one.
- **Cache key without the tenant or user:** people see the wrong data. Fix: put the scope in the key.
- **App fails when Redis fails:** fix it by falling back to the database, with short timeouts.
- **Nobody watches the dead-letter queue:** lost work goes unnoticed. Fix: add an alert.
- **Sending the message before saving the row:** the worker finds nothing. Fix: use an outbox table.

## Compare with

| | Queue | Topic | Cache |
|---|---|---|---|
| Purpose | One worker handles each message | Each subscriber gets a copy | Fast reads |
| Data life | Until processed or expired | Per subscription | Until expiry or eviction |

## Where I used this

- What did you cache, and why that data?
- How did you clear the cache after a change?
- Which slow task did you move to the background?
- What happened when a job failed?

## Remember this

- Cache-aside: look, miss, load, save.
- Delete the key after a write, and set an expiry.
- Queues deliver at least once, so be idempotent.
- Watch hit rate, queue length and dead letters.
