# Nullable value types and nullable reference types

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your SQL Server table `Employee` has a column `ManagerId INT NULL`. The CEO has no manager, so the value is `NULL`. In C#, a plain `int` cannot hold null. It is always a number, and its default is 0. If you read NULL as 0, the report says the CEO reports to employee 0.

The other side is worse. A `string` or a `Customer` can be null, but the compiler does not warn you. One missing `if (x != null)` gives the most common error in .NET: `NullReferenceException`. C# has two features for these two problems.

## The idea in plain words

Think of a form at a hospital with a box for "Blood group". Some patients do not know it. A good form has a tick box: "Not known". Now "not known" is a clear answer, different from any blood group.

- A **nullable value type**, like `int?`, adds that "not known" box to a value type. `int?` holds a number or null.
- A **nullable reference type**, like `string?`, is a label on a form field. It says "this field may be empty". The compiler then checks that you handle the empty case. The label changes nothing at run time. It only makes the compiler warn you.

A **value type** holds its data directly, like `int`, `DateTime`, `decimal` and structs. A **reference type** holds a reference to an object, like `string`, arrays and classes.

## How it works

**Nullable value types (C# 2 and later):**

1. `int?` is short for `Nullable<int>`. It is a struct with two parts: `HasValue` (a `bool`) and `Value` (the `int`).
2. If `HasValue` is false, the variable is null. Reading `.Value` then throws `InvalidOperationException`.
3. `GetValueOrDefault()` returns the value, or the default (0 for `int`) when it is null.
4. Operators are **lifted**. That means they work on nullable values too. `null + 5` gives null. `null > 5` gives false.

**Nullable reference types, NRT (C# 8 and later):**

1. You turn it on with `<Nullable>enable</Nullable>` in the project file, or `#nullable enable` at the top of a file.
2. After that, `string` means "never null" and `string?` means "may be null".
3. The compiler tracks each variable. It warns when you use a `string?` without a null check, or put null into a `string`.
4. It is only a compile-time check. At run time, `string` and `string?` are the same type. Nothing stops a null that comes from JSON, the database or old code.

```mermaid
flowchart LR
    A["int? x"] --> B{x.HasValue?}
    B -->|yes| C["x.Value is a real int"]
    B -->|no| D["x is null: .Value throws"]
    E["string? s"] --> F{"compiler: did you check s != null?"}
    F -->|yes| G[no warning]
    F -->|no| H["warning CS8602: possible null"]
```

## Code you would write at work

Reading and writing a nullable SQL Server column with ADO.NET. This works on .NET Framework 4.6.1 (C# 7.3):

```csharp
// SQL NULL comes back as DBNull.Value, not as C# null
int ordinal = reader.GetOrdinal("ManagerId");
int? managerId = reader.IsDBNull(ordinal)
    ? (int?)null              // C# 7.3 needs the cast; C# 9 and later work it out
    : reader.GetInt32(ordinal);

// Going the other way: ADO.NET wants DBNull.Value for NULL, not null
command.Parameters.AddWithValue("@ManagerId", (object)managerId ?? DBNull.Value);

// Safe reads
int level = managerId.GetValueOrDefault();   // 0 when null
string text = managerId?.ToString() ?? "No manager";
```

Nullable reference types in a .NET 6+ project, where they are on by default in new templates:

```csharp
#nullable enable
public class Customer
{
    public string Name { get; set; } = "";       // never null, so give it a value
    public string? Email { get; set; }           // may be null, and that is OK
}

public string GetEmailDomain(Customer c)
{
    // return c.Email.Split('@')[1];  -> warning CS8602: Email may be null
    if (c.Email is null) return "unknown";
    return c.Email.Split('@')[1];    // no warning: the compiler knows it is not null here
}
```

Tell the compiler about a `TryXxx` method, so callers get no false warnings:

```csharp
using System.Diagnostics.CodeAnalysis; // .NET Core 3.0 and later

public bool TryFind(int id, [NotNullWhen(true)] out Customer? customer)
{
    customer = _cache.GetValueOrDefault(id);
    return customer != null;
}

// if (TryFind(5, out var c)) Console.WriteLine(c.Name); // no warning inside the if
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| C# 2 (.NET Framework 2.0) | `Nullable<T>`, `int?`, `HasValue`, `Value`, and `??`. | "Nullable value types have existed since C# 2. EF6 maps a NULL column to `int?`." |
| C# 6 (works on .NET Framework 4.6.1) | `?.` null-conditional operator: `customer?.Address?.City`. | "I use `?.` and `??` together to read deep values safely." |
| C# 7 and 7.3 (default for .NET Framework) | `is null` pattern. No nullable reference types. | "On .NET Framework we rely on null checks and code reviews." |
| C# 8 (.NET Core 3.0) | **Nullable reference types** (opt-in) and `??=`. Not officially supported on .NET Framework, because the framework library has no nullable notes. | "NRT came in C# 8. It gives warnings, not run-time checks." |
| C# 9 (.NET 5) | `is not null`. `T?` works for any generic `T`. More attributes, like `[MemberNotNull]`. | "I write `if (x is not null)`." |
| .NET 6 | New project templates turn on `<Nullable>enable</Nullable>`. `ArgumentNullException.ThrowIfNull(x)` added. | "New projects start with NRT on. We fix warnings as we go." |
| C# 11 (.NET 7) | `required` members: the caller must set them in an object initializer. This fixes many "non-nullable property" warnings. | "`required` lets me keep a property non-nullable without a dummy default." |
| C# 14 (.NET 10) | Null-conditional assignment: `customer?.Email = value` assigns only when `customer` is not null. | "C# 14 lets `?.` appear on the left side of `=`." |

## Interview questions

### Q1. What is a nullable value type?

**Say this first:** A value type like `int` cannot be null. `int?`, which is `Nullable<int>`, can hold an `int` or null. We use it for optional numbers and dates, like a NULL column in SQL Server.

<details>
<summary>Deeper answer</summary>

`Nullable<T>` is a struct with `HasValue` and `Value`. `T` must be a value type, so `Nullable<string>` is not allowed. You also cannot nest it, like `int??`.

```csharp
int? age = null;
Console.WriteLine(age.HasValue);           // False
Console.WriteLine(age.GetValueOrDefault()); // 0
Console.WriteLine(age ?? -1);              // -1
// Console.WriteLine(age.Value);           // throws InvalidOperationException
```

</details>

**Follow-ups:**
- What is the default value of `int?`? (null)
- What does `.Value` throw when there is no value?

**Avoid saying:** "`int?` is a reference type, so it can be null." It is a struct.

### Q2. What happens when you box a nullable value type?

**Say this first:** If it has a value, the runtime boxes only the inner value. So a boxed `int?` with 5 becomes a boxed `int`. If it is null, boxing gives a plain null reference, not a box.

<details>
<summary>Deeper answer</summary>

```csharp
int? a = 5;
object o = a;
Console.WriteLine(o.GetType()); // System.Int32, not Nullable<Int32>

int? b = null;
object p = b;
Console.WriteLine(p == null);   // True
```

This is why `(object)managerId ?? DBNull.Value` works. When `managerId` is null, the cast gives null, and `??` picks `DBNull.Value`.

</details>

**Follow-ups:**
- Can you unbox a boxed `int` into an `int?`? (Yes.)
- What does `GetType()` return on a null `int?`? (It throws `NullReferenceException`, because the null boxes to null.)

**Avoid saying:** "Boxing an `int?` gives a `Nullable<int>` on the heap."

### Q3. What does `null + 5` give with nullable ints? And `null > 5`?

**Say this first:** `null + 5` gives null. Most operators on nullable values return null if any side is null. Comparisons like `>` and `<` return false if any side is null. But `null == null` returns true.

<details>
<summary>Deeper answer</summary>

```csharp
int? x = null, y = 5;
Console.WriteLine(x + y);    // empty line: the result is null
Console.WriteLine(x > y);    // False
Console.WriteLine(x < y);    // False - both are false!
Console.WriteLine(x == null);// True
```

`bool?` uses three-valued logic with `&` and `|`. `null & false` is false. `null | true` is true. You cannot write `if (flag)` with a `bool?`. Write `if (flag == true)` instead.

This is close to SQL Server, where `NULL > 5` is unknown, so a `WHERE` clause skips the row. But in SQL, `NULL = NULL` is also unknown. In C#, `null == null` is true.

</details>

**Follow-ups:**
- How is C# null different from SQL NULL? (In SQL you must use `IS NULL`.)
- How do you sort a list where some values are null?

**Avoid saying:** "It throws an exception." Lifted operators do not throw.

### Q4. What are nullable reference types?

**Say this first:** Nullable reference types are a C# 8 feature that makes the compiler warn about possible nulls. When it is on, `string` means never null, and `string?` means may be null. It only gives warnings. The run-time type is the same.

<details>
<summary>Deeper answer</summary>

Common warnings:

| Warning | Meaning |
| --- | --- |
| CS8600 | You put a possible null into a non-nullable variable. |
| CS8602 | You use a value that may be null, like `s.Length`. |
| CS8618 | A non-nullable property has no value when the constructor ends. |

Teams often make these warnings into build errors with `<WarningsAsErrors>nullable</WarningsAsErrors>`. A null can still arrive from JSON, reflection, or a library without NRT. So keep guard checks at the edges, like controller inputs.

</details>

**Follow-ups:**
- How do you turn it on for an old project? (File by file with `#nullable enable`.)
- Does NRT change the IL or the run-time behaviour? (No. It adds attributes that tools read.)

**Avoid saying:** "With NRT on, NullReferenceException can never happen." It reduces them, but it is only a compile-time check.

### Q5. What is the null-forgiving operator `!`?

**Say this first:** Writing `!` after an expression, like `name!`, tells the compiler: "trust me, this is not null". It removes the warning. It does nothing at run time, so if I am wrong, I still get a `NullReferenceException`.

<details>
<summary>Deeper answer</summary>

Good use: a value the compiler cannot see, like a field set by a framework.

```csharp
public class OrderPageModel
{
    public Order Order { get; set; } = null!; // set by the framework before use
}
```

Bad use: putting `!` everywhere to make the warnings go away. That hides real bugs. Better options are a null check, a `required` property (C# 11), or attributes like `[NotNullWhen(true)]`.

</details>

**Follow-ups:**
- What does `[NotNullWhen(true)]` do?
- When would you use `required` instead of `= null!`?

**Avoid saying:** "`!` converts null to a default value." It only silences the compiler.

### Q6. How do null columns in SQL Server map to C#?

**Say this first:** A NULL `INT` column maps to `int?`. A NULL `NVARCHAR` maps to `string`, or `string?` with NRT on. In ADO.NET, a NULL comes back as `DBNull.Value`, so I check `reader.IsDBNull` and pass `DBNull.Value` for null parameters.

<details>
<summary>Deeper answer</summary>

In EF6 and EF Core, a property of type `int?` creates a nullable column, and `int` creates `NOT NULL`. With NRT on, EF Core also treats a non-nullable `string` as a required column. ASP.NET Core model validation treats a non-nullable reference property as required too. So turning on NRT can change your database migration and validation. Check both when you switch it on.

Dapper and EF hide `DBNull` for you. Plain ADO.NET does not.

</details>

**Follow-ups:**
- What is the difference between `null` and `DBNull.Value`?
- What happens if you call `reader.GetInt32` on a NULL column? (It throws `SqlNullValueException`.)

**Avoid saying:** "SQL NULL becomes C# null automatically everywhere." In ADO.NET it becomes `DBNull.Value`.

### Q7. How do you handle a NullReferenceException in production?

**Say this first:** First I find the line from the stack trace and the logs, for example in Application Insights. Then I find why the value was null: missing data, a failed call, or a wrong assumption. I fix the cause, and add a guard or a clear exception at the boundary. I do not wrap the line in try-catch.

<details>
<summary>Deeper answer</summary>

Good habits:

- Check inputs at the start of public methods: `if (order == null) throw new ArgumentNullException(nameof(order));` or `ArgumentNullException.ThrowIfNull(order)` on .NET 6 and later.
- Return empty collections, not null.
- Use `?.` and `??` when null is a normal case.
- Turn on NRT in new code, and fix the warnings.

</details>

**Follow-ups:**
- Why is `ArgumentNullException` better than a `NullReferenceException` later?
- Should a method return null or an empty list?

**Avoid saying:** "Catch NullReferenceException and continue." That hides the bug and corrupts data.

## Mistakes in real projects

1. **Using `.Value` without a check.** It throws `InvalidOperationException` when the value is null. Fix: use `HasValue`, `??` or `GetValueOrDefault()`.
2. **Reading a NULL column as 0 or an empty string.** Reports show wrong numbers. Fix: use `int?` and show "not set" in the UI.
3. **Passing C# null as a SQL parameter.** ADO.NET then fails, saying the parameter was not supplied. Fix: pass `DBNull.Value`.
4. **`!` everywhere after turning on NRT.** The warnings go away, but the bugs stay. Fix: add real checks, `required` members, or nullable attributes.
5. **Turning on NRT without checking migrations.** EF Core changes `string` columns to `NOT NULL`. Fix: review the generated migration before you apply it.

## Compare with

| | Nullable value type `int?` | Nullable reference type `string?` | TypeScript `string \| null` with `strictNullChecks` |
| --- | --- | --- | --- |
| C# version | 2 | 8 | not C# |
| Changes the run-time type | yes, it is `Nullable<int>` | no, same `string` | no, compile time only |
| What null misuse gives | `InvalidOperationException` on `.Value` | compiler warning, then maybe a `NullReferenceException` | compiler error, then maybe a run-time error |
| Turned on by | always available | `<Nullable>enable</Nullable>` | `strict` or `strictNullChecks` in `tsconfig.json` |

Related pages: [Operators and null operators](operators-and-null-operators.md) and [Encapsulation and properties](encapsulation-and-properties-get-set-init-required.md).

## Where I used this

- Which columns in your SQL Server tables were nullable? How did you show "not set" in Angular?
- Did a `NullReferenceException` reach production? What was the cause, and how did you find it?
- Did you turn on nullable reference types in a .NET Core project? How many warnings did you fix, and how?
- In ADO.NET code, did you use `DBNull.Value` for optional parameters?

## Remember this

- `int?` is `Nullable<int>`, a struct with `HasValue` and `Value`.
- `.Value` on null throws. Use `??` or `GetValueOrDefault()`.
- `null + 5` is null. `null > 5` and `null < 5` are both false.
- NRT (C# 8) is warnings only. `string` and `string?` are the same at run time.
- SQL NULL in ADO.NET is `DBNull.Value`, not C# null.
