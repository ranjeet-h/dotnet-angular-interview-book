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

## Remember this

- November 2020, STS, ended May 2022.
- One ".NET" after .NET Core 3.1.
- C# 9 brought records.
- EF Core 5 added many-to-many and split queries.
