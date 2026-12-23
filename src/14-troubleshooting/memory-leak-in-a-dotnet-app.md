# Memory leak in a .NET app

> Type: D · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

The interviewer says, "Memory keeps growing until the app restarts. How do you find the cause?"

## Ask first

- Does memory keep growing, or does it go up and then stay flat?
- How long until the app crashes or restarts?
- Did it start after a release?
- Is it .NET Framework on IIS, or modern .NET?
- Can you take a memory dump from production or a test copy?

## The key decision

**Compare two memory snapshots and find what grows.** A leak in .NET usually means something still holds a reference. The garbage collector (the part that frees unused objects) cannot remove an object that is still in use.

High memory alone is not a leak. The collector may keep memory for later use. A leak keeps growing under steady traffic.

## Big picture diagram

```mermaid
flowchart TD
    A[Memory keeps growing] --> B[Watch heap size over hours]
    B --> C{Is the managed heap growing?}
    C -->|Yes| D[Take snapshot 1, wait, take snapshot 2]
    D --> E[Find types that grew]
    E --> F[Follow the path to the GC root]
    C -->|No| G[Look at unmanaged memory: handles, native libraries]
    F --> H[Fix the reference, test under load]
    G --> H
```

## Choices and trade-offs

| Tool | Good for | Note |
|---|---|---|
| `dotnet-counters` | Live heap size and GC counts | Modern .NET; light to run |
| `dotnet-gcdump` | A small snapshot of the managed heap | It triggers a full collection |
| `dotnet-dump` | A full process dump | Large file; may hold private data |
| Visual Studio or dotMemory | Comparing snapshots | Easy to read; dotMemory is paid |
| PerfView | Deep analysis, also for .NET Framework | Harder to learn |

## Deep dive

### Common causes

- **Events:** a long-living object holds a short-living subscriber. Unsubscribe with `-=`.
- **Static collections:** a static `List` or `Dictionary` that only grows.
- **Cache with no limit:** `IMemoryCache` entries with no expiry and no size limit.
- **Not disposing:** streams, database connections or timers left open.
- **Captive dependency:** a singleton holds a scoped service, such as `DbContext`.
- **New `HttpClient` per call:** this mostly exhausts sockets, not memory. Use `IHttpClientFactory`.

### A leak and its fix

```csharp
public class PriceScreen : IDisposable
{
    private readonly PriceFeed _feed;   // lives as long as the app

    public PriceScreen(PriceFeed feed)
    {
        _feed = feed;
        _feed.PriceChanged += OnPrice;  // the feed now holds this screen
    }

    private void OnPrice(object? sender, EventArgs e) { }

    // Without this line, every screen stays in memory.
    public void Dispose() => _feed.PriceChanged -= OnPrice;
}
```

### Commands to use

```text
dotnet-counters monitor -p 1234 System.Runtime
dotnet-gcdump collect -p 1234
dotnet-dump collect -p 1234
```

Open the dump and run `dumpheap -stat` to list types by size. Then run `gcroot <address>` to see who holds one object.

More detail is in [Memory leaks in .NET](../02-dotnet-runtime/memory-leaks-in-dotnet-and-how-to-find-them.md) and [Garbage collection](../02-dotnet-runtime/garbage-collection.md).

### On .NET Framework 4.x

The `dotnet-*` tools do not attach to .NET Framework processes. Use Task Manager or ProcDump to take a dump. Then open it with Visual Studio, WinDbg or PerfView. IIS application pool recycling can hide a leak.

### A worked investigation

These are example numbers. The managed heap is 300 MB after start. It is 1.8 GB a day later, with the same traffic.

1. Collect a GC dump in the morning and another three hours later.
2. Compare them. `PriceScreen` objects grew from 40 to 52,000.
3. Take a full dump and find one instance.

```text
dotnet-dump analyze core_dump
> dumpheap -type PriceScreen
> gcroot 000001f2a4c0b2d8
```

4. The root path shows `PriceFeed.PriceChanged`, then the delegate list, then the screen.
5. The feed is a singleton, so it keeps every screen alive.

### Unbounded cache and its fix

```csharp
// Bad: a new key for every search text, kept forever.
_cache.Set($"search:{text}", results);

// Good: a size limit and an expiry.
builder.Services.AddMemoryCache(o => o.SizeLimit = 10_000);

_cache.Set($"search:{text}", results, new MemoryCacheEntryOptions
{
    Size = 1,                                               // counts toward SizeLimit
    AbsoluteExpirationRelativeToNow = TimeSpan.FromMinutes(5)
});
```

When you set `SizeLimit`, every entry must give a `Size`.

### Other quiet sources

```csharp
// A timer keeps its callback target alive until you dispose it.
private readonly Timer _timer;

// A registration on a long-living token holds the delegate.
using var registration = appStopping.Register(OnStopping);

// Disposable results of a factory must be disposed by the caller.
await using var connection = new SqlConnection(connectionString);
```

A service resolved from the root provider with a transient disposable lifetime also piles up. The container keeps it until the app stops.

### The large object heap

Objects of 85,000 bytes or more go to the **large object heap**. It is not compacted by default. Many big arrays can leave gaps. Memory then looks high even after a collection. Stream large files, or rent buffers from `ArrayPool<byte>`.

```csharp
var buffer = ArrayPool<byte>.Shared.Rent(128 * 1024);
try
{
    int read;
    while ((read = await input.ReadAsync(buffer, 0, buffer.Length)) > 0)
    {
        await output.WriteAsync(buffer, 0, read);
    }
}
finally
{
    ArrayPool<byte>.Shared.Return(buffer);   // always give it back
}
```

### In containers and on Azure

A container has a memory limit. The platform restarts the app when it passes the limit. The logs may show only a restart. Watch the memory chart in Azure Monitor for a saw-tooth shape.

### Counters on .NET Framework

In Performance Monitor, watch these counters for your worker process.

| Counter | What a steady rise suggests |
|---|---|
| `.NET CLR Memory \ # Bytes in all Heaps` | Managed objects are piling up |
| `Process \ Private Bytes` rising alone | Unmanaged memory is growing |
| `.NET CLR Memory \ # of Pinned Objects` | Pinned buffers from native calls |

## What can fail

- Taking a full dump pauses the app and uses disk space.
- A dump holds real user data. Store it safely and delete it after use.
- Restarting on a schedule hides the leak and it returns.
- One snapshot cannot show growth. You need two.

## Good vs average answer

| Average answer | Good answer |
|---|---|
| "I will increase the server memory." | "I check if it grows forever under steady traffic." |
| "I will call `GC.Collect()`." | "I compare two snapshots and follow the GC root." |
| "I will restart the app pool." | "I restart to protect users, then find the cause." |

## Interview questions

### Q1. How can .NET leak memory with a garbage collector?

**Say this first:** The collector frees only objects that nothing can reach. A leak is a reference I forgot to remove.

<details>
<summary>Deeper answer</summary>

Common holders are static collections, events, caches and timers. Unmanaged memory can also leak when I do not dispose a wrapper.

</details>

**Follow-ups:**
- What is a GC root?

**Avoid saying:** ".NET cannot leak." It can.

### Q2. What is a GC root?

**Say this first:** It is a starting point that the collector treats as alive. Examples are static fields, local variables and GC handles.

<details>
<summary>Deeper answer</summary>

The collector follows references from the roots. Anything it reaches stays. `gcroot` shows the chain that keeps one object alive.

</details>

**Follow-ups:**
- Do two objects that point to each other leak?

### Q3. What are generations?

**Say this first:** New objects start in generation 0. Survivors move to 1 and then 2. Young generations are collected more often.

<details>
<summary>Deeper answer</summary>

A leak usually ends in generation 2. A steady rise in generation 2 size is a useful sign.

</details>

**Follow-ups:**
- What goes to the large object heap?

### Q4. Should you call `GC.Collect()`?

**Say this first:** No. It cannot free objects that are still referenced, and it pauses the app.

<details>
<summary>Deeper answer</summary>

In a test, forcing a collection can show the live size. It is a measuring step, not a fix.

</details>

**Follow-ups:**
- How does a finalizer delay freeing memory?

### Q5. How is a socket problem different from a memory leak?

**Say this first:** Creating a new `HttpClient` per call mainly uses up sockets. Calls then fail, even with free memory.

<details>
<summary>Deeper answer</summary>

In modern .NET I use `IHttpClientFactory`. On .NET Framework 4.6.1 I keep one shared instance and watch for DNS changes.

</details>

**Follow-ups:**
- How do you see open connections?

### Q6. How do you protect users while you investigate?

**Say this first:** I restart or recycle on a plan, or add instances. I collect a dump first, so the evidence stays.

<details>
<summary>Deeper answer</summary>

A scheduled recycle is a short-term guard. I record it as a workaround with an owner and a date.

</details>

**Follow-ups:**
- Why is a dump sensitive?

### Q7. The managed heap is flat, but process memory grows. What next?

**Say this first:** The leak is probably unmanaged: native libraries, undisposed handles or many threads.

<details>
<summary>Deeper answer</summary>

I check for types that wrap native resources, such as images, fonts, COM objects and crypto handles. Each needs `Dispose`. Many assemblies loaded at run time can also grow memory, for example from repeated code generation.

</details>

**Follow-ups:**
- What does `using` compile to?

## Common mistakes

- Judging a leak from Task Manager alone.
- Subscribing to an event of a singleton and never unsubscribing.
- Using user input as a cache key with no size limit.
- Registering a singleton that captures a `DbContext`.
- Fixing the code and not repeating the load test.

## Remember this

- A .NET leak is usually an unwanted reference.
- Take two snapshots and compare them.
- Check events, static collections, caches and disposal first.
- Managed heap flat but memory growing means look at unmanaged memory.
- Dumps contain private data. Handle them with care.
