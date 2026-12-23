# C# versions timeline

> Type: Guide · Checked on: 2026-12-22

## In one line

C# has grown from a basic object language in 2002 to C# 15 in 2026.

## Release facts

| C# | Year | Ships with | Remember it for |
| --- | --- | --- | --- |
| 1 | 2002 | Framework 1.0 | Classes, delegates, events |
| 2 | 2005 | Framework 2.0 | Generics, nullable value types, `yield` |
| 3 | 2007 | Framework 3.5 | LINQ, lambdas, `var` |
| 4 | 2010 | Framework 4.0 | `dynamic`, named and optional arguments |
| 5 | 2012 | Framework 4.5 | `async` and `await` |
| 6 | 2015 | Visual Studio 2015 | `?.`, `nameof`, string interpolation |
| 7.x | 2017 to 2018 | Visual Studio 2017 | Tuples, pattern matching |
| 8 | 2019 | .NET Core 3.0 | Nullable reference types, async streams |
| 9 | 2020 | .NET 5 | Records, `init` |
| 10 | 2021 | .NET 6 | Global and file-scoped usings and namespaces |
| 11 | 2022 | .NET 7 | `required`, raw strings, list patterns |
| 12 | 2023 | .NET 8 | Primary constructors, collection expressions |
| 13 | 2024 | .NET 9 | More `params` types, `Lock` |
| 14 | 2025 | .NET 10 | Extension members, `field` |
| 15 | 2026 | .NET 11 | Union types |

## What changed that matters

- **The target framework picks the C# version.** .NET Framework gets C# 7.3 by default. .NET 10 gets C# 14.
- **Some features are only compiler features.** Others need support from the runtime or new types.
- **Do not force a newer version** with `LangVersion` unless your team agrees.

### One task, five eras

```csharp
// C# 1: a property needs a field and two accessors
private string name;
public string Name { get { return name; } set { name = value; } }

// C# 3: auto-property
public string Name { get; set; }

// C# 6: initial value
public string Name { get; set; } = "";

// C# 9: set only at creation
public string Name { get; init; }

// C# 11: the caller must set it
public required string Name { get; init; }

// C# 14: logic without a hand-written field
public string Name { get; set => field = value.Trim(); }
```

This is a good way to answer "How has C# changed?". Pick one small thing and walk through it.

### How versions reach your project

| Your target | Default C# |
| --- | --- |
| .NET Framework 4.x | 7.3 |
| .NET Standard 2.0 | 7.3 |
| .NET 6 | 10 |
| .NET 8 | 12 |
| .NET 10 | 14 |
| .NET 11 | 15 |

A library that targets `netstandard2.0` also gets 7.3 by default.

## What interviewers ask

### Q1. Which C# version does your project use?

**Say this first:** We are on .NET Framework 4.6.1, so it is C# 7.3 or lower. It also depends on the build tools.

<details>
<summary>Deeper answer</summary>

Check the Visual Studio version and the `LangVersion` setting. Then give one feature you use and one you wish you had.

</details>

**Follow-ups:**
- Which newer feature would help your code most?

### Q2. Which C# version added `async` and `await`?

**Say this first:** C# 5, with .NET Framework 4.5.

<details>
<summary>Deeper answer</summary>

Before that, code used `Task` continuations or callback methods. `async` makes the same work read from top to bottom.

</details>

### Q3. Which version added LINQ?

**Say this first:** C# 3, with .NET Framework 3.5.

<details>
<summary>Deeper answer</summary>

LINQ needed lambdas, extension methods and `var`. All three arrived together.

</details>

### Q4. Which version added records, and why do they matter?

**Say this first:** C# 9. They make data types with value equality in one line.

<details>
<summary>Deeper answer</summary>

Use them for messages, request models and value objects. Keep classes for entities with identity.

</details>

**Follow-ups:**
- What does `with` do?

### Q5. What is the difference between a compiler feature and a runtime feature?

**Say this first:** A compiler feature is turned into older code at build time. A runtime feature needs help from the engine that runs the code.

<details>
<summary>Deeper answer</summary>

`?.` is a compiler feature. Default interface methods need runtime support. That is why the Framework cannot use them.

</details>

**Follow-ups:**
- Give another example of each.

### Q6. Your library is used by Framework and .NET 10 apps. Which features can you use?

**Say this first:** I target both, or `netstandard2.0`. The shared code stays at what the oldest target allows.

<details>
<summary>Deeper answer</summary>

With several targets you can use `#if` blocks for newer APIs. Keep them few, because they double the testing.

</details>

**Follow-ups:**
- What is multi-targeting?

### Q7. Why did C# add nullable reference types so late?

**Say this first:** Old code already allowed null everywhere. So the feature had to be optional and warning based.

<details>
<summary>Deeper answer</summary>

Changing it into errors would have broken a huge amount of code. Each project turns it on when ready.

</details>

**Follow-ups:**
- How would you turn it on in a large project?

### Q8. Which three versions changed daily work the most?

**Say this first:** C# 2 for generics, C# 3 for LINQ and C# 5 for async.

<details>
<summary>Deeper answer</summary>

This is an opinion question. Give your choice and one example from your own code for each.

</details>

**Avoid saying:** A bare list of features with no example.

## Common mistakes

- Saying async came with .NET Framework 4.0. `async` and `await` came with 4.5.
- Saying LINQ came in C# 4.
- Linking the C# version to Visual Studio only. The target framework sets the default.
- Guessing years. If unsure, give the version number only.
- Calling C# 15 the version for .NET Framework projects.

## Remember this

- 2 generics, 3 LINQ, 5 async.
- 6 `?.`, 7 tuples and patterns.
- 8 nullable references, 9 records.
- Framework default is 7.3.
