# C# 8 to 10

> Type: Guide · Checked on: 2026-12-22

## In one line

C# 8 to 10 made code safer with null checks and shorter with records and new syntax.

## Release facts

| C# | With | Main additions |
| --- | --- | --- |
| 8 | .NET Core 3.0 (2019) | Nullable reference types, switch expressions, async streams, `using` declarations, ranges, default interface methods |
| 9 | .NET 5 (2020) | Records, `init`, top-level statements, `new()` |
| 10 | .NET 6 (2021) | Global `using`, file-scoped namespaces, `record struct` |

## What changed that matters

```csharp
#nullable enable
string? middleName = null;        // may be null, so check before use

var fee = plan switch             // C# 8 switch expression
{
    "gold" => 0m,
    "silver" => 50m,
    _ => 100m,
};

await foreach (var row in ReadRowsAsync()) { }  // async stream

using var stream = File.OpenRead(path);         // disposed at end of scope
var last = items[^1];                           // last item
```

**Nullable reference types** are compiler warnings. They do not stop a null at run time.

### Before and after

**Null checks.** The compiler now tells you which values need one.

```csharp
public string Greet(Customer? customer)
{
    if (customer is null) return "Hello";
    return $"Hello {customer.Name}";   // safe: the compiler knows it is not null
}
```

**Records and `with`.** Change a copy and keep the original.

```csharp
public record Address(string City, string Pin);

var home = new Address("Pune", "411001");
var office = home with { Pin = "411045" };
```

**`init` setters** allow object initialisers but block later changes.

```csharp
public class Invoice
{
    public int Id { get; init; }
}
```

**File-scoped namespaces** save one level of indentation.

```csharp
namespace Shop.Orders;          // C# 10

public class OrderService { }
```

**Property patterns** read like a rule.

```csharp
var needsReview = order is { Total: > 50000, Customer: { IsNew: true } };
```

### Turning on nullable checks in an old code base

1. Move to a target that supports C# 8 or later.
2. Turn it on file by file with `#nullable enable`.
3. Fix warnings at the edges first: API models and database entities.
4. Then set `<Nullable>enable</Nullable>` for the whole project.

Turning it on everywhere in one go gives hundreds of warnings. Teams then ignore them all.

## What interviewers ask

### Q1. What do nullable reference types do?

**Say this first:** They let you mark which references may be null. The compiler warns you before a null error can happen.

<details>
<summary>Deeper answer</summary>

`string?` may be null. `string` should not be. Data from outside, such as JSON, can still be null, so validate it.

</details>

**Follow-ups:**
- What does the `!` operator do?

### Q2. What is the difference between a class and a record?

**Say this first:** A record compares by value and supports `with` copies. A class compares by reference by default.

<details>
<summary>Deeper answer</summary>

Use records for data such as request models. Use classes for objects with identity and behaviour.

</details>

### Q3. What is an async stream?

**Say this first:** It returns items one by one as they arrive. You read it with `await foreach`.

<details>
<summary>Deeper answer</summary>

The return type is `IAsyncEnumerable<T>`. It saves memory, because you do not load everything first.

</details>

### Q4. What is a switch expression?

**Say this first:** It is a `switch` that returns a value. It is shorter and has no `break` lines.

<details>
<summary>Deeper answer</summary>

If no arm matches, it throws an exception at run time. Add a `_` arm when the input can be anything.

</details>

**Follow-ups:**
- When is a dictionary clearer than a switch?

### Q5. What does `init` do?

**Say this first:** The property can be set only while the object is created. After that it is read-only.

<details>
<summary>Deeper answer</summary>

It keeps the initialiser syntax that many people like. It does not force the caller to set the value. C# 11 added `required` for that.

</details>

**Follow-ups:**
- Is an object with `init` fully immutable?

### Q6. What is a default interface method?

**Say this first:** An interface member with a body. It lets you add a member without breaking classes that already implement it.

<details>
<summary>Deeper answer</summary>

It needs runtime support, so .NET Framework does not have it. It is not a way to share state. Interfaces still have no instance fields.

</details>

**Follow-ups:**
- When would you use an abstract class instead?

### Q7. Why are records a poor fit for EF Core entities?

**Say this first:** Entities have identity and change over time. Records compare by value and suit data that does not change.

<details>
<summary>Deeper answer</summary>

Two different rows with equal values would count as equal. Value equality also changes as the object changes. Use classes for entities and records for request and response models.

</details>

**Follow-ups:**
- How would you compare two entities?

### Q8. Does `string name` guarantee the value is not null?

**Say this first:** No. It is a compile-time promise only. Data from JSON, a database or old code can still be null.

<details>
<summary>Deeper answer</summary>

Validate at the boundary of your system. Treat warnings as errors in new projects, so the promise stays useful.

</details>

**Avoid saying:** "Nullable reference types prevent null reference exceptions." They reduce them.

## Common mistakes

- Silencing warnings with `!` everywhere.
- Expecting records to be deeply immutable. A list inside a record can still change.
- Using a switch expression with no fallback arm for outside input.
- Saying async streams and `Task<List<T>>` are the same.
- Claiming these features at work when the project targets .NET Framework.

## Remember this

- 8: nullable references and async streams.
- 9: records and `init`.
- 10: global usings and file-scoped namespaces.
- Warnings are not run-time checks.
