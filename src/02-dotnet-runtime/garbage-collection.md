# Garbage collection

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

In C and C++, you free every object yourself. Forget once, and memory leaks. Free twice, and the app crashes. Teams spent weeks hunting these bugs.

.NET removes most of that work. The **garbage collector (GC)** finds objects that nobody uses and frees their memory. But it is not magic. A wrong pattern makes the GC run too often and slow your API. Interviewers ask about the GC to see if you understand what your code costs at run time.

## The idea in plain words

Think of a busy restaurant. Waiters keep putting new plates on tables. A cleaning staff member walks around from time to time. They check which plates still have a customer sitting at them. Plates with no customer get cleared. Then the staff pushes the used tables together, so there is one big empty space for new guests.

- The tables are the **managed heap**, the memory where .NET keeps objects.
- A customer at a table is a **reference** from your code to an object.
- Clearing plates with no customer is the **collection**.
- Pushing tables together is **compaction**.
- The staff checks the newest tables most often, because most guests leave quickly. That is the idea of **generations**.

In one line: the GC frees objects that no live code can reach, and it checks young objects more often than old ones.

## How it works

1. **Allocate.** When you write `new Order()`, the CLR puts the object on the managed heap. This is very fast. The CLR only moves a pointer forward.
2. **Trigger.** When generation 0 fills up its budget, a GC starts. A GC can also start when the machine is low on memory, or when code calls `GC.Collect()`.
3. **Find the roots.** **Roots** are the starting points the GC trusts. They are local variables on thread stacks, static fields, CPU registers and GC handles.
4. **Mark.** The GC follows every reference from the roots. Every object it reaches is alive. Everything else is garbage.
5. **Sweep and compact.** The GC frees the garbage. It then moves live objects together to remove gaps, and updates every reference to them.
6. **Promote.** Objects that survive move up one generation.

```mermaid
flowchart LR
    N["new object"] --> G0["Gen 0: new, short-lived objects"]
    G0 -->|"survives a GC"| G1["Gen 1: buffer between young and old"]
    G1 -->|"survives a GC"| G2["Gen 2: long-lived objects"]
    BIG["new object of 85,000 bytes or more"] --> LOH["Large object heap (counted as Gen 2)"]
```

**Generations** split the heap by age:

| Generation | What lives there | How often it is collected |
| --- | --- | --- |
| Gen 0 | New objects: request data, DTOs, strings | Very often. Cheap. |
| Gen 1 | Objects that survived one GC | Often |
| Gen 2 | Long-lived objects: caches, singletons, static data | Rarely. A full GC is costly. |
| Large object heap (LOH) | Objects of 85,000 bytes or more, like big arrays | Only with Gen 2 |

Most objects die young. So the GC checks Gen 0 often and Gen 2 rarely. This keeps most collections short.

There are two main modes:

- **Workstation GC** runs collections on the thread that triggered them, with one heap. It suits desktop apps.
- **Server GC** uses one heap and one GC thread per CPU core. It gives better throughput for web servers, but uses more memory.

Both modes can do **background GC**, which collects Gen 2 while your threads keep running.

## Code you would write at work

Seeing generations at work (any .NET version):

```csharp
var order = new object();
Console.WriteLine(GC.GetGeneration(order)); // 0: just created

GC.Collect();                               // for learning only, never in real code
Console.WriteLine(GC.GetGeneration(order)); // 1: survived one GC

GC.Collect();
Console.WriteLine(GC.GetGeneration(order)); // 2: survived two GCs

var bigArray = new byte[85_000];            // 85,000 bytes plus object header
Console.WriteLine(GC.GetGeneration(bigArray)); // 2: large objects go to the LOH
```

Cutting GC work by reusing big buffers instead of allocating new ones (.NET Core 2.1 and later; on .NET Framework, add the `System.Buffers` NuGet package):

```csharp
using System.Buffers;

public static long CopyAndCount(Stream source, Stream target)
{
    // Rent from a shared pool instead of new byte[81920] on every call
    byte[] buffer = ArrayPool<byte>.Shared.Rent(81920);
    try
    {
        long total = 0;
        int read;
        while ((read = source.Read(buffer, 0, buffer.Length)) > 0)
        {
            target.Write(buffer, 0, read);
            total += read;
        }
        return total;
    }
    finally
    {
        ArrayPool<byte>.Shared.Return(buffer); // give it back so others reuse it
    }
}
```

Choosing the GC mode.

In .NET Framework (`app.config` for a console or Windows service app):

```xml
<configuration>
  <runtime>
    <gcServer enabled="true" />      <!-- one heap and GC thread per core -->
    <gcConcurrent enabled="true" />  <!-- background GC for Gen 2 -->
  </runtime>
</configuration>
```

In modern .NET (`.csproj`). ASP.NET Core projects already use server GC by default:

```xml
<PropertyGroup>
  <ServerGarbageCollection>true</ServerGarbageCollection>
  <ConcurrentGarbageCollection>true</ConcurrentGarbageCollection>
</PropertyGroup>
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.0 | Background GC for workstation mode. | "Background GC lets Gen 2 run while the app keeps working." |
| .NET Framework 4.5 | Background GC for server mode too. | "Server GC got background collection in 4.5." |
| .NET Framework 4.5.1 | You can ask for one LOH compaction with `GCSettings.LargeObjectHeapCompactionMode = GCLargeObjectHeapCompactionMode.CompactOnce`. | "The LOH is not compacted by default, but we can compact it once when needed." |
| .NET Core 3.0 | GC respects Docker container memory limits. | "In containers, the GC reads the memory limit of the container." |
| .NET 5 | **Pinned object heap (POH)** for arrays that must never move: `GC.AllocateArray<byte>(size, pinned: true)`. | "Pinned buffers get their own heap, so they do not fragment Gen 0." |
| .NET 7 | The GC moved from large memory segments to smaller **regions**. | "Regions make it easier for the GC to give memory back." |
| .NET 8 and .NET 9 | **DATAS** (Dynamic Adaptation To Application Sizes) lets server GC grow and shrink the number of heaps. It is on by default for server GC from .NET 9. | "From .NET 9, server GC adapts its heap count, so it uses less memory for small apps." |

The basics (generations, LOH at 85,000 bytes, workstation vs server) are the same from .NET Framework to .NET 10.

## Interview questions

### Q1. How does the garbage collector work?

**Say this first:** The GC starts from roots, like local variables and static fields. It marks every object it can reach as alive. It frees everything else, then compacts the live objects so there are no gaps.

<details>
<summary>Deeper answer</summary>

A GC runs when Gen 0 uses up its budget, when the OS reports low memory, or when code calls `GC.Collect()`. During most of the work, the GC pauses your managed threads. Background GC reduces the pause for Gen 2. After compaction, new allocations are fast again, because free memory is one block. The GC collects only managed memory. Native handles and memory need `Dispose`.

</details>

**Follow-ups:**
- What is a GC root?
- Does the GC pause the app? (Yes, for part of the work. Gen 0 and Gen 1 pauses are short.)

**Avoid saying:** "The GC uses reference counting." .NET uses tracing from roots. That is why circular references are not a problem.

### Q2. What are generations, and why does .NET use them?

**Say this first:** The heap is split into Gen 0, Gen 1 and Gen 2 by object age. New objects go in Gen 0, and survivors move up. Most objects die young, so checking Gen 0 often and Gen 2 rarely keeps GC fast.

<details>
<summary>Deeper answer</summary>

A Gen 0 collection only looks at young objects, so it is quick. A Gen 1 collection also checks Gen 0. A Gen 2 collection is a **full GC**: it checks everything, including the LOH. Full GCs are costly. Too many Gen 2 GCs usually mean objects live just long enough to get promoted. A common cause is caching request data, or holding objects in long async flows.

You can watch this with `dotnet-counters`. It shows Gen 0, Gen 1 and Gen 2 counts and the time spent in GC.

</details>

**Follow-ups:**
- Why is Gen 1 needed? (It is a buffer, so short-lived objects that survive one GC do not go straight to Gen 2.)
- What is the "mid-life crisis" problem? (Objects that die soon after they reach Gen 2.)

**Avoid saying:** "Gen 2 objects are never collected." They are collected, but less often.

### Q3. What is the large object heap (LOH), and what problems can it cause?

**Say this first:** Objects of 85,000 bytes or more go to the large object heap. It is collected only with Gen 2, and it is not compacted by default. So many big, short-lived arrays cause full GCs and memory **fragmentation**, which means free memory is broken into small gaps.

<details>
<summary>Deeper answer</summary>

Typical causes: reading whole files into `byte[]`, big `string` values from large JSON, or `MemoryStream` that grows past 85,000 bytes. Fixes:

- Reuse buffers with `ArrayPool<T>`.
- Stream data instead of loading it all. For example, use `JsonSerializer.DeserializeAsync(stream)`.
- Use `RecyclableMemoryStream` (a Microsoft NuGet package) in place of `MemoryStream`.
- Compact the LOH once if needed, with `GCSettings.LargeObjectHeapCompactionMode`.

</details>

**Follow-ups:**
- Why is the LOH not compacted? (Moving big objects is costly.)
- What is the pinned object heap?

**Avoid saying:** "The LOH is never collected." It is collected with Gen 2.

### Q4. What is the difference between workstation GC and server GC?

**Say this first:** Workstation GC uses one heap and suits desktop apps. Server GC uses one heap and one GC thread per CPU core, so it handles more requests per second. ASP.NET Core uses server GC by default.

<details>
<summary>Deeper answer</summary>

Server GC uses more memory, because each core has its own heap. On a small Azure App Service plan with many apps, that can matter. Options:

- Keep server GC and let DATAS adapt the heap count (.NET 9 and later).
- Set `GCHeapCount` to limit heaps.
- Switch to workstation GC for small, low-traffic services.

Both modes support background (concurrent) GC for Gen 2.

</details>

**Follow-ups:**
- How do you turn on server GC in .NET Framework? (`<gcServer enabled="true"/>` in config.)
- What is concurrent or background GC?

**Avoid saying:** "Server GC is only for Windows Server." It is a GC mode, not tied to the OS edition.

### Q5. What is the difference between Dispose and Finalize?

**Say this first:** `Dispose` is a method you call yourself, usually with `using`, to free resources now. `Finalize`, written as `~ClassName()`, is called by the GC at an unknown time, as a safety net. Use `Dispose` for cleanup, and add a finalizer only if your class owns a native resource directly.

<details>
<summary>Deeper answer</summary>

An object with a finalizer costs more. When it becomes garbage, the GC cannot free it at once. It puts it on a queue, and a **finalizer thread** runs `~ClassName()` later. The object survives one extra GC, so it often moves to Gen 1 or Gen 2. That is why `Dispose` calls `GC.SuppressFinalize(this)`: the cleanup is done, so the finalizer is skipped.

In practice, most classes never need a finalizer. Wrap native handles in `SafeHandle`, which has its own finalizer. See [Managed vs unmanaged code, P/Invoke](managed-vs-unmanaged-code-p-invoke.md).

</details>

**Follow-ups:**
- Does `using` call `Dispose` if an exception happens? (Yes. It compiles to `try/finally`.)
- What is `IAsyncDisposable` and `await using`? (C# 8 and .NET Core 3.0 and later.)

**Avoid saying:** "Dispose frees the object's memory." The GC frees memory. `Dispose` releases resources like connections and handles.

### Q6. Should you call GC.Collect()?

**Say this first:** Almost never. The GC tunes itself based on how your app allocates. Forcing a collection moves live objects to older generations and can make performance worse.

<details>
<summary>Deeper answer</summary>

There are a few valid cases. One is a test that checks for a memory leak. Another is a desktop app after a one-time big job, like closing a large document. Even then, measure first. If you think you need `GC.Collect()` in a web API, the real problem is usually too many allocations or a leak. See [Memory leaks in .NET and how to find them](memory-leaks-in-dotnet-and-how-to-find-them.md).

</details>

**Follow-ups:**
- What does `GC.WaitForPendingFinalizers()` do?
- How would you measure GC impact? (`dotnet-counters`, PerfView, Application Insights.)

**Avoid saying:** "We call GC.Collect() after every request to keep memory low." It hurts throughput.

### Q7. When is an object eligible for garbage collection?

**Say this first:** When no root can reach it any more. That means no live local variable, static field or other live object refers to it. Setting a variable to `null` is rarely needed, because the JIT knows when a local is no longer used.

<details>
<summary>Deeper answer</summary>

In a Release build, the JIT can treat an object as dead after its last use in a method, even before the method ends. In a Debug build, locals live until the end of the method, so the GC behaves differently. Common things that keep objects alive by accident: static collections, event handlers, caches with no size limit, timers, and closures captured by long-lived lambdas.

</details>

**Follow-ups:**
- Do circular references stop collection? (No. If nothing reaches the circle from a root, both objects are collected.)
- What is a `WeakReference`?

**Avoid saying:** "An object is collected as soon as it goes out of scope." It becomes eligible. The GC frees it later, when it runs.

### Q8. Are value types always stored on the stack?

**Say this first:** No. A value type lives where it is declared. A local `int` is on the stack, but an `int` field inside a class object lives on the heap with that object. Boxed value types and values captured by lambdas or async methods are on the heap too.

<details>
<summary>Deeper answer</summary>

The stack holds method frames and is freed when the method returns. The GC does not manage it. The heap holds reference type objects and anything that must outlive the method. Examples of value types on the heap:

- An array of `int`: the whole array is a heap object.
- A struct field inside a class.
- A local `int` used inside a lambda or after an `await`. The compiler moves it into a hidden class.
- A boxed `int`, like `object o = 5;`.

</details>

**Follow-ups:**
- What is boxing, and why does it add GC work?
- What is a `ref struct`, like `Span<T>`? (A struct that can never go on the heap.)

**Avoid saying:** "Value types on stack, reference types on heap, always." It is a common but wrong rule.

### Q9. How do you reduce GC pressure in a busy API?

**Say this first:** Allocate less. Reuse buffers with `ArrayPool`, use `StringBuilder` instead of string concatenation in loops, and stream big data instead of loading it all. Then measure with `dotnet-counters` to see if GC time drops.

<details>
<summary>Deeper answer</summary>

More ideas:

- Avoid boxing, for example by using generic collections instead of `ArrayList`.
- Use `Span<T>` and `ReadOnlySpan<char>` to slice strings and arrays without copying.
- Avoid LINQ in very hot loops. Each LINQ call allocates small objects.
- Use `AsNoTracking()` in EF Core read queries, so the change tracker holds fewer objects.
- Cache objects that are costly to build, but give the cache a size limit.

Measure before and after with BenchmarkDotNet's `[MemoryDiagnoser]`, which shows bytes allocated per call.

</details>

**Follow-ups:**
- What does "% time in GC" mean in counters?
- What is `ObjectPool<T>` in ASP.NET Core?

**Avoid saying:** "Add more RAM to the server." It hides the problem and costs money.

### Q10. What is a weak reference?

**Say this first:** A weak reference points to an object without keeping it alive. The GC can still collect the object. I check `TryGetTarget` before I use it, because the object may be gone.

<details>
<summary>Deeper answer</summary>

```csharp
var weak = new WeakReference<byte[]>(new byte[1000]);

if (weak.TryGetTarget(out byte[] data))
{
    Console.WriteLine(data.Length); // still alive, so use it
}
else
{
    Console.WriteLine("collected"); // rebuild or reload it
}
```

Weak references suit caches of objects you can rebuild, and event systems that must not hold subscribers. They are not a full cache. You have no size limit or expiry, so use `IMemoryCache` for real caching.

</details>

**Follow-ups:**
- What is `ConditionalWeakTable`? (It attaches extra data to an object without keeping it alive.)
- Why is a weak reference not a good cache?

**Avoid saying:** "A weak reference stops the GC from collecting the object." It does the opposite.

## Mistakes in real projects

1. **Calling `GC.Collect()` to "fix" memory.** It hides a leak and slows the app. Fix: find what keeps objects alive, using a memory dump.
2. **Loading big files into memory.** Each upload of 20 MB goes to the LOH and causes full GCs. Fix: stream to Azure Blob Storage, or use `ArrayPool` buffers.
3. **Adding finalizers to normal classes.** Every object then survives an extra GC. Fix: remove the finalizer. Use `IDisposable` and `SafeHandle` only where needed.
4. **Running many small services with server GC on a small App Service plan.** Memory use is high. Fix: use .NET 9 or later with DATAS, limit heaps, or use workstation GC for small services.
5. **Measuring memory in a Debug build.** Objects live longer there. Fix: test memory in a Release build.

## Compare with

| | Stack | Managed heap |
| --- | --- | --- |
| What lives there | Method frames, local value types, references | Objects, arrays, boxed values, captured locals |
| Who frees it | Freed when the method returns | The garbage collector |
| Speed | Very fast | Fast to allocate; GC has a cost |
| Size | Small (about 1 MB per thread by default on Windows) | Large, grows as needed |

## Where I used this

- Did you ever see high memory or slow requests in production? What did the GC counters show?
- Have you used `ArrayPool`, `StringBuilder` or streaming to cut allocations? What changed?
- Which GC mode does your main service use, and why?
- Did you ever remove a `GC.Collect()` call or a finalizer from old code? What happened?

## Remember this

- GC marks objects reachable from roots, frees the rest, then compacts.
- Gen 0 = new and cheap to collect; Gen 2 = old and costly; survivors move up.
- 85,000 bytes or more → large object heap, collected only with Gen 2.
- Server GC for web servers (ASP.NET Core default); workstation GC for desktop.
- `Dispose` = you clean up now; finalizer = GC safety net; don't call `GC.Collect()`.
