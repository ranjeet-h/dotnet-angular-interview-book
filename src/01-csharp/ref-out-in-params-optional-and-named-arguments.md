# ref, out, in, params, optional and named arguments

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A method must check a user input and return two things: did it work, and the parsed number. A method can return only one value. So how does `int.TryParse("42", out int n)` give you both?

Another method has six parameters, and four of them are usually the same. Every caller writes `Send(to, subject, body, false, true, 3)`. Nobody remembers what `false, true, 3` means. C# has keywords for both problems. `ref`, `out` and `in` change how a value is passed. `params`, optional and named arguments change how you call a method.

## The idea in plain words

Think of filling a form at a bank.

- **Pass by value (the default):** you give the clerk a photocopy of your form. If the clerk writes on it, your original does not change.
- **ref:** you give the clerk your original filled form. The clerk can read it and change it, and you get the changed form back.
- **out:** you give the clerk a blank form. The clerk must fill it in before handing it back.
- **in:** you show the clerk your original form, but the clerk may only read it, not write on it.
- **params:** a form with "attach any number of documents". You can attach none, one or ten.
- **Optional and named arguments:** fields marked "leave blank for default", and fields with clear labels, so you can fill them in any order.

In C#, an **argument** is the value you pass when you call a method. A **parameter** is the variable in the method that receives it.

## How it works

1. **By value** is the default. The method gets a copy of the variable. For a reference type, the copy is a copy of the reference. So the method can change the object, but it cannot make the caller's variable point to a new object.
2. **ref** passes the variable itself. The caller must assign it first. Both the caller and the method write `ref`.
3. **out** also passes the variable itself. The caller does not need to assign it. The method must assign it before it returns.
4. **in** (C# 7.2) passes the variable by reference, but the method cannot change it. It is useful for large structs, because it avoids copying them.
5. **params** lets the caller pass any number of values. The compiler puts them in an array. It must be the last parameter, and a method can have only one.
6. **Optional parameters** have a default value, like `int retries = 3`. The caller can skip them. They must come after the required ones.
7. **Named arguments** let the caller write the parameter name, like `retries: 5`. This makes calls clear and lets you skip some optional ones.

```mermaid
flowchart TD
    Q{What does the method need to do with the caller's variable?}
    Q -->|Only read a copy| V[By value - default]
    Q -->|Read and change it| R[ref - caller must assign first]
    Q -->|Only give back a value| O[out - method must assign]
    Q -->|Read a big struct without a copy| I[in - read-only reference]
```

## Code you would write at work

The `TryParse` pattern with `out`. This works on C# 7 and later, so it works on .NET Framework 4.6.1:

```csharp
public bool TryGetDiscount(string couponCode, out decimal percent)
{
    percent = 0; // out must be assigned on every path
    if (string.IsNullOrWhiteSpace(couponCode)) return false;
    if (couponCode == "DIWALI10") { percent = 10; return true; }
    return false;
}

// Caller: "out var" declares the variable inline (C# 7)
if (TryGetDiscount(input, out var discount))
    total -= total * discount / 100;

// Discard with _ when you only need the bool (C# 7)
bool isNumber = int.TryParse(text, out _);
```

`ref` to swap two values, and `in` for a big struct:

```csharp
static void Swap(ref int a, ref int b)
{
    int temp = a; a = b; b = temp; // changes the caller's variables
}

public readonly struct GeoPoint { public readonly double Lat, Lng, Alt; /* ... */ }

static double DistanceKm(in GeoPoint from, in GeoPoint to)
{
    // from.Lat = 0;  -> compile error: "in" is read-only
    return 0; // real formula here; no copy of the structs was made
}

int x = 1, y = 2;
Swap(ref x, ref y); // x = 2, y = 1
```

`params`, optional and named arguments in an email helper:

```csharp
public void SendEmail(string to, string subject, string body,
                      bool isHtml = false, int retries = 3, params string[] attachments)
{
    // attachments is never null when the caller skips it: it is an empty array
    foreach (var file in attachments) { /* attach */ }
}

// Callers
SendEmail("a@x.com", "Hi", "Body");                       // uses defaults, no attachments
SendEmail("a@x.com", "Bill", "<b>Due</b>", isHtml: true);  // named: clear meaning
SendEmail("a@x.com", "Docs", "See files", false, 3, "a.pdf", "b.pdf");
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| C# 1 to 3 (.NET Framework 1.0 to 3.5) | `ref`, `out` and `params` exist. No optional or named arguments, so people wrote many overloads. | "Before C# 4 we used overloads to fake default values." |
| C# 4 (.NET Framework 4.0) | **Optional and named arguments** added. They made COM and Office interop much easier. | "Optional and named arguments came in C# 4, so they work in all our .NET Framework 4.x code." |
| C# 7 and 7.3 (default for .NET Framework projects) | `out var` and discards `out _`. C# 7.2 adds `in` parameters and named arguments that are not at the end, if they are in the right position. | "`out var` and `in` both work on .NET Framework 4.6.1 with C# 7.3." |
| C# 12 (.NET 8) | `ref readonly` parameters: like `in`, but the caller must pass a variable, not a value. | "`ref readonly` is a stricter `in`." |
| C# 13 (.NET 9) | **params collections**: `params` can be `Span<T>`, `ReadOnlySpan<T>`, `List<T>`, `IEnumerable<T>` and more, not only arrays. | "Since C# 13, `params ReadOnlySpan<T>` avoids allocating an array." |
| C# 14 (.NET 10) | Lambda parameters can take modifiers like `ref` and `out` without writing their types. | "Small change. The rules for methods are the same." |

## Interview questions

### Q1. What is the difference between ref and out?

**Say this first:** Both pass the variable itself, not a copy. With `ref`, the caller must assign the variable before the call, and the method may read it. With `out`, the caller need not assign it, but the method must assign it before returning.

<details>
<summary>Deeper answer</summary>

| | ref | out |
| --- | --- | --- |
| Caller must assign first | yes | no |
| Method must assign | no | yes, on every path |
| Method can read it before assigning | yes | no |
| Typical use | change a value in place | return extra values, like `TryParse` |

You cannot overload two methods that differ only by `ref` and `out`. To the runtime, both are the same kind of parameter.

</details>

**Follow-ups:**
- Can you overload `M(int x)` and `M(ref int x)`? (Yes.)
- Why can an async method not have `ref` or `out` parameters?

**Avoid saying:** "out is one-way and ref is two-way, so out is faster." The speed is the same. The difference is the assignment rules.

### Q2. If you pass an object without ref, can the method change it?

**Say this first:** The method can change the object's properties, because it has a copy of the reference that points to the same object. But it cannot make the caller's variable point to a new object. With `ref`, it can.

<details>
<summary>Deeper answer</summary>

```csharp
class Cart { public int Count; }

void AddOne(Cart c)       { c.Count++; }        // caller sees Count change
void Reset(Cart c)        { c = new Cart(); }   // caller does NOT see this
void ResetRef(ref Cart c) { c = new Cart(); }   // caller's variable now points to the new cart

var cart = new Cart { Count = 5 };
AddOne(cart);        // cart.Count = 6
Reset(cart);         // cart.Count is still 6
ResetRef(ref cart);  // cart.Count = 0, a new object
```

In C#, everything is passed by value by default. For a reference type, the value is the reference.

</details>

**Follow-ups:**
- What happens with a `string`, which is a reference type? (Strings cannot change, so the method can only make its own copy point to a new string.)
- Is a struct passed by value or by reference?

**Avoid saying:** "Reference types are always passed by reference." The reference is passed by value unless you use `ref`.

### Q3. What is the `in` keyword, and when would you use it?

**Say this first:** `in` passes a value by reference, but read-only. The method cannot change it. I use it for large structs, so the call does not copy many bytes. For small types like `int`, it gives no benefit.

<details>
<summary>Deeper answer</summary>

`in` came in C# 7.2. The caller can skip the `in` keyword at the call site. If you pass a literal or a value that needs conversion, the compiler makes a hidden temporary copy and passes a reference to it.

Use `in` with a `readonly struct`. If the struct is not readonly, calling a method on an `in` parameter can make a hidden **defensive copy**. The compiler makes this copy to protect the original. Then you lose the speed you wanted.

</details>

**Follow-ups:**
- What is a defensive copy?
- What does `ref readonly` add in C# 12?

**Avoid saying:** "`in` is the opposite of `out`, it means input only." It is about read-only references, not data direction.

### Q4. What are the rules for params?

**Say this first:** `params` must be the last parameter, and a method can have only one. The caller can pass a list of values, an array, or nothing. If the caller passes nothing, the method gets an empty array, not null.

<details>
<summary>Deeper answer</summary>

```csharp
static int Sum(params int[] numbers) => numbers?.Sum() ?? 0;

Sum();          // numbers is an empty array
Sum(1, 2, 3);   // compiler builds new int[] { 1, 2, 3 }
Sum(new[] { 4, 5 }); // passes your array as is
Sum(null);      // numbers is null! So check for null if callers might do this
```

Each call with a list builds a new array. In hot code, that is extra memory. Since C# 13, `params ReadOnlySpan<int>` can avoid the array. `string.Format` and `Console.WriteLine` are well-known `params` methods.

</details>

**Follow-ups:**
- Can you have `params` and optional parameters together? (Yes. Optional ones come before `params`.)
- How is `params` different from passing a `List<int>`?

**Avoid saying:** "params can be anywhere in the list."

### Q5. What are optional parameters, and what is their hidden problem?

**Say this first:** Optional parameters have a default value, so callers can skip them. The default must be a compile-time constant. The hidden problem is that the compiler copies the default into the caller. If a library changes the default, old callers keep the old one until they are recompiled.

<details>
<summary>Deeper answer</summary>

Allowed defaults: constants, `null`, `default(T)`, and `new MyStruct()`. You cannot write `DateTime date = DateTime.Now`. The common fix:

```csharp
public Report Build(DateTime? from = null)
{
    var start = from ?? DateTime.Today.AddDays(-30); // real default, worked out at run time
    // ...
}
```

Optional parameters also show up in ASP.NET. An action like `Get(int page = 1)` makes the `page` query value optional. This works in Web API 2 and in ASP.NET Core.

For public library methods, many teams prefer overloads. An overload's default lives inside the library, so it updates with the library.

</details>

**Follow-ups:**
- How is this like the const versioning problem?
- If you have `M(int a)` and `M(int a, int b = 0)`, which one does `M(1)` call? (The first. C# prefers the overload that needs no defaults filled in.)

**Avoid saying:** "Optional parameters are the same as overloads." They behave differently when a library changes.

### Q6. What are named arguments, and why use them?

**Say this first:** Named arguments let me write the parameter name in the call, like `isHtml: true`. They make the call readable when there are many `bool` or number values. They also let me skip some optional parameters and set a later one.

<details>
<summary>Deeper answer</summary>

```csharp
// Hard to read
CreateUser("ravi", true, false, 30);

// Clear
CreateUser("ravi", isAdmin: true, sendWelcomeMail: false, sessionMinutes: 30);
```

Named arguments can be in any order. Before C# 7.2, once you use a name, all later arguments must be named too. From C# 7.2, a named argument can come before positional ones, if it is in its correct position.

A risk: if someone renames a parameter in a library, callers that use the old name stop compiling. So parameter names become part of the public API.

</details>

**Follow-ups:**
- Do named arguments change which method is called?
- Can you use named arguments with `params`?

**Avoid saying:** "Named arguments are only for optional parameters." You can name any argument.

### Q7. Where can you not use ref, out or in?

**Say this first:** An `async` method and an iterator method that uses `yield` cannot have `ref`, `out` or `in` parameters. A lambda cannot capture a `ref` or `out` parameter. You also cannot pass a property as a `ref` or `out` argument, because a property is a method, not a variable.

<details>
<summary>Deeper answer</summary>

An async method may pause and continue later on another thread, after the caller's stack frame is gone. A reference to a stack variable would then be unsafe. So the compiler blocks it. To return extra values from an async method, return a tuple or a small class:

```csharp
public async Task<(bool Found, decimal Price)> TryGetPriceAsync(int productId) // C# 7 tuple
{
    var price = await _repository.GetPriceAsync(productId);
    return (price.HasValue, price ?? 0m);
}
```

</details>

**Follow-ups:**
- How do you return many values from a method without `out`? (A tuple, a class, or a record.)
- Can you pass `obj.Count` as `ref`? (No, if `Count` is a property. Yes, if it is a field.)

**Avoid saying:** "You can use out in async methods if you await first."

## Mistakes in real projects

1. **Too many `out` parameters.** A method with four `out` values is hard to read and cannot be async. Fix: return a tuple, a result class or a record.
2. **`ref` when it is not needed.** People add `ref` to "pass by reference" a class. It lets the method replace the caller's object by mistake. Fix: pass normally; use `ref` only when the method must change the caller's variable.
3. **Changing a default value in a shared library.** Old callers keep the old default. Fix: use overloads in public APIs, or rebuild all callers.
4. **Calling a `params` method in a hot loop.** Each call makes a new array. Fix: pass an existing array, or use `params ReadOnlySpan<T>` on C# 13 and later.
5. **Many `bool` arguments with no names.** `Save(true, false, true)` hides meaning and swaps are easy. Fix: use named arguments, or an options class or enum.

## Compare with

| | By value (default) | ref | out | in |
| --- | --- | --- | --- | --- |
| What is passed | a copy | the variable | the variable | the variable, read-only |
| Caller must assign first | yes | yes | no | yes |
| Method can change caller's variable | no | yes | yes, must assign | no |
| Keyword at call site | none | `ref` required | `out` required | `in` optional |
| Allowed in async methods | yes | no | no | no |

Related pages: [Tuples and deconstruction](tuples-and-deconstruction.md) and [Value types vs reference types](value-types-vs-reference-types-boxing-and-unboxing.md).

## Where I used this

- Did you write a `TryXxx(..., out ...)` method, like `TryGetUser` or `TryParseDate`?
- Did you have a method with many `bool` flags? Did you fix it with named arguments or an options class?
- Did you use optional parameters in Web API or MVC actions, like `page = 1` or `pageSize = 20`?
- Did you ever turn an `out` method into an async method? How did you return the extra value?

## Remember this

- ref: caller assigns first, method may change. out: method must assign.
- in: read-only reference, for big readonly structs.
- params: last parameter, only one, empty array when the caller passes nothing.
- Optional defaults are copied into the caller, like const.
- No `ref`, `out` or `in` in async or iterator methods. Return a tuple instead.
