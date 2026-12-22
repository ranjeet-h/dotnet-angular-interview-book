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

## Remember this

- 8: nullable references and async streams.
- 9: records and `init`.
- 10: global usings and file-scoped namespaces.
- Warnings are not run-time checks.
