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

## Remember this

- November 2023, LTS, ended November 10, 2026.
- Keyed services and `IExceptionHandler`.
- C# 12: primary constructors and collection expressions.
- Move to .NET 10.
