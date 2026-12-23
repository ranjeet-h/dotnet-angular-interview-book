# Threads, ThreadPool, lock, race conditions and deadlocks

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An app keeps a count of how many orders it processed today. Ten threads add to this count at the same time. At the end of the day, the count says 9,812. The real number is 10,000. No error was ever logged.

In another app, two background jobs update the same two records. Sometimes both jobs stop forever. Restarting the service is the only fix.

Both bugs happen when more than one thread touches the same data. Interviewers ask about threads to check that you can find and fix these bugs.

## The idea in plain words

Think of one shared register at a society gate, and several security guards.

- Each guard is a **thread**. A thread is one line of work that the CPU runs. One app (a **process**) can have many threads.
- Two guards try to write in the register at the same time. One overwrites the other's line. That is a **race condition**: the result depends on who is faster.
- The fix is a rule: "Only the guard holding the pen may write." That pen is a **lock**. Others wait until the pen is free.
- Guard A holds the pen and wants the stamp. Guard B holds the stamp and wants the pen. Both wait forever. That is a **deadlock**.

A **thread** is a path of execution inside a process. Threads in one process share the same memory. That is why they are fast to share data, and why they can break each other's data.

## How it works

1. **Creating threads.** You can create a thread with `new Thread(...)`. Each one is costly, about 1 MB of stack memory by default, and slow to start.
2. **The thread pool.** .NET keeps a set of ready threads called the **ThreadPool**. `Task.Run`, async continuations and ASP.NET requests all use it. Reusing threads is much cheaper than creating new ones.
3. **Shared data.** When two threads read and write the same variable, steps can mix. `count++` is three steps: read, add 1, write. Two threads can both read 5 and both write 6. One increment is lost.
4. **Locking.** `lock (obj) { ... }` lets only one thread at a time run the code inside. Others wait at the start of the block. The compiler turns `lock` into `Monitor.Enter` and `Monitor.Exit` inside a try/finally, so the lock is freed even on an exception.
5. **Atomic operations.** For simple numbers, `Interlocked.Increment(ref count)` does read, add and write as one step that cannot be split. This is called an **atomic** operation.
6. **Deadlock.** If thread 1 holds lock A and waits for B, while thread 2 holds B and waits for A, both wait forever.

```mermaid
flowchart LR
    T1[Thread 1 holds lock A] -->|waits for| B[(Lock B)]
    T2[Thread 2 holds lock B] -->|waits for| A[(Lock A)]
    B -.held by.-> T2
    A -.held by.-> T1
```

There are two related problems:

- **Livelock:** threads are not blocked, but they keep reacting to each other and make no progress. Like two people in a narrow corridor who keep stepping aside the same way.
- **Starvation:** one thread never gets a turn, because others always take the lock or the CPU first.

## Code you would write at work

A race condition and two fixes. This works the same on .NET Framework 4.x and .NET 10:

```csharp
public class OrderCounter
{
    private int _count;
    private readonly object _sync = new object(); // private object only for locking

    public void AddUnsafe() => _count++;          // BUG: read-add-write can mix between threads

    public void AddWithLock()
    {
        lock (_sync)                              // one thread at a time inside
        {
            _count++;
        }
    }

    public void AddAtomic() => Interlocked.Increment(ref _count); // fastest for a single number

    public int Count => Volatile.Read(ref _count); // read the latest value, not a cached one
}
```

Avoiding a deadlock by always taking locks in the same order:

```csharp
// Transfer between two accounts. Always lock the lower Id first.
public void Transfer(Account from, Account to, decimal amount)
{
    var first  = from.Id < to.Id ? from : to;
    var second = from.Id < to.Id ? to : from;

    lock (first.Sync)
    lock (second.Sync)     // same order on every thread, so no circular wait
    {
        from.Balance -= amount;
        to.Balance += amount;
    }
}
```

You cannot use `await` inside `lock`. The compiler gives error CS1996. For async code, use `SemaphoreSlim`:

```csharp
private readonly SemaphoreSlim _gate = new SemaphoreSlim(1, 1); // 1 = only one caller at a time

public async Task RefreshTokenAsync()
{
    await _gate.WaitAsync();            // waits without blocking a thread
    try
    {
        _token = await _authClient.GetTokenAsync();
    }
    finally
    {
        _gate.Release();                // always release, even on error
    }
}
```

A thread-safe, lazy singleton. `Lazy<T>` is thread-safe by default:

```csharp
public sealed class Settings
{
    private static readonly Lazy<Settings> _instance = new Lazy<Settings>(() => new Settings());
    public static Settings Instance => _instance.Value; // created once, on first use, by one thread
    private Settings() { }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | `Thread`, `ThreadPool`, `lock`/`Monitor`, `Mutex`, `Semaphore`, `ReaderWriterLockSlim`, `Interlocked`. `SemaphoreSlim` and `Lazy<T>` arrived in 4.0. `SemaphoreSlim.WaitAsync` arrived in 4.5. `Thread.Abort` works but is unsafe. | "On 4.6.1 we use lock for sync code and SemaphoreSlim.WaitAsync for async code." |
| .NET Core 1.0 to .NET 8 | Same types. `Thread.Abort` throws `PlatformNotSupportedException`. Use `CancellationToken` to stop work. | "There is no Thread.Abort in .NET Core. We cancel with tokens." |
| .NET 9 and later (C# 13) | New `System.Threading.Lock` type. `lock` on a `Lock` object uses its faster API. `lock` on an `object` still works. | "On .NET 9 and later, a new Lock type can replace `object` for lock fields." |

## Interview questions

### Q1. What is the difference between a process and a thread?

**Say this first:** A process is a running program with its own memory. A thread is a path of execution inside a process. All threads in one process share the same memory, so they can share data but can also break it.

<details>
<summary>Deeper answer</summary>

Each process is isolated. One crashing process does not corrupt another one's memory. Threads are lighter. Each has its own stack but shares the heap, which holds objects and static fields. In IIS, each app pool is a worker process, `w3wp.exe`. Many request threads run inside it.

</details>

**Follow-ups:**
- What does each thread have of its own? (its stack, its registers, thread-local storage)
- What is an app domain? (.NET Framework only: an isolation unit inside one process.)

**Avoid saying:** "A thread is a small process." Threads share memory; processes do not.

### Q2. What is the ThreadPool, and why use it?

**Say this first:** The ThreadPool is a set of threads that .NET keeps ready and reuses. Creating a thread is slow and uses memory. So `Task.Run`, timers, async continuations and ASP.NET requests all use pool threads instead.

<details>
<summary>Deeper answer</summary>

The pool starts with a small number of threads, often equal to the CPU core count. It adds more slowly when all are busy. That is why blocking pool threads with `.Result` or `Thread.Sleep` causes **starvation**: new work waits for a free thread. Pool threads are **background threads**, so they do not keep the app alive. Use `ThreadPool.QueueUserWorkItem` or, more often, `Task.Run` to queue work.

</details>

**Follow-ups:**
- What is the difference between foreground and background threads?
- When would you create your own Thread? (long-running dedicated work, or a thread that needs special settings)

**Avoid saying:** "The ThreadPool has unlimited threads." It has limits and grows slowly.

### Q3. What is the difference between a foreground and a background thread?

**Say this first:** A foreground thread keeps the process alive until it finishes. A background thread is stopped when all foreground threads end. `new Thread()` is foreground by default. Pool threads are background.

<details>
<summary>Deeper answer</summary>

Set `thread.IsBackground = true` for helper threads that should not block shutdown. In a console app, if `Main` ends while a foreground thread still runs, the app keeps running. If the thread is background, it is stopped mid-work, with no `finally` blocks run. So do not do important saves on background threads without waiting for them.

</details>

**Follow-ups:**
- How do you wait for a thread to finish? (`Join()`)
- How do you stop a thread safely? (a `CancellationToken` the thread checks)

**Avoid saying:** "Background threads run with lower priority." Priority is a separate setting.

### Q4. What is a race condition, and how do you fix it?

**Say this first:** A race condition is a bug where the result depends on the timing of threads. For example, two threads do `count++` at the same time and one increment is lost. You fix it with `lock`, an `Interlocked` method, or by not sharing the data.

<details>
<summary>Deeper answer</summary>

`count++` is read, add, write. Thread A reads 5. Thread B reads 5. Both write 6. Fixes, from lightest to heaviest:

- Do not share. Give each thread its own data and combine at the end.
- Use `Interlocked` for single numbers.
- Use a thread-safe collection, like `ConcurrentDictionary`.
- Use `lock` for several steps that must happen together.

Race conditions also happen in databases. Two requests read stock 1 and both sell it. There the fix is a transaction, a row lock, or a concurrency token.

</details>

**Follow-ups:**
- Is `List<T>` thread-safe? (No, use `ConcurrentBag` or a lock.)
- How do you find a race condition? (load tests, logging, code review of shared state)

**Avoid saying:** "Make the variable static so all threads share it." Sharing is the cause, not the fix.

### Q5. What does lock do, and what object should you lock on?

**Say this first:** `lock` lets only one thread at a time run the code inside the block. It is a short form of `Monitor.Enter` and `Monitor.Exit` in a try/finally. Lock on a private readonly object made only for locking.

<details>
<summary>Deeper answer</summary>

Do not lock on `this`, on `typeof(MyClass)` or on a string. Other code can lock on the same object, and that can cause deadlocks you cannot see. Strings with the same text can be the same object because of string interning.

Keep the code inside a lock short. Never call slow I/O or unknown code inside it. The `lock` statement works only with reference types. On .NET 9 and later, you can use a `System.Threading.Lock` object instead of `object`.

</details>

**Follow-ups:**
- What is `Monitor.TryEnter`? (try to take the lock with a timeout)
- What are `Monitor.Wait` and `Monitor.Pulse`? (let a thread wait inside a lock until another thread signals it)

**Avoid saying:** "lock(this) is fine." It exposes your lock to every caller.

### Q6. What is the difference between lock, Mutex, Semaphore and SemaphoreSlim?

**Say this first:** `lock` is for one thread at a time inside one process, and it is the fastest. `Mutex` can work across processes. A semaphore lets a set number of threads in at once. `SemaphoreSlim` is the light, in-process version, and it supports `await` with `WaitAsync`.

<details>
<summary>Deeper answer</summary>

| Tool | Threads allowed | Across processes | Works with async |
| --- | --- | --- | --- |
| `lock` / `Monitor` | 1 | No | No |
| `Mutex` | 1 | Yes, with a name | No |
| `Semaphore` | N | Yes, with a name | No |
| `SemaphoreSlim` | N | No | Yes, `WaitAsync` |
| `ReaderWriterLockSlim` | Many readers or 1 writer | No | No |

A named `Mutex` is a common way to allow only one copy of a desktop app. For many servers, none of these work. You need a distributed lock, for example in Azure Blob Storage (a blob lease), Redis or SQL Server (`sp_getapplock`).

</details>

**Follow-ups:**
- How do you lock across two web servers behind a load balancer?
- When is `ReaderWriterLockSlim` useful? (data read often, written rarely)

**Avoid saying:** "Mutex is the same as lock." Mutex is slower and works across processes.

### Q7. What is a deadlock? How do you prevent one?

**Say this first:** A deadlock is when two or more threads each hold a lock the other needs, so all wait forever. Prevent it by always taking locks in the same order, keeping locks short, and using timeouts like `Monitor.TryEnter`.

<details>
<summary>Deeper answer</summary>

A deadlock needs four things together. These are called the **Coffman conditions**:

1. Mutual exclusion: only one thread can hold the resource.
2. Hold and wait: a thread holds one lock while waiting for another.
3. No preemption: nobody can take a lock away by force.
4. Circular wait: A waits for B, and B waits for A.

Break any one and the deadlock cannot happen. Lock ordering breaks circular wait. A timeout breaks endless waiting.

SQL Server also has deadlocks between transactions. SQL Server detects them, picks one transaction as the **deadlock victim**, and rolls it back with error 1205. The app should retry it.

</details>

**Follow-ups:**
- What is a livelock? (threads keep changing state in reply to each other but make no progress)
- What is starvation? (one thread never gets the resource)
- How do you find a deadlock in production? (a memory dump, then look at what each thread waits on)

**Avoid saying:** "Deadlocks only happen in databases." They happen in any code with two locks.

### Q8. What do Interlocked and volatile do?

**Say this first:** `Interlocked` methods do small operations, like increment or compare-and-swap, as one step that cannot be split. `volatile` makes sure every read gets the latest value from memory. `volatile` alone does not make `count++` safe.

<details>
<summary>Deeper answer</summary>

`Interlocked.Increment`, `Decrement`, `Add`, `Exchange` and `CompareExchange` are **lock-free**: they use special CPU instructions instead of a lock. They are faster than `lock` for a single value. `volatile` stops the compiler and CPU from caching or reordering reads and writes of a field. A common use is a `bool _stop` flag read by a loop on another thread. For anything with more than one step, use `lock`.

</details>

**Follow-ups:**
- What does `CompareExchange` do? (sets a value only if it still equals the expected value)
- Is reading a `long` atomic on a 32-bit process? (No. Use `Interlocked.Read`.)

**Avoid saying:** "volatile makes a field thread-safe." It only fixes visibility, not multi-step updates.

### Q9. Why can't you use await inside a lock?

**Say this first:** A lock belongs to one thread. After `await`, the rest of the method can run on a different thread. That thread does not own the lock, so it could not release it. The compiler blocks this with error CS1996. Use `SemaphoreSlim` with `WaitAsync` instead.

<details>
<summary>Deeper answer</summary>

`SemaphoreSlim` is not tied to a thread. Any thread can call `Release`. It is also not **re-entrant**. A method that holds the gate and calls `WaitAsync` again will wait forever. A `lock` is re-entrant: the same thread can take it twice.

</details>

**Follow-ups:**
- Why must `Release` be in a `finally`?
- Can `SemaphoreSlim` be used across processes? (No.)

**Avoid saying:** "Put the await inside Task.Run inside the lock." It still blocks and hides the problem.

## Mistakes in real projects

1. **Static `List<T>` or `Dictionary` changed by many requests.** You get lost items or "collection was modified" errors. Fix: use `ConcurrentDictionary`, or a lock.
2. **`lock (this)` or `lock ("key")`.** Other code may lock the same object. Fix: lock on a private readonly object.
3. **Slow work inside a lock**, like an HTTP call. All other threads queue behind it. Fix: do the slow work outside, and lock only to update shared data.
4. **Locks taken in a different order in two places.** A rare deadlock appears under load. Fix: one fixed lock order everywhere.
5. **Using `lock` to protect data shared by several servers.** It only works inside one process. Fix: a distributed lock, or let SQL Server handle it with transactions.

## Compare with

| | Thread | ThreadPool thread | Task |
| --- | --- | --- | --- |
| Who creates it | You, with `new Thread` | .NET, reused | .NET, usually on a pool thread |
| Cost | High | Low | Low |
| Foreground or background | Foreground by default | Background | Runs on background threads |
| Returns a result | No | No | Yes, `Task<T>` |
| Best for | Rare long-running work | Short work items | Almost all new code |

## Where I used this

- Did your app have a static cache or counter shared by all requests? How did you make it safe?
- Did you ever see a deadlock, in C# or in SQL Server (error 1205)? How did you find it?
- Did you use `SemaphoreSlim` to limit calls to an external API?
- Did you ever need a lock across several servers? What did you use?

## Remember this

- Race condition: the result depends on timing. Fix with `lock`, `Interlocked`, or no sharing.
- `lock` = `Monitor.Enter`/`Exit` in try/finally. Lock on a private readonly object.
- Deadlock: circular wait. Always take locks in the same order.
- No `await` inside `lock`. Use `SemaphoreSlim.WaitAsync`.
- `lock` works in one process only. Many servers need a distributed lock.
