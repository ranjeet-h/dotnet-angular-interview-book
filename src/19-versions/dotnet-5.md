# .NET 5

> Type: Guide · Checked on: 2026-12-22

## In one line

.NET 5 joined the .NET Core line into one product called ".NET".

## Release facts

| Item | Value |
| --- | --- |
| Released | November 10, 2020 |
| Support type | STS |
| End of support | May 10, 2022 |
| C# version | C# 9 |

## What changed that matters

- **One name.** After .NET Core 3.1 came .NET 5. The number 4 was skipped to avoid mix-ups with Framework 4.x.
- **Target name** is `net5.0`.
- **C# 9:** records, `init` setters, top-level statements, better pattern matching.
- **EF Core 5:** many-to-many without a join class, filtered `Include`, split queries.
- **ASP.NET Core 5:** Swagger is on in the Web API template.
- **Single file publish** got much better.

```csharp
// C# 9: a record gives value equality and a short syntax
public record Money(decimal Amount, string Currency);
```

### Why the changes matter

**One product.** Before .NET 5, teams had to choose between Framework, Core and Xamarin. From .NET 5, new server and desktop work has one clear path.

**Records.** A data class used to need a constructor, `Equals`, `GetHashCode` and `ToString`. A record writes them for you.

```csharp
// Before C# 9: many lines just to hold two values
public class Money
{
    public Money(decimal amount, string currency) { Amount = amount; Currency = currency; }
    public decimal Amount { get; }
    public string Currency { get; }
    // plus Equals and GetHashCode by hand
}

// C# 9: the same idea in one line
public record Price(decimal Amount, string Currency);
```

**Split queries.** Loading two collections with one SQL join repeats rows many times. A split query sends one SQL statement per collection.

```csharp
// EF Core 5: avoids a huge joined result
var orders = await db.Orders
    .Include(o => o.Lines)
    .Include(o => o.Payments)
    .AsSplitQuery()          // several smaller SELECTs
    .ToListAsync();
```

**Top-level statements** remove the `class Program` and `Main` wrapper in small programs.

### Upgrade and breaking-change points

- Change `netcoreapp3.1` to `net5.0` in the project file, then update packages together.
- `net5.0-windows` is needed for Windows Forms and WPF.
- .NET 5 uses ICU for culture work on Windows too. String searches can behave differently.
- `BinaryFormatter` methods were marked obsolete for new web apps.
- Code that needs Web Forms or WCF hosting still cannot move as it is.

```xml
<!-- project file: one line decides the target -->
<PropertyGroup>
  <TargetFramework>net5.0</TargetFramework>
</PropertyGroup>
```

## What interviewers ask

### Q1. Why is there no .NET Core 4?

**Say this first:** Microsoft skipped 4 to avoid confusion with .NET Framework 4.x. .NET 5 is the next step after .NET Core 3.1.

<details>
<summary>Deeper answer</summary>

.NET 5 did not replace the Framework. Framework 4.8 still exists for old apps. New work moved to .NET.

</details>

**Follow-ups:**
- Can a .NET 5 app use a Framework library?

### Q2. What is a record?

**Say this first:** A record is a type made for data. Two records with the same values are equal.

<details>
<summary>Deeper answer</summary>

By default a record is a reference type. You can copy it with `with`, like `money with { Amount = 10 }`.

</details>

**Avoid saying:** "A record can never change." It can, if you write setters.

### Q3. Should a team still run .NET 5?

**Say this first:** No. Support ended in May 2022. I would move to an LTS release such as .NET 10.

<details>
<summary>Deeper answer</summary>

Move in steps if needed. Read the breaking changes for each version and run your tests after each step.

</details>

### Q4. What is a split query, and when does it hurt?

**Say this first:** It loads each included collection with its own SQL query. It avoids repeated rows. The cost is more round trips.

<details>
<summary>Deeper answer</summary>

Data can change between the queries. Use a transaction if the parts must match. With one small collection, a single query is often better.

</details>

**Follow-ups:**
- What is a cartesian explosion?

**Avoid saying:** "Split queries are always faster." Measure both on real data.

### Q5. Why did string comparison change for some apps in .NET 5?

**Say this first:** .NET 5 moved Windows to the ICU library for culture rules. Some culture-aware searches then gave different results.

<details>
<summary>Deeper answer</summary>

The safe habit is to say what you mean.

```csharp
// Ordinal compares raw characters, the same on every machine
var found = line.IndexOf("\n", StringComparison.Ordinal);
```

</details>

**Follow-ups:**
- When do you want culture-aware comparison?

### Q6. What was new in Entity Framework Core 5?

**Say this first:** Many-to-many without a join class, filtered `Include` and split queries. These removed common workarounds.

<details>
<summary>Deeper answer</summary>

```csharp
// Filtered Include: load only open orders
db.Customers.Include(c => c.Orders.Where(o => !o.IsClosed));
```

You still add a join class when the link has its own data, such as a date.

</details>

**Follow-ups:**
- How do you see the SQL that is sent?

### Q7. Can a .NET 5 app share code with a .NET Framework app?

**Say this first:** Yes, through a library that targets `netstandard2.0`, or that lists both targets.

<details>
<summary>Deeper answer</summary>

.NET 5 can use a `netstandard2.0` library. The Framework can use it too. A `net5.0` library cannot be used by the Framework. See [multi-targeting](../04-moving-to-modern-dotnet/dotnet-standard-and-multi-targeting.md).

</details>

**Follow-ups:**
- How do you write code that differs per target?

## Common mistakes

- Saying .NET 5 is the next .NET Framework. It follows .NET Core.
- Calling .NET 5 an LTS release. It was not.
- Comparing text without a `StringComparison` value, then blaming the runtime.
- Using a record as an EF Core entity without thinking about value equality.
- Jumping several versions without reading each list of breaking changes.

### Q8. You still have a .NET 5 service. Plan the upgrade.

**Say this first:** I move it to .NET 10. I update the target and packages, then work through warnings and tests.

<details>
<summary>Deeper answer</summary>

1. Check that the hosting platform and pipeline support .NET 10.
2. Read the breaking changes for .NET 6 through 10.
3. Replace removed or obsolete APIs, such as `WebRequest`.
4. Compare query results and response JSON before and after.
5. Release to staging, watch logs, then release to production.

</details>

**Follow-ups:**
- Why not go one version at a time in production?

## Remember this

- November 2020, STS, ended May 2022.
- One ".NET" after .NET Core 3.1.
- C# 9 brought records.
- EF Core 5 added many-to-many and split queries.
