# C# 11 and later

> Type: Guide · Checked on: 2026-12-22

## In one line

C# 11 to 15 cut boilerplate and added union types, the biggest recent change.

## Release facts

| C# | With | Main additions |
| --- | --- | --- |
| 11 | .NET 7 | `required`, raw string literals, list patterns, generic math |
| 12 | .NET 8 | Primary constructors, collection expressions |
| 13 | .NET 9 | `params` collections, `Lock`, partial properties |
| 14 | .NET 10 | Extension members, `field`, null-conditional assignment |
| 15 | .NET 11 | Union types, closed classes, extension indexers, labeled `break` |

## What changed that matters

```csharp
// C# 11: the caller must set Email
public class User { public required string Email { get; init; } }

// C# 12: primary constructor and collection expression
public class OrderService(IOrderRepository repo)
{
    private readonly string[] _states = ["New", "Paid"];
}

// C# 14: assign only when customer is not null
customer?.Name = "Asha";
```

These need the matching .NET version. .NET Framework projects stay on 7.3 by default.

## What interviewers ask

### Q1. What does `required` do?

**Say this first:** It forces the caller to set the property when creating the object. The compiler gives an error if not.

<details>
<summary>Deeper answer</summary>

It is a compile-time rule. It does not check that the value makes sense.

</details>

**Follow-ups:**
- How is it different from a constructor parameter?

### Q2. What is a primary constructor?

**Say this first:** You write the parameters next to the class name, and the whole class can use them.

<details>
<summary>Deeper answer</summary>

In a normal class they are not properties. They are not read-only either, so assign to a `readonly` field if that matters.

</details>

**Avoid saying:** "They become public properties." That is true for records only.

### Q3. Which newer feature would help your team most?

**Say this first:** Pick one and tie it to a real bug. For example, `required` stops half-filled objects.

<details>
<summary>Deeper answer</summary>

Say what it replaces and what it would cost to adopt.

</details>

## Remember this

- 11: `required` and raw strings.
- 12: primary constructors.
- 14: extension members and `field`.
- 15: unions.
