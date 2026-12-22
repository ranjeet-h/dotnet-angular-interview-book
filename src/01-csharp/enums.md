# Enums

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An order table in SQL Server has a `Status` column with values 1, 2 and 3. The code is full of checks like `if (order.Status == 2)`. Nobody remembers if 2 means "Paid" or "Shipped". One day a developer types 4 by mistake, and nothing stops them.

An **enum** gives each number a name. You write `OrderStatus.Paid` instead of 2. The code becomes readable, and the compiler catches typos. Interviewers ask about enums to see if you know their hidden traps too.

## The idea in plain words

Think of a bank token machine. Each counter has a number, but the board also shows a name: "1 - Cash", "2 - Loans", "3 - Enquiry". Staff talk about the "Loans counter", not "counter 2". The number is still there underneath.

An **enum** (short for enumeration) is a value type that gives names to a fixed set of numbers. Each name is called a **member**. Underneath, every member is a plain number.

## How it works

1. **You declare the enum.** `enum OrderStatus { Pending, Paid, Shipped }` creates three members.
2. **C# numbers the members.** By default, the first member is 0, and each next member is one more. So `Pending` is 0, `Paid` is 1 and `Shipped` is 2. You can set your own numbers.
3. **The underlying type is `int` by default.** The **underlying type** is the number type used to store the enum. You can pick another whole-number type, like `byte` or `long`: `enum Size : byte { ... }`.
4. **It is a value type.** Every enum derives from `System.Enum`, which derives from `System.ValueType`. So it is copied like an `int`.
5. **The compiler does not limit the value.** You can cast any number to an enum, even one with no name. `(OrderStatus)99` builds and runs. So you must check values that come from outside.
6. **A `[Flags]` enum** holds several members at once. Each member is a power of two, so each one uses its own bit. You combine members with `|`.

```mermaid
flowchart LR
    S["string 'Paid' from JSON or UI"] -->|Enum.TryParse| E[OrderStatus.Paid]
    N["int 1 from SQL Server"] -->|cast| E
    E -->|ToString| S2["'Paid'"]
    E -->|cast to int| N2[1]
```

## Code you would write at work

An enum that is saved in SQL Server. Fixed numbers keep old rows correct (any C# version):

```csharp
public enum OrderStatus
{
    None = 0,       // safe default: a new or empty value is 0
    Pending = 1,
    Paid = 2,
    Shipped = 3,
    Cancelled = 9   // gaps are fine; never renumber after data exists
}

public class Order
{
    public int Id { get; set; }
    public OrderStatus Status { get; set; }  // EF6 and EF Core store this in an INT column
}
```

Parsing and checking input safely:

```csharp
// Enum.TryParse<T> exists since .NET Framework 4.0. "out OrderStatus status" needs C# 7.0.
if (Enum.TryParse(input, true, out OrderStatus status)   // true = ignore case
    && Enum.IsDefined(typeof(OrderStatus), status))  // TryParse alone accepts "99"
{
    order.Status = status;
}
else
{
    return BadRequest("Unknown status");
}
```

A `[Flags]` enum for permissions:

```csharp
[Flags]
public enum Permission
{
    None   = 0,
    Read   = 1,       // 0001
    Write  = 2,       // 0010
    Delete = 4,       // 0100
    Admin  = Read | Write | Delete  // 0111
}

var p = Permission.Read | Permission.Write;
Console.WriteLine(p);                          // "Read, Write", because of [Flags]
bool canWrite = (p & Permission.Write) != 0;   // fast on every version
bool canDelete = p.HasFlag(Permission.Delete); // false; slow on .NET Framework, fast on .NET Core 2.1+
p &= ~Permission.Write;                        // remove one flag
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| C# 1 (.NET Framework 1.0) | Enums, `[Flags]`, `Enum.Parse`, `Enum.GetValues(typeof(T))`, `Enum.IsDefined`. | "Enum basics are the same since .NET 1.0." |
| .NET Framework 4.0 | Generic `Enum.TryParse<T>` and `HasFlag` arrive. `HasFlag` boxes its values, so it is slow in hot loops. | "On .NET Framework, I use `(flags & X) != 0` in hot code instead of `HasFlag`." |
| EF5 and EF6 (.NET Framework 4.5 and later) | Entity Framework maps enum properties to number columns. | "EF stores our enums as `INT` in SQL Server." |
| C# 7.3 | Generic constraint `where T : struct, Enum`. You can write one helper method for all enums. | "I wrote a generic `ParseOrDefault<T>` helper with the `Enum` constraint." |
| C# 8 (.NET Core 3.0) | Switch expressions make enum mapping short. The compiler warns if you miss a member and have no `_` case. | "I map enums with switch expressions and a `_` case for unknown values." |
| .NET Core 2.1 to .NET 5 | `HasFlag` became fast in .NET Core 2.1. .NET 5 adds generic methods like `Enum.GetValues<T>()` and `Enum.GetNames<T>()`. | "On .NET 5 and later, I write `Enum.GetValues<OrderStatus>()`, with no cast." |
| .NET 8 to .NET 10 and later | No change to enum rules. `System.Text.Json` still writes enums as numbers unless you add `JsonStringEnumConverter`. | "We add the string converter so the API and Angular see names, not numbers." |

## Interview questions

### Q1. What is an enum, and why do we use it?

**Say this first:** An enum is a value type that gives names to a fixed set of whole numbers. We use it instead of magic numbers or strings, so the code is readable and the compiler catches typos. The default underlying type is `int`.

<details>
<summary>Deeper answer</summary>

Without an enum, you write `if (status == 2)` and must remember what 2 means. With an enum, you write `if (status == OrderStatus.Paid)`. Visual Studio also shows the members in IntelliSense.

The underlying type can be `byte`, `sbyte`, `short`, `ushort`, `int`, `uint`, `long` or `ulong`. A `byte` enum is useful when you store it in a SQL Server `TINYINT` column.

An enum cannot have methods of its own. If you need behaviour, write an extension method, or use a small class instead.

</details>

**Follow-ups:**
- Can an enum have a `string` underlying type? (No. Only whole-number types.)
- Can two members have the same value? (Yes, it is allowed, but it is confusing.)

**Avoid saying:** "An enum is a class." It is a value type.

### Q2. What is the default value of an enum, and why should you define a zero member?

**Say this first:** The default value of any enum is 0, even if no member has the value 0. A new object, an empty field, or `default(T)` all give 0. So I always add a member for 0, like `None` or `Unknown`, so the default has a clear meaning.

<details>
<summary>Deeper answer</summary>

```csharp
public enum Priority { Low = 1, Medium = 2, High = 3 }

var task = new TaskItem();          // Priority field is 0
Console.WriteLine(task.Priority);   // prints "0", because no member is 0
```

The value 0 is not any of the three priorities. Code that does `switch` on it may throw or do the wrong thing. Code analysis rule CA1008 warns about this. It says enums should have a zero-value member.

For `[Flags]` enums, the zero member must mean "nothing set", and it must be named `None`.

</details>

**Follow-ups:**
- What does `ToString()` give for a value with no name? (The number as text, like "0" or "99".)
- What value does EF read if the column holds 7 but no member is 7? (It reads 7 as the enum. No error.)

**Avoid saying:** "The default is the first member." It is 0. That is the first member only if the first member is 0.

### Q3. Can you cast any int to an enum? How do you check it is valid?

**Say this first:** Yes. `(OrderStatus)99` builds and runs without an error, even if 99 has no name. To check, use `Enum.IsDefined`. I check every enum value that comes from outside, like an API body, a query string or a database column.

<details>
<summary>Deeper answer</summary>

```csharp
var status = (OrderStatus)99;
Console.WriteLine(status);                                 // "99"
Console.WriteLine(Enum.IsDefined(typeof(OrderStatus), status)); // False
```

There is a trap with `TryParse`. It accepts number strings, so `Enum.TryParse("99", out OrderStatus s)` returns `true`. So I always combine `TryParse` with `IsDefined`.

In ASP.NET Core, a model can get an undefined number from JSON. Add `[EnumDataType(typeof(OrderStatus))]` on the property, and model validation rejects unknown values.

`IsDefined` does not work well with `[Flags]` combinations. For `Read | Write`, it returns `false`, because 3 is not a named member.

</details>

**Follow-ups:**
- Why does C# allow undefined values? (Flags combinations need numbers that are not single members.)
- How do you validate an enum in an MVC 5 model? (The same `[EnumDataType]` attribute works there too.)

**Avoid saying:** "The cast throws an exception for an invalid value." It does not throw.

### Q4. What is a [Flags] enum? How do you check and combine flags?

**Say this first:** A `[Flags]` enum lets one variable hold several members at once. Each member is a power of two, like 1, 2, 4 and 8, so each one uses its own bit. You combine with `|`, check with `&` or `HasFlag`, and remove with `& ~`.

<details>
<summary>Deeper answer</summary>

```csharp
var p = Permission.Read | Permission.Delete;  // 1 | 4 = 5
bool canRead = (p & Permission.Read) == Permission.Read; // true
p |= Permission.Write;                         // add Write
p &= ~Permission.Delete;                       // remove Delete
Console.WriteLine(p);                          // "Read, Write"
```

The `[Flags]` attribute changes how `ToString()` prints a combined value. It prints the names joined with commas. The attribute does **not** set the numbers for you. You must still give powers of two by hand.

Without the attribute, `(Permission)3` prints "3". In SQL Server, you can store the combined number in one `INT` column and check a flag with `WHERE (Permissions & 2) = 2`.

</details>

**Follow-ups:**
- Why must values be powers of two? (So no two members share a bit. Otherwise 3 could mean "1 and 2" or a member named 3.)
- Why was `HasFlag` slow on .NET Framework? (It boxed both values. .NET Core 2.1 made it fast.)

**Avoid saying:** "`[Flags]` numbers the members 1, 2, 4 automatically." You must write the numbers.

### Q5. How do you convert between an enum, a string and an int?

**Say this first:** To get the name, call `ToString()`. To get the number, cast it, like `(int)status`. To go from a string, use `Enum.TryParse`. To go from an int, cast it and then check with `Enum.IsDefined`.

<details>
<summary>Deeper answer</summary>

```csharp
OrderStatus s = OrderStatus.Paid;

string name = s.ToString();       // "Paid"
int number = (int)s;              // 2
string nameOf = nameof(OrderStatus.Paid); // "Paid", at compile time, C# 6 and later

var fromText = (OrderStatus)Enum.Parse(typeof(OrderStatus), "Shipped"); // throws if unknown
Enum.TryParse("shipped", true, out OrderStatus fromTextSafe);  // true means ignore case
var fromInt = (OrderStatus)3;

foreach (OrderStatus value in Enum.GetValues(typeof(OrderStatus)))  // all members
    Console.WriteLine($"{(int)value} = {value}");
```

On .NET 5 and later, generic versions avoid the cast: `Enum.GetValues<OrderStatus>()` and `Enum.Parse<OrderStatus>("Shipped")`.

</details>

**Follow-ups:**
- Is `Enum.Parse` case-sensitive? (Yes, by default. Pass `true` to ignore case.)
- How do you show a friendly name, like "Out for delivery"? (A `[Display(Name = ...)]` or `[Description]` attribute, read with reflection, or a simple `switch` method.)

**Avoid saying:** "`ToString()` always gives a member name." For an undefined value, it gives the number.

### Q6. How do you store an enum in SQL Server and send it to Angular?

**Say this first:** In SQL Server, I store the number in an `INT` or `TINYINT` column. I fix the numbers in the enum so they never change. For the API, I send the name as a string, using `JsonStringEnumConverter` or Newtonsoft's `StringEnumConverter`. Angular then works with readable names.

<details>
<summary>Deeper answer</summary>

Storing the number is small and fast. But renumbering the enum breaks old rows. Storing a string is easier to read in SQL queries, but it uses more space. EF Core can store names with `.HasConversion<string>()`.

```csharp
// ASP.NET Core: send enums as names in every response
builder.Services.AddControllers()
    .AddJsonOptions(o => o.JsonSerializerOptions.Converters.Add(new JsonStringEnumConverter()));

// Web API 2 on .NET Framework, with Newtonsoft.Json
config.Formatters.JsonFormatter.SerializerSettings.Converters.Add(new StringEnumConverter());
```

On the Angular side, I define a matching type, like `type OrderStatus = 'Pending' | 'Paid' | 'Shipped';`, or a TypeScript `enum` with string values. Some teams also keep a lookup table in SQL Server with the names, for reports.

</details>

**Follow-ups:**
- What breaks if a developer adds a member in the middle without numbers? (Every member after it gets a new number, so old rows show the wrong status.)
- How do you keep the C# and TypeScript enums in sync? (Code generation from Swagger, like NSwag, or a shared review checklist.)

**Avoid saying:** "Enums are always sent as names in JSON." `System.Text.Json` sends numbers by default.

### Q7. What is the difference between an enum and constants?

**Say this first:** An enum groups related named values into one type, so a method can ask for an `OrderStatus` and the compiler checks it. Constants, like `const int Paid = 2;`, are just separate numbers. Any `int` can be passed where a constant is expected, so there is no type safety.

<details>
<summary>Deeper answer</summary>

```csharp
void Ship(OrderStatus status) { }   // only OrderStatus values, or an explicit cast
void Ship(int status) { }           // any number at all

Ship(OrderStatus.Paid);             // clear
Ship(2);                            // what is 2?
```

Both enum values and constants are copied into the calling code at compile time. So if a shared library changes the number, other assemblies keep the old number until they are rebuilt.

Sometimes each value needs its own data or behaviour, like a display name and a rule. Then some teams use a class with static instances. This is often called the **enumeration class** or **smart enum** pattern.

</details>

**Follow-ups:**
- What is `const` versus `readonly`? (See the page "const vs readonly vs static readonly".)
- When would you use a lookup table in SQL Server instead of an enum? (When users or admins add new values without a code change.)

**Avoid saying:** "Enums are slower than constants." They compile to the same numbers.

## Mistakes in real projects

1. **No explicit numbers on a stored enum.** Someone adds a member in the middle, and every old row now means something else. Fix: give every member a fixed number, and only add new ones at the end.
2. **No zero member.** New objects get the value 0, which matches nothing. Fix: add `None = 0` or `Unknown = 0`.
3. **Trusting values from outside.** An API gets status 99 and saves it. Fix: check with `Enum.IsDefined` or `[EnumDataType]`.
4. **`[Flags]` without powers of two.** Values 1, 2, 3 overlap, so checks give wrong answers. Fix: use 1, 2, 4, 8, or `1 << 0`, `1 << 1`, `1 << 2`.
5. **Switch without a default case.** A new member is added, and old switches silently do nothing. Fix: add a `default` or `_` case that throws or logs.

## Compare with

| | `enum` | `const int` values | Enumeration class (smart enum) |
| --- | --- | --- | --- |
| Type safety | Yes | No | Yes |
| Can hold data and methods | No (only extension methods) | No | Yes |
| Stored as | Number | Number | Usually number or name |
| Easy to list all values | `Enum.GetValues` | No | A static list you write |
| Best for | Fixed sets like status or type | Single settings | Values with their own rules |

## Where I used this

- Which enums in your project are stored in SQL Server? Do they have fixed numbers and a zero member?
- Did you ever see a bug after someone added a new enum member? What was the fix?
- Does your API send enums to Angular as numbers or as names? Why did the team choose that?
- Did you ever use a `[Flags]` enum, for example for user roles or notification settings?

## Remember this

- An enum is a value type with named whole numbers. The default type is `int`.
- The default value is always 0. Define `None = 0`.
- Any number can be cast to an enum. Check with `Enum.IsDefined`. `TryParse` accepts "99".
- `[Flags]` needs powers of two. Combine with `|`, check with `&`.
- Fix the numbers of stored enums. Send names to Angular with a string enum converter.
