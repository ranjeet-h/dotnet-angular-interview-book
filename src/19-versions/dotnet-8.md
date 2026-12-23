# .NET 8

> Type: Guide · Checked on: 2026-12-22

## In one line

.NET 8 was a popular LTS release that many companies still run, though its support has now ended.

## Release facts

| Item | Value |
| --- | --- |
| Released | November 14, 2023 |
| Support type | LTS |
| End of support | November 10, 2026 |
| C# version | C# 12 |

## What changed that matters

- **C# 12:** primary constructors for classes, collection expressions like `[1, 2, 3]`.
- **Keyed services** in dependency injection: register several implementations by a key.
- **`IExceptionHandler`** for central error handling.
- **`TimeProvider`** so you can fake time in tests.
- **Frozen collections** for data that is read often and never changed.
- **Blazor Web App** can mix server and browser rendering.
- **EF Core 8:** complex types and better JSON column support.

```csharp
// .NET 8: two senders, picked by key
builder.Services.AddKeyedScoped<ISender, EmailSender>("email");
builder.Services.AddKeyedScoped<ISender, SmsSender>("sms");

public class Alerts([FromKeyedServices("sms")] ISender sender) { }
```

### Why the changes matter

**Central error handling** gives every error the same shape.

```csharp
// .NET 8
public sealed class ApiErrors(ILogger<ApiErrors> log) : IExceptionHandler
{
    public async ValueTask<bool> TryHandleAsync(
        HttpContext http, Exception ex, CancellationToken ct)
    {
        log.LogError(ex, "Unhandled error");   // full detail stays on the server
        http.Response.StatusCode = 500;
        await http.Response.WriteAsJsonAsync(new { title = "Something went wrong" }, ct);
        return true;
    }
}

builder.Services.AddExceptionHandler<ApiErrors>();
builder.Services.AddProblemDetails();
app.UseExceptionHandler();
```

**`TimeProvider`** removes hidden calls to the system clock, so date rules can be tested.

```csharp
public class OfferService(TimeProvider clock)
{
    public bool IsOpen(Offer o) => clock.GetUtcNow() < o.EndsAt;
}
```

**Collection expressions** give one syntax for many collection types.

```csharp
int[] first = [1, 2];
List<int> all = [.. first, 3, 4];   // .. spreads another collection
```

**Primitive collections** in EF Core 8 let a `List<string>` property be stored as JSON and queried.

### Upgrade and breaking-change points

- Default container images listen on port 8080, not 80. Update probes and port mappings.
- The container images also offer a non-root user.
- EF Core 8 translates `Contains` on a list with `OPENJSON`. It fails on very old compatibility levels.
- `BinaryFormatter` is disabled for more project types.
- Support ended on November 10, 2026.

## What interviewers ask

### Q1. What are keyed services?

**Say this first:** They let you register more than one implementation of an interface and choose one by name.

<details>
<summary>Deeper answer</summary>

Before .NET 8, teams used a factory or a dictionary. Keys remove that extra code. Do not turn the container into a service locator.

</details>

**Follow-ups:**
- How did you solve this before?

### Q2. What does `IExceptionHandler` do?

**Say this first:** It is one place to turn exceptions into clean API responses. You register it and add the exception handler middleware.

<details>
<summary>Deeper answer</summary>

Return a `ProblemDetails` response. Log the full error on the server. Never send stack traces to the client.

</details>

### Q3. Your app is on .NET 8. What now?

**Say this first:** Support ended on November 10, 2026. I would plan the move to .NET 10, which is LTS.

<details>
<summary>Deeper answer</summary>

Read the breaking changes for .NET 9 and 10. Update packages, run tests, then deploy to staging.

</details>

**Avoid saying:** "It works, so we can leave it." It no longer gets security fixes.

### Q4. Why did my container stop answering after moving to .NET 8?

**Say this first:** The default port changed from 80 to 8080. The platform was still calling port 80.

<details>
<summary>Deeper answer</summary>

Change the port in the platform settings, or set `ASPNETCORE_HTTP_PORTS`. Also check health probes in Azure.

</details>

**Follow-ups:**
- Why is a non-root container user safer?

### Q5. What is a primary constructor on a class?

**Say this first:** The parameters sit next to the class name. It removes the field and constructor lines in most services.

<details>
<summary>Deeper answer</summary>

The parameters are captured, not read-only. Copy one into a `readonly` field if no code should change it.

</details>

**Follow-ups:**
- How is this different from a record?

### Q6. EF Core 8 broke a `Contains` query on an old database. What happened?

**Say this first:** EF Core 8 uses `OPENJSON` for a list of values. That needs compatibility level 130 or higher.

<details>
<summary>Deeper answer</summary>

Raise the database level after testing. Or tell EF the real level with `UseCompatibilityLevel`, so it writes older SQL.

</details>

**Follow-ups:**
- How do you check the level of a database?

### Q7. What are frozen collections?

**Say this first:** `FrozenDictionary` and `FrozenSet` are built once and then only read. Reads are very fast.

<details>
<summary>Deeper answer</summary>

Building them costs more. Use them for lookup data loaded at start-up, such as country codes.

</details>

**Avoid saying:** "Use them in place of every dictionary." They suit read-heavy data only.

## Common mistakes

- Sending the exception message to the client from the error handler.
- Using `DateTime.UtcNow` inside rules you want to unit test.
- Forgetting the port change in Docker and Azure settings.
- Using keyed services where one clear interface would be enough.
- Saying .NET 8 is still supported. It is not.

### Q8. How would you test code that depends on today's date?

**Say this first:** I inject `TimeProvider`. In tests I pass a fake one with a fixed time.

<details>
<summary>Deeper answer</summary>

```csharp
// package: Microsoft.Extensions.TimeProvider.Testing
var clock = new FakeTimeProvider(new DateTimeOffset(2026, 3, 31, 23, 59, 0, TimeSpan.Zero));
var service = new OfferService(clock);
clock.Advance(TimeSpan.FromMinutes(2));   // now it is April
```

Before this, teams wrote their own `IClock` interface. That still works.

</details>

**Follow-ups:**
- What date bugs have you seen at month end?

## Remember this

- November 2023, LTS, ended November 10, 2026.
- Keyed services and `IExceptionHandler`.
- C# 12: primary constructors and collection expressions.
- Move to .NET 10.
