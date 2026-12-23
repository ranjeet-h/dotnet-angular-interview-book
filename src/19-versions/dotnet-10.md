# .NET 10

> Type: Guide · Checked on: 2026-12-22

## In one line

.NET 10 is the current LTS release, and it is the safe target for new work.

## Release facts

| Item | Value |
| --- | --- |
| Released | November 11, 2025 |
| Support type | LTS |
| End of support | November 14, 2028 |
| C# version | C# 14 |

## What changed that matters

- **C# 14:** extension members, the `field` keyword, null-conditional assignment like `order?.Note = "x";`.
- **File-based apps:** run one file with `dotnet run app.cs`, with no project file.
- **ASP.NET Core 10:** built-in validation for minimal APIs, passkey support in Identity, server-sent events.
- **EF Core 10:** `LeftJoin` and `RightJoin`, named query filters, SQL Server 2025 vector and JSON types.

```csharp
// C# 14: the field keyword, no hand-written backing field
public string Name
{
    get;
    set => field = value.Trim();
}
```

```csharp
// EF Core 10: two filters you can turn off one at a time
modelBuilder.Entity<Order>()
    .HasQueryFilter("SoftDelete", o => !o.IsDeleted)
    .HasQueryFilter("Tenant", o => o.TenantId == _tenantId);
```

### Why the changes matter

**Null-conditional assignment** removes small `if` blocks.

```csharp
// Before C# 14
if (order != null) { order.Note = note; }

// C# 14: the right side runs only when order is not null
order?.Note = note;
```

**Built-in validation** means a minimal API can return 400 without a helper library.

```csharp
// .NET 10
builder.Services.AddValidation();

app.MapPost("/users", (CreateUser request) => Results.Ok());

public record CreateUser([Required] string Name, [EmailAddress] string Email);
```

**`LeftJoin`** replaces the hard `GroupJoin`, `SelectMany`, `DefaultIfEmpty` pattern.

```csharp
// .NET 10 LINQ, translated by EF Core 10
var rows = db.Orders.LeftJoin(db.Payments,
    o => o.Id,
    p => p.OrderId,
    (o, p) => new { o.Id, Paid = p == null ? 0 : p.Amount });
```

### Upgrade and breaking-change points

- EF Core 10 needs .NET 10. It does not run on .NET Framework.
- EF Core 10 writes parameter lists for `Contains` differently. Check plans for heavy queries.
- When EF targets a database level of 170, JSON columns can use the native `json` type. Review the migration before you run it.
- Cookie sign-in no longer redirects API endpoints to the login page. They get 401 or 403.
- Tooling must be new enough: update the SDK, the IDE and the pipeline agent.

## What interviewers ask

### Q1. Why pick .NET 10 over .NET 11?

**Say this first:** .NET 10 is LTS. Both end on the same day in November 2028, but many teams prefer the LTS line.

<details>
<summary>Deeper answer</summary>

Choose .NET 11 if you need one of its features. Plan your next upgrade either way.

</details>

**Follow-ups:**
- What is the difference between LTS and STS?

### Q2. What are extension members?

**Say this first:** C# 14 lets an `extension` block add methods and properties to a type you do not own.

<details>
<summary>Deeper answer</summary>

```csharp
public static class TextExtensions
{
    extension(string text)
    {
        public bool IsBlank => string.IsNullOrWhiteSpace(text);
    }
}
```

</details>

**Avoid saying:** "They change the original class." They do not.

### Q3. What are named query filters for?

**Say this first:** Before, an entity had one global filter. Now it can have several, and a query can switch off one by name.

<details>
<summary>Deeper answer</summary>

Use `IgnoreQueryFilters(["SoftDelete"])` to keep the tenant filter while showing deleted rows.

</details>

### Q4. What is a file-based app?

**Say this first:** A single `.cs` file that you run with `dotnet run`. It needs no project file.

<details>
<summary>Deeper answer</summary>

```csharp
#:package Dapper@2.1.66
Console.WriteLine("Quick data fix script");
```

It suits small scripts and learning. A real service should still be a project.

</details>

**Follow-ups:**
- When would you turn it into a project?

### Q5. How do you write a left join in LINQ now?

**Say this first:** In .NET 10 there is a `LeftJoin` method. Older versions use `GroupJoin` with `DefaultIfEmpty`.

<details>
<summary>Deeper answer</summary>

Show both, because many code bases are older. The right side can be null, so check it in the result.

</details>

**Follow-ups:**
- What SQL does it produce?

### Q6. What does the `field` keyword give you?

**Say this first:** You can add logic to one accessor and keep the compiler-made backing field.

<details>
<summary>Deeper answer</summary>

Before, you had to declare a private field and write both accessors. A class that already has a member named `field` needs `@field` or `this.field`.

</details>

**Follow-ups:**
- Where would you not put logic in a setter?

### Q7. What is passkey support in Identity?

**Say this first:** Users sign in with a device key, such as a fingerprint unlock, in place of a password.

<details>
<summary>Deeper answer</summary>

It follows the WebAuthn standard. The server stores a public key, not a secret. See [password hashing and Identity](../13-security/password-hashing-and-identity.md).

</details>

**Avoid saying:** "The server stores the fingerprint." It never receives it.

### Q8. What would make you delay a move to .NET 10?

**Say this first:** A key library that does not support it, or a server we cannot update. I would set a date to remove that block.

<details>
<summary>Deeper answer</summary>

Check third-party packages first. Then check hosting, the build agent and monitoring tools. Waiting past a support end date needs a written risk.

</details>

**Follow-ups:**
- Who decides to accept that risk?

## Common mistakes

- Writing `order?.Total = Calculate();` and forgetting that `Calculate` is skipped when `order` is null.
- Adding `AddValidation()` and assuming it covers business rules. It checks shape only.
- Upgrading the app but keeping an old SDK in Azure DevOps.
- Running a new migration without reading what column types changed.
- Calling .NET 10 an STS release.

## Remember this

- November 2025, LTS, ends November 14, 2028.
- C# 14: extension members and `field`.
- `dotnet run app.cs`.
- EF Core 10: `LeftJoin` and named filters.
