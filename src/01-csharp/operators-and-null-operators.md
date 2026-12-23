# Operators and null operators (?., ??, ??=)

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

The most common crash in .NET is the `NullReferenceException`. A customer has no address, and the code reads `customer.Address.City`. The page shows the yellow error screen.

Before C# 6, the fix was a tower of `if (x != null)` checks. The code became long and hard to read. The null operators `?.`, `??` and `??=` fix this in one line each.

Interviewers also ask small operator questions, like `i++` versus `++i`, or what `7 / 2` gives. These look easy, but many people get them wrong under pressure.

## The idea in plain words

Think of a society security guard with a visitor register.

- **`?.`** is the guard who checks first if the flat owner is at home. If nobody is home, the guard sends the visitor back. He does not break the door. The result is `null`, not a crash.
- **`??`** is the guard's backup plan. If the owner is not home, the parcel goes to the secretary. If the left side is `null`, use the right side.
- **`??=`** is the guard filling an empty register line. If the line is empty, he writes the name now. If it is filled, he leaves it.

An **operator** is a symbol that does work on values, like `+`, `==` or `&&`. The **null operators** are operators that handle `null` safely without `if` blocks.

## How it works

1. **`a?.B`**, the **null-conditional operator**. If `a` is `null`, the whole expression gives `null` and stops there. If `a` is not `null`, it reads `a.B` as normal.
2. **`a?[0]`** does the same for an index. If the array or list is `null`, you get `null` instead of a crash.
3. **`a ?? b`**, the **null-coalescing operator**. If `a` is not `null`, the result is `a`. If `a` is `null`, the result is `b`. The right side runs only when needed.
4. **`a ??= b`**, the **null-coalescing assignment**. If `a` is `null`, it sets `a = b`. If `a` already has a value, nothing happens.
5. **Short-circuit.** `a?.B.C.D` stops at the first `null`. If `a` is `null`, C# does not touch `.C` or `.D` at all.
6. **The result type.** `customer?.Age` gives `int?`, not `int`. The result must be able to hold `null`. So you often add `?? 0` at the end.

```mermaid
flowchart LR
    A["customer?.Address?.City ?? Unknown"] --> B{customer is null?}
    B -->|yes| U[Unknown]
    B -->|no| C{Address is null?}
    C -->|yes| U
    C -->|no| D{City is null?}
    D -->|yes| U
    D -->|no| E[City value]
```

Other operators you must know:

| Group | Operators | Note |
| --- | --- | --- |
| Arithmetic | `+ - * / %` | `int / int` drops the decimals. `%` is the remainder. |
| Increment | `++ --` | `i++` gives the old value. `++i` gives the new value. |
| Comparison | `== != < > <= >=` | For classes, `==` compares references unless overloaded. |
| Logical | `&& \|\| !` | `&&` and `\|\|` skip the right side when the answer is known. |
| Bitwise | `& \| ^ ~ << >>` | `&` and `\|` on `bool` always run both sides. |
| Conditional | `cond ? a : b` | Called the **ternary operator**. |
| Type | `is`, `as`, `typeof`, `nameof` | Covered on the page "var vs dynamic vs object; is, as, casting and pattern matching". |

## Code you would write at work

Safe reading of nested data, from C# 6 (Visual Studio 2015 and .NET Framework 4.6):

```csharp
// Before C# 6: many checks
string city = "Unknown";
if (order != null && order.Customer != null && order.Customer.Address != null)
{
    city = order.Customer.Address.City ?? "Unknown";
}

// C# 6 and later: one line, same result
string city2 = order?.Customer?.Address?.City ?? "Unknown";

int itemCount = order?.Items?.Count ?? 0;   // Count is int, ?. makes it int?, ?? turns it back to int
string firstSku = order?.Items?[0]?.Sku;    // null if order or Items is null
```

Guard clauses and safe events:

```csharp
public class OrderService
{
    private readonly IOrderRepository _repository;
    public event EventHandler OrderPlaced;

    public OrderService(IOrderRepository repository)
    {
        // C# 7.0 throw expression: fail fast if DI gave us null
        _repository = repository ?? throw new ArgumentNullException(nameof(repository));
    }

    protected void OnOrderPlaced()
    {
        // ?. reads the event once, so another thread cannot make it null between check and call
        OrderPlaced?.Invoke(this, EventArgs.Empty);
    }
}
```

Lazy loading with `??=`, from C# 8:

```csharp
private List<Country> _countries;

public List<Country> GetCountries()
{
    // Load from SQL Server only the first time. Later calls reuse the list.
    _countries ??= _repository.LoadCountries();
    return _countries;
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| C# 1 (.NET Framework 1.0) | Arithmetic, logical, bitwise and ternary operators. No null operators. | "We wrote `if (x != null)` checks by hand." |
| C# 2 (.NET Framework 2.0) | `??` arrives, together with nullable value types like `int?`. | "`??` is older than most people think. It came with C# 2." |
| C# 6 (.NET Framework 4.6, Visual Studio 2015) | `?.` and `?[]` arrive. `nameof` arrives too. | "Our .NET Framework 4.6.1 code uses `?.` everywhere." |
| C# 7.0 | Throw expressions: `x ?? throw new ...`. `is null` checks. | "I use `?? throw` for guard clauses in constructors." |
| C# 8 (.NET Core 3.0) | `??=` arrives. Nullable reference types add the `!` null-forgiving operator. | "Officially C# 8 needs .NET Core 3.0 or later. Some teams use `??=` on .NET Framework by raising `LangVersion`, but that is not officially supported." |
| C# 9 (.NET 5) | `is not null` reads better than `!= null`. Patterns can use `and`, `or` and `not`. | "I write `if (x is not null)`, because `!=` can be overloaded." |
| C# 11 (.NET 7) | `>>>`, the unsigned right shift operator. | "Rare in business code." |
| C# 14 (.NET 10) | **Null-conditional assignment**: `customer?.Name = "Asha";` assigns only if `customer` is not `null`. | "In .NET 10, `?.` can be used on the left side of an assignment too." |

## Interview questions

### Q1. What does the ?. operator do?

**Say this first:** It is the null-conditional operator. If the object on the left is `null`, the whole expression returns `null` instead of throwing a `NullReferenceException`. It came in C# 6.

<details>
<summary>Deeper answer</summary>

`?.` short-circuits the rest of the chain. In `a?.B.C`, if `a` is `null`, C# does not read `.C`. So you do not need `?.` before every dot, only where a value can really be `null`.

The result type becomes nullable. `string?.Length` gives `int?`. So you usually combine it with `??`:

```csharp
int length = name?.Length ?? 0;
```

There is also `?[]` for indexes: `orders?[0]` returns `null` if `orders` is `null`. Note: `?[]` does not protect you from an empty list. `orders?[0]` on an empty list still throws `ArgumentOutOfRangeException`.

</details>

**Follow-ups:**
- What type does `customer?.Age` return if `Age` is `int`? (`int?`.)
- Does `?.` hide bugs? (It can, if a value should never be `null`. Then a crash is better.)

**Avoid saying:** "`?.` checks for empty strings too." It only checks for `null`.

### Q2. What is the difference between ?? and ??=?

**Say this first:** `a ?? b` returns `a` if it is not `null`, otherwise `b`. It does not change `a`. `a ??= b` assigns `b` to `a` only when `a` is `null`. `??` came in C# 2 and `??=` came in C# 8.

<details>
<summary>Deeper answer</summary>

```csharp
string name = null;
string shown = name ?? "Guest";   // shown = "Guest", name is still null

name ??= "Guest";                 // now name = "Guest"
name ??= "Admin";                 // no change, name is already set
```

The right side runs only when the left side is `null`. So `_cache ??= LoadFromDatabase();` calls the database only the first time. `??` is also right-associative. `a ?? b ?? c` means `a ?? (b ?? c)`, so it returns the first non-null value.

</details>

**Follow-ups:**
- Is `_cache ??= Load()` thread-safe? (No. Two threads can both see `null` and both load. Use `Lazy<T>` or a lock.)
- Can you use `??` with a non-nullable `int`? (No. The left side must be able to be `null`.)

**Avoid saying:** "`??=` is the same as `=`." It assigns only when the value is `null`.

### Q3. What is the result of `int? a = null; int r = a ?? 0 + 5;`? What if a is 2?

**Say this first:** When `a` is `null`, `r` is 5. When `a` is 2, `r` is 2, not 7. The `??` operator has very low precedence, so C# reads it as `a ?? (0 + 5)`.

<details>
<summary>Deeper answer</summary>

**Precedence** is the order in which C# applies operators, like multiplication before addition. `??` is lower than arithmetic and comparison operators. It is just above the ternary `?:` and assignment.

If you want "a or 0, then add 5", use brackets:

```csharp
int? a = 2;
int wrong = a ?? 0 + 5;    // 2
int right = (a ?? 0) + 5;  // 7
```

My rule: when I mix `??` with other operators, I always add brackets. It makes the intent clear to the next reader.

</details>

**Follow-ups:**
- What does `a ?? b ?? c` return? (The first value that is not `null`.)
- Which runs first, `&&` or `||`? (`&&` has higher precedence.)

**Avoid saying:** "C# reads left to right, so it is 7." Precedence decides, not reading order.

### Q4. What is the difference between i++ and ++i?

**Say this first:** Both add 1 to `i`. `i++` gives back the old value, then adds 1. `++i` adds 1 first, then gives back the new value. The difference only matters when you use the result in the same expression.

<details>
<summary>Deeper answer</summary>

```csharp
int i = 5;
int a = i++;   // a = 5, i = 6
int b = ++i;   // b = 7, i = 7
```

The first form is called **post-increment**. The second is called **pre-increment**. In a `for` loop like `for (int i = 0; i < n; i++)`, both forms work the same, because the result is not used.

A classic trick question:

```csharp
int x = 5;
x = x++;       // x is still 5: the old value 5 is saved, x becomes 6, then 5 is assigned back
```

</details>

**Follow-ups:**
- Is `i++` thread-safe? (No. Use `Interlocked.Increment(ref i)`.)
- What is `x += x++ + ++x` when `x` is 1? (Avoid code like this. It gives 5, but nobody should have to work that out.)

**Avoid saying:** "`++i` is faster in C#." For an `int`, the compiler makes them the same speed.

### Q5. What is the difference between && and &?

**Say this first:** `&&` is the conditional AND. It skips the right side when the left side is `false`. `&` on `bool` always runs both sides. On numbers, `&` is a bitwise AND.

<details>
<summary>Deeper answer</summary>

The skip is called **short-circuit evaluation**. It matters when the right side depends on the left side:

```csharp
// safe: IsActive is read only when user is not null
if (user != null && user.IsActive) { Show(user); }

// crashes when user is null: both sides run
if (user != null & user.IsActive) { Show(user); }
```

The same rule applies to `||` and `|`. `||` skips the right side when the left side is `true`. Bitwise use looks like this: `5 & 3` is 1, because `101 & 011` is `001`. Bitwise operators are common with `[Flags]` enums.

</details>

**Follow-ups:**
- What does `^` do on two `bool` values? (XOR: true when exactly one is true.)
- When would you want `&` on bools? (When both sides must run, like two validations that both log errors.)

**Avoid saying:** "They are the same, `&&` is just the newer syntax." Only `&&` short-circuits.

### Q6. What does 7 / 2 give in C#? And -7 % 3?

**Say this first:** `7 / 2` is 3, because dividing two integers drops the decimals. Write `7 / 2.0` or `7m / 2` to get 3.5. `-7 % 3` is -1, because the remainder takes the sign of the left number.

<details>
<summary>Deeper answer</summary>

| Expression | Result | Why |
| --- | --- | --- |
| `7 / 2` | `3` | Integer division cuts towards zero |
| `-7 / 2` | `-3` | Cuts towards zero, not down |
| `7 / 2.0` | `3.5` | One side is `double`, so the result is `double` |
| `7 % 3` | `1` | Remainder |
| `-7 % 3` | `-1` | Sign follows the left side |
| `5 / 0` | `DivideByZeroException` | Integer division by zero throws |
| `5.0 / 0` | `Infinity` | `double` division by zero does not throw |

A real bug: `int percent = done / total * 100;` gives 0 for 3 out of 4. Fix it with `done * 100 / total`, or use `decimal`.

</details>

**Follow-ups:**
- How do you check if a number is even? (`n % 2 == 0`.)
- What does `Math.Round(2.5)` give? (2. It uses banker's rounding by default. Pass `MidpointRounding.AwayFromZero` to get 3.)

**Avoid saying:** "`7 / 2` gives 3.5." Not with two integers.

### Q7. What is the ! operator after a variable, like name!.Length?

**Say this first:** It is the null-forgiving operator from C# 8. It tells the compiler, "I know this is not null, stop warning me." It does nothing at run time. If the value is really `null`, the code still crashes.

<details>
<summary>Deeper answer</summary>

It only matters when **nullable reference types** are on. That feature makes the compiler warn you when a value might be `null`. Sometimes you know better than the compiler, like after a check it cannot see. Then you write `!` to remove the warning.

Use it rarely. Each `!` is a place where you turned off a safety check. Prefer a real check, or `??` with a default. The page "Nullable value types and nullable reference types" covers this in detail.

</details>

**Follow-ups:**
- What is the difference between `!value` and `value!`? (The first is logical NOT. The second is null-forgiving.)
- How do you turn on nullable reference types? (`<Nullable>enable</Nullable>` in the `.csproj`.)

**Avoid saying:** "`!` converts null to a default value." It changes nothing at run time.

## Mistakes in real projects

1. **`?.` everywhere, even where `null` is a bug.** The code never crashes, but it shows empty data and hides the real problem. Fix: use `?.` only where `null` is a valid state. Fail fast with `?? throw` elsewhere.
2. **Forgetting brackets with `??`.** `total ?? 0 * rate` multiplies only the `0`. Fix: write `(total ?? 0) * rate`.
3. **Integer division in percentages.** `passed / total * 100` gives 0. Fix: multiply first, or convert to `decimal`.
4. **Using `&` instead of `&&` in a null check.** Both sides run, and the second side crashes. Fix: use `&&` and `||` for conditions.
5. **`??=` used as a cache in multi-threaded code.** Two requests both load the data. Fix: use `Lazy<T>`, `IMemoryCache` or a lock.

## Compare with

| | `?.` | `??` | `??=` | `?:` |
| --- | --- | --- | --- | --- |
| Question it answers | "Is this null? Then stop." | "Is this null? Then use that." | "Is this null? Then fill it." | "Is this true? Then A, else B." |
| Changes a variable | No (C# 14 allows it on the left of `=`) | No | Yes | No |
| Example | `user?.Name` | `name ?? "Guest"` | `list ??= new()` | `age >= 18 ? "Adult" : "Minor"` |
| Since | C# 6 | C# 2 | C# 8 | C# 1 |

## Where I used this

- Where did a `NullReferenceException` happen in production? Would `?.` have hidden it or fixed it?
- Do you use `?? throw new ArgumentNullException(...)` in your constructors?
- Did you ever find an integer division bug in a report or a progress bar?
- Which C# version does your .NET Framework 4.6.1 project build with? Can you use `??=` there?

## Remember this

- `?.` returns `null` instead of crashing. The result type becomes nullable.
- `??` gives a fallback. `??=` fills a variable only if it is `null`.
- `??` has low precedence. Add brackets when you mix it with maths.
- `i++` gives the old value; `++i` gives the new value.
- `7 / 2` is 3. `&&` short-circuits; `&` does not.
