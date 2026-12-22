# .NET 11

> Type: Guide · Checked on: 2026-12-22

## In one line

.NET 11 is the newest release, an STS version with union types in C# 15.

Check the official release notes for the full list.

## Release facts

| Item | Value |
| --- | --- |
| Released | November 10, 2026 |
| Support type | STS |
| End of support | November 14, 2028 |
| C# version | C# 15 |

## What changed that matters

- **C# 15:** union types, closed class hierarchies, extension indexers, labeled `break` and `continue`.
- **Runtime async:** the runtime itself now handles async methods, not only compiler-made code.
- **ASP.NET Core 11:** automatic CSRF protection, async validation, OpenAPI 3.2 by default.
- **EF Core 11:** `MaxBy` and `MinBy` translate to SQL, plus JSON indexes for SQL Server.
- **Breaking change:** EF Core now assumes SQL Server compatibility level 160 by default.
- **Libraries:** Zstandard compression and a `FullJoin` LINQ method.

**CSRF** is an attack where another site makes your browser send a request.

```csharp
// C# 15: a Pet is exactly one of these
public union Pet(Cat, Dog);

string Name(Pet pet) => pet switch
{
    Dog d => d.Name,
    Cat c => c.Name,   // no default case is needed
};
```

## What interviewers ask

### Q1. What is a union type?

**Say this first:** A union holds one value out of a fixed list of types. The compiler warns you if a `switch` misses one.

<details>
<summary>Deeper answer</summary>

It suits results such as success, not found or invalid. Before, teams used a base class or a library.

</details>

**Follow-ups:**
- How is it different from a base class?

### Q2. What is a closed hierarchy?

**Say this first:** A `closed` base class can only be inherited inside its own assembly. So the compiler knows all the direct children.

<details>
<summary>Deeper answer</summary>

Use a union when the types are unrelated. Use a closed hierarchy when they share a base class.

</details>

### Q3. What should you check before upgrading to .NET 11?

**Say this first:** I read the breaking changes, check minimum hardware, and test database queries.

<details>
<summary>Deeper answer</summary>

Check the SQL Server compatibility level of your database. Set it in `UseSqlServer` if your server is older than SQL Server 2022.

</details>

**Avoid saying:** "STS means it is a preview." It is a full, supported release.

## Remember this

- November 2026, STS, ends November 2028.
- C# 15: unions and closed classes.
- Check the EF Core compatibility level.
- .NET 10 stays the LTS choice.
