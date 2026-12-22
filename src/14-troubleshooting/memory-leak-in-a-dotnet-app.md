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

### Likely follow-up questions

- **"Can .NET have leaks when it has a garbage collector?"** Yes. The collector frees only objects that nothing references.
- **"What is a GC root?"** A starting point the collector treats as alive, such as a static field or a local variable.
- **"Would you call `GC.Collect()`?"** No. It does not free objects that are still referenced.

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

## Remember this

- A .NET leak is usually an unwanted reference.
- Take two snapshots and compare them.
- Check events, static collections, caches and disposal first.
- Managed heap flat but memory growing means look at unmanaged memory.
- Dumps contain private data. Handle them with care.
