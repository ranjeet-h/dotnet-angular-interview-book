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

## Remember this

- November 2025, LTS, ends November 14, 2028.
- C# 14: extension members and `field`.
- `dotnet run app.cs`.
- EF Core 10: `LeftJoin` and named filters.
