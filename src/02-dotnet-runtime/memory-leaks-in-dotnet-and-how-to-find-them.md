# Memory leaks in .NET and how to find them

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

An API on Azure App Service starts at 300 MB of memory on Monday. By Thursday it uses 2 GB. Requests get slow, and then the app restarts by itself. The team adds a nightly restart, and the problem "goes away" for a while.

People think .NET cannot leak memory, because it has a garbage collector. It can. The GC frees only objects that nothing points to. If your code keeps a reference by mistake, the object stays forever. Interviewers ask this to see if you can find and fix a real production problem, not only explain theory.

## The idea in plain words

Think of a railway station cloakroom. You leave your bag and get a token. The staff keeps every bag that has a token in the register. They cannot throw a bag away while its token is still listed, even if the owner never comes back.

- The bags are your objects.
- The register entries are **references**.
- The cloakroom staff is the GC. It removes only bags with no token.
- A **memory leak** is a register that keeps tokens for bags nobody will collect. The room fills up.

In .NET, a **memory leak** means objects you no longer need stay reachable from a root, so the GC can never free them. A **root** is a starting point the GC trusts, such as a static field or a live local variable.

## How it works

Most .NET leaks come from a few patterns. Each one keeps a path from a root to objects you no longer need.

1. **Event handlers.** When object A subscribes to an event on object B, B holds a reference to A. If B lives long (for example, a singleton or a static event), A can never be freed.
2. **Static collections.** A `static List<T>` or `static Dictionary` lives for the whole app. Items added and never removed stay forever.
3. **Caches with no limit.** A cache with no size limit and no expiry is a static collection with a nicer name.
4. **Timers.** A running `System.Threading.Timer` or `System.Timers.Timer` keeps its callback, and everything the callback uses, alive.
5. **Wrong DI lifetimes.** A singleton that holds a scoped `DbContext` keeps every tracked entity in memory.
6. **Unmanaged leaks.** Not calling `Dispose` on things like `Bitmap`, streams or native handles. The GC heap looks fine, but process memory grows.
7. **Dynamic code that never unloads.** Some `XmlSerializer` constructors create a new hidden assembly on every call. It is true in .NET Framework and in modern .NET. These assemblies are never unloaded, so memory grows.

To find a leak, you follow these steps:

```mermaid
flowchart TD
    A["See memory grow: Azure metrics, Application Insights, dotnet-counters"] --> B{"Does GC heap grow, or only process memory?"}
    B -->|"GC heap grows"| C["Take two heap snapshots or dumps, some time apart"]
    B -->|"Only process memory grows"| U["Look for undisposed native resources: handles, Bitmap, COM"]
    C --> D["Compare: which object types keep growing?"]
    D --> E["Find the GC root path of one leaked object"]
    E --> F["Fix the reference: unsubscribe, limit cache, fix lifetime"]
    F --> G["Load test again and confirm memory stays flat"]
```

## Code you would write at work

**Event handler leak and the fix.** The feed is a singleton. Each widget subscribes, so the feed holds every widget ever created (C# 7.3, works on .NET Framework 4.6.1):

```csharp
public class PriceFeed                     // registered as a singleton
{
    public event EventHandler<decimal> PriceChanged;
}

public class PriceWidget : IDisposable
{
    private readonly PriceFeed _feed;

    public PriceWidget(PriceFeed feed)
    {
        _feed = feed;
        _feed.PriceChanged += OnPriceChanged;  // the feed now holds a reference to this widget
    }

    private void OnPriceChanged(object sender, decimal price) { /* update screen */ }

    public void Dispose()
    {
        _feed.PriceChanged -= OnPriceChanged;  // remove the reference so the GC can free us
    }
}
```

**Unlimited cache and the fix.** Give the cache a size limit and an expiry (ASP.NET Core, `Microsoft.Extensions.Caching.Memory`):

```csharp
// Program.cs: once SizeLimit is set, every entry must say its Size
builder.Services.AddMemoryCache(options => options.SizeLimit = 10_000);

// In a service
_cache.Set(customerId, customer, new MemoryCacheEntryOptions
{
    Size = 1,                                        // counts toward the 10,000 limit
    SlidingExpiration = TimeSpan.FromMinutes(10),    // removed if not used for 10 minutes
    AbsoluteExpirationRelativeToNow = TimeSpan.FromHours(1)
});
```

**XmlSerializer leak and the fix.** Only `new XmlSerializer(Type)` and `new XmlSerializer(Type, string)` reuse their generated assembly. Other constructors make a new one every time:

```csharp
// Leaks: a new hidden assembly on every call, never unloaded
var serializer = new XmlSerializer(typeof(Invoice), new XmlRootAttribute("Inv"));

// Fix: create it once and reuse it
private static readonly XmlSerializer InvoiceSerializer =
    new XmlSerializer(typeof(Invoice), new XmlRootAttribute("Inv"));
```

**Finding the leak with the .NET command-line tools** (modern .NET):

```bash
dotnet tool install --global dotnet-counters
dotnet tool install --global dotnet-dump

dotnet-counters monitor -p 4120        # watch "GC Heap Size" and Gen 2 counts live
dotnet-dump collect -p 4120            # write a full memory dump file
dotnet-dump analyze ./dump_file.dmp    # open it; then run the commands below
#   dumpheap -stat                     -> object counts and sizes by type
#   dumpheap -type PriceWidget         -> list objects of one type, with addresses
#   gcroot <address>                   -> the chain of references that keeps it alive
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | Tools: Visual Studio Diagnostic Tools (memory snapshots), PerfView, ProcDump or Task Manager to take a dump, WinDbg with SOS (`!dumpheap -stat`, `!gcroot`). Extra leak sources: InProc session state, `HttpRuntime.Cache`, `XmlSerializer` constructors. | "On our 4.6.1 app, I took two dumps with ProcDump and compared them in WinDbg or Visual Studio." |
| .NET Core 3.x and later | Cross-platform tools: `dotnet-counters`, `dotnet-gcdump`, `dotnet-dump`. They work on Windows, Linux and in containers. | "In .NET Core I use dotnet-counters first, then dotnet-dump with gcroot." |
| ASP.NET Core 2.1 and later | `IHttpClientFactory` fixes the old `new HttpClient()` per request problem. | "We use IHttpClientFactory, so we do not run out of sockets." |
| All versions on Azure App Service | "Diagnose and solve problems" in the portal can collect a memory dump. Application Insights shows memory over time. Auto-heal can restart on a memory limit. | "Auto-heal is a stop-gap. The real fix is finding the root path in a dump." |

The patterns that cause leaks are the same in every version. Only the tools changed.

## Interview questions

### Q1. Can a .NET application have a memory leak if it has a garbage collector?

**Say this first:** Yes. The GC frees only objects that no root can reach. If my code keeps a reference by mistake, through a static list, an event, a cache or a timer, the object stays alive forever. There are also unmanaged leaks, when native resources are not disposed.

<details>
<summary>Deeper answer</summary>

So there are two kinds of leaks:

- **Managed leak:** objects stay reachable. The GC heap size keeps growing, and Gen 2 gets bigger after each full GC.
- **Unmanaged leak:** native memory or handles are not freed. The GC heap is flat, but the process's private bytes or handle count keep growing.

The check tells you where to look. A growing GC heap means a managed leak, so look for references. Flat GC heap with growing process memory means an unmanaged leak, so look for missing `Dispose`.

</details>

**Follow-ups:**
- How do you tell a managed leak from an unmanaged leak?
- Is high memory always a leak?

**Avoid saying:** "No, the GC prevents all leaks." That is the answer the interviewer hopes you will not give.

### Q2. What are the common causes of memory leaks in .NET?

**Say this first:** Event handlers that are never removed, static collections that keep growing, and caches with no size limit or expiry. Also timers that are never disposed, wrong DI lifetimes, and undisposed native resources.

<details>
<summary>Deeper answer</summary>

A longer list for a senior answer:

- Subscribing to a long-lived or `static` event without unsubscribing.
- `static` dictionaries used as caches.
- `MemoryCache` with no `SizeLimit` and no expiry.
- `System.Threading.Timer` or `System.Timers.Timer` not disposed.
- A singleton that holds a scoped service like `DbContext`. This is a **captive dependency**. See [Dependency injection and service lifetimes](../05-aspnet-core/dependency-injection.md).
- A long-lived `DbContext` that tracks thousands of entities.
- Lambdas that capture large objects and are stored in long-lived places.
- `XmlSerializer` constructors that generate a new assembly on every call.
- In .NET Framework: big objects in InProc session state.
- Unbounded queues where the producer is faster than the consumer.

</details>

**Follow-ups:**
- Why does an event subscription keep the subscriber alive?
- How does a captive dependency leak memory?

**Avoid saying:** "Not setting variables to null." Local variables do not need `null`. The JIT already knows when they stop being used.

### Q3. How would you find a memory leak in production?

**Say this first:** First I confirm the leak with metrics: memory keeps growing under normal load and does not come down after full GCs. Then I take two memory dumps some time apart. I compare which object types grow, and I use `gcroot` to see what holds them.

<details>
<summary>Deeper answer</summary>

Step by step:

1. **Confirm.** Look at Application Insights or Azure Monitor. Check memory over days, not minutes.
2. **Narrow it.** Use `dotnet-counters` to see if the GC heap grows or only process memory.
3. **Capture.** Take a dump with `dotnet-dump collect`, or from the Azure portal through "Diagnose and solve problems". On .NET Framework, use ProcDump or Task Manager.
4. **Compare.** Take a second dump later. Run `dumpheap -stat` in both. Look for types whose count grows, like your own classes or `byte[]`.
5. **Find the owner.** Run `gcroot` on one leaked object. It shows the chain, for example: static field, then cache, then dictionary, then your object.
6. **Fix and prove.** Fix the code. Run a load test, for example with Azure Load Testing or k6, and check that memory stays flat.

A full dump has all memory, including customer data. Store it safely and delete it after.

</details>

**Follow-ups:**
- What is the difference between `dotnet-gcdump` and `dotnet-dump`? (gcdump has only the object graph and is smaller. dump has the whole process memory.)
- How do you take a dump from a container?

**Avoid saying:** "I would restart the app every night." That hides the problem. It is a stop-gap, not a fix.

### Q4. How does an event handler cause a memory leak, and how do you fix it?

**Say this first:** When you subscribe with `+=`, the publisher stores a delegate that points to the subscriber. If the publisher lives longer than the subscriber, the subscriber can never be freed. The fix is to unsubscribe with `-=`, usually in `Dispose`.

<details>
<summary>Deeper answer</summary>

The direction matters. The publisher holds the subscriber, not the other way round. So a short-lived publisher with a long-lived subscriber is fine. The leak happens when a short-lived object subscribes to a long-lived one, like a singleton service or a `static` event.

Other fixes:

- Use **weak events**, which hold the subscriber with a `WeakReference`. WPF has `WeakEventManager` for this.
- Use an observable with an explicit subscription that you dispose, like RxJS `Subscription` in Angular.

</details>

**Follow-ups:**
- Does a lambda subscription leak? (Yes, the same way. Also, you cannot remove it unless you keep the delegate in a variable.)
- What is a weak reference?

**Avoid saying:** "Events always leak." They leak only when the publisher lives longer than the subscriber.

### Q5. What is the difference between a memory leak and high memory usage?

**Say this first:** High memory can be normal. Server GC, caches and traffic spikes use a lot of memory, but it stays at a level. A leak keeps growing under steady load and never comes back down, even after full GCs.

<details>
<summary>Deeper answer</summary>

Server GC keeps extra memory ready, because freeing and taking it back again costs time. So a busy ASP.NET Core app can sit at a high level for hours. That is a flat line, not a leak. A sawtooth pattern, where memory goes up and drops after each GC, is also healthy. A leak looks like a staircase that only climbs. If memory is high but steady, you tune the GC or the cache size. If it climbs, you hunt for references.

</details>

**Follow-ups:**
- How does DATAS in .NET 9 change server GC memory use?
- How do you set a memory limit for an app in a container?

**Avoid saying:** "Memory above 1 GB means a leak." The trend matters, not the number.

### Q6. How can a cache cause a memory leak?

**Say this first:** A cache with no size limit and no expiry only grows. Every new key adds an entry that is never removed. I fix it with a size limit, a sliding or absolute expiry, or a distributed cache like Azure Cache for Redis for large data.

<details>
<summary>Deeper answer</summary>

Typical bad code is `static ConcurrentDictionary<string, Report>` keyed by user and date. Each new date adds entries forever. With `IMemoryCache`:

- Set `SizeLimit` on the cache, and `Size` on every entry. Without `Size`, `Set` throws once a limit exists.
- Set `SlidingExpiration` and `AbsoluteExpirationRelativeToNow`.
- Watch for keys with high **cardinality**, meaning a huge number of different values, like a search text.

In .NET Framework, `HttpRuntime.Cache` and `MemoryCache.Default` have the same risk, so always set expiry.

</details>

**Follow-ups:**
- When would you move from `IMemoryCache` to Redis?
- What is `HybridCache` in newer ASP.NET Core? (A cache that combines in-memory and distributed caching. Check the docs for your version.)

**Avoid saying:** "Caches never leak because the GC cleans them." The cache holds references, so the GC cannot.

### Q7. Why is creating a new HttpClient per request a problem?

**Say this first:** Each `HttpClient` you dispose leaves its socket open for a while in TIME_WAIT state. Under load, the server runs out of sockets, and calls start failing. The fix is to reuse clients through `IHttpClientFactory`, or one shared static client.

<details>
<summary>Deeper answer</summary>

This is a resource leak more than a memory leak, but it is asked in the same discussion. A single static `HttpClient` fixes socket exhaustion, but it does not pick up DNS changes. `IHttpClientFactory`, from ASP.NET Core 2.1, pools and recycles the handlers, so it fixes both. On .NET Framework, use one static `HttpClient` and set `ServicePointManager` settings if DNS changes matter.

</details>

**Follow-ups:**
- What is a typed client in `IHttpClientFactory`?
- How does `SocketsHttpHandler.PooledConnectionLifetime` help?

**Avoid saying:** "Wrap HttpClient in `using` on every call." That is exactly what causes the problem.

## Mistakes in real projects

1. **Restarting the app on a schedule instead of fixing the leak.** The leak grows with traffic and one day the restart is not enough. Fix: take dumps, find the root path, fix the reference.
2. **Subscribing to a singleton's events from scoped or transient classes.** Fix: unsubscribe in `Dispose`, or use a pattern with a disposable subscription.
3. **Static dictionary as a cache.** Fix: use `IMemoryCache` with `SizeLimit` and expiry, or Redis.
4. **Taking only one dump.** One dump shows what is big, not what grows. Fix: take two or three dumps some time apart and compare.
5. **Leaving memory dumps in shared folders.** Dumps hold passwords, tokens and customer data. Fix: keep them in a locked storage account and delete them after the analysis.

## Compare with

| | Managed leak | Unmanaged leak |
| --- | --- | --- |
| What grows | GC heap size, Gen 2 size | Process private bytes, handle count |
| Typical cause | References kept by statics, events, caches | Missing `Dispose` on native resources, COM objects |
| Main tool | Heap dump: `dumpheap -stat`, `gcroot` | Handle count in Task Manager or counters, native memory tools |
| Typical fix | Remove the reference | Call `Dispose`, use `SafeHandle`, release COM objects |

## Where I used this

- Did you ever see memory grow on a server for days? What was the cause?
- Which tool did you use first: Visual Studio, WinDbg, dotnet-dump or the Azure portal?
- Have you found an event handler, static list or cache that held objects too long? How did you prove it?
- What check did you add so the leak would not come back, such as a load test in the Azure DevOps pipeline?

## Remember this

- .NET can leak: the GC cannot free objects that are still reachable.
- Top causes: events, statics, unlimited caches, timers, captive dependencies, missing `Dispose`.
- GC heap grows = managed leak; only process memory grows = unmanaged leak.
- Two dumps apart → `dumpheap -stat` → `gcroot` → fix → load test.
- Restarts and auto-heal are stop-gaps, not fixes.
