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

### Why the changes matter

**Set-based updates.** The old way loads every row, changes it, then saves. The new way sends one statement.

```csharp
// Before EF Core 7
var old = await db.Sessions.Where(s => s.ExpiresOn < now).ToListAsync();
db.Sessions.RemoveRange(old);
await db.SaveChangesAsync();          // many DELETE statements

// EF Core 7
await db.Sessions.Where(s => s.ExpiresOn < now).ExecuteDeleteAsync(); // one DELETE
```

**JSON columns.** You can keep a small object graph inside one column and still query it.

```csharp
// EF Core 7: Address is stored as JSON in the Customers table
modelBuilder.Entity<Customer>().OwnsOne(c => c.Address, a => a.ToJson());
```

**Route groups** set a shared prefix and shared rules once.

```csharp
var orders = app.MapGroup("/api/orders").RequireAuthorization();
orders.MapGet("/", ListOrders);
orders.MapGet("/{id:int}", GetOrder);
```

**Raw string literals** make JSON in tests easy to read.

```csharp
var body = """
    { "name": "Asha", "city": "Pune" }
    """;
```

### Upgrade and breaking-change points

- `Microsoft.Data.SqlClient` in EF Core 7 encrypts connections by default. A server without a trusted certificate then fails to connect.
- Fix the certificate. Use `TrustServerCertificate=True` only on a developer machine.
- Containers and SDK behaviour changed in small ways, so read the .NET 7 compatibility list.
- .NET 7 is out of support, so target .NET 10 now.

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

### Q4. When is `ExecuteUpdate` the wrong choice?

**Say this first:** When rules live in the entity or in `SaveChanges` hooks. `ExecuteUpdate` skips them.

<details>
<summary>Deeper answer</summary>

Audit columns set in an interceptor on save are not written. Concurrency tokens are not checked for you. Add the condition in the `Where` yourself.

</details>

**Follow-ups:**
- How would you keep an audit trail?

### Q5. What is output caching?

**Say this first:** The server keeps a full response and returns it again without running the endpoint. It saves database work.

<details>
<summary>Deeper answer</summary>

```csharp
builder.Services.AddOutputCache();
app.UseOutputCache();
app.MapGet("/products", GetProducts)
   .CacheOutput(p => p.Expire(TimeSpan.FromMinutes(1)));
```

Do not cache a response that differs per user, unless the cache key includes the user.

</details>

**Follow-ups:**
- How is it different from response caching headers?

**Avoid saying:** "Cache everything." Private data can leak to other users.

### Q6. What is an endpoint filter?

**Say this first:** It runs code before and after a minimal API handler. It is like an action filter in MVC.

<details>
<summary>Deeper answer</summary>

Use it for validation or logging on a route or a group. Middleware runs for all requests. A filter sees the handler arguments.

</details>

**Follow-ups:**
- In what order do several filters run?

### Q7. A connection stopped working after an EF Core 7 upgrade. Why?

**Say this first:** Encryption is on by default. The client now checks the server certificate.

<details>
<summary>Deeper answer</summary>

Install a certificate that the client trusts. Do not switch encryption off in production as a quick fix.

</details>

**Follow-ups:**
- Where do you keep the connection string?

## Common mistakes

- Mixing `ExecuteUpdate` with tracked entities, then saving old values over new ones.
- Adding `TrustServerCertificate=True` to the production connection string.
- Caching signed-in pages with a key that ignores the user.
- Calling .NET 7 an LTS release.
- Assuming the built-in rate limiter is shared across servers. It counts per server.

### Q8. What does Native AOT give and what does it cost?

**Say this first:** It gives fast start-up and a smaller memory footprint. It costs you some dynamic features, such as free use of reflection.

<details>
<summary>Deeper answer</summary>

In .NET 7 it was mainly for console apps. .NET 8 extended it to some ASP.NET Core APIs. Check that each library supports it before you choose it.

</details>

**Follow-ups:**
- What is the JIT, and what is different here?

## Remember this

- November 2022, STS, ended May 2024.
- `ExecuteUpdate` and `ExecuteDelete`.
- Rate limiting and output caching.
- C# 11: `required` and raw strings.
