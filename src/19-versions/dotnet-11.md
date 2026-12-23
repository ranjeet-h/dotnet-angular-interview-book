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

### Why the changes matter

**Unions** replace a base class or a status code with a clear list of outcomes.

```csharp
// C# 15
public record Found(Order Order);
public record NotFound(int Id);
public record Rejected(string Reason);
public union OrderResult(Found, NotFound, Rejected);

IResult ToHttp(OrderResult result) => result switch
{
    Found f => Results.Ok(f.Order),
    NotFound n => Results.NotFound(n.Id),
    Rejected r => Results.BadRequest(r.Reason),
};
```

**Labeled loops** remove flag variables from nested loops.

```csharp
rows: foreach (var row in sheet)
{
    foreach (var cell in row)
    {
        if (cell.IsBad) { continue rows; }   // skip to the next row
    }
    Import(row);
}
```

**Collection arguments** pass settings to the collection you create.

```csharp
HashSet<string> codes = [with(StringComparer.OrdinalIgnoreCase), "ab", "AB"];
// one item, because case is ignored
```

**Async validation** lets a rule call a database without blocking a thread.

### Runtime async in plain words

Before, the C# compiler built a state machine for each `async` method. With runtime async, the runtime does that work. You get shorter stack traces and less overhead.

The .NET libraries are built this way. For your own project, the docs show `<Features>runtime-async=on</Features>`. Check the current docs before you rely on the default.

### Upgrade and breaking-change points

- x86 and x64 servers now need the `x86-64-v2` CPU level. Very old machines cannot run .NET 11.
- `DateOnly.TryParse` and `TimeOnly.TryParse` can now throw for some invalid input arguments. Read the compatibility page.
- Float to small integer conversions now clamp to the range of the target type.
- EF Core 11 throws from `Migrate()` when there are no migrations.
- EF Core 11 uses a newer SQL client. Entra ID sign-in needs an extra package.
- Named mutexes on Linux now default to the user scope.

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

### Q4. What is runtime async?

**Say this first:** The runtime itself handles suspending and resuming async methods. Before, only compiler-made state machines did that.

<details>
<summary>Deeper answer</summary>

Your `async` and `await` code looks the same. The gains are cleaner stack traces and better speed. Measure your own app before you claim a number.

</details>

**Follow-ups:**
- Explain how `await` works today.

**Avoid saying:** "Async methods now run on a new thread." That was never true.

### Q5. What is new for CSRF protection?

**Say this first:** ASP.NET Core 11 turns protection on by default through middleware. Most apps no longer call `UseAntiforgery()` themselves.

<details>
<summary>Deeper answer</summary>

It checks where a browser request came from. You should still read the docs for API clients and special forms. See [CSRF and CORS](../13-security/xss-csrf-and-cors-across-the-stack.md).

</details>

**Follow-ups:**
- Does a bearer token API need CSRF protection?

### Q6. What changes for SQL Server users of EF Core 11?

**Say this first:** The default compatibility level is now 160, which is SQL Server 2022. Older servers need a setting.

<details>
<summary>Deeper answer</summary>

```csharp
// keep SQL that SQL Server 2019 understands
options.UseSqlServer(cs, o => o.UseCompatibilityLevel(150));
```

Without it, EF can write functions such as `LEAST` that old servers do not have.

</details>

**Follow-ups:**
- What is Azure SQL's level?

### Q7. Would you use unions in a public library today?

**Say this first:** Only if all users are on .NET 11. A union changes how callers write code.

<details>
<summary>Deeper answer</summary>

Adding a case later breaks every exhaustive `switch`. That is useful inside one app. In a shared library it is a breaking change.

</details>

**Follow-ups:**
- How is this different from an enum?

## Common mistakes

- Calling .NET 11 an LTS release.
- Adding a default arm to every union `switch`. The compiler can then not warn about a new case.
- Upgrading without checking the server CPU and the SQL Server level.
- Using .NET 11 features in a library that .NET 10 apps must use.
- Promising speed gains from runtime async before you measure.

## Remember this

- November 2026, STS, ends November 2028.
- C# 15: unions and closed classes.
- Check the EF Core compatibility level.
- .NET 10 stays the LTS choice.
