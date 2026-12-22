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

## Remember this

- 2 generics, 3 LINQ, 5 async.
- 6 `?.`, 7 tuples and patterns.
- 8 nullable references, 9 records.
- Framework default is 7.3.
