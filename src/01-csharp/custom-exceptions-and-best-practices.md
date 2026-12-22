# Custom exceptions and best practices

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Your Web API returns HTTP 500 for every error. "Order not found" gives 500. "Not enough stock" gives 500. A real database crash also gives 500. The Angular app cannot tell them apart, so it shows "Something went wrong" for all of them.

Inside the code, the service throws `new Exception("Order not found")`. The controller can only check the message text to decide what to do. One day someone changes the text, and the check breaks. Custom exceptions, plus a few clear rules, fix this.

## The idea in plain words

Think of the complaint desk at a railway station. If every complaint is written as "Problem", the staff cannot send it to the right team. So the form has types: "Lost luggage", "Ticket refund", "Cleanliness". Each type goes to its own desk.

- A **custom exception** is a complaint type with its own name, like `OrderNotFoundException`.
- Extra details, like the ticket number, are **properties** on the exception, like `OrderId`.
- The **global exception handler** is the desk that reads the type and sends the right reply: 404, 400, 409 or 500.

A **custom exception** is your own class that inherits from `Exception`. It names one kind of error, so callers can catch it by type instead of reading the message.

## How it works

1. Create a class that inherits from `System.Exception`, or from one of your own base exceptions. End the name with `Exception`.
2. Add the standard constructors: one with no parameters, one with a message, and one with a message and an inner exception. The **inner exception** is the original error you are wrapping.
3. Add read-only properties for useful data, like `OrderId`.
4. Throw it where the rule breaks: `throw new OrderNotFoundException(id);`.
5. Catch it only where you can act on it. In a Web API, that is usually one **global exception handler**. It is code that runs for every unhandled error and turns it into an HTTP response.
6. The handler maps each type to a status code and returns a clear JSON body. For other errors, it logs the details and returns 500 without the stack trace.

```mermaid
flowchart LR
    S[Service throws OrderNotFoundException] --> C[Controller does not catch]
    C --> H[Global exception handler]
    H -->|NotFoundException| R404[404 + ProblemDetails JSON]
    H -->|BusinessRuleException| R409[409 + ProblemDetails JSON]
    H -->|anything else| R500[log full error, return 500 with a trace id]
    R404 --> A[Angular shows the right message]
    R409 --> A
    R500 --> A
```

**ProblemDetails** is a standard JSON shape for API errors, with fields like `type`, `title`, `status` and `detail`.

## Code you would write at work

A custom exception for .NET Framework 4.6.1. The serialization parts are only needed on .NET Framework, for passing exceptions across AppDomain or remoting boundaries:

```csharp
[Serializable]
public class OrderNotFoundException : Exception
{
    public int OrderId { get; }

    public OrderNotFoundException() { }
    public OrderNotFoundException(string message) : base(message) { }
    public OrderNotFoundException(string message, Exception inner) : base(message, inner) { }
    public OrderNotFoundException(int orderId) : base($"Order {orderId} was not found.")
    {
        OrderId = orderId;
    }

    // .NET Framework only. Obsolete from .NET 8, so leave it out in new code.
    protected OrderNotFoundException(SerializationInfo info, StreamingContext context)
        : base(info, context) => OrderId = info.GetInt32(nameof(OrderId));

    public override void GetObjectData(SerializationInfo info, StreamingContext context)
    {
        base.GetObjectData(info, context);
        info.AddValue(nameof(OrderId), OrderId); // save the extra property too
    }
}
```

A small hierarchy for .NET 8 and later. Callers can catch the base type or the exact one:

```csharp
public abstract class AppException(string message) : Exception(message) { } // C# 12 primary constructor

public class NotFoundException(string message) : AppException(message) { }
public class BusinessRuleException(string message) : AppException(message) { }

public sealed class OrderNotFoundException(int orderId)
    : NotFoundException($"Order {orderId} was not found.")
{
    public int OrderId { get; } = orderId;
}
```

One global handler maps the types to HTTP status codes. This uses `IExceptionHandler` from ASP.NET Core 8:

```csharp
public sealed class AppExceptionHandler : IExceptionHandler
{
    public async ValueTask<bool> TryHandleAsync(HttpContext http, Exception ex, CancellationToken ct)
    {
        var status = ex switch
        {
            NotFoundException => StatusCodes.Status404NotFound,
            BusinessRuleException => StatusCodes.Status409Conflict,
            _ => 0
        };
        if (status == 0) return false; // not ours: the default handler logs it and returns 500

        http.Response.StatusCode = status;
        await http.Response.WriteAsJsonAsync(
            new ProblemDetails { Status = status, Title = ex.Message }, ct); // safe, planned message
        return true;
    }
}

// Program.cs
builder.Services.AddProblemDetails();
builder.Services.AddExceptionHandler<AppExceptionHandler>();
// ...
app.UseExceptionHandler();
```

The same idea in ASP.NET Web API 2 on .NET Framework, with an exception filter:

```csharp
public class AppExceptionFilter : ExceptionFilterAttribute
{
    public override void OnException(HttpActionExecutedContext context)
    {
        if (context.Exception is OrderNotFoundException)
            context.Response = context.Request.CreateErrorResponse(
                HttpStatusCode.NotFound, context.Exception.Message);
        // Other exceptions: leave Response empty, so Web API returns 500
    }
}

// WebApiConfig.Register: config.Filters.Add(new AppExceptionFilter());
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: classes | Inherit from `Exception`. Add `[Serializable]` and the serialization constructor if exceptions cross AppDomains or remoting. | "On .NET Framework we added `[Serializable]` and the serialization constructor, as the guidelines said." |
| .NET Framework 4.x: MVC 5 | `HandleErrorAttribute`, `customErrors` in `web.config`, and `Application_Error` in Global.asax. | "In MVC 5, `Application_Error` was our last safety net." |
| .NET Framework 4.x: Web API 2 | `ExceptionFilterAttribute` for mapping types. Web API 2.1 added global `IExceptionLogger` and `IExceptionHandler`. | "We used one exception filter to map our exception types to status codes." |
| ASP.NET Core 1.0 to 6 | `UseExceptionHandler`, developer exception page, or custom middleware with try-catch. | "We wrote one middleware that catches, logs and maps exceptions." |
| ASP.NET Core 7 | `AddProblemDetails()` gives a standard ProblemDetails body for errors. | "Errors now return the standard ProblemDetails JSON." |
| .NET 8 to .NET 10 | `IExceptionHandler` with `AddExceptionHandler<T>()`. The binary serialization constructor and `GetObjectData` on `Exception` are marked obsolete (warning SYSLIB0051). | "Since .NET 8 I implement `IExceptionHandler`, and I no longer add serialization constructors." |

## Interview questions

### Q1. How do you create a custom exception, and when should you?

**Say this first:** I inherit from `Exception` and end the name with `Exception`. I add the three standard constructors and any useful properties, like `OrderId`. I create one only when a caller needs to catch that error by type, or map it to a status code. Otherwise I reuse a built-in type.

<details>
<summary>Deeper answer</summary>

Reuse built-in types when they fit:

| Situation | Built-in type |
| --- | --- |
| A bad argument | `ArgumentException`, `ArgumentNullException`, `ArgumentOutOfRangeException` |
| Object in the wrong state for this call | `InvalidOperationException` |
| Action not allowed by this type | `NotSupportedException` |
| Code not written yet | `NotImplementedException` |

Create your own for business errors: `OrderNotFoundException`, `InsufficientStockException`, `PaymentDeclinedException`. These carry business meaning that built-in types do not.

</details>

**Follow-ups:**
- Which constructors should a custom exception have?
- Should you make it `sealed`? (Yes, if nothing should inherit from it.)

**Avoid saying:** "I create a custom exception for every method." That makes too many types with no real use.

### Q2. Should a custom exception inherit from Exception or ApplicationException?

**Say this first:** From `Exception`. Microsoft first suggested `ApplicationException`, but later said it adds no value. Today the guidance is to inherit from `Exception`, or from a more specific base, like your own `AppException`.

<details>
<summary>Deeper answer</summary>

`ApplicationException` was meant to separate app errors from system errors. In practice, the .NET library itself did not follow that rule, so the split never worked. A base class of your own, like `AppException` or `DomainException`, gives you the useful part: one type to catch for all your business errors.

</details>

**Follow-ups:**
- Why might you add your own base exception class?
- What is `SystemException`? (The base for many runtime exceptions, like `NullReferenceException`.)

**Avoid saying:** "ApplicationException is required for custom exceptions."

### Q3. How do you map exceptions to HTTP status codes in a Web API?

**Say this first:** I do it in one place, not in every controller. In ASP.NET Core 8, I implement `IExceptionHandler` and return ProblemDetails. It gives 404 for not found, 409 or 400 for broken business rules, and 500 for the rest. In Web API 2, I use a global exception filter.

<details>
<summary>Deeper answer</summary>

| Exception type | Status | Why |
| --- | --- | --- |
| `NotFoundException` | 404 Not Found | the resource does not exist |
| Validation error | 400 Bad Request | the client sent bad data |
| `BusinessRuleException` | 409 Conflict or 422 Unprocessable Entity | the request is valid but breaks a rule |
| your `ForbiddenException` | 403 Forbidden | the user may not do this |
| anything else | 500 Internal Server Error | a real bug or an outage |

Input validation usually does not need exceptions. `[ApiController]` returns 400 with details when the model is not valid. On the Angular side, an `HttpInterceptor` reads the status and the ProblemDetails `title` to show the right message.

</details>

**Follow-ups:**
- What is ProblemDetails? (A standard JSON format for API errors, defined in RFC 9457, which replaced RFC 7807.)
- How do you avoid leaking a stack trace to the client?

**Avoid saying:** "We catch exceptions in every controller action." That repeats code and misses some errors.

### Q4. What are the best practices for exception handling?

**Say this first:** Catch only what you can handle, and let the rest go up to one global handler. Keep the original error with `throw;` or as an inner exception. Log once, with the full exception. Never show stack traces to users. Check arguments early and fail fast.

<details>
<summary>Deeper answer</summary>

A checklist:

1. Validate inputs at the start of public methods. Use `ArgumentNullException.ThrowIfNull(x)` on .NET 6 and later.
2. Throw the most specific type that fits.
3. Write messages that help: what failed, and the key value. "Order 1042 was not found", not "Error".
4. Do not put passwords, card numbers or personal data in messages. Messages end up in logs.
5. Wrap low-level errors with context: `throw new ImportFailedException($"Row {row} failed", ex);`.
6. Do not use exceptions for normal flow. Use `TryParse` or a result object.
7. Do not throw from `finally`, `Dispose`, `ToString` or `GetHashCode`.
8. Log with a **correlation id**, which is an id that ties all logs of one request together. Return that id to the client, so support can find the logs in Application Insights.

</details>

**Follow-ups:**
- What is "fail fast"?
- What is the difference between logging and handling an exception?

**Avoid saying:** "Wrap every method body in try-catch." That hides bugs.

### Q5. Why does throwing `new Exception("...")` cause problems?

**Say this first:** A plain `Exception` has no meaning in its type. Callers must read the message text to know what happened, and that breaks when the text changes. Callers who want to catch it must write `catch (Exception)`, which also catches real bugs. A specific type fixes both problems.

<details>
<summary>Deeper answer</summary>

```csharp
// Hard to handle
throw new Exception("Stock not available");
// caller: catch (Exception ex) when (ex.Message.Contains("Stock")) { ... } -> fragile

// Clear
throw new InsufficientStockException(productId, requested, available);
// caller: catch (InsufficientStockException ex) { ShowStockMessage(ex.Available); }
```

Code analysis rules warn about throwing `Exception` or `SystemException` directly.

</details>

**Follow-ups:**
- What extra properties would you put on `InsufficientStockException`?

**Avoid saying:** "The message is enough, we can parse it."

### Q6. Do you still need `[Serializable]` and the serialization constructor?

**Say this first:** On .NET Framework, the old guidelines said yes, so exceptions could cross AppDomain or remoting boundaries. In .NET Core and .NET 5 and later, those features are gone or rare. From .NET 8, the serialization constructor and `GetObjectData` on `Exception` are obsolete, so I leave them out in new code.

<details>
<summary>Deeper answer</summary>

When you move a .NET Framework project to .NET 8, the old serialization code gives warning SYSLIB0051. You can remove it, unless something still uses binary serialization. `BinaryFormatter` itself is unsafe, and newer .NET versions turn it off. If you need to send error details across services, send a ProblemDetails JSON body or a message with an error code. Do not send the exception object.

</details>

**Follow-ups:**
- Why is `BinaryFormatter` unsafe? (It can run attacker code when it reads untrusted data.)
- How do you pass error details from one microservice to another?

**Avoid saying:** "Every custom exception must have `[Serializable]`." That was a .NET Framework rule.

### Q7. Exceptions or a Result pattern for business errors?

**Say this first:** Both are valid, and teams choose one style. Exceptions keep the main code clean and work well with a global handler. A Result object makes expected failures visible in the method signature and costs less. I use Result for expected outcomes, like "coupon not valid", and exceptions for things that should not happen.

<details>
<summary>Deeper answer</summary>

```csharp
public sealed record Result<T>(bool IsSuccess, T? Value, string? Error)
{
    public static Result<T> Ok(T value) => new(true, value, null);
    public static Result<T> Fail(string error) => new(false, default, error);
}

public Result<decimal> ApplyCoupon(string code) =>
    code == "DIWALI10" ? Result<decimal>.Ok(10m) : Result<decimal>.Fail("Coupon is not valid");
```

| | Exceptions | Result object |
| --- | --- | --- |
| Visible in the signature | no | yes |
| Cost | high when thrown | low |
| Easy to forget to handle | no, it crashes | yes, if you ignore `IsSuccess` |
| Good for | broken rules, outages, bugs | expected business outcomes |

</details>

**Follow-ups:**
- Which style did your last project use, and why?
- How do you return a Result from a controller?

**Avoid saying:** "Exceptions are always wrong for business errors." It is a design choice with trade-offs.

### Q8. How do you handle exceptions in background jobs and queues?

**Say this first:** A background loop must catch exceptions for each item, log them, and keep going. Otherwise one bad message stops the whole worker. In Azure Service Bus, a message that fails a few times goes to the **dead-letter queue**. That is a side queue for messages that keep failing.

<details>
<summary>Deeper answer</summary>

```csharp
// .NET 6+ BackgroundService
protected override async Task ExecuteAsync(CancellationToken stoppingToken)
{
    while (!stoppingToken.IsCancellationRequested)
    {
        try { await ProcessNextBatchAsync(stoppingToken); }
        catch (OperationCanceledException) when (stoppingToken.IsCancellationRequested) { break; }
        catch (Exception ex) { _logger.LogError(ex, "Batch failed"); } // log and keep running
        await Task.Delay(TimeSpan.FromSeconds(30), stoppingToken);
    }
}
```

Since .NET 6, an unhandled exception in a `BackgroundService` stops the host by default. The catch above prevents that.

</details>

**Follow-ups:**
- What is a poison message?
- How do you retry with a delay? (A retry policy, for example with the Polly library.)

**Avoid saying:** "Background errors do not matter because no user sees them." Lost orders and missed emails are real damage.

## Mistakes in real projects

1. **Returning 500 for business errors.** The UI cannot show a useful message, and alerts fire for normal cases. Fix: map your exception types to 404, 400 or 409 in one global handler.
2. **Sending the stack trace to the client.** Attackers learn your code and libraries. Fix: return ProblemDetails with a safe message and a trace id. Keep details in the logs.
3. **Custom exceptions with no data.** `StockException` with only a message forces callers to parse text. Fix: add properties like `ProductId` and `Available`.
4. **Personal data in exception messages.** Emails, phone numbers or card numbers end up in Application Insights. Fix: log ids, not personal values.
5. **Too many exception types.** Fifty types that nobody catches separately. Fix: a small hierarchy, such as `NotFoundException`, `BusinessRuleException`, `ConflictException`.

## Compare with

| | Custom exception | Built-in exception | Result object |
| --- | --- | --- | --- |
| Meaning | your business error | a general error kind | an expected outcome |
| Example | `OrderNotFoundException` | `ArgumentNullException` | `Result<Order>.Fail("Not found")` |
| How the caller handles it | `catch` by type, or a global handler | usually a bug fix, not a catch | check `IsSuccess` |
| Cost | high when thrown | high when thrown | low |

Related pages: [Exceptions: try, catch, finally](exceptions-try-catch-finally-throw-vs-throw-ex.md) and [Dependency injection](../05-aspnet-core/dependency-injection.md).

## Where I used this

- Which custom exceptions did your project have? How were they mapped to HTTP status codes?
- How did your Angular app show API errors? Did it read a ProblemDetails body in an interceptor?
- Did you move error handling from Web API 2 filters to ASP.NET Core middleware or `IExceptionHandler`?
- Did you ever find personal data or a stack trace in an API response or a log? What did you change?

## Remember this

- Inherit from `Exception`, end the name with `Exception`, add three constructors and useful properties.
- Create custom exceptions only when someone will catch or map them by type.
- Map types to status codes in one global handler. Return ProblemDetails, never a stack trace.
- `[Serializable]` and the serialization constructor are for .NET Framework. Obsolete from .NET 8.
- Log once, with the full exception and a correlation id.
