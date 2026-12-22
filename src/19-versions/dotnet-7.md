# .NET 7

> Type: Guide · Checked on: 2026-12-22

## In one line

.NET 7 was a short support release with speed work and useful web and data features.

## Release facts

| Item | Value |
| --- | --- |
| Released | November 8, 2022 |
| Support type | STS |
| End of support | May 14, 2024 |
| C# version | C# 11 |

## What changed that matters

- **C# 11:** raw string literals, `required` members, list patterns.
- **ASP.NET Core 7:** rate limiting, output caching, route groups, endpoint filters.
- **EF Core 7:** `ExecuteUpdate` and `ExecuteDelete`, JSON columns.
- **Native AOT** for console apps. AOT means compiling to native code before the app runs.

```csharp
// EF Core 7: one UPDATE statement, no entities loaded
await db.Orders
    .Where(o => o.Status == "New")
    .ExecuteUpdateAsync(s => s.SetProperty(o => o.Status, "Queued"));
```

## What interviewers ask

### Q1. What do `ExecuteUpdate` and `ExecuteDelete` solve?

**Say this first:** Before, EF loaded rows into memory and saved them one by one. These methods send one SQL statement.

<details>
<summary>Deeper answer</summary>

They skip change tracking and run at once, without `SaveChanges`. Objects already in memory are not updated. Use a transaction when you need several steps together.

</details>

**Follow-ups:**
- What happens to tracked entities?

### Q2. What is rate limiting?

**Say this first:** It caps how many requests a caller can send in a time window. It protects the API from overload and abuse.

<details>
<summary>Deeper answer</summary>

.NET 7 added middleware with fixed window, sliding window, token bucket and concurrency limiters. When the limit is hit, return status 429.

</details>

**Avoid saying:** "It stops all attacks." It is one layer only.

### Q3. Why would a team skip .NET 7?

**Say this first:** It was STS with a short life. Many teams move from one LTS to the next.

<details>
<summary>Deeper answer</summary>

Then they get the .NET 7 features when they move to .NET 8.

</details>

## Remember this

- November 2022, STS, ended May 2024.
- `ExecuteUpdate` and `ExecuteDelete`.
- Rate limiting and output caching.
- C# 11: `required` and raw strings.
