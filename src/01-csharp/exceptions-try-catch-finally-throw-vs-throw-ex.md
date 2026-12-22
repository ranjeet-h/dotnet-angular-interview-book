# Exceptions: try, catch, finally, throw vs throw ex

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A customer reports that "Place order" fails now and then. You open the logs. The stack trace points to a `catch` block in `OrderService`, not to the real line that failed. Someone wrote `throw ex;`, and that cut off the real stack trace.

In the same service, a file handle stays open after an error, because the close call was not in a `finally` block. After a few hundred errors, the server runs out of handles. Good exception handling keeps the real error, cleans up always, and does not hide bugs.

## The idea in plain words

Think of a fire alarm system in an office building.

- The **try** block is the normal work on each floor.
- When there is a fire, someone presses the alarm. That is **throw**.
- The alarm goes up the building, floor by floor, until a fire warden takes charge. That warden is a **catch** block.
- Whatever happens, the security guard locks the server room at the end of the day. That is **finally**. It runs with or without a fire.
- `throw;` passes the original alarm to the next floor, with the full record of where the fire started. `throw ex;` is like a warden pressing a new alarm on their own floor. Everyone now thinks the fire started there.

An **exception** is an object that describes an error. It stops normal flow and moves up the call stack until some `catch` block handles it.

## How it works

1. Code runs inside `try`. If a line throws, the rest of the `try` block is skipped.
2. The runtime looks at the `catch` blocks in order. It picks the first one whose type matches the exception, or a parent type of it.
3. If no `catch` in this method matches, the exception goes to the calling method. This repeats up the **call stack**, which is the chain of method calls that led to this line.
4. Before leaving each method, the runtime runs that method's `finally` blocks.
5. If nothing catches it at all, the app crashes. In ASP.NET, a global handler usually catches it and returns an error page or a 500 response.
6. Every exception has a **stack trace**. It lists each method in the chain and the line numbers, when PDB files are present. A **PDB** file holds the debug symbols that map code to line numbers.

```mermaid
flowchart TD
    T[try block runs] -->|no error| F[finally runs]
    T -->|exception thrown| C{matching catch?}
    C -->|yes| H[catch runs] --> F
    C -->|no| F2[finally runs] --> U[exception goes up to the caller]
    F --> N[code after try continues]
```

The main exception types you should know:

| Type | When it happens |
| --- | --- |
| `NullReferenceException` | You use a member on a null reference. |
| `ArgumentException`, `ArgumentNullException`, `ArgumentOutOfRangeException` | A method gets a bad argument. You throw these yourself. |
| `InvalidOperationException` | The object is in the wrong state for this call, like `.Value` on an empty `int?`. |
| `InvalidCastException` | A cast to the wrong type. |
| `FormatException` | `int.Parse("abc")`. |
| `KeyNotFoundException` | A dictionary read with a missing key. |
| `IndexOutOfRangeException` | A bad array index. |
| `DivideByZeroException` | Integer division by zero. |
| `TimeoutException`, `SqlException`, `HttpRequestException` | Network and database errors. |
| `NotImplementedException`, `NotSupportedException` | Code not written yet, or an action the type does not allow. |
| `StackOverflowException`, `OutOfMemoryException` | Serious runtime problems. Stack overflow cannot be caught. |

## Code you would write at work

The basic shape, with specific catches first. This works on .NET Framework 4.6.1:

```csharp
public Invoice LoadInvoice(string path)
{
    StreamReader reader = null;
    try
    {
        reader = new StreamReader(path);
        return InvoiceParser.Parse(reader.ReadToEnd());
    }
    catch (FileNotFoundException ex)           // most specific first
    {
        _logger.Warn($"Invoice file missing: {path}", ex);
        return null;
    }
    catch (FormatException ex)
    {
        // Wrap with context, and keep the original as InnerException
        throw new InvalidDataException($"Invoice {path} is not valid", ex);
    }
    finally
    {
        reader?.Dispose(); // runs on success, on error and after return
    }
}
```

In real code, `using` writes the `try` and `finally` for you:

```csharp
using (var reader = new StreamReader(path))   // C# 8+ also allows: using var reader = ...;
{
    return InvoiceParser.Parse(reader.ReadToEnd());
} // Dispose is called here, even if Parse throws
```

An **exception filter** (C# 6) retries a SQL Server deadlock. Error number 1205 means "chosen as deadlock victim":

```csharp
for (int attempt = 1; ; attempt++)
{
    try
    {
        _repository.SaveOrder(order);
        break;
    }
    catch (SqlException ex) when (ex.Number == 1205 && attempt < 3) // filter: catch only these
    {
        Thread.Sleep(200 * attempt); // wait a little, then try again
    }
    // Any other SqlException, or the 3rd deadlock, goes up with its full stack trace
}
```

Rethrow the right way:

```csharp
catch (Exception ex)
{
    _logger.Error("Payment failed", ex);
    throw;          // keeps the original stack trace
    // throw ex;    // WRONG: the stack trace now starts here
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| C# 1 to 5 (.NET Framework 1.0 to 4.5) | `try`, `catch`, `finally`, `throw`. .NET 4.5 added `ExceptionDispatchInfo` to rethrow an exception later and keep its stack trace. | "The core rules have not changed since C# 1." |
| C# 6 (works on .NET Framework 4.6.1) | **Exception filters** with `when`. `await` is allowed inside `catch` and `finally`. | "I use `when` to catch only the errors I can handle, like SQL error 1205." |
| C# 7 (default 7.3 on .NET Framework) | **Throw expressions**: `x ?? throw new ArgumentNullException(nameof(x))`. | "I write guard checks in one line with throw expressions." |
| C# 8 (.NET Core 3.0) | `using var` declarations. | "`using var` disposes at the end of the block, with less nesting." |
| .NET 6 to .NET 8 | Helper guards: `ArgumentNullException.ThrowIfNull` (.NET 6), `ArgumentException.ThrowIfNullOrEmpty` (.NET 7), `ArgumentOutOfRangeException.ThrowIfNegative` (.NET 8). | "Since .NET 6 I use the built-in `ThrowIf` helpers." |
| .NET 9 and .NET 10 | Throwing became faster in the runtime. The language rules are the same. | "Exceptions are still for errors, not normal flow." |

## Interview questions

### Q1. What is the difference between `throw` and `throw ex`?

**Say this first:** `throw;` rethrows the same exception and keeps the original stack trace. `throw ex;` throws it again as if it started on that line, so the stack trace loses where the error really happened. I always use `throw;` to rethrow.

<details>
<summary>Deeper answer</summary>

```csharp
void A() { try { B(); } catch (Exception ex) { throw ex; } } // trace now starts in A
void B() { C(); }
void C() { throw new InvalidOperationException("bad state"); }
```

With `throw ex;` the trace shows only `A`. With `throw;` it shows `C`, `B` and `A`. You lose the most useful part, the line that failed.

A third option is `throw new MyException("context", ex);`. It adds a message and keeps the original as `InnerException`. To rethrow a saved exception later, in another place, use `ExceptionDispatchInfo.Capture(ex).Throw();`.

</details>

**Follow-ups:**
- When would you wrap an exception instead of rethrowing it?
- What does `ExceptionDispatchInfo` do?

**Avoid saying:** "They are the same, `throw` is just shorter."

### Q2. Does finally always run?

**Say this first:** It runs in almost every case: after normal flow, after an exception, and even after a `return` in `try` or `catch`. It does not run if the process is killed, if `Environment.FailFast` is called, or on a `StackOverflowException`. Also do not rely on it when an exception is never caught anywhere and the app crashes.

<details>
<summary>Deeper answer</summary>

```csharp
static int GetNumber()
{
    int x = 1;
    try { return x; }       // the return value 1 is saved here
    finally { x = 2; }      // runs, but does not change the saved value
}
// GetNumber() returns 1
```

You cannot `return` from a `finally` block. The compiler blocks it. If `finally` itself throws, the new exception replaces the old one, and the original is lost. So keep `finally` small and safe.

</details>

**Follow-ups:**
- What if both `catch` and `finally` throw?
- Is `using` the same as `try-finally`? (Yes. It calls `Dispose` in a `finally`.)

**Avoid saying:** "finally runs only when there is an exception."

### Q3. Why must specific catch blocks come before general ones?

**Say this first:** The runtime picks the first `catch` that matches. If `catch (Exception)` comes first, it matches everything, and the specific blocks below it would never run. C# makes that a compile error.

<details>
<summary>Deeper answer</summary>

```csharp
try { /* ... */ }
catch (Exception ex) { }          // catches all
catch (SqlException ex) { }       // compile error CS0160: already caught above
```

Order from the most specific type to the most general. `SqlException` before `DbException` before `Exception`.

</details>

**Follow-ups:**
- Can one `catch` handle two types? (Yes, with a filter: `catch (Exception ex) when (ex is IOException || ex is TimeoutException)`.)
- What is the base class of all exceptions? (`System.Exception`.)

**Avoid saying:** "The order of catch blocks does not matter."

### Q4. What is an exception filter?

**Say this first:** An exception filter is a `when` condition on a `catch`, added in C# 6. The `catch` runs only if the condition is true. If it is false, the exception keeps going up as if this `catch` did not exist, and the stack trace stays clean.

<details>
<summary>Deeper answer</summary>

```csharp
catch (HttpRequestException ex) when (IsTransient(ex)) { /* retry */ }
catch (SqlException ex) when (ex.Number == 1205)       { /* deadlock: retry */ }
```

The filter runs before the stack unwinds. **Unwinding** means leaving each method on the way up. So a debugger or a crash dump still shows the place of the error. Some teams use a filter that logs and returns `false`. It logs every exception without catching it.

</details>

**Follow-ups:**
- How is a filter better than catching and rethrowing?
- Can a filter call a method? (Yes, any expression that returns `bool`.)

**Avoid saying:** "`when` is the same as an `if` inside the catch block." An `if` inside catches first, then decides.

### Q5. Should you catch `Exception`?

**Say this first:** Not in normal business code. Catch only the exceptions you can handle. Catching `Exception` is fine at the top level: a global error handler, a background job loop, or a message consumer. There I log it and keep the app running.

<details>
<summary>Deeper answer</summary>

Bad: catch everything and do nothing.

```csharp
try { SaveOrder(order); }
catch (Exception) { }  // swallowed: the order is lost, and nobody knows
```

Good places for a broad catch:

- ASP.NET Core exception middleware, or `Application_Error` in Global.asax for MVC 5.
- A loop in a `BackgroundService` or a Windows Service, so one bad message does not stop the service.
- An Azure Function or queue consumer that logs and moves a bad message aside.

Always log with the full exception object, so the log has the stack trace and inner exceptions.

</details>

**Follow-ups:**
- What does "swallowing an exception" mean?
- What do you log? (`ex.ToString()`, or pass `ex` to the logger, not only `ex.Message`.)

**Avoid saying:** "We wrap every method in try-catch for safety." It hides bugs and fills the logs.

### Q6. What happens to exceptions in async code?

**Say this first:** With `await`, the exception comes out at the `await` line, like normal code, so `try-catch` works. With `.Result` or `.Wait()`, it comes wrapped in an `AggregateException`. An exception in an `async void` method cannot be caught by the caller and can crash the process.

<details>
<summary>Deeper answer</summary>

```csharp
try
{
    await _client.GetStringAsync(url); // HttpRequestException comes out here
}
catch (HttpRequestException ex) { /* handle */ }

var text = _client.GetStringAsync(url).Result; // throws AggregateException with the real one inside
```

With `Task.WhenAll`, `await` throws only the first exception. To see all of them, read the task's `Exception.InnerExceptions`. Use `async void` only for UI event handlers.

</details>

**Follow-ups:**
- Why is `.Result` risky in ASP.NET MVC 5? (It can deadlock on the request context.)
- What does `GetAwaiter().GetResult()` throw? (The original exception, not `AggregateException`.)

**Avoid saying:** "try-catch does not work with async." It works with `await`.

### Q7. What does this code print?

```csharp
try
{
    Console.WriteLine("A");
    throw new InvalidOperationException("X");
}
catch (InvalidOperationException ex)
{
    Console.WriteLine("B " + ex.Message);
    return;
}
finally
{
    Console.WriteLine("C");
}
Console.WriteLine("D");
```

**Say this first:** It prints `A`, then `B X`, then `C`. `D` is not printed. The `return` in `catch` leaves the method, but `finally` runs first.

<details>
<summary>Deeper answer</summary>

Line by line:

1. `A` prints.
2. The throw skips the rest of `try`.
3. The `InvalidOperationException` catch matches, so `B X` prints.
4. `return` starts to leave the method. Before it leaves, `finally` runs, so `C` prints.
5. The method has returned, so `D` never runs.

</details>

**Follow-ups:**
- What if there was no `return` in the catch? (Then `D` also prints.)
- What if `finally` threw a new exception?

**Avoid saying:** "`return` skips finally."

### Q8. Why should you not use exceptions for normal flow?

**Say this first:** Throwing is slow compared to an `if` check, because the runtime builds a stack trace and searches for handlers. It also makes the code hard to read. For expected cases, like bad user input, I use `TryParse`, validation, or a result object.

<details>
<summary>Deeper answer</summary>

```csharp
// Slow under load: an exception for every bad input
try { qty = int.Parse(input); } catch (FormatException) { qty = 0; }

// Better
if (!int.TryParse(input, out qty)) qty = 0;
```

Use exceptions for situations the method cannot handle: a missing database, a broken rule that should never happen, bad arguments from a developer. For a "customer not found" case in an API, many teams return a result or `null`, and the controller returns 404.

</details>

**Follow-ups:**
- What is the Result pattern?
- How do you return 404 in Web API 2 and in ASP.NET Core? (`NotFound()` in both.)

**Avoid saying:** "Exceptions are free in .NET." They cost much more than an `if`.

## Mistakes in real projects

1. **`throw ex;`** The stack trace loses the real line. Fix: use `throw;`, or wrap with `throw new X("context", ex);`.
2. **Empty catch blocks.** Errors disappear and data goes wrong silently. Fix: handle it, or log and rethrow, or do not catch.
3. **Logging only `ex.Message`.** You lose the stack trace and the inner exception. Fix: log the whole exception object.
4. **Cleanup outside `finally`.** Connections and files stay open after an error. Fix: use `using` or `finally`.
5. **Logging the same exception at every layer.** One error shows up five times in Application Insights. Fix: log once, at the place that handles it, usually the global handler.

## Compare with

| | `throw;` | `throw ex;` | `throw new X("msg", ex);` |
| --- | --- | --- | --- |
| Same exception object | yes | yes | no, a new one |
| Original stack trace | kept | lost | kept inside `InnerException` |
| Adds context | no | no | yes, a new message and type |
| When to use | log and rethrow | never | turn a low-level error into a clear one |

Related pages: [Custom exceptions and best practices](custom-exceptions-and-best-practices.md) and [Async pitfalls](async-pitfalls-deadlocks-async-void-configureawait-cancellation.md).

## Where I used this

- Did you find a bug where the logs showed the wrong line because of `throw ex;`?
- Did you add retry logic for SQL Server deadlocks or timeouts? How did you pick which errors to retry?
- How did your MVC 5 or Web API 2 app handle unhandled errors: `Application_Error`, `HandleErrorAttribute`, or an exception filter?
- Did a missing `using` or `finally` ever leak connections and cause "timeout expired, max pool size reached"?

## Remember this

- `throw;` keeps the stack trace. `throw ex;` loses it. Never write `throw ex;`.
- finally runs after return and after errors, but not after a process kill or stack overflow.
- Catch specific types first. Catch `Exception` only at the top level.
- `when` filters (C# 6) catch only what you can handle.
- `await` throws the real exception. `.Result` wraps it in `AggregateException`.
