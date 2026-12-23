# Concurrent and immutable collections

> Type: A · Level: Senior · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A Web API keeps a `static Dictionary<string, Product>` as a cache. It works on the developer's machine. In production, under load, it throws strange errors. Sometimes the CPU goes to 100% and the app hangs.

The reason is that every web request runs on its own thread. Many threads write to the same `Dictionary` at once, and `Dictionary` is not built for that. You can add a `lock` everywhere, but then threads wait for each other.

.NET gives two other answers. **Concurrent collections** let many threads read and write safely. **Immutable collections** never change after they are made, so sharing them is always safe.

## The idea in plain words

Think of a bank with many counters.

- A normal `Dictionary` is **one register book** that any clerk can grab and write in. Two clerks writing on the same page at once spoil it.
- A `Dictionary` with a `lock` is the same book with a **token system**. Only the clerk holding the token may write. Others wait in line.
- A `ConcurrentDictionary` is a register with **many small sections, each with its own token**. Clerks working on different sections do not wait for each other.
- An **immutable collection** is a **printed rate card**. Nobody can change it. To change a rate, the bank prints a new card. People holding the old card still see the old rates, and nothing breaks.

A **thread-safe** collection is one that many threads can use at the same time without corrupting it. An **immutable** collection is one that can never change after it is created.

## How it works

1. **Concurrent collections** live in `System.Collections.Concurrent`. They have been in .NET since .NET Framework 4.0.
2. `ConcurrentDictionary<TKey, TValue>` splits its data into parts, each with its own lock. Writes lock only one part. Reads use no lock at all. So many threads work at once.
3. Its methods combine "check" and "change" into one safe step: `TryAdd`, `TryRemove`, `TryUpdate`, `GetOrAdd`, `AddOrUpdate`.
4. `ConcurrentQueue<T>` and `ConcurrentStack<T>` are lock-free. **Lock-free** means they use special CPU instructions instead of locks. They have `TryDequeue` and `TryPop`, because another thread may have taken the last item.
5. `ConcurrentBag<T>` is an unordered bag. Each thread keeps its own small list inside it. It is fast when the same threads add and take.
6. `BlockingCollection<T>` wraps a concurrent collection for **producer-consumer** work. A **producer** adds items, and a **consumer** takes them. If the collection is empty, the consumer waits. If it is full, the producer waits.
7. **Channels** (`System.Threading.Channels`) do the same job with `async` and `await`. So no thread sits blocked while it waits.
8. **Immutable collections** live in `System.Collections.Immutable`. `Add` does not change the collection. It returns a new collection that shares most of its inside parts with the old one. This is called **structural sharing**.
9. **Frozen collections** (.NET 8 and later) are built once and then only read. They spend extra time at creation to make every later lookup faster.

```mermaid
flowchart TD
    Q{Many threads use the data?}
    Q -->|No| N[List or Dictionary]
    Q -->|Yes| W{Does the data change after startup?}
    W -->|Never| F[FrozenDictionary .NET 8+, or ImmutableDictionary]
    W -->|Rarely, as a whole| I[Immutable collection, swap the reference]
    W -->|Often, item by item| C[ConcurrentDictionary]
    W -->|Items flow from producer to consumer| P[Channel or BlockingCollection]
```

## Code you would write at work

**A hit counter shared by all requests.** Works on .NET Framework 4.0 and later:

```csharp
public class HitCounter
{
    private readonly ConcurrentDictionary<string, int> _hits =
        new ConcurrentDictionary<string, int>(StringComparer.OrdinalIgnoreCase);

    // AddOrUpdate is safe: no increment is lost, even with many threads.
    public void Record(string clientId) =>
        _hits.AddOrUpdate(clientId, 1, (key, old) => old + 1);

    public int Get(string clientId) => _hits.TryGetValue(clientId, out var n) ? n : 0;
}
```

**Run an expensive load only once per key.** `GetOrAdd` may call the factory more than once under a race, so wrap it in `Lazy<T>`:

```csharp
private readonly ConcurrentDictionary<string, Lazy<Task<Report>>> _reports =
    new ConcurrentDictionary<string, Lazy<Task<Report>>>();

public Task<Report> GetReportAsync(string id) =>
    _reports.GetOrAdd(id, key => new Lazy<Task<Report>>(() => BuildReportAsync(key)))
            .Value; // many Lazy objects may be made, but only the stored one runs BuildReportAsync
```

**Producer-consumer with a Channel.** In-box from .NET Core 3.0. On .NET Framework, add the `System.Threading.Channels` NuGet package:

```csharp
// Bounded: the producer waits when 100 items are waiting. This protects memory.
var channel = Channel.CreateBounded<OrderMessage>(100);

// Producer, for example a controller action
await channel.Writer.WriteAsync(new OrderMessage(orderId));

// Consumer, for example a BackgroundService in ASP.NET Core
await foreach (var msg in channel.Reader.ReadAllAsync(stoppingToken)) // .NET Core 3.0 and later
{
    await ProcessAsync(msg);
}
```

**The same on .NET Framework 4.x with BlockingCollection:**

```csharp
var queue = new BlockingCollection<OrderMessage>(boundedCapacity: 100);

Task.Run(() =>
{
    foreach (var msg in queue.GetConsumingEnumerable()) // blocks this thread until an item arrives
        Process(msg);
});

queue.Add(new OrderMessage(42)); // blocks if 100 items are already waiting
queue.CompleteAdding();          // tells the consumer loop to finish after the last item
```

**Immutable settings swapped as a whole.** On .NET Framework, add the `System.Collections.Immutable` NuGet package:

```csharp
private ImmutableDictionary<string, decimal> _rates = ImmutableDictionary<string, decimal>.Empty;

public void Reload(IDictionary<string, decimal> fresh)
{
    // Build a new dictionary, then swap the reference in one step.
    // Readers see either the old one or the new one, never a half-built one.
    _rates = fresh.ToImmutableDictionary();
}

public decimal GetRate(string code) => _rates.TryGetValue(code, out var r) ? r : 0m;
```

**Frozen lookup data** that never changes after startup (.NET 8 and later):

```csharp
// Built once at startup. Every lookup after that is very fast.
FrozenDictionary<string, string> stateNames = LoadStates()
    .ToFrozenDictionary(s => s.Code, s => s.Name, StringComparer.OrdinalIgnoreCase);
```

**Read-only view for callers.** This is not immutable, but it stops callers from changing your list:

```csharp
public class Order
{
    private readonly List<OrderLine> _lines = new List<OrderLine>();
    public IReadOnlyList<OrderLine> Lines => _lines.AsReadOnly(); // callers cannot Add or Remove
    public void AddLine(OrderLine line) => _lines.Add(line);      // only the class changes it
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 2.0 to 3.5 | No concurrent collections. You use `lock` around `Dictionary` or `Queue`. `ReadOnlyCollection<T>` exists. | "Before 4.0 we wrapped normal collections in a lock." |
| .NET Framework 4.0 to 4.8 | `ConcurrentDictionary`, `ConcurrentQueue`, `ConcurrentStack`, `ConcurrentBag`, `BlockingCollection` are built in. `IReadOnlyList<T>` and `IReadOnlyDictionary` since 4.5. Immutable collections and Channels come as NuGet packages. | "On 4.6.1 we used `ConcurrentDictionary` for caches and `BlockingCollection` for background work." |
| .NET Framework 4.x with NuGet | Immutable collections and Channels work through NuGet packages. Newer package versions may drop old frameworks, so check which version supports yours. | "On 4.6.1 we added the NuGet package for immutable collections." |
| .NET Core 3.0 and later | Immutable collections and Channels are in the box. `ChannelReader.ReadAllAsync` returns `IAsyncEnumerable<T>`, used with `await foreach`. | "For async producer-consumer I use Channels with a BackgroundService." |
| .NET 8 and later | `FrozenDictionary` and `FrozenSet` in `System.Collections.Frozen`. | "For lookup data that never changes, frozen collections give the fastest reads." |
| .NET 9 and 10 | Same types. Performance keeps improving. Check the release notes for your version. | "The choice of type is the same. Newer versions are faster." |

## Interview questions

### Q1. What is ConcurrentDictionary, and when do you use it?

**Say this first:** `ConcurrentDictionary` is a dictionary that many threads can read and write at the same time. Reads take no lock, and writes lock only a small part. I use it for shared in-memory data, such as a per-key counter or a small cache in a web app.

<details>
<summary>Deeper answer</summary>

Its methods do "check and change" in one safe step. `TryAdd` adds only if the key is new. `GetOrAdd` returns the value or adds one. `AddOrUpdate` adds or changes. `TryUpdate(key, newValue, expectedOldValue)` changes only if the value is still what you expect.

Some members are costly. `Count`, `Keys`, `Values` and `ToArray` take all the locks for a moment. Do not call them in a hot loop.

`foreach` on it is safe while other threads write. But you may or may not see changes made during the loop. It is not a snapshot.

</details>

**Follow-ups:**
- Is `Count` on a `ConcurrentDictionary` cheap?
- Would you use it as a real cache? (for a simple one; `IMemoryCache` adds expiry and size limits)

**Avoid saying:** "ConcurrentDictionary locks the whole dictionary on each call." It does not. Reads are lock-free.

### Q2. Does GetOrAdd run the value factory only once?

**Say this first:** No. If two threads call `GetOrAdd` for the same missing key at the same time, both may run the factory. Only one result is stored, and both threads get that stored value. If the factory is expensive or has side effects, wrap the value in `Lazy<T>`.

<details>
<summary>Deeper answer</summary>

The factory runs outside the dictionary's lock. This is on purpose, so slow factories do not block other keys. With `Lazy<T>`, two `Lazy` objects may be created, but only the stored one is ever read. A `Lazy<T>` with the default mode runs its code only once. So the expensive work runs once.

`AddOrUpdate` has the same rule. Its update function may run more than once, so it must have no side effects. It must only compute the new value.

</details>

**Follow-ups:**
- What would go wrong if the factory sends an email?
- Which `LazyThreadSafetyMode` is the default? (`ExecutionAndPublication`)

**Avoid saying:** "GetOrAdd is atomic, so the factory runs once." The store is atomic. The factory call is not.

### Q3. Is a Dictionary with a lock worse than a ConcurrentDictionary?

**Say this first:** Not always. A `lock` is simple and fast when there are few threads or when you must change several things together. `ConcurrentDictionary` is better when many threads read and write different keys a lot.

<details>
<summary>Deeper answer</summary>

`ConcurrentDictionary` protects one call at a time. If you need two changes to happen together, like "remove from A and add to B", it cannot do that. A `lock` around both steps can.

`ConcurrentDictionary` also uses more memory. For a dictionary that is read a lot and almost never changed, an immutable or frozen dictionary is often best. Readers then need no lock at all.

</details>

**Follow-ups:**
- What is a `ReaderWriterLockSlim`? (many readers or one writer at a time)
- What is lock contention? (threads waiting for the same lock)

**Avoid saying:** "Always use ConcurrentDictionary, it is always faster." With a single thread it is slower than `Dictionary`.

### Q4. Does using a concurrent collection make my code thread-safe?

**Say this first:** No. Each single call is safe. But two calls in a row are not safe together. For example, `if (!dict.ContainsKey(k)) dict.TryAdd(k, v)` has a gap between the check and the add.

<details>
<summary>Deeper answer</summary>

This bug is called **check-then-act**. Another thread can act in the gap. The fix is to use the one method that does both steps, such as `GetOrAdd`, `AddOrUpdate` or `TryUpdate`.

Also, the objects inside the collection are not protected. If two threads change the same `Customer` object stored in a `ConcurrentDictionary`, that object can still be corrupted.

</details>

**Follow-ups:**
- How do you safely increment a value in a `ConcurrentDictionary`?
- What if the stored object is a `List<T>`? (the list itself is not safe; use an immutable list or a lock)

**Avoid saying:** "Thread-safe collection means no more race conditions." Races move to your own logic.

### Q5. What is BlockingCollection, and what replaced it?

**Say this first:** `BlockingCollection<T>` is for producer-consumer work. The consumer waits when it is empty, and the producer waits when it is full. In .NET Core 3.0 and later, Channels do the same job with `async`, so no thread is blocked while it waits.

<details>
<summary>Deeper answer</summary>

`BlockingCollection` blocks a real thread while waiting. In a web app, blocked threads mean fewer threads for requests. A `Channel` waits with `await`, so the thread goes back to the thread pool.

A **bounded** channel has a size limit. When it is full, `WriteAsync` waits. This is called **back-pressure**. It stops a fast producer from filling memory. `BoundedChannelOptions.FullMode` can also drop the oldest or newest item instead.

For work that must survive an app restart, use a real queue like Azure Service Bus or Azure Storage Queues. In-memory queues lose their items when the app stops.

</details>

**Follow-ups:**
- How do you tell the consumer that no more items will come? (`CompleteAdding`, or `Writer.Complete()`)
- Would you use a Channel to send emails after an order? (fine for small apps; use Azure Service Bus when items must not be lost)

**Avoid saying:** "A Channel saves messages if the app crashes." It is only in memory.

### Q6. What is the difference between a read-only collection and an immutable collection?

**Say this first:** A read-only collection is a view. You cannot change it through the view, but the owner can still change the list under it. An immutable collection can never change, by anyone. Any "change" gives you a new collection.

<details>
<summary>Deeper answer</summary>

```csharp
var list = new List<int> { 1, 2 };
IReadOnlyList<int> view = list.AsReadOnly();
list.Add(3);
Console.WriteLine(view.Count);   // 3: the view sees the owner's change

var imm = ImmutableList.Create(1, 2);
var imm2 = imm.Add(3);
Console.WriteLine(imm.Count);    // 2: the old list never changes
Console.WriteLine(imm2.Count);   // 3
```

Returning a `List<T>` typed as `IReadOnlyList<T>` is weaker still. A caller can cast it back to `List<T>` and change it. `AsReadOnly()` returns a wrapper, so a cast does not work.

</details>

**Follow-ups:**
- Is an immutable collection thread-safe? (yes for reading; swapping the reference needs care)
- What does `ImmutableInterlocked.Update` do? (safely swaps a shared immutable reference)

**Avoid saying:** "ReadOnlyCollection is immutable." It is a read-only wrapper over a list that can change.

### Q7. Are immutable collections slow?

**Say this first:** Some operations are slower than normal collections. `ImmutableList<T>` is a balanced tree, so index access is O(log n), not O(1). For many changes in a row, use a **builder**, then make the immutable collection once at the end.

<details>
<summary>Deeper answer</summary>

- `ImmutableList<T>`: a tree. Changes are cheap, because they share most nodes. Reads are slower than `List<T>`.
- `ImmutableArray<T>`: a real array inside. Reads are as fast as an array. But every change copies the whole array. Good for data built once and read a lot.
- Builder: `var b = ImmutableList.CreateBuilder<int>(); b.Add(1); ... var list = b.ToImmutable();`. The builder can change, so filling it is fast.

For data that never changes after startup, .NET 8 frozen collections are faster to read than immutable ones.

</details>

**Follow-ups:**
- When would you pick `ImmutableArray<T>` over `ImmutableList<T>`?
- What does structural sharing mean?

**Avoid saying:** "Each Add copies the whole collection." That is true for `ImmutableArray`, not for `ImmutableList` or `ImmutableDictionary`.

### Q8. What are frozen collections in .NET 8?

**Say this first:** `FrozenDictionary` and `FrozenSet` are read-only collections for data that never changes after it is created. They take longer to create, but lookups are faster than a normal `Dictionary`. I use them for lookup data loaded at startup, like country codes or feature flags.

<details>
<summary>Deeper answer</summary>

You create them with `ToFrozenDictionary()` or `ToFrozenSet()`. At creation, .NET looks at your keys and picks the fastest way to look them up. That costs time once. After that, every read is faster, and many threads can read with no lock.

Do not use them for data that you rebuild often, such as every request. The creation cost would be paid again and again.

</details>

**Follow-ups:**
- How is a frozen dictionary different from an immutable dictionary? (frozen has no "change and return new" methods and is tuned for reads)
- What did you use before .NET 8? (`ImmutableDictionary`, or a `Dictionary` that nobody writes to after startup)

**Avoid saying:** "Frozen collections are thread-safe for writes." You cannot write to them at all.

### Q9. When would you use ConcurrentBag?

**Say this first:** When order does not matter and the same threads both add and take items. Each thread has its own small list inside the bag, so it rarely waits. A typical use is collecting results from parallel work.

<details>
<summary>Deeper answer</summary>

```csharp
var results = new ConcurrentBag<PriceResult>();
Parallel.ForEach(products, p => results.Add(CalculatePrice(p))); // each thread adds safely
```

If one thread only adds and another only takes, a `ConcurrentQueue<T>` is usually faster. A bag also gives no order, so do not use it when order matters.

</details>

**Follow-ups:**
- Would `PLINQ` with `ToList()` be simpler here? (often yes)

**Avoid saying:** "ConcurrentBag is a thread-safe List." It has no index and no order.

## Mistakes in real projects

1. **A `static Dictionary` or `List` written by many requests.** It corrupts under load. Fix: use `ConcurrentDictionary`, an immutable collection swapped as a whole, or `IMemoryCache`.
2. **Check-then-act on a concurrent collection.** `ContainsKey` and then `TryAdd` has a race. Fix: use `GetOrAdd` or `AddOrUpdate`.
3. **Side effects in the `GetOrAdd` or `AddOrUpdate` factory.** The factory can run twice, so an email can be sent twice. Fix: keep factories pure, or wrap the value in `Lazy<T>`.
4. **Calling `Count` or `Keys` on a busy `ConcurrentDictionary` many times.** Each call takes all the locks. Fix: call it rarely, or keep your own counter with `Interlocked`.
5. **An unbounded in-memory queue.** A fast producer fills memory and the app crashes. Fix: use a bounded Channel or `BlockingCollection`, or a real queue like Azure Service Bus.

## Compare with

| | ConcurrentDictionary | Immutable collections | Frozen collections | ReadOnlyCollection |
| --- | --- | --- | --- | --- |
| Can it change? | Yes, safely by many threads | No; "changes" return a new one | No | Not through the view; the owner can |
| Best for | Shared data that changes item by item | Data that changes as a whole, now and then | Data that never changes after startup | Hiding a list from callers |
| Reads | Fast, no lock | A bit slower (trees) | Fastest | Same as the list |
| Available on .NET Framework 4.6.1 | Built in | NuGet package | Not built in; the .NET 8 package targets 4.6.2 and later | Built in |

## Where I used this

- Did you have a `static` collection in a web app? Was it safe? Did you ever see a bug from it?
- Did you build a background worker that reads from an in-memory queue? Which type did you use, and what happened on app restart?
- Did you cache lookup data, like states or settings? How did you refresh it safely?
- Did you expose a list from a class? How did you stop callers from changing it?

## Remember this

- `Dictionary` and `List` are not safe for writes from many threads.
- `ConcurrentDictionary`: lock-free reads, small locks on writes. Use `GetOrAdd` and `AddOrUpdate`, not check-then-act.
- `GetOrAdd` may run the factory twice. Wrap expensive work in `Lazy<T>`.
- Producer-consumer: `BlockingCollection` on .NET Framework, Channels with `async` in .NET Core 3.0 and later.
- Read-only is a view. Immutable never changes. Frozen (.NET 8) is the fastest for data that never changes.
