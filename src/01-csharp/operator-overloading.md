# Operator overloading

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your billing code has a `Money` type with an amount and a currency. To add two bills, the team writes `bill1.Add(bill2)`. To compare, they write `bill1.IsEqualTo(bill2)`. Long formulas become hard to read.

Worse, someone writes `bill1 == bill2` on two `Money` objects with the same amount. For a class, it returns `false`, because `==` compares references by default. Operator overloading lets you write `bill1 + bill2` and `bill1 == bill2`, and have them mean what the business means.

## The idea in plain words

Think of the "+" key on a calculator and on a cash register at a shop. Both have a "+" key. On the calculator it adds numbers. On the register it adds an item to the bill, with tax. Same symbol, but each machine decides what it means for its own data.

**Operator overloading** means you define what an operator like `+`, `-`, `==` or `<` does for your own type. You write it as a `public static` method with the keyword `operator`.

## How it works

1. You add a method like `public static Money operator +(Money a, Money b)` to your type.
2. At least one parameter must be the type that holds the operator. You cannot change how `+` works for two `int` values.
3. When the compiler sees `a + b`, it looks at the **compile-time types** of `a` and `b`. It finds the matching `operator +` and calls it.
4. Some operators come in pairs. If you define `==`, you must define `!=`. The same goes for `<` and `>`, and for `<=` and `>=`.
5. When you define `a + b`, you get `a += b` for free. The compiler turns `a += b` into `a = a + b`.
6. You can also define **conversion operators**. An `implicit` conversion happens without a cast. An `explicit` conversion needs a cast like `(decimal)money`.

Operators you **can** overload:

| Kind | Operators |
| --- | --- |
| Unary (one value) | `+`, `-`, `!`, `~`, `++`, `--`, `true`, `false` |
| Arithmetic | `+`, `-`, `*`, `/`, `%` |
| Bitwise and shift | `&`, `|`, `^`, `<<`, `>>`, and `>>>` from C# 11 |
| Comparison (in pairs) | `==` and `!=`, `<` and `>`, `<=` and `>=` |

Operators you **cannot** overload: `=`, `.`, `?:`, `??`, `new`, `is`, `as`, `typeof`, `&&`, `||`, and `[]`. For `[]`, write an indexer. For casts, write a conversion operator. `&&` and `||` work on your type if you define `&`, `|`, `true` and `false`.

## Code you would write at work

A `Money` type with `+`, `==` and a conversion. It works on C# 7.3, so it runs on .NET Framework 4.6.1:

```csharp
public readonly struct Money : IEquatable<Money>
{
    public decimal Amount { get; }
    public string Currency { get; }

    public Money(decimal amount, string currency) { Amount = amount; Currency = currency; }

    public static Money operator +(Money a, Money b)
    {
        // Business rule: never add rupees to dollars by mistake
        if (a.Currency != b.Currency) throw new InvalidOperationException("Currency mismatch");
        return new Money(a.Amount + b.Amount, a.Currency);
    }

    public static bool operator ==(Money a, Money b) => a.Equals(b);
    public static bool operator !=(Money a, Money b) => !a.Equals(b); // required pair for ==

    // Keep Equals and GetHashCode in line with ==, so Dictionary and LINQ agree with it
    public bool Equals(Money other) => Amount == other.Amount && Currency == other.Currency;
    public override bool Equals(object obj) => obj is Money m && Equals(m);
    public override int GetHashCode() => (Amount, Currency).GetHashCode(); // needs ValueTuple on 4.6.1

    // Explicit, because turning Money into a plain number drops the currency
    public static explicit operator decimal(Money m) => m.Amount;
}
```

Using it reads like the business rule:

```csharp
var total = new Money(500m, "INR") + new Money(250m, "INR");
total += new Money(50m, "INR");          // uses operator + automatically
bool same = total == new Money(800m, "INR"); // true: value equality
decimal raw = (decimal)total;            // explicit cast needed
```

On C# 9 and later, a `record` writes `==`, `!=`, `Equals` and `GetHashCode` for you:

```csharp
// C# 9+ (.NET 5 and later)
public record Money(decimal Amount, string Currency)
{
    public static Money operator +(Money a, Money b) =>
        a.Currency == b.Currency
            ? new Money(a.Amount + b.Amount, a.Currency)
            : throw new InvalidOperationException("Currency mismatch");
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| C# 1 to 7.3 (.NET Framework 4.x) | `public static` operator methods, conversion operators, pair rules. Same as today. | "Operator overloading has been in C# from version 1. The rules have not changed much." |
| C# 7 | `is null` checks do not call your `==`. That helps avoid recursion inside `==`. | "Inside an `==` overload, I check for null with `is null` or `ReferenceEquals`." |
| C# 9 (.NET 5) | `record` types generate value-based `==` and `!=`. | "For value objects I now use records. They give equality for free." |
| C# 11 (.NET 7) | **Static abstract interface members**. This powers **generic math**: interfaces like `INumber<T>` and `IAdditionOperators<,,>`. Also `checked` operators and `>>>`. | "Since .NET 7 a generic method can use `+` on `T`, through generic math interfaces." |
| C# 14 (.NET 10) | Adds user-defined compound assignment operators, like `+=`, written as instance methods. Before this, `+=` always used `+`. | "C# 14 lets a type define `+=` itself, to avoid making a new object. Check the docs for the exact syntax." |

## Interview questions

### Q1. What is operator overloading?

**Say this first:** Operator overloading lets me define what an operator like `+` or `==` means for my own type. I write a `public static` method with the `operator` keyword. For example, `Money + Money` can add amounts and check the currency.

<details>
<summary>Deeper answer</summary>

It is a form of **compile-time polymorphism**. The same symbol does different work for different types. The compiler picks the operator by the static types of the operands. Good uses are value types from the business: money, quantity, date ranges, vectors, matrix math. Do not use it where the meaning is not obvious. `customer + order` confuses readers.

</details>

**Follow-ups:**
- Is operator overloading compile-time or run-time polymorphism?
- Give a real example from the .NET library. (`string` overloads `==`; `DateTime` overloads `-` to give a `TimeSpan`.)

**Avoid saying:** "We use it to make code shorter." The goal is clear meaning, not short code.

### Q2. What are the rules for overloading operators?

**Say this first:** The method must be `public` and `static`. At least one parameter must be the containing type. Some operators must come in pairs: `==` with `!=`, `<` with `>`, and `<=` with `>=`.

<details>
<summary>Deeper answer</summary>

- Unary operators take one parameter. Binary operators take two.
- You cannot invent new symbols, like `**`.
- You cannot change precedence. `*` still runs before `+`.
- If you overload `==`, the compiler warns you to override `Equals` and `GetHashCode` too.
- `++` and `--` are one method. C# handles the prefix and postfix forms for you.
- `true` and `false` must be overloaded together.

</details>

**Follow-ups:**
- Which operators cannot be overloaded?
- Can you overload `+=`? (Not directly before C# 14. It uses `+`.)

**Avoid saying:** "Operator methods can be instance methods." Before C# 14 they are always static. C# 14 adds instance compound assignment only.

### Q3. If you overload `==`, what else must you do?

**Say this first:** I must also overload `!=`. I should override `Equals(object)` and `GetHashCode()` so they give the same answer as `==`. I usually also implement `IEquatable<T>`.

<details>
<summary>Deeper answer</summary>

`Dictionary`, `HashSet`, LINQ `Distinct` and `Contains` call `Equals` and `GetHashCode`, not `==`. If `==` says two objects are equal but `GetHashCode` differs, a `HashSet` keeps both. Bugs like this are hard to find. The rule: equal objects must return the same hash code.

</details>

**Follow-ups:**
- What happens to a `Dictionary` if `GetHashCode` changes after you add a key?
- Why does `IEquatable<T>` help a struct? (It avoids boxing in `Equals`.)

**Avoid saying:** "Only `==` is needed. `Equals` is separate." They must agree, or collections break.

### Q4. Why can an `==` overload crash with StackOverflowException?

**Say this first:** If you write `if (a == null)` inside your own `operator ==`, it calls itself again and again. That is endless recursion, and the stack overflows. Use `a is null` or `ReferenceEquals(a, null)` instead.

<details>
<summary>Deeper answer</summary>

```csharp
public sealed class Customer
{
    public int Id { get; set; }

    public static bool operator ==(Customer a, Customer b)
    {
        // if (a == null) ...  -> calls this method again: stack overflow
        if (ReferenceEquals(a, b)) return true;  // same object, or both null
        if (a is null || b is null) return false; // "is null" does not call operator ==
        return a.Id == b.Id;
    }
    public static bool operator !=(Customer a, Customer b) => !(a == b);
    public override bool Equals(object obj) => obj is Customer c && c.Id == Id;
    public override int GetHashCode() => Id.GetHashCode();
}
```

A `StackOverflowException` cannot be caught. The whole process stops, so this bug takes down the app.

</details>

**Follow-ups:**
- Why does `is null` not call the overload?
- Is it a good idea to overload `==` on an entity class? (Usually no. Entities are compared by identity. Value objects are a better fit.)

**Avoid saying:** "Wrap it in try-catch." You cannot catch a stack overflow.

### Q5. Are overloaded operators virtual? What does this print?

**Say this first:** No. Operators are static, so the compiler picks one by the declared type, not the run-time type. If both variables are declared as `object`, `==` compares references, even if they hold equal strings.

<details>
<summary>Deeper answer</summary>

```csharp
string s1 = "hello";
string s2 = new string("hello".ToCharArray()); // same text, different object
object o1 = s1, o2 = s2;

Console.WriteLine(s1 == s2);      // True  - string's == compares text
Console.WriteLine(o1 == o2);      // False - object's == compares references
Console.WriteLine(o1.Equals(o2)); // True  - Equals is virtual, so string's version runs
```

This is why `Equals` and `==` can give different answers. `Equals` is a virtual method. `==` is a static operator.

</details>

**Follow-ups:**
- How does this affect generic code? (Inside a method on `T`, `==` is not available unless `T` is a class, and then it compares references.)
- How does generic math in .NET 7 solve this?

**Avoid saying:** "`==` and `Equals` are always the same." They are separate and can differ.

### Q6. What is the difference between implicit and explicit conversion operators?

**Say this first:** An implicit conversion happens without a cast, so use it only when it is always safe. An explicit conversion needs a cast in code. Use explicit when data could be lost or the conversion could fail.

<details>
<summary>Deeper answer</summary>

```csharp
public readonly struct Percent
{
    public decimal Value { get; }
    public Percent(decimal value) { Value = value; }

    public static implicit operator decimal(Percent p) => p.Value / 100m; // always safe
    public static explicit operator Percent(decimal d) =>                 // can fail, so explicit
        d >= 0 && d <= 100 ? new Percent(d) : throw new ArgumentOutOfRangeException(nameof(d));
}
```

The .NET library follows the same idea. `int` to `long` is implicit. `long` to `int` is explicit. The `as` operator never calls your conversion operators. A cast does.

</details>

**Follow-ups:**
- Can a conversion operator throw?
- Can you define a conversion to or from an interface? (No.)

**Avoid saying:** "Implicit is always better because it is shorter." Hidden conversions that lose data cause bugs.

### Q7. How does generic math use operators in .NET 7 and later?

**Say this first:** C# 11 lets interfaces have static abstract members, including operators. .NET 7 uses this for interfaces like `INumber<T>`. So I can write one `Sum<T>` method that uses `+` on any number type.

<details>
<summary>Deeper answer</summary>

```csharp
// .NET 7+ (C# 11). Needs: using System.Numerics;
public static T Sum<T>(IEnumerable<T> values) where T : INumber<T>
{
    T total = T.Zero;
    foreach (var v in values) total += v; // + comes from the interface
    return total;
}
```

Before .NET 7, you wrote one method per type, or used `dynamic`, which is slow. Your own types can join in by implementing `IAdditionOperators<TSelf, TOther, TResult>`.

</details>

**Follow-ups:**
- What is a static abstract interface member?
- Is this available on .NET Framework? (No.)

**Avoid saying:** "C# generics never support operators." That was true before .NET 7.

## Mistakes in real projects

1. **`==` without `Equals` and `GetHashCode`.** Collections and LINQ ignore `==`, so `Distinct` keeps duplicates. Fix: override all three together, or use a `record`.
2. **`a == null` inside `operator ==`.** Endless recursion and a crash. Fix: use `is null` or `ReferenceEquals`.
3. **Surprising meanings.** `order + item` that saves to the database hides a side effect. Fix: use a named method like `order.AddItem(item)`.
4. **Implicit conversion that loses data.** `Money` turns into `decimal` silently, and the currency is gone. Fix: make lossy conversions explicit.
5. **Overloading `==` on EF entities.** Change tracking and identity get confusing. Fix: compare entities by key in code, and keep operators for value objects.

## Compare with

| | Overloaded `==` | `Equals` method |
| --- | --- | --- |
| Kind | static operator | virtual instance method |
| Chosen by | compile-time type | run-time type |
| Used by collections | no | yes, with `GetHashCode` |
| Works on null left side | yes | no, `null.Equals(x)` throws |
| Default for a class | reference equality | reference equality |
| Default for a struct | not defined (compile error) | compares all fields |

Related pages: [Value types vs reference types](value-types-vs-reference-types-boxing-and-unboxing.md) and [Polymorphism](polymorphism-overloading-overriding-hiding-early-and-late-binding.md).

## Where I used this

- Did you have a value object like `Money`, `Quantity` or `DateRange`? Did you add operators or use a record?
- Have you seen a bug where `==` and `Equals` gave different answers?
- Did you use `DateTime - DateTime` to get a `TimeSpan` in a report or SLA check?
- On .NET 7 or later, did you write generic code with `INumber<T>`?

## Remember this

- Operators are `public static` methods with the `operator` keyword.
- `==` needs `!=`. Also override `Equals` and `GetHashCode`.
- Operators are not virtual. The compile-time type decides.
- Use `is null` inside `==` to avoid a stack overflow.
- Implicit conversions must be safe. Lossy ones are explicit.
