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

### More examples by version

**C# 11 list patterns** check the shape of a list.

```csharp
var kind = parts switch
{
    [] => "empty",
    ["GET", var path] => $"read {path}",
    ["DELETE", ..] => "delete",
    _ => "other",
};
```

**C# 11 raw strings** keep SQL and JSON readable.

```csharp
var sql = """
    SELECT Id, Name
    FROM Customers
    WHERE City = @city
    """;
```

**C# 12 type alias** gives a short name to a long type.

```csharp
using OrderRow = (int Id, decimal Total);
```

**C# 13 `params` collections** avoid building an array for each call.

```csharp
public static int Sum(params ReadOnlySpan<int> values)
{
    var total = 0;
    foreach (var v in values) total += v;
    return total;
}
```

**C# 14 extension members** add properties, not only methods.

```csharp
public static class OrderExtensions
{
    extension(Order order)
    {
        public bool IsLarge => order.Total > 100000;
    }
}
```

**C# 15 closed classes** let the compiler check a `switch` over a class family.

```csharp
public closed record class Payment;
public record class Card(string Last4) : Payment;
public record class Upi(string Id) : Payment;
```

### Adopting new features safely

- Upgrade the target framework first. The language version follows it.
- Agree a few rules in `.editorconfig`, so the code stays consistent.
- Change old code only when you already touch it.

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

### Q4. What is a list pattern?

**Say this first:** It matches a list or array by its length and items. `..` means any number of items.

<details>
<summary>Deeper answer</summary>

It suits parsing commands or route parts. For long rules, normal code is often easier to read.

</details>

**Follow-ups:**
- What does `[_, .. var rest]` give you?

### Q5. What is a partial property?

**Say this first:** C# 13 lets one file declare a property and another file implement it. Source generators use this.

<details>
<summary>Deeper answer</summary>

A source generator writes code at build time. You write the declaration, and the tool writes the body, for example change notification.

</details>

**Follow-ups:**
- Name a source generator you have used.

### Q6. How are a union and a closed class different?

**Say this first:** A union lists unrelated types. A closed class limits who can inherit from one base class.

<details>
<summary>Deeper answer</summary>

Both let the compiler check that a `switch` covers all cases. Pick a closed class when the cases share data or behaviour.

</details>

**Follow-ups:**
- Which would you use for an API result?

### Q7. What are static abstract members used for?

**Say this first:** C# 11 lets an interface require static members. This powers generic math.

<details>
<summary>Deeper answer</summary>

```csharp
// needs: using System.Numerics;
T Total<T>(T[] items) where T : INumber<T>
{
    var sum = T.Zero;
    foreach (var item in items) sum += item;
    return sum;
}
```

</details>

**Follow-ups:**
- Would you need this in business code?

### Q8. Can you use these features on .NET Framework 4.8?

**Say this first:** Not in a supported way. The default stays at C# 7.3, and several features need runtime support.

<details>
<summary>Deeper answer</summary>

Some syntax can be forced with `LangVersion`. Microsoft does not support that mix, so I avoid it in production.

</details>

**Follow-ups:**
- What would you do to get them?

## Common mistakes

- Saying `required` validates values. It only forces the caller to set them.
- Treating primary constructor parameters as read-only.
- Using every new syntax in one pull request, so review becomes hard.
- Saying extension members change the class. They do not.
- Mixing up which version added what. If unsure, say so.

## Remember this

- 11: `required` and raw strings.
- 12: primary constructors.
- 14: extension members and `field`.
- 15: unions.
