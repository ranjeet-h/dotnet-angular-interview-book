# C# 7.x

> Type: Guide · Checked on: 2026-12-22

## In one line

C# 7.x added tuples and pattern matching, and 7.3 is the default for .NET Framework projects.

## Release facts

| Version | Year | Main additions |
| --- | --- | --- |
| 7.0 | 2017 | Tuples, `out var`, `is` patterns, local functions |
| 7.1 | 2017 | `async Main`, `default` literal |
| 7.2 | 2017 | `in` parameters, `readonly struct`, `private protected` |
| 7.3 | 2018 | More generic constraints (`unmanaged`, `Enum`, `Delegate`), `==` on tuples |

## What changed that matters

```csharp
// Tuples: return two values without a new class
(int count, decimal total) Summary(List<Order> orders)
    => (orders.Count, orders.Sum(o => o.Amount));

var (count, total) = Summary(orders);

// out var and type patterns
if (int.TryParse(input, out var id)) { Load(id); }

if (shape is Circle c && c.Radius > 0) { Draw(c); }
```

- A **tuple** is a small group of values.
- A **local function** is a method inside a method.
- `Span<T>` arrived in this period. On .NET Framework it needs the `System.Memory` package.

### More code worth knowing

**`is` patterns and `switch` on types** replace repeated casts.

```csharp
// C# 7.0
switch (payment)
{
    case CardPayment card when card.Amount > 100000:
        Review(card);
        break;
    case CardPayment card:
        Charge(card);
        break;
    case null:
        throw new ArgumentNullException(nameof(payment));
}
```

**Local functions** keep a helper next to the only method that uses it.

```csharp
decimal Total(IEnumerable<OrderLine> lines)
{
    return lines.Sum(line => WithTax(line.Amount));

    decimal WithTax(decimal amount) => amount * 1.18m;
}
```

**`ValueTuple` on 4.6.1.** Tuples need the `ValueTuple` type. Before Framework 4.7, add the `System.ValueTuple` package.

```csharp
public (bool Ok, string Error) Validate(Order order)
    => order.Lines.Count > 0 ? (true, null) : (false, "No lines");
```

**`ref` returns and `readonly struct`** help fast, low-allocation code. Most business code never needs them.

```csharp
public readonly struct Money
{
    public Money(decimal amount) => Amount = amount;
    public decimal Amount { get; }
}
```

### Upgrade points

- Moving to 7.x needs Visual Studio 2017 or newer build tools.
- The build server must have tools as new as the developer machines.
- You do not set `LangVersion` on Framework projects. The default is 7.3.

## What interviewers ask

### Q1. Tuple or a class: when do you use which?

**Say this first:** A tuple suits private helper methods. For a public API I use a named class or struct.

<details>
<summary>Deeper answer</summary>

Tuple element names are weak. They are not real property names at run time.

</details>

**Follow-ups:**
- What is deconstruction?

### Q2. What does `async Main` help with?

**Say this first:** It lets a console app use `await` in `Main`, without blocking on `.Result`.

<details>
<summary>Deeper answer</summary>

It arrived in C# 7.1. Before that you wrote `GetAwaiter().GetResult()`.

</details>

### Q3. What can you not use on C# 7.3?

**Say this first:** Records, nullable reference types, switch expressions and `using` declarations are all later.

<details>
<summary>Deeper answer</summary>

These arrived in C# 8 or 9. Saying this shows you know your own project's limits.

</details>

**Avoid saying:** "We use records" when your project is on .NET Framework.

### Q4. What is the difference between `Tuple<T1,T2>` and `(T1, T2)`?

**Say this first:** `Tuple` is an old class with `Item1` and `Item2`. The new syntax is a struct, `ValueTuple`, with names you choose.

<details>
<summary>Deeper answer</summary>

`ValueTuple` is a value type with public fields. It avoids a heap allocation in many cases. Names exist for the compiler, not as real members.

</details>

**Follow-ups:**
- Why do names disappear in JSON output?

### Q5. What is pattern matching with `when`?

**Say this first:** A `case` checks the type, then `when` adds a condition. The order of cases matters.

<details>
<summary>Deeper answer</summary>

Put the most specific case first. The compiler gives an error if an earlier case already covers a later one.

</details>

**Follow-ups:**
- What happens when the value is null?

### Q6. What does `private protected` mean?

**Say this first:** Only derived classes in the same assembly can use the member.

<details>
<summary>Deeper answer</summary>

`protected internal` is wider: derived classes anywhere, or any code in the assembly. See [access modifiers](../01-csharp/access-modifiers.md).

</details>

**Follow-ups:**
- Which do you use most, and why?

### Q7. What is `out var`, and why is it nicer?

**Say this first:** You declare the variable inside the call. You do not need a separate line before it.

<details>
<summary>Deeper answer</summary>

```csharp
if (cache.TryGetValue(key, out var product)) return product;
```

Use `out _` when you only need the true or false result.

</details>

**Follow-ups:**
- Why prefer `TryParse` to `Parse` for user input?

### Q8. Why is a local function sometimes better than a lambda?

**Say this first:** It has a name, can be recursive, and can be declared after the return line. It can also avoid an allocation.

<details>
<summary>Deeper answer</summary>

A common use is argument checking in iterator or async methods. The outer method checks at once, and the local function does the work.

</details>

**Follow-ups:**
- When does an iterator method run its first line?

## Common mistakes

- Using tuples in public API models. A named type is clearer.
- Forgetting the `System.ValueTuple` package on 4.6.1.
- Saying switch expressions came in C# 7. They came in C# 8.
- Putting a broad `case` before a narrow one.
- Changing `LangVersion` to force new syntax into an old project.

## Remember this

- 7.0: tuples, `out var`, patterns.
- 7.1: `async Main`.
- 7.3 is the Framework default.
- Records and nullable references come later.
