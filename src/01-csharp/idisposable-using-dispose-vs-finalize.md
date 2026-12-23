# IDisposable, using, Dispose vs Finalize

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A report page opens a `SqlConnection` but forgets to close it when an error happens. For a few days, nothing goes wrong. Then traffic grows. Suddenly every page fails with "Timeout expired. The timeout period elapsed prior to obtaining a connection from the pool."

The garbage collector frees memory. It does not know when you are done with a database connection, a file or a network socket. If you wait for the garbage collector, these resources stay open for a long time. `IDisposable` and `using` let you close them at the exact moment you are done.

## The idea in plain words

Think of borrowing a book from a library.

- The library will send a reminder after a few weeks if you forget. That is the **finalizer**: a late safety net that runs at a time you do not choose.
- A good reader returns the book the moment they finish. That is **Dispose**.
- `using` is like a rule at the reading room door. When you leave, the book goes back on the counter, even if you leave in a hurry. So `Dispose` runs even when an exception happens.

**IDisposable** is an interface with one method, `Dispose()`. A class implements it when it holds a resource that must be released early. Examples are a database connection, a file handle or a timer.

A **managed resource** is memory that .NET tracks, like a `List<T>`. An **unmanaged resource** is something .NET does not track by itself, like an operating system file handle.

## How it works

1. The **garbage collector (GC)** frees memory of objects that nothing points to any more. It runs when it decides to, not when you want.
2. Some objects hold more than memory: a connection, a file lock or a socket. These must be released as soon as possible.
3. Such a class implements `IDisposable`. Its `Dispose()` method releases the resource.
4. The `using` statement calls `Dispose()` for you at the end of the block. The compiler turns it into a try/finally, so `Dispose` runs even on an exception.
5. A **finalizer** (`~ClassName()`) is a method the GC calls before it frees an object. It is a backup for when nobody called `Dispose`. It runs late, on a special finalizer thread, and you cannot know when.
6. `GC.SuppressFinalize(this)` in `Dispose` tells the GC, "Already cleaned up, skip the finalizer." This saves work.

What `using` turns into:

```csharp
// You write:
using (var conn = new SqlConnection(cs)) { conn.Open(); }

// The compiler makes roughly this:
var conn = new SqlConnection(cs);
try { conn.Open(); }
finally { if (conn != null) ((IDisposable)conn).Dispose(); }
```

```mermaid
flowchart TD
    A[Object holds a resource] --> B{Did your code call Dispose?}
    B -->|Yes, often through using| C[Resource released now]
    C --> D[SuppressFinalize: GC skips the finalizer]
    B -->|No| E[GC finds the object later]
    E --> F[Finalizer runs, if the class has one]
    F --> G[Resource released late, or never if there is no finalizer]
```

## Code you would write at work

Using a connection and a command on .NET Framework 4.6.1. The `using` block closes the connection, even on an error:

```csharp
// .NET Framework 4.x: System.Data.SqlClient
using (var conn = new SqlConnection(connectionString))
using (var cmd = new SqlCommand("SELECT COUNT(*) FROM dbo.Orders", conn))
{
    conn.Open();
    int count = (int)cmd.ExecuteScalar();
} // Dispose returns the connection to the pool here
```

The same in C# 8 and later, with a **using declaration**. The object is disposed at the end of the method or block:

```csharp
// .NET Core 3.0+ / .NET 5+: Microsoft.Data.SqlClient
await using var conn = new SqlConnection(connectionString); // IAsyncDisposable: async cleanup
await conn.OpenAsync(ct);
await using var cmd = new SqlCommand("SELECT COUNT(*) FROM dbo.Orders", conn);
var count = (int)(await cmd.ExecuteScalarAsync(ct))!;
// both are disposed here, in reverse order
```

Your own class that owns a disposable object. Most classes need only this simple form, with no finalizer:

```csharp
public sealed class CsvExporter : IDisposable
{
    private readonly StreamWriter _writer;
    private bool _disposed;

    public CsvExporter(string path) => _writer = new StreamWriter(path);

    public void WriteRow(string line)
    {
        if (_disposed) throw new ObjectDisposedException(nameof(CsvExporter)); // clear error after Dispose
        _writer.WriteLine(line);
    }

    public void Dispose()
    {
        if (_disposed) return;   // safe to call twice
        _writer.Dispose();       // flushes and closes the file
        _disposed = true;
    }
}
```

The full dispose pattern. Use it only when a class owns an unmanaged handle directly, or when other classes inherit from it:

```csharp
public class NativeBuffer : IDisposable
{
    private IntPtr _handle = Marshal.AllocHGlobal(1024); // unmanaged memory: the GC does not track it
    private bool _disposed;

    public void Dispose()
    {
        Dispose(true);
        GC.SuppressFinalize(this);   // cleaned up already, so the finalizer is not needed
    }

    protected virtual void Dispose(bool disposing)
    {
        if (_disposed) return;
        if (disposing)
        {
            // Called from Dispose(): safe to dispose other managed objects here.
        }
        Marshal.FreeHGlobal(_handle); // always free unmanaged memory
        _disposed = true;
    }

    ~NativeBuffer() => Dispose(false); // backup if someone forgot Dispose. Do not touch managed objects.
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x (C# up to 7.3) | `IDisposable`, the `using` block, finalizers, `SafeHandle`, the `Dispose(bool)` pattern. Finalizers usually run when the process exits. | "On 4.6.1 we wrap connections, files and streams in using blocks." |
| .NET Core 3.0 and C# 8 | `using` declarations (`using var x = ...;`). `IAsyncDisposable` with `DisposeAsync()` and `await using`. | "We use using declarations to avoid deep nesting, and await using for async cleanup." |
| .NET Core and .NET 5 to 10 and later | Finalizers are **not** run when the process exits. So never trust a finalizer to save data. | "In .NET Core, a finalizer may never run. Dispose is the only reliable cleanup." |
| .NET 7 and later | `ObjectDisposedException.ThrowIf(_disposed, this)` is a one-line guard. | "There is a helper for the disposed check now." |

## Interview questions

### Q1. Why do we need IDisposable if .NET has a garbage collector?

**Say this first:** The GC frees memory, but only when it decides to run. Connections, files and sockets are limited and must be released right away. `IDisposable` lets us release them at the exact moment we are done, without waiting for the GC.

<details>
<summary>Deeper answer</summary>

The GC tracks memory. It does not know that a `SqlConnection` holds a slot in the connection pool, or that a `FileStream` locks a file. If we wait for the GC, the pool can run out under load, or another process cannot open the file. `Dispose` is **deterministic**: it runs exactly when we call it. The GC is **non-deterministic**: we cannot know when it runs.

</details>

**Follow-ups:**
- What is the difference between managed and unmanaged resources?
- Does calling `Dispose` free the object's memory? (No. The GC frees memory later. `Dispose` frees the resource.)

**Avoid saying:** "Dispose frees the object from memory." It releases resources; memory is still the GC's job.

### Q2. What does the using statement do?

**Say this first:** `using` calls `Dispose` at the end of the block, even if an exception is thrown. The compiler turns it into a try/finally block. It works with any type that implements `IDisposable`.

<details>
<summary>Deeper answer</summary>

There are two forms. The `using` block works in every C# version. The `using` declaration, `using var x = ...;`, came in C# 8. It disposes at the end of the enclosing scope. If you stack several, they are disposed in reverse order. If the variable is null, `Dispose` is skipped, so there is no `NullReferenceException`. Do not confuse this with the `using System;` directive, which only imports a namespace.

</details>

**Follow-ups:**
- What happens if the constructor inside `using` throws? (The variable is never set, so there is nothing to dispose.)
- Can you use `using` with a type that is not `IDisposable`? (No, compile error. One exception: `ref struct` types with a `Dispose` method, C# 8.)

**Avoid saying:** "using closes the connection only if there is no error." It closes it in all cases.

### Q3. What is the difference between Dispose and Finalize?

**Say this first:** `Dispose` is called by your code, at a time you choose, usually through `using`. `Finalize` is called by the garbage collector, at a time you cannot choose, as a backup. Always prefer `Dispose`. Write a finalizer only if the class owns an unmanaged handle directly.

<details>
<summary>Deeper answer</summary>

| | Dispose | Finalize (finalizer) |
| --- | --- | --- |
| Who calls it | Your code or `using` | The GC, on the finalizer thread |
| When | Right away, when you call it | Later, unknown time, maybe never |
| How you write it | `public void Dispose()` | `~ClassName()` |
| Can it use other managed objects | Yes | No, they may already be finalized |
| Cost | Low | Objects with finalizers live longer and slow down the GC |

An object with a finalizer survives at least one extra GC cycle. The GC must first put it in a queue and run the finalizer. Only then can it free the memory.

</details>

**Follow-ups:**
- Why do objects with finalizers cost more?
- In which order are finalizers called? (No fixed order.)

**Avoid saying:** "Finalize and Dispose are the same, one is just older."

### Q4. Explain the Dispose(bool) pattern. Why call GC.SuppressFinalize?

**Say this first:** `Dispose()` calls `Dispose(true)`. The finalizer calls `Dispose(false)`. The bool says whether it is safe to touch other managed objects. `GC.SuppressFinalize(this)` tells the GC the cleanup is done, so it can skip the finalizer and free the object sooner.

<details>
<summary>Deeper answer</summary>

When `disposing` is true, your code called `Dispose`. All the other objects are still alive, so you dispose them too. When `disposing` is false, the GC called the finalizer. Other managed objects may already be gone, so you only release unmanaged resources. The method is `protected virtual` so that a child class can add its own cleanup and call `base.Dispose(disposing)`. If the class is `sealed` and has no unmanaged handle, you do not need this pattern. A simple `Dispose()` is enough.

</details>

**Follow-ups:**
- What happens if `Dispose` is called twice? (It should do nothing the second time.)
- Should `Dispose` throw exceptions? (No. Callers run it in `finally` blocks.)

**Avoid saying:** "Every class should have a finalizer to be safe." Finalizers cost performance and are rarely needed.

### Q5. What is SafeHandle, and why use it?

**Say this first:** `SafeHandle` is a built-in class that wraps an operating system handle and has its own finalizer. If your class keeps a `SafeHandle` instead of a raw `IntPtr`, your class does not need a finalizer at all.

<details>
<summary>Deeper answer</summary>

.NET uses `SafeHandle` types inside `FileStream` and similar classes, for example `SafeFileHandle`. They are written carefully so the handle is released even in rare failure cases. Your own class only implements a normal `Dispose()` that disposes the `SafeHandle`. In normal business apps, you almost never write a finalizer. You only dispose the objects you own.

</details>

**Follow-ups:**
- When would you write a finalizer yourself? (Almost never, only for a raw unmanaged handle without a SafeHandle.)

**Avoid saying:** "SafeHandle is for thread safety." It is about releasing handles safely.

### Q6. Who disposes objects created by the DI container?

**Say this first:** The container disposes the services it creates. Scoped services are disposed at the end of the request. Singletons are disposed when the app shuts down. Objects you create yourself with `new` are yours to dispose.

<details>
<summary>Deeper answer</summary>

That is why you do not wrap an injected `DbContext` in `using`. The container owns it, and the next class in the same request may still need it. If you register a ready-made object with `AddSingleton(instance)`, the container does not dispose it, because it did not create it. Transient disposable services are kept until their scope ends. Many of them in a long-lived scope can hold memory. See the page on [dependency injection](../05-aspnet-core/dependency-injection.md) for lifetimes.

</details>

**Follow-ups:**
- What is the error "Cannot access a disposed object"? (Something used a scoped service after its scope ended, often in fire-and-forget code.)
- How does a `BackgroundService` get and dispose a scoped `DbContext`? (`IServiceScopeFactory.CreateScope()` inside a `using`.)

**Avoid saying:** "Always wrap injected services in using." That disposes something the container still owns.

### Q7. Is it correct to create HttpClient inside a using block for every call?

**Say this first:** No. `HttpClient` is meant to be reused. Creating and disposing one per call can leave many sockets in a waiting state, and under load the server runs out of sockets. This is called **socket exhaustion**. Use `IHttpClientFactory` in ASP.NET Core, or one shared instance on .NET Framework.

<details>
<summary>Deeper answer</summary>

When you dispose an `HttpClient`, its connection closes, but the operating system keeps the socket in a `TIME_WAIT` state for a while. Thousands of calls leave thousands of these sockets. A single static `HttpClient` fixes that, but it may keep an old DNS result forever. `IHttpClientFactory`, from ASP.NET Core 2.1, pools and recycles the handlers, so it fixes both problems. On .NET Framework 4.6.1, teams usually use one static or singleton `HttpClient`.

</details>

**Follow-ups:**
- What is a typed client with `AddHttpClient<T>()`?
- How does `IHttpClientFactory` fix the DNS problem? (It replaces handlers after a set lifetime.)

**Avoid saying:** "Everything that implements IDisposable must be disposed right after each use." HttpClient is the known exception.

### Q8. What is IAsyncDisposable?

**Say this first:** It is the async version of `IDisposable`, with one method, `DisposeAsync()`, which returns a `ValueTask`. You use it with `await using`. It fits cleanup that does I/O, like flushing a stream or closing a network connection, so no thread is blocked.

<details>
<summary>Deeper answer</summary>

It came with C# 8 and .NET Core 3.0. `DbContext`, `SqlConnection` (in Microsoft.Data.SqlClient), streams and `ServiceProvider` scopes implement it. If a class implements both interfaces, `await using` calls `DisposeAsync`, and a normal `using` calls `Dispose`. In ASP.NET Core, the container calls `DisposeAsync` when it can.

</details>

**Follow-ups:**
- Why does `DisposeAsync` return `ValueTask` and not `Task`? (Disposal often finishes without waiting, so `ValueTask` avoids an allocation.)

**Avoid saying:** "await using runs the dispose in the background." It waits for the cleanup to finish.

### Q9. What is the difference between Close and Dispose?

**Say this first:** For most .NET classes, like `SqlConnection` and `FileStream`, `Close` and `Dispose` release the same resource. `Close` is a name that reads well. The difference is that a closed `SqlConnection` can be opened again, but after `Dispose` the object should not be used. Use `using` and you do not need to call `Close`.

<details>
<summary>Deeper answer</summary>

```csharp
var conn = new SqlConnection(connectionString);
conn.Open();
conn.Close();   // returned to the pool
conn.Open();    // allowed: the same object opens again
conn.Dispose(); // after this, do not use the object again
```

`Close` is not on `IDisposable`. So `using` cannot call it, and it calls `Dispose` instead.

</details>

**Follow-ups:**
- Does `SqlConnection.Dispose` really close the network connection? (No. It returns it to the connection pool.)

**Avoid saying:** "You must call Close and then Dispose." `Dispose` already closes it.

## Mistakes in real projects

1. **Connections opened without `using`.** An error skips the `Close` call, and the pool runs dry. Fix: always `using`, or `await using`.
2. **`new HttpClient()` per request.** Socket exhaustion under load. Fix: `IHttpClientFactory`, or one shared instance on .NET Framework.
3. **Disposing an injected `DbContext`.** Later code in the request fails with "Cannot access a disposed object". Fix: let the container dispose it.
4. **A finalizer in a normal class "to be safe".** It slows the GC and adds no value. Fix: remove it; use `SafeHandle` if you really own a handle.
5. **Returning a stream or reader from inside a `using`.** The caller gets an object that is already disposed. Fix: return the data, or let the caller own the `using`.

## Compare with

| | `Dispose` | Finalizer | `using` | `Close` |
| --- | --- | --- | --- | --- |
| What it is | A method on `IDisposable` | A method the GC calls | A C# statement that calls `Dispose` | A method on some classes |
| Who triggers it | Your code | The GC | The compiler-made `finally` | Your code |
| When | Right away | Unknown time, maybe never | End of the block or scope | Right away |
| Use it for | All resource cleanup | Backup for raw handles only | Almost every disposable you create | Readable code; same as Dispose for most types |

## Where I used this

- Did you ever see "Timeout expired ... obtaining a connection from the pool"? What was left open?
- Did your .NET Framework project create `HttpClient` per call? Did you change it?
- Did you write a class that implements `IDisposable`? What did it own?
- Did you get "Cannot access a disposed object"? Where did it come from?

## Remember this

- The GC frees memory. `Dispose` frees resources like connections and files, right away.
- `using` = try/finally that calls `Dispose`, even on an error.
- Finalizer = late backup by the GC. In .NET Core it may never run.
- Most classes need only a simple `Dispose()`, no finalizer.
- Do not dispose what the DI container gave you. Reuse `HttpClient`.
