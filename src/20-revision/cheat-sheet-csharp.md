# Cheat sheet: C#

> Type: Guide · Checked on: 2026-12-22

Read this the night before. Open the linked page if a row is not clear.

## Types

| Point | Remember |
| --- | --- |
| Value types | `int`, `bool`, `struct`, `enum`. Assignment copies the value. |
| Reference types | `class`, `string`, array, delegate. Assignment copies the reference. |
| Boxing | Value type stored as `object`. It costs a heap allocation. |
| `string` | Immutable. Use `StringBuilder` for many changes in a loop. |
| `const` | Fixed at compile time. |
| `readonly` | Set once, at declaration or in a constructor. |
| `var` | Type is fixed at compile time. |
| `dynamic` | Type is checked at run time. |

See [value and reference types](../01-csharp/value-types-vs-reference-types-boxing-and-unboxing.md).

## OOP

| Point | Remember |
| --- | --- |
| Encapsulation | Keep data private. Expose it through properties and methods. |
| Abstraction | Show what a thing does, and hide how. |
| Inheritance | One base class, many interfaces. |
| Polymorphism | Overloading is compile time. Overriding is run time. |
| `override` vs `new` | `override` replaces the method. `new` only hides it. |
| Abstract class | Shared state and code for related types. |
| Interface | A contract. A class can implement many. |

## Access modifiers

| Modifier | Who can use it |
| --- | --- |
| `public` | Everyone |
| `private` | Only the same type |
| `protected` | Same type and derived types |
| `internal` | Same assembly |
| `protected internal` | Same assembly **or** derived types |
| `private protected` | Derived types **and** same assembly |

## Parameters

- `ref`: the caller must set the value first. The method may change it.
- `out`: the method must set it.
- `in`: passed by reference and read-only.

## Async

- `await` frees the thread while the work waits.
- Use `Task` or `Task<T>`. Use `async void` only for event handlers.
- `.Result` and `.Wait()` can deadlock in classic ASP.NET and desktop apps.
- Use `Task.WhenAll` to run independent calls together.
- Pass a `CancellationToken` down to every slow call.

## Collections

| Type | Find | Use it for |
| --- | --- | --- |
| `List<T>` | O(n) | Ordered items, access by index |
| `Dictionary<K,V>` | O(1) average | Lookup by key |
| `HashSet<T>` | O(1) average | Unique items |
| `Queue<T>` | O(n) | First in, first out |
| `Stack<T>` | O(n) | Last in, first out |

## LINQ, errors and cleanup

- LINQ queries run when you loop over them or call `ToList()`, `Count()` or `First()`.
- `First` throws on no match. `FirstOrDefault` returns the default value.
- `Single` throws if there is more than one match.
- `throw;` keeps the stack trace. `throw ex;` resets it.
- `using` calls `Dispose()`, even when an error happens.

## Newer features

| Version | Feature |
| --- | --- |
| C# 8 | Nullable reference types, switch expressions |
| C# 9 | Records, `init` |
| C# 10 | Global usings, record structs |
| C# 11 | `required` members, raw string literals |
| C# 12 | Primary constructors for classes, collection expressions |

C# 7.3 is the default for .NET Framework projects. See [C# versions](../19-versions/csharp-versions-timeline.md).
