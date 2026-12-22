# Span and Memory in plain words

> Type: A · Level: Senior · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An API reads a big CSV file line by line. For each line, the code calls `Split(',')` and then `Substring` to clean each field. Every call creates new strings on the heap. With a million lines, that is many millions of small objects.

The garbage collector (GC) is the part of .NET that frees unused objects. It now runs again and again, and the API gets slow. You did not need those copies. You only wanted to look at parts of the text that already existed.

`Span<T>` and `Memory<T>` let you look at a part of existing data without copying it.

## The idea in plain words

Think of a long railway train with 20 coaches. A ticket checker is told, "Check coaches 5 to 8." Nobody builds a new train with those four coaches. The checker walks to coach 5 and stops after coach 8.

- The train is your array or string. It stays where it is.
- The words "coaches 5 to 8" are the **span**: a start point and a length.
- Checking the coaches is reading or writing the data in place.

**`Span<T>`** is a small struct that points to a block of memory and knows its length. It lets you read and write that block, or a slice of it, without copying. **`ReadOnlySpan<T>`** is the same, but you can only read.

**`Memory<T>`** is the same idea, but it can be stored in a field and used across `await`. You turn it into a span when you need to do the actual work.

## How it works

1. **A span is two values.** It holds a reference to the first item and a length. It is a struct, so creating one allocates nothing on the heap.
2. **It can point to three kinds of memory.** An array or string on the heap. A buffer on the stack, made with `stackalloc`. Or native memory from outside .NET, like a pointer from a C library.
3. **Slicing is free.** `span.Slice(2, 3)` or `span[2..5]` gives a new span over the same memory. Nothing is copied.
4. **`Span<T>` is a `ref struct`.** A **ref struct** is a struct that can only live on the stack. So the compiler stops you from putting it in a class field, boxing it, or capturing it in a lambda.
5. **Why that rule?** A span may point to stack memory. Stack memory disappears when the method returns. If a span lived on the heap, it could point to memory that is already gone.
6. **`Memory<T>` is a normal struct.** It can live on the heap, so it works in async code and in fields. Call `.Span` on it inside a normal method to get a `Span<T>` for the real work.

```mermaid
flowchart LR
    A[Array or string on the heap] --> S[Span of T]
    B[stackalloc buffer on the stack] --> S
    C[Native memory] --> S
    A --> M[Memory of T]
    M -->|.Span| S
    S --> W[Read or write in place, no copy]
```

A span can point to all three kinds of memory. `Memory<T>` never points to stack memory, so it is safe to store. It usually wraps an array or a string.

## Code you would write at work

**Parse numbers without making substrings.** This needs .NET Core 2.1 or later, because `int.Parse` takes a span there:

```csharp
// "12,45,7" -> 64, with no new strings created
static int SumCsv(ReadOnlySpan<char> line)
{
    int total = 0;
    while (true)
    {
        int comma = line.IndexOf(',');
        ReadOnlySpan<char> part = comma < 0 ? line : line.Slice(0, comma);
        total += int.Parse(part);        // parses the slice in place, no Substring
        if (comma < 0) break;
        line = line.Slice(comma + 1);    // move forward; still the same string
    }
    return total;
}

int sum = SumCsv("12,45,7".AsSpan()); // a string turns into ReadOnlySpan<char>
```

**A small buffer on the stack.** No heap allocation at all. Keep `stackalloc` small, because the stack is only about 1 MB:

```csharp
Span<char> buffer = stackalloc char[32];          // safe code since C# 7.2
if (DateTime.Now.TryFormat(buffer, out int written, "yyyy-MM-dd"))
{
    ReadOnlySpan<char> date = buffer.Slice(0, written);
    Console.WriteLine(date.ToString());            // ToString makes one string, only at the end
}
```

**Memory with async and a pooled buffer.** `Span<T>` cannot cross an `await`, so the buffer travels as `Memory<T>`:

```csharp
// .NET Core 2.1 and later: Stream.ReadAsync takes Memory<byte>
static async Task<long> CountNewLinesAsync(Stream stream)
{
    byte[] rented = ArrayPool<byte>.Shared.Rent(8192); // reuse arrays, less GC work
    try
    {
        Memory<byte> buffer = rented;  // Memory is allowed across await
        long count = 0;
        int read;
        while ((read = await stream.ReadAsync(buffer)) > 0)
        {
            count += CountLines(buffer.Span.Slice(0, read)); // Span for the sync work
        }
        return count;
    }
    finally
    {
        ArrayPool<byte>.Shared.Return(rented); // always give it back
    }
}

static int CountLines(ReadOnlySpan<byte> data)
{
    int lines = 0;
    foreach (byte b in data)
        if (b == (byte)'\n') lines++;
    return lines;
}
```

`ArrayPool<T>` is a shared pool of arrays. `Rent` may give you a bigger array than you asked for, so always use the real count, like `read` above.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | No span in the framework. You can add the `System.Memory` NuGet package on 4.6.1 and later. It works, but it is slower, because the old runtime does not know about spans. Most framework methods, like `int.Parse`, have no span overloads. | "On our 4.6.1 app, spans would not help much. The framework methods still need strings and arrays." |
| .NET Core 2.1 (C# 7.2) | `Span<T>`, `Memory<T>` and `ref struct` arrive. The runtime is tuned for them. Many methods get span overloads, like `int.Parse`, `Stream.ReadAsync` and `TryFormat`. | "Span came in C# 7.2 and .NET Core 2.1. That is when it became fast." |
| .NET Core 3.0 to .NET 7 (C# 8 to 11) | Ranges like `span[2..5]` work (C# 8). More span-based methods in the libraries. UTF-8 string literals like `"GET"u8` give a `ReadOnlySpan<byte>` (C# 11). | "ASP.NET Core and System.Text.Json use spans inside. That is part of why they are fast." |
| .NET 8 to .NET 10 (C# 12 to 14) | Collection expressions can create spans (C# 12). `params ReadOnlySpan<T>` is allowed (C# 13). Async methods and iterators may use span locals, but not across an `await` or `yield` (C# 13). More implicit conversions between arrays and spans (C# 14). | "Newer C# makes spans easier to use. The core rules have not changed." |

## Interview questions

### Q1. What is Span of T, and why was it added?

**Say this first:** `Span<T>` is a struct that points to a block of memory and knows its length. It lets you read or write a part of an array, string or buffer without copying it. It was added so that high-speed code, like parsers, can avoid many small heap allocations.

<details>
<summary>Deeper answer</summary>

Before spans, taking part of a string meant `Substring`, which copies. Taking part of an array meant a copy, or passing the array plus an offset and a count everywhere.

A span gives one type for all three kinds of memory: heap arrays, stack memory from `stackalloc`, and native memory. Slicing a span costs nothing. Fewer allocations mean less GC work, and so lower and steadier response times.

ASP.NET Core's Kestrel server and `System.Text.Json` use spans heavily for this reason.

</details>

**Follow-ups:**
- Does creating a span allocate memory? (No, it is a struct on the stack.)
- What is `ReadOnlySpan<T>` for? (Read-only views, for example over a string.)

**Avoid saying:** "Span is a new kind of collection, like List." It holds no data of its own. It is only a view over memory that someone else owns.

### Q2. What is the difference between Span and Memory?

**Say this first:** `Span<T>` is a `ref struct`, so it can live only on the stack. It cannot be a class field, and it cannot cross an `await`. `Memory<T>` is a normal struct, so you can store it and use it in async code. When you want to do the work, you call `.Span` on the `Memory<T>`.

<details>
<summary>Deeper answer</summary>

| | `Span<T>` | `Memory<T>` |
| --- | --- | --- |
| Kind of type | `ref struct` | normal struct |
| Class field | No | Yes |
| Across `await` | No | Yes |
| Can point to `stackalloc` memory | Yes | No |
| Speed | Fastest | Slightly slower; get `.Span` to work on it |

A good rule: take `Memory<T>` in async methods and in fields. Take `Span<T>` or `ReadOnlySpan<T>` in normal methods that do the actual reading and writing.

</details>

**Follow-ups:**
- What is `ReadOnlyMemory<T>`? (The read-only version of `Memory<T>`.)
- What is `IMemoryOwner<T>`? (An owner that gives you `Memory<T>` and returns it to a pool on `Dispose`.)

**Avoid saying:** "Memory of T is stored on the heap and Span is stored on the stack." Both are small structs. The difference is where they are allowed to live, not where the data is.

### Q3. Why can't you use Span in an async method or as a class field?

**Say this first:** A span might point to stack memory. Stack memory is gone when the method returns. A span on the heap, as a field or inside an async state machine, could point to memory that no longer exists. So the compiler only lets a span live on the stack.

<details>
<summary>Deeper answer</summary>

An async method is turned by the compiler into a **state machine**. The local variables that live across an `await` move into fields of that state machine. Those fields can end up on the heap. So a `Span<T>` local cannot cross an `await`.

Since C# 13, you may declare a span local inside an async method. The rule is that it must not be used across an `await`. The same applies to `yield` in iterators.

The same reason blocks other things too. You cannot box a span or put it in an `object`. You cannot capture it in a lambda. In older C#, you cannot use it as a generic type argument.

Fix: pass `Memory<T>` through the async code. Inside a normal helper method, use `.Span`.

</details>

**Follow-ups:**
- What other types are `ref struct`? (`ReadOnlySpan<T>`, `Utf8JsonReader`.)
- What does "allows ref struct" mean in C# 13? (A generic method can accept ref struct type arguments.)

**Avoid saying:** "Span is not thread-safe, so it is banned in async." Thread safety is not the reason. The reason is memory safety.

### Q4. What does stackalloc do, and when is it safe?

**Say this first:** `stackalloc` creates a small buffer on the stack instead of the heap. Since C# 7.2 you can assign it to a `Span<T>` in safe code, without the `unsafe` keyword. It is fast and the GC never sees it, but you must keep it small.

<details>
<summary>Deeper answer</summary>

The stack is small, usually about 1 MB per thread. A big `stackalloc` can cause a `StackOverflowException`, which kills the process. You cannot catch it.

A common pattern is to use the stack for small sizes and a pooled array for big ones:

```csharp
byte[]? rented = null;
Span<byte> buffer = length <= 256
    ? stackalloc byte[256]
    : (rented = ArrayPool<byte>.Shared.Rent(length));
try
{
    // ... use buffer.Slice(0, length) ...
}
finally
{
    if (rented != null) ArrayPool<byte>.Shared.Return(rented);
}
```

Never put `stackalloc` inside a loop. Each pass takes more stack, and nothing is freed until the method returns.

</details>

**Follow-ups:**
- Can you return a span that points to `stackalloc` memory? (No, the compiler stops you.)
- What is `ArrayPool<T>`, and why use it?

**Avoid saying:** "stackalloc is unsafe code." With `Span<T>` it is safe code. The old pointer form needs `unsafe`.

### Q5. How is ReadOnlySpan of char better than Substring?

**Say this first:** `Substring` creates a new string and copies the characters. `AsSpan().Slice(...)` gives a view over the same characters and copies nothing. In a loop over many lines, this removes many allocations.

<details>
<summary>Deeper answer</summary>

```csharp
string line = "IN-560001-Bengaluru";
string code1 = line.Substring(3, 6);                   // new string "560001"
ReadOnlySpan<char> code2 = line.AsSpan().Slice(3, 6); // view, no copy
int pin = int.Parse(code2);                           // .NET Core 2.1 and later
```

You still need a real string when you store the value or pass it to an API that takes `string`. Call `ToString()` on the span at that point. The goal is to make one string at the end, not one at every step.

Also, a string is immutable. So `AsSpan()` on a string gives a `ReadOnlySpan<char>`, never a writable `Span<char>`.

</details>

**Follow-ups:**
- How do you compare a span to a string? (`span.Equals("abc", StringComparison.OrdinalIgnoreCase)`, an extension method in `MemoryExtensions`.)
- How do you trim a span? (`span.Trim()`, an extension method in `MemoryExtensions`.)

**Avoid saying:** "Span makes string code faster everywhere." It only helps on hot paths with many allocations. Normal business code rarely needs it.

### Q6. Can you use Span in a .NET Framework 4.6.1 project?

**Say this first:** Yes, by adding the `System.Memory` NuGet package. But the gain is small. The old runtime has no special support for spans, so they are slower than on .NET Core. And most framework methods only accept strings and arrays.

<details>
<summary>Deeper answer</summary>

On .NET Framework, `System.Memory` gives a "portable" span. It works correctly. But it is a little bigger and slower than the "fast" span that .NET Core 2.1 and later build into the runtime.

The bigger problem is the libraries. On .NET Framework, `int.Parse`, `Stream.Read` and many others have no span overloads. So you often end up calling `ToString()` or `ToArray()`, which brings the copy back.

In the interview, say this plainly. Spans are one of the real speed reasons to move from .NET Framework to modern .NET.

</details>

**Follow-ups:**
- What other speed gains come with moving to .NET 8 or later?
- How would you measure the gain? (BenchmarkDotNet, with its memory diagnoser for allocations.)

**Avoid saying:** "Span does not exist on .NET Framework." It does, through the NuGet package. It is just less useful there.

### Q7. When should you not use Span?

**Say this first:** In normal business code, like controllers, services and EF queries, spans add little. They make code harder to read. Use them on hot paths, like parsers, serializers and tight loops, and only after a profiler or benchmark shows many allocations.

<details>
<summary>Deeper answer</summary>

Signs that spans may help:

- A profiler shows lots of short-lived strings or arrays.
- The GC runs often, and Gen 0 collections pause the app.
- The code parses text or bytes in a loop.

Signs that spans will not help:

- The time goes to the database or the network, not to the CPU.
- The code runs once per request, not a million times.

Measure with **BenchmarkDotNet**, a library for small, careful speed tests. Add `[MemoryDiagnoser]` to see the bytes each call allocates.

</details>

**Follow-ups:**
- What are Gen 0, Gen 1 and Gen 2 in the GC?
- How do you find allocation hot spots in a live app? (dotnet-counters, dotnet-trace, or the Visual Studio profiler.)

**Avoid saying:** "We should change all strings to spans." That makes code harder to read for no real gain.

## Mistakes in real projects

1. **Keeping a span after the data changes.** You take a span over a `List<T>` with `CollectionsMarshal.AsSpan`, then add items. The list grows into a new array, and the span still points to the old one. Fix: take the span after all adds, and do not change the list while you use it.
2. **Big `stackalloc`.** Someone writes `stackalloc byte[length]` with a size from the user. A large size crashes the process. Fix: cap the size and use `ArrayPool<T>` above the cap.
3. **Forgetting to return a pooled array.** `ArrayPool.Rent` without `Return` in a `finally` means the pool keeps making new arrays. Fix: always return it in `finally`.
4. **Reading past the real data in a rented array.** `Rent(100)` may give 128 items. Code that loops over the whole array reads old data. Fix: slice to the real length, like `buffer.Span.Slice(0, read)`.
5. **Calling `ToString()` or `ToArray()` at every step.** That brings back the copy you wanted to avoid. Fix: stay with spans until the last step.

## Compare with

| | `Span<T>` | `Memory<T>` | `ArraySegment<T>` | Array |
| --- | --- | --- | --- | --- |
| What it is | View over memory | Storable view over memory | Older view over an array | Owns its data |
| Allocates when you slice | No | No | No | Copy needed |
| Class field | No | Yes | Yes | Yes |
| Across `await` | No | Yes | Yes | Yes |
| Can point to `stackalloc` memory | Yes | No | No | No |
| Since | C# 7.2 / .NET Core 2.1 | C# 7.2 / .NET Core 2.1 | .NET Framework 2.0 | Always |

## Where I used this

- Did you ever parse large CSV, fixed-width or log files? How much memory did it use, and could spans have helped?
- Have you seen high GC time or many Gen 0 collections in a performance check? What was creating the objects?
- Did you use `ArrayPool<T>` or `RecyclableMemoryStream` for file uploads or report exports?
- If your 4.6.1 app moves to .NET 8 or later, which hot path would you change to spans first?

## Remember this

- `Span<T>` is a view over memory: a start and a length. Slicing copies nothing.
- `Span<T>` is a `ref struct`: stack only. No fields, no boxing, not across `await`.
- `Memory<T>` is the storable, async-safe version. Call `.Span` to do the work.
- Use spans on hot paths, after measuring. Do not change normal business code.
- .NET Framework gets spans only through `System.Memory`, and they are slower there.
