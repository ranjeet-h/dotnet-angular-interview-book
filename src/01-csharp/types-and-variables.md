# Types and variables

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A developer stores a product price in a `double`. The cart adds 0.1 and 0.2. The total shows 0.30000000000000004. The customer sees a wrong bill.

Another developer stores a row count in an `int`. One day the count passes 2.1 billion. The number turns negative, and no error is shown.

Both bugs come from picking the wrong type. Interviewers ask about types early because they show how carefully you think about data.

## The idea in plain words

Think of tiffin boxes. A small box holds one roti. A big box holds a full meal. You cannot put a full meal in the small box, and a big box for one roti wastes space.

- The box size is the **type**. It decides what fits and how much memory it takes.
- The label on the box is the **variable name**.
- The food inside is the **value**.

A **type** tells the compiler what kind of data a value is and what you can do with it. A **variable** is a named place in memory that holds a value of one type.

C# is a **statically typed** language. This means every variable has a fixed type that the compiler knows before the program runs.

## How it works

1. **You declare a variable.** You give a type and a name, like `int count;`. You can also let the compiler find the type with `var count = 0;`.
2. **The compiler checks every use.** If you try to put a string into an `int`, the build fails. This catches many bugs before you run the code.
3. **The type maps to a .NET type.** The C# keyword `int` is only a short name, called an **alias**, for `System.Int32`. Both mean exactly the same thing.
4. **The type decides the size and the range.** An `int` takes 4 bytes. It holds numbers from about minus 2.1 billion to plus 2.1 billion.
5. **The type decides the kind.** Some types are **value types**, like `int` and `bool`. Others are **reference types**, like `string` and classes. The page "Value types vs reference types" explains the difference.

These are the built-in types you must know:

| C# keyword | .NET type | Size | Holds | Example |
| --- | --- | --- | --- | --- |
| `bool` | `System.Boolean` | 1 byte in practice | `true` or `false` | `bool isActive = true;` |
| `byte` | `System.Byte` | 1 byte | 0 to 255 | `byte age = 30;` |
| `short` | `System.Int16` | 2 bytes | about -32 thousand to 32 thousand | `short year = 2026;` |
| `int` | `System.Int32` | 4 bytes | about -2.1 billion to 2.1 billion | `int count = 10;` |
| `long` | `System.Int64` | 8 bytes | about 9.2 quintillion either side | `long views = 5_000_000_000L;` |
| `float` | `System.Single` | 4 bytes | about 6 to 9 digits of precision | `float ratio = 0.5f;` |
| `double` | `System.Double` | 8 bytes | about 15 to 17 digits of precision | `double distance = 12.75;` |
| `decimal` | `System.Decimal` | 16 bytes | 28 to 29 digits, exact base-10 | `decimal price = 99.99m;` |
| `char` | `System.Char` | 2 bytes | one UTF-16 character | `char grade = 'A';` |
| `string` | `System.String` | varies | text | `string name = "Asha";` |
| `object` | `System.Object` | varies | any value | `object anything = 5;` |

The letters after numbers are **suffixes**. `L` means long, `f` means float and `m` means decimal. Without a suffix, `5` is an `int` and `5.0` is a `double`.

```mermaid
flowchart TD
    T[All C# types derive from System.Object]
    T --> V[Value types: hold the data itself]
    T --> R[Reference types: hold an address of the data]
    V --> V1[int, long, double, decimal, bool, char]
    V --> V2[struct, enum]
    R --> R1[string, object]
    R --> R2[class, interface, array, delegate]
```

## Code you would write at work

Choosing the right type for each field (any C# version):

```csharp
public class OrderLine
{
    public int OrderId { get; set; }        // fits SQL Server INT
    public long AuditId { get; set; }       // fits SQL Server BIGINT, grows past 2.1 billion
    public decimal UnitPrice { get; set; }  // money must be exact, so decimal
    public double DistanceKm { get; set; }  // measurement, small error is fine
    public bool IsGift { get; set; }        // SQL Server BIT
    public string ProductName { get; set; } // SQL Server NVARCHAR
}
```

Safe conversion from user input. `TryParse` does not throw on bad input:

```csharp
// .NET Framework 4.x style: declare the out variable first
int quantity;
if (!int.TryParse(textBoxQty.Text, out quantity))
{
    quantity = 1; // fall back instead of crashing on "abc"
}

// C# 7.0 and later: declare the out variable inline
if (int.TryParse(input, out var qty) && qty > 0)
{
    // qty is an int here
}
```

Catching overflow where it matters:

```csharp
int maxRows = int.MaxValue;
int wrapped = unchecked(maxRows + 1); // -2147483648, wraps silently (the default)

try
{
    int safe = checked(maxRows + 1);  // throws OverflowException instead
}
catch (OverflowException)
{
    // log and use long for this value
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| C# 1 to 2 (.NET Framework 1.x to 2.0) | All built-in types exist. Every variable needs an explicit type. | "The built-in types and their sizes have not changed since C# 1." |
| C# 3 (.NET Framework 3.5) | `var` arrives. The compiler infers the type from the right side. | "`var` is still strongly typed. The compiler fixes the type at build time." |
| C# 4 (.NET Framework 4.0) | `dynamic` arrives. The type is checked at run time instead. | "I avoid `dynamic` except for COM or very loose JSON." |
| C# 6 (.NET Framework 4.6, Visual Studio 2015) | No new types. This is the default C# version for .NET Framework 4.6.x projects built with Visual Studio 2015. | "Our 4.6.1 project started on C# 6." |
| C# 7.0 to 7.3 | Digit separators (`1_000_000`), binary literals (`0b1010`), inline `out var`, and the `default` literal (7.1). C# 7.3 is the default for .NET Framework projects in newer Visual Studio. | "On .NET Framework we can use C# 7.3 features without extra setup." |
| C# 9 (.NET 5) | Target-typed `new()`, and `nint` and `nuint` for native-size integers. .NET 5 adds the `Half` type. | "I can write `List<int> ids = new();`." |
| .NET 7 (C# 11) | `Int128` and `UInt128` types. Generic math lets one method work for all number types through interfaces like `INumber<T>`. | "Generic math is rare in business code, but I know it exists." |
| .NET 8 to .NET 10 and later | No change to the core types. Newer C# versions add syntax, not new basic types. | "The basics are the same in .NET 10." |

## Interview questions

### Q1. What is the difference between int and Int32?

**Say this first:** There is no difference. `int` is a C# alias for `System.Int32`. They compile to the same type. I use `int` in code because it is the common style.

<details>
<summary>Deeper answer</summary>

Every C# keyword type has a .NET type behind it. `string` is `System.String`, `bool` is `System.Boolean`, and `long` is `System.Int64`. The keyword never changes size by platform. An `int` is always 32 bits, on 32-bit and 64-bit machines.

The only place you must use the .NET name is when the C# keyword is not allowed. For example, you write `Int32.MaxValue` or `int.MaxValue`, and both work. Style guides and analyzers usually prefer the keyword.

</details>

**Follow-ups:**
- What is the difference between `string` and `String`? (Same answer: alias.)
- Is `int` always 4 bytes? (Yes, in C# it is always 32 bits.)

**Avoid saying:** "`Int32` is a class and `int` is a primitive." Both are the same struct, `System.Int32`.

### Q2. When do you use decimal, double and float?

**Say this first:** I use `decimal` for money, because it stores base-10 numbers exactly. I use `double` for science, measurements and maths, where tiny errors are fine. I rarely use `float`, except for graphics or to save memory.

<details>
<summary>Deeper answer</summary>

`double` and `float` are **binary floating point**. They cannot store some decimal fractions, like 0.1, exactly. So small errors add up:

```csharp
double a = 0.1 + 0.2;   // 0.30000000000000004
decimal b = 0.1m + 0.2m; // 0.3 exactly
Console.WriteLine(a == 0.3);  // False
Console.WriteLine(b == 0.3m); // True
```

`decimal` is slower and uses 16 bytes, but it is exact for money. In SQL Server, money columns are usually `DECIMAL(18,2)` or similar. EF and ADO.NET map them to C# `decimal`.

Also, dividing a `double` by zero gives `Infinity`. Dividing an `int` or a `decimal` by zero throws `DivideByZeroException`.

</details>

**Follow-ups:**
- How would you compare two doubles safely? (Check if the difference is smaller than a small tolerance.)
- Which SQL Server type maps to C# `decimal`?

**Avoid saying:** "`double` is more accurate because it is bigger." It has a bigger range, but it is not exact for decimal fractions.

### Q3. What is var? Is it the same as dynamic?

**Say this first:** `var` lets the compiler infer the type from the value on the right. The type is still fixed at compile time. `dynamic` is different: the type check happens at run time.

<details>
<summary>Deeper answer</summary>

```csharp
var count = 10;       // count is int, forever
// count = "ten";     // build error

dynamic thing = 10;
thing = "ten";        // fine at build time
thing.Foo();          // fails only at run time
```

Rules for `var`:

- It must be a local variable.
- You must give it a value on the same line.
- `var x = null;` does not build, because the compiler cannot infer a type.

I use `var` when the type is clear from the right side, like `var orders = new List<Order>();`. I write the type when it helps the reader. The page "var vs dynamic vs object" goes deeper.

</details>

**Follow-ups:**
- Can a method return `var`? (No. Only local variables can use it.)
- Does `var` make code slower? (No. The compiled code is the same.)

**Avoid saying:** "`var` is like JavaScript `var`." In C#, the type never changes after the line.

### Q4. What is the difference between int.Parse, int.TryParse and Convert.ToInt32?

**Say this first:** `int.Parse` throws an exception if the text is not a valid number. `int.TryParse` returns `false` instead of throwing. `Convert.ToInt32` returns 0 for `null`, and it can also convert other types, like `double`.

<details>
<summary>Deeper answer</summary>

| Input | `int.Parse` | `int.TryParse` | `Convert.ToInt32` |
| --- | --- | --- | --- |
| `"42"` | 42 | true, 42 | 42 |
| `"abc"` | `FormatException` | false, 0 | `FormatException` |
| `null` | `ArgumentNullException` | false, 0 | 0 |
| `"9999999999"` | `OverflowException` | false, 0 | `OverflowException` |

With a `double`, `Convert.ToInt32` rounds to the nearest even number when the value is halfway. This is called **banker's rounding**. So `Convert.ToInt32(2.5)` is 2 and `Convert.ToInt32(3.5)` is 4. A cast, `(int)2.9`, cuts off the decimals and gives 2.

For user input, I use `TryParse`, because bad input is normal and not exceptional.

</details>

**Follow-ups:**
- How do you parse a number with commas, like "1,25,000"? (Use `NumberStyles` and a culture.)
- What does `(int)-2.9` give? (-2, because a cast cuts towards zero.)

**Avoid saying:** "They are all the same." They behave differently for `null`, bad input and decimals.

### Q5. What happens when an int overflows?

**Say this first:** By default, C# does not check overflow at run time. The value wraps around, so `int.MaxValue + 1` becomes `int.MinValue`. You can use the `checked` keyword or a project setting to throw an `OverflowException` instead.

<details>
<summary>Deeper answer</summary>

The default is called **unchecked** context. It is fast, but it hides bugs. There are three ways to turn checks on:

1. Wrap one expression: `checked(a + b)`.
2. Wrap a block: `checked { ... }`.
3. Turn it on for the whole project with `<CheckForOverflowUnderflow>true</CheckForOverflowUnderflow>` in the `.csproj` file.

Constant expressions are always checked at build time. So `int x = int.MaxValue + 1;` does not build. If a value can grow past 2.1 billion, like log row IDs, I use `long` from the start.

</details>

**Follow-ups:**
- Which SQL Server type would you use for a table that may pass 2 billion rows? (`BIGINT`.)
- Does `checked` affect `double`? (No. Floating-point overflow gives infinity.)

**Avoid saying:** "C# always throws on overflow." It does not, unless you ask it to.

### Q6. What are the default values of types? Can you use a local variable before giving it a value?

**Say this first:** Fields get default values automatically: 0 for numbers, `false` for `bool`, and `null` for reference types. Local variables do not. The compiler gives an error if you read a local variable before you assign it.

<details>
<summary>Deeper answer</summary>

```csharp
public class Counter
{
    private int _total;     // starts at 0 automatically

    public void Run()
    {
        int local;
        // Console.WriteLine(local); // error CS0165: use of unassigned local variable
        local = 5;
        Console.WriteLine(local + _total); // fine
    }
}
```

You can get the default of any type with `default(T)`. Since C# 7.1, you can write `default` alone when the type is clear, like `int x = default;`.

</details>

**Follow-ups:**
- What is `default` for a struct? (Every field set to its own default.)
- What is the default of `DateTime`? (`DateTime.MinValue`, which is 1 January 0001.)

**Avoid saying:** "Local variables are 0 by default." They are not usable at all until assigned.

### Q7. What are implicit and explicit conversions?

**Say this first:** An implicit conversion is safe, so the compiler does it for you, like `int` to `long`. An explicit conversion can lose data, so you must write a cast, like `(int)myLong`.

<details>
<summary>Deeper answer</summary>

```csharp
int small = 100;
long big = small;          // implicit: every int fits in a long
double d = small;          // implicit
decimal money = small;     // implicit

long huge = 5_000_000_000L;
int cut = (int)huge;       // explicit: data is lost, gives 705032704
// decimal price = 10.5;   // error: 10.5 is a double, a cast or the m suffix is needed
decimal price = 10.5m;     // fine
```

There is no implicit conversion between `double` and `decimal` in either direction. This stops you from mixing exact and inexact numbers by mistake.

</details>

**Follow-ups:**
- What is the difference between a cast and `Convert`? (A cast cuts decimals; `Convert` rounds.)
- Can you convert a `string` to `int` with a cast? (No. Use `Parse` or `TryParse`.)

**Avoid saying:** "A cast is always safe." A cast from a bigger type can lose data silently.

## Mistakes in real projects

1. **Money in `double`.** Totals are off by tiny amounts, and reports do not match SQL Server. Fix: use `decimal` in C# and `DECIMAL(p,s)` in SQL.
2. **IDs in `int` for tables that grow fast.** The ID passes 2.1 billion and inserts fail. Fix: use `long` and `BIGINT` for log, audit and event tables.
3. **`int.Parse` on user input.** One bad value crashes the request. Fix: use `TryParse` and show a clear error.
4. **`var` everywhere, even when the type is unclear.** `var result = service.Get();` hides what `result` is. Fix: write the type when the right side does not show it.
5. **Comparing doubles with `==`.** A check like `if (total == 0.3)` fails at random. Fix: compare with a small tolerance, or use `decimal`.

## Compare with

| | `int` | `long` | `double` | `decimal` |
| --- | --- | --- | --- | --- |
| Size | 4 bytes | 8 bytes | 8 bytes | 16 bytes |
| Exact? | Yes, whole numbers | Yes, whole numbers | No, binary fraction | Yes, base-10 fraction |
| Speed | Fast | Fast | Fast | Slower |
| Use for | Counts, normal IDs | Big IDs, ticks, file sizes | Measurements, maths | Money, tax, rates |
| SQL Server match | `INT` | `BIGINT` | `FLOAT` | `DECIMAL`, `NUMERIC` |

## Where I used this

- Which fields in your project store money? Are they `decimal` in C# and `DECIMAL` in SQL Server?
- Did you ever see a rounding bug in a report or an invoice? What type caused it?
- Did you ever change a column from `INT` to `BIGINT`? Why, and what else had to change?
- Where did you replace `int.Parse` with `TryParse` after a crash?

## Remember this

- `int` is an alias for `System.Int32`. They are the same type.
- Money is `decimal` with the `m` suffix. Measurements can be `double`.
- `var` is compile-time typed. `dynamic` is run-time typed.
- Overflow wraps silently unless you use `checked`.
- Use `TryParse` for user input. `Convert.ToInt32(null)` gives 0; `int.Parse(null)` throws.
