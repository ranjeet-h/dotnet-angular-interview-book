# var vs dynamic vs object; is, as, casting and pattern matching

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A payment API returns different objects: `CardPayment`, `UpiPayment` or `NetBankingPayment`. Your code gets them as one base type and must do different work for each. Old code did `if (p is CardPayment)` and then cast again. That checks the type twice and breaks when someone gets the cast wrong.

At the same time, people mix up three ways to hold "some value": `var`, `dynamic` and `object`. One is checked by the compiler, one is checked only at run time, and one needs a cast. Picking the wrong one gives slow code or run-time crashes. This page covers both topics, because interviewers ask them together.

## The idea in plain words

Think of three parcels at a courier office.

- **var** is a parcel with a label the clerk writes for you, from what is inside. Once written, the label cannot change. The clerk checks it at the counter.
- **object** is a parcel labelled only "Item". Anything fits. To use what is inside, you must open it and say what it is. That is a **cast**.
- **dynamic** is a parcel with no label that nobody checks at the counter. It is checked only when someone opens it at the destination. If it is wrong, the problem shows up there, at run time.

For checking types:

- **is** asks "Is this parcel a laptop?" and gives yes or no.
- **as** says "Treat it as a laptop, or give me nothing (null)".
- A **cast** says "This is a laptop", and throws an error if it is not.
- **Pattern matching** asks "Is it a laptop? If yes, give it to me as one", all in one step.

## How it works

1. **var** (C# 3): the compiler works out the type from the right side. `var total = 10m;` makes `total` a `decimal`, forever. It is the same as writing the type. It works only for local variables, and the variable must be given a value at once.
2. **object**: every type comes from `System.Object`. An `object` variable can hold anything. To use the real members, you cast it back. Putting a value type into `object` is called **boxing**. It copies the value to the heap.
3. **dynamic** (C# 4): the compiler skips type checks. At run time, the **DLR** (Dynamic Language Runtime) looks up the member. If it is not there, you get `RuntimeBinderException`.
4. **is** tests a type and returns `bool`. It is true for the type and for any type that inherits from it.
5. **as** converts to a reference type or a nullable type. It returns null if the conversion fails.
6. **A cast** `(T)x` converts or throws `InvalidCastException`.
7. **Pattern matching** (C# 7 and later) tests and extracts in one step: `if (p is CardPayment card)`. Later versions added patterns for properties, ranges, `and`, `or`, `not` and lists.

```mermaid
flowchart TD
    Q{You have a base-type value and need the real type}
    Q -->|Just need yes or no| IS["x is T"]
    Q -->|Test and use it| PM["x is T t  (pattern)"]
    Q -->|Fine to get null on failure| AS["x as T"]
    Q -->|Sure it is T, crash if not| CAST["(T)x"]
    Q -->|Many types or rules| SW["switch expression with patterns"]
```

## Code you would write at work

Type checks on .NET Framework 4.6.1 with C# 7.3:

```csharp
public decimal GetFee(Payment payment)
{
    // Pattern matching: test and get a typed variable in one step
    if (payment is CardPayment card)
        return card.IsInternational ? payment.Amount * 0.03m : payment.Amount * 0.02m;

    // switch with type patterns and "when" (C# 7)
    switch (payment)
    {
        case UpiPayment upi when upi.Amount > 2000m: return 0m; // business rule: free above 2000
        case UpiPayment _:                            return 1m;
        case null: throw new ArgumentNullException(nameof(payment));
        default:   return 5m;
    }
}
```

The same rules in .NET 8 and later, with a switch expression and newer patterns:

```csharp
// C# 9+ relational and logical patterns, C# 10 extended property patterns
public decimal GetFee(Payment payment) => payment switch
{
    CardPayment { IsInternational: true } c => c.Amount * 0.03m,
    CardPayment c                           => c.Amount * 0.02m,
    UpiPayment { Amount: > 2000m }          => 0m,
    UpiPayment                              => 1m,
    NetBankingPayment { Bank.Code: "SBI" }  => 3m,   // nested property, C# 10
    null => throw new ArgumentNullException(nameof(payment)),
    _    => 5m                                         // discard: everything else
};
```

`var`, `object` and `dynamic` side by side:

```csharp
var count = 5;          // int, fixed at compile time
// count = "five";      // compile error

object box = 5;         // boxed int
int n = (int)box + 1;   // needs a cast to use it

dynamic d = 5;
d = "five";             // allowed: checked only at run time
int len = d.Length;     // works now, because d is a string
// d.Foo();             // compiles, but throws RuntimeBinderException at run time

var anon = new { Id = 1, Name = "Asha" }; // anonymous type: only var can hold it
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| C# 1 and 2 | `object`, casts, `is` (type test only) and `as`. | "The old way was `is` then a cast, or `as` then a null check." |
| C# 3 (.NET Framework 3.5) | `var` and anonymous types, for LINQ. | "`var` came with LINQ, mainly for anonymous types." |
| C# 4 (.NET Framework 4.0) | `dynamic` and the DLR. MVC's `ViewBag` is `dynamic`. | "`ViewBag` in MVC is dynamic, so typos fail only at run time." |
| C# 7 and 7.3 (default for .NET Framework) | Type patterns: `x is T t`, `case T t when ...`, `is null`. | "On .NET Framework 4.6.1, I can use `is T t` and `switch` with `when`." |
| C# 8 (.NET Core 3.0) | Switch expressions, property patterns, tuple patterns, positional patterns. | "Switch expressions replace long if-else chains." |
| C# 9 (.NET 5) | Relational patterns (`> 100`), `and`, `or`, `not`, and `is not null`. | "I write `if (x is not null)` and `Age: >= 18 and < 60`." |
| C# 10 (.NET 6) | Extended property patterns: `{ Address.City: "Pune" }`. | "I can match nested properties without nested braces." |
| C# 11 (.NET 7) | List patterns: `[first, .., last]`, `[1, 2, ..]`. | "List patterns match arrays and lists by shape." |
| C# 12 to 14 (.NET 8 to .NET 10) | No big changes to these features. | "Same features, used more widely." |
| C# 15 (.NET 11) | Union types and `closed` classes let a `switch` cover every case without a default arm. | "C# 15 makes some switches complete. I check the docs for my version." |

## Interview questions

### Q1. What is the difference between var, object and dynamic?

**Say this first:** `var` is typed at compile time; the compiler picks the type from the value, and it never changes. `object` can hold anything, but you need a cast to use its real members. `dynamic` skips compile-time checks, and members are looked up at run time.

<details>
<summary>Deeper answer</summary>

| | var | object | dynamic |
| --- | --- | --- | --- |
| Type checked | compile time | compile time, as `object` | run time |
| Can change type later | no | holds any type | yes |
| Cast needed to use members | no | yes | no |
| IntelliSense | yes | only `object` members | no |
| Error if wrong | compile error | `InvalidCastException` | `RuntimeBinderException` |
| Where allowed | local variables only | anywhere | anywhere |

`dynamic` is slower, because the DLR binds each call at run time. It caches the result, so repeat calls are faster.

</details>

**Follow-ups:**
- When would you use `dynamic`? (COM or Office interop, dynamic JSON, `ViewBag`.)
- Is `var` slower than writing the type? (No. The IL is the same.)

**Avoid saying:** "var is like JavaScript var, it can hold anything." C# `var` is strongly typed.

### Q2. What are the rules for var?

**Say this first:** `var` works only for local variables. You must give it a value in the same line, and the value cannot be a bare `null`. After that the type is fixed. You cannot use it for fields, parameters or return types.

<details>
<summary>Deeper answer</summary>

```csharp
var a = 10;          // int
var b = 10L;         // long
var c = 10.5;        // double, not decimal
var d = new List<string>();
// var e;            // error: must be initialized
// var f = null;     // error: no type to infer
var g = (string)null; // allowed, type is string
```

Use `var` when the type is clear from the right side, like `new` or a cast. Write the type when it is not clear, like `var x = GetData();`.

</details>

**Follow-ups:**
- Why do you need `var` for anonymous types?
- Does `var` with LINQ give `IEnumerable` or `IQueryable`? (Whatever the query returns. With EF it is usually `IQueryable<T>`.)

**Avoid saying:** "You can use var for class fields."

### Q3. What is the difference between `is`, `as` and a cast?

**Say this first:** `is` checks the type and returns true or false. `as` converts and returns null if it fails, but only for reference and nullable types. A cast converts and throws `InvalidCastException` if it fails.

<details>
<summary>Deeper answer</summary>

```csharp
object o = "hello";

bool isText = o is string;   // true
string s1 = o as string;     // "hello"
int? n1 = o as int?;         // null, no exception
string s2 = (string)o;       // "hello"
int n2 = (int)o;             // InvalidCastException
// int n3 = o as int;        // compile error: int cannot be null
```

`as` never calls your user-defined conversion operators. A cast does, if the compiler can see one. Since C# 7, `if (o is string s)` is the best choice when you test and use the value.

</details>

**Follow-ups:**
- Why is `is` then a cast slower than `as` then a null check? (It checks the type twice.)
- When is a cast better than `as`? (When the wrong type is a bug, and you want to fail fast with a clear error.)

**Avoid saying:** "`as` is always better because it does not throw." A silent null can hide the bug and fail later with a `NullReferenceException`.

### Q4. Why does this unboxing throw?

```csharp
object o = 5;        // boxed int
long l = (long)o;    // ?
```

**Say this first:** It throws `InvalidCastException`. You can unbox only to the exact value type that was boxed. Here that is `int`. To get a `long`, unbox to `int` first: `(long)(int)o`.

<details>
<summary>Deeper answer</summary>

A normal `int` to `long` cast works because the compiler knows both types. With `object`, the compiler only knows "object to long", so it emits an unbox to `long`. At run time the box holds an `int`, so the unbox fails.

```csharp
long ok = (long)(int)o;           // unbox to int, then widen to long
long alsoOk = Convert.ToInt64(o); // Convert handles many types
```

This often happens with `reader["Total"]` in ADO.NET or values from `DataTable`. The SQL type decides the boxed type. An `INT` column boxes an `int`. A `BIGINT` column boxes a `long`.

</details>

**Follow-ups:**
- What is boxing, and why does it cost memory?
- What does `Convert.ToInt32(null)` return? (0. But `int.Parse(null)` throws.)

**Avoid saying:** "It works because int fits in long."

### Q5. What is pattern matching in C#?

**Say this first:** Pattern matching tests a value against a shape and pulls out data in one step. For example, `if (p is CardPayment card)` checks the type and gives me a typed variable. Newer versions add property, relational, logical and list patterns, mostly used in switch expressions.

<details>
<summary>Deeper answer</summary>

Main patterns:

| Pattern | Example | Version |
| --- | --- | --- |
| Type / declaration | `x is Customer c` | C# 7 |
| Constant | `x is null`, `case 0:` | C# 7 |
| Property | `{ Status: "Paid" }` | C# 8 |
| Tuple / positional | `(isMember, isNew) switch { (true, _) => ... }` | C# 8 |
| Relational | `> 100`, `<= 0` | C# 9 |
| Logical | `and`, `or`, `not` | C# 9 |
| Extended property | `{ Address.City: "Pune" }` | C# 10 |
| List | `[first, .., last]` | C# 11 |

```csharp
// C# 9+: a GST slab, written as data rules
static decimal GstRate(decimal price) => price switch
{
    <= 0m            => throw new ArgumentOutOfRangeException(nameof(price)),
    < 1000m          => 0.05m,
    >= 1000m and < 5000m => 0.12m,
    _                => 0.18m
};
```

The rates here are only an example of the syntax.

</details>

**Follow-ups:**
- What is the difference between a switch statement and a switch expression?
- What happens if no arm matches in a switch expression? (The compiler warns. At run time it throws an exception.)

**Avoid saying:** "Pattern matching is regex for objects." It is about types and shapes, not text.

### Q6. What is the difference between `x is null` and `x == null`?

**Say this first:** `x is null` always checks for a real null reference. `x == null` calls the `==` operator, and a type can overload `==` to do something else. So `is null` is safer, and since C# 9 I also use `is not null`.

<details>
<summary>Deeper answer</summary>

In most code both give the same answer. The difference shows with types that overload `==`. For example, Unity game objects compare "destroyed" objects as equal to null. In an `==` overload itself, `x == null` causes endless recursion, so `is null` is the only safe check there.

</details>

**Follow-ups:**
- What does `is not` do in C# 9?
- Can you overload `is`? (No.)

**Avoid saying:** "They are always the same." Overloaded `==` can change the result.

### Q7. When is dynamic a bad choice, and when is it useful?

**Say this first:** It is a bad choice for normal business code, because typos fail only at run time and there is no IntelliSense. It is useful for COM and Office interop, for quick reads of JSON with unknown shape, and it is what MVC's `ViewBag` uses.

<details>
<summary>Deeper answer</summary>

Limits of `dynamic`:

- Extension methods do not work on a `dynamic` receiver. A call like `d.Count()` fails at run time.
- A LINQ call with a lambda on a `dynamic`, like `d.Where(x => x)`, does not compile.
- You cannot pass a lambda directly to a dynamic call without a cast.
- On .NET Framework, the project needs a reference to `Microsoft.CSharp`.

For JSON, a typed DTO class is better. If the shape is unknown, `JsonElement` (System.Text.Json) or `JObject` (Newtonsoft.Json) is safer than `dynamic`. In MVC, a strongly typed view model is better than `ViewBag`.

</details>

**Follow-ups:**
- What is `ExpandoObject`? (An object you can add members to at run time, used with `dynamic`.)
- What is the difference between `ViewBag` and `ViewData`? (`ViewData` is a dictionary. `ViewBag` is a `dynamic` wrapper over the same data.)

**Avoid saying:** "dynamic is the same as object." `object` is checked at compile time. `dynamic` is not.

### Q8. What is the difference between `is`, `GetType()` and `typeof`?

**Say this first:** `x is Animal` is true for `Animal` and for any class that inherits from it. `x.GetType() == typeof(Animal)` is true only for the exact type. `typeof(T)` gets the `Type` object at compile time, and `GetType()` gets it from an object at run time.

<details>
<summary>Deeper answer</summary>

```csharp
class Animal { }
class Dog : Animal { }

Animal a = new Dog();
Console.WriteLine(a is Animal);                  // True
Console.WriteLine(a is Dog);                     // True
Console.WriteLine(a.GetType() == typeof(Animal)); // False
Console.WriteLine(a.GetType() == typeof(Dog));    // True
```

Use `is` for normal checks. Use exact type checks only when inheritance must not count, which is rare.

</details>

**Follow-ups:**
- What does `GetType()` do on a null reference? (It throws `NullReferenceException`.)
- What is `typeof(List<>)`? (An open generic type, used in reflection and DI registration.)

**Avoid saying:** "`is` checks the exact type."

## Mistakes in real projects

1. **`as` with no null check.** The code fails later with a `NullReferenceException` far from the real cause. Fix: use `is T t`, or a cast if the wrong type is a bug.
2. **`is` then a cast.** The type is checked twice and the code is longer. Fix: use `if (x is T t)`.
3. **Wrong unboxing from ADO.NET.** `(long)reader["Count"]` throws when the column is `INT`. Fix: unbox to the exact type, or use `reader.GetInt32(...)`.
4. **`dynamic` for API data.** A renamed JSON field breaks production with `RuntimeBinderException`. Fix: use a typed DTO.
5. **`var` that hides the type.** `var result = Process();` makes reviews hard. Fix: write the type when the right side does not show it.

## Compare with

| | is | as | cast `(T)x` | pattern `x is T t` |
| --- | --- | --- | --- | --- |
| Result | `bool` | `T` or null | `T` | `bool` plus a typed variable |
| On failure | false | null | `InvalidCastException` | false |
| Works with value types | yes | only nullable types | yes | yes |
| Calls user-defined conversions | no | no | yes | no |
| Best for | yes/no checks | optional conversion | "must be this type" | test and use |

Related pages: [Value types vs reference types, boxing and unboxing](value-types-vs-reference-types-boxing-and-unboxing.md) and [Modern C# in one place](modern-csharp-in-one-place.md).

## Where I used this

- Did you have a base class with many subtypes, like payments, notifications or documents? How did you branch on the type?
- Did you replace an `if-else` chain with a switch expression in .NET Core code?
- Did you use `ViewBag` in MVC, and did a typo ever break a view?
- Did you hit `InvalidCastException` when reading values from a `DataTable` or `SqlDataReader`?

## Remember this

- var: compile-time type, locals only. object: needs a cast. dynamic: checked at run time.
- is: bool. as: null on failure. Cast: throws on failure.
- Unbox only to the exact boxed type.
- Use `x is T t` to test and use in one step (C# 7, works on .NET Framework).
- Switch expressions with property, relational and logical patterns need C# 8 and 9.
