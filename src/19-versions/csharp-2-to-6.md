# C# 2 to 6

> Type: Guide · Checked on: 2026-12-22

## In one line

These versions gave C# the tools you use every day: generics, LINQ, async and short null checks.

## Release facts

| C# | Year | Main additions |
| --- | --- | --- |
| 2 | 2005 | Generics, `Nullable<T>`, `yield`, anonymous methods, partial classes |
| 3 | 2007 | LINQ, lambdas, extension methods, `var`, anonymous types, auto properties |
| 4 | 2010 | `dynamic`, named and optional arguments, variance for generic interfaces |
| 5 | 2012 | `async`, `await`, caller info attributes |
| 6 | 2015 | `?.`, `nameof`, `$""` strings, expression-bodied members, exception filters |

## What changed that matters

```csharp
// C# 6 features you can use on .NET Framework
var city = order?.Customer?.City ?? "Unknown";   // no nested null checks

if (name == null)
    throw new ArgumentNullException(nameof(name)); // safe when you rename

try { await SaveAsync(); }
catch (SqlException ex) when (ex.Number == 1205)   // 1205 is a deadlock
{
    log.Warn($"Deadlock: {ex.Message}");
}
```

A **generic** type lets you write one class that works with many types, safely.

## What interviewers ask

### Q1. What did generics fix?

**Say this first:** Before generics, lists held `object`. That meant casts, boxing and errors at run time.

<details>
<summary>Deeper answer</summary>

`List<int>` stores integers directly. The compiler stops you adding a string.

</details>

**Follow-ups:**
- What is boxing?

### Q2. What are extension methods?

**Say this first:** They are static methods that you call like instance methods. LINQ is built on them.

<details>
<summary>Deeper answer</summary>

The first parameter has `this` before the type. An instance method with the same signature always wins.

</details>

### Q3. What does `nameof` give you?

**Say this first:** It gives the name of a variable or member as a string. Renaming tools keep it correct.

<details>
<summary>Deeper answer</summary>

Use it in argument exceptions and in logging.

</details>

**Avoid saying:** "It reads the value of the variable." It only reads the name.

## Remember this

- 2: generics. 3: LINQ.
- 4: `dynamic` and optional arguments.
- 5: `async` and `await`.
- 6: `?.`, `nameof`, interpolation.
