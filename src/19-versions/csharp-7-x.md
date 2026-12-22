# C# 7.x

> Type: Guide · Checked on: 2026-12-22

## In one line

C# 7.x added tuples and pattern matching, and 7.3 is the default for .NET Framework projects.

## Release facts

| Version | Year | Main additions |
| --- | --- | --- |
| 7.0 | 2017 | Tuples, `out var`, `is` patterns, local functions |
| 7.1 | 2017 | `async Main`, `default` literal |
| 7.2 | 2017 | `in` parameters, `readonly struct`, `private protected` |
| 7.3 | 2018 | More generic constraints (`unmanaged`, `Enum`, `Delegate`), `==` on tuples |

## What changed that matters

```csharp
// Tuples: return two values without a new class
(int count, decimal total) Summary(List<Order> orders)
    => (orders.Count, orders.Sum(o => o.Amount));

var (count, total) = Summary(orders);

// out var and type patterns
if (int.TryParse(input, out var id)) { Load(id); }

if (shape is Circle c && c.Radius > 0) { Draw(c); }
```

- A **tuple** is a small group of values.
- A **local function** is a method inside a method.
- `Span<T>` arrived in this period. On .NET Framework it needs the `System.Memory` package.

## What interviewers ask

### Q1. Tuple or a class: when do you use which?

**Say this first:** A tuple suits private helper methods. For a public API I use a named class or struct.

<details>
<summary>Deeper answer</summary>

Tuple element names are weak. They are not real property names at run time.

</details>

**Follow-ups:**
- What is deconstruction?

### Q2. What does `async Main` help with?

**Say this first:** It lets a console app use `await` in `Main`, without blocking on `.Result`.

<details>
<summary>Deeper answer</summary>

It arrived in C# 7.1. Before that you wrote `GetAwaiter().GetResult()`.

</details>

### Q3. What can you not use on C# 7.3?

**Say this first:** Records, nullable reference types, switch expressions and `using` declarations are all later.

<details>
<summary>Deeper answer</summary>

These arrived in C# 8 or 9. Saying this shows you know your own project's limits.

</details>

**Avoid saying:** "We use records" when your project is on .NET Framework.

## Remember this

- 7.0: tuples, `out var`, patterns.
- 7.1: `async Main`.
- 7.3 is the Framework default.
- Records and nullable references come later.
