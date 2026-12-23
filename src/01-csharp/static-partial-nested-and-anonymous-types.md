# Static, partial, nested and anonymous types

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

These four kinds of types solve four small, everyday problems:

- You need helper methods like `ToIndianCurrency(decimal)` that need no object. Creating `new Helper()` every time is pointless. A **static class** fixes this.
- A tool generates code for a class, like a WebForms designer file. Your own code for the same class must not be lost when the tool runs again. A **partial class** fixes this.
- A class needs a small helper type that no one else should use. A **nested type** keeps it hidden inside.
- A LINQ query needs to return just a name and a total, only inside one method. Writing a full class for that is too much. An **anonymous type** fixes this.

## The idea in plain words

Each one has its own picture:

- **Static:** the notice board in a housing society. There is only one, and every flat reads the same board. No one creates their own copy.
- **Partial:** a tiffin box with several compartments, filled by different people. When it is closed, it is still one tiffin.
- **Nested:** a locker inside a bedroom cupboard. It belongs to that cupboard and is reached through it.
- **Anonymous:** a paper chit with "Name: Asha, Total: 500" written on it. It has values but no printed form name, and you use it right away.

The one-line definitions:

- A **static class** cannot be created with `new` and holds only static members. A **static member** belongs to the type, not to any one object.
- A **partial type** is one class, struct, interface or record whose code is split across several files.
- A **nested type** is a type declared inside another type.
- An **anonymous type** is a small class with read-only properties that the compiler creates for you from `new { ... }`.

## How it works

**Static classes and members**

1. Write `static class TaxRules`. The compiler stops `new TaxRules()` and stops any class from inheriting it.
2. All members must be `static`. Call them by type name: `TaxRules.Gst(amount)`.
3. A static field has one copy for the whole app domain. On ASP.NET, that means one copy shared by every request and every user.
4. A static class can have a static constructor. It cannot implement interfaces.

**Partial types**

1. Write `partial class Customer` in two or more files.
2. All parts must be in the same assembly and the same namespace, and all must use the `partial` keyword.
3. The compiler joins them into one class. If one part says `sealed`, `abstract` or a base class, the whole class gets it.
4. A **partial method** is declared in one part and written in another. If the classic kind (no access modifier, returns `void`) has no body anywhere, the compiler removes the calls.

**Nested types**

1. Declare a class inside another class.
2. The nested type is `private` by default.
3. It can use the outer type's private members, including private static ones. For instance members, it needs a reference to an outer object.
4. Outside code names it as `Outer.Inner`, if its access allows.

**Anonymous types**

1. Write `var row = new { Name = "Asha", Total = 500m };`.
2. The compiler creates an `internal sealed` class with a hidden name and read-only properties.
3. `Equals` and `GetHashCode` compare the values, so two objects with the same values are equal. `ToString` shows the values.
4. Two anonymous objects with the same property names, types and order in one assembly share the same type.
5. You must use `var`, because you cannot type the class name.

## Code you would write at work

A static helper class with one shared, read-only field. This works on .NET Framework 4.6.1 and modern .NET:

```csharp
public static class MoneyFormat
{
    private static readonly CultureInfo India = new CultureInfo("en-IN"); // created once, shared

    public static string ToRupees(decimal amount) => amount.ToString("C", India);
}

// Caller: no object needed
string text = MoneyFormat.ToRupees(150000m);
```

A partial class with generated code. This pattern is used by WebForms `.designer.cs` files and EF6 Database First:

```csharp
// Customer.generated.cs  (a tool writes and rewrites this file)
public partial class Customer
{
    public int Id { get; set; }
    public string Name { get; set; }
    partial void OnNameChanged(); // classic partial method: no body here
}

// Customer.cs  (your file, the tool never touches it)
public partial class Customer
{
    public bool IsValid() => !string.IsNullOrWhiteSpace(Name);
    partial void OnNameChanged() { /* your logic, optional */ }
}
```

A source-generated partial method. This needs .NET 7 or later:

```csharp
public static partial class Validators
{
    [GeneratedRegex(@"^[6-9][0-9]{9}\z")]       // Indian mobile number
    public static partial Regex MobileRegex();  // the generator writes the body at build time
}
```

A nested type that only the outer class uses:

```csharp
public class ReportBuilder
{
    private readonly List<Line> _lines = new List<Line>();

    public void Add(string label, decimal value) => _lines.Add(new Line(label, value));

    private sealed class Line // hidden: no other class needs it
    {
        public Line(string label, decimal value) { Label = label; Value = value; }
        public string Label { get; }
        public decimal Value { get; }
    }
}
```

An anonymous type in a LINQ projection. This works on .NET Framework 3.5 and later:

```csharp
var totals = orders
    .GroupBy(o => o.CustomerName)
    .Select(g => new { Customer = g.Key, Total = g.Sum(o => o.Amount) }) // only what this screen needs
    .ToList();

foreach (var t in totals)
    Console.WriteLine($"{t.Customer}: {t.Total}");
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x (C# up to 7.3) | Static classes and partial types (C# 2). Partial methods and anonymous types (C# 3). `using static` (C# 6). WebForms, WinForms and EF6 designers use partial classes. | "In WebForms, the `.designer.cs` file is the other half of the page's partial class." |
| .NET 5 and later (C# 9) | **Extended partial methods:** they can have access modifiers, return values and `out` parameters. Then they must have a body. Source generators use this. | "Source generators fill in partial methods at build time." |
| .NET 6 and later (C# 10) | `with` works on anonymous types, making a copy with some values changed. | "I can copy an anonymous object with `with`." |
| .NET 7 and later (C# 11) | `file` types. `[GeneratedRegex]` on a partial method. | "We use `GeneratedRegex` so the regex is built at compile time." |
| .NET 9 and later (C# 13) | Partial properties and indexers. | "Generators can now fill in properties too." |
| .NET 10 and later (C# 14) | Partial constructors and partial events. | "More partial members. Check the docs for your version." |

## Interview questions

### Q1. What is a static class? What are its rules?

**Say this first:** A static class cannot be created with `new` and holds only static members. It cannot be inherited and cannot inherit from another class. We use it for helpers that need no state, like formatting, and for extension methods.

<details>
<summary>Deeper answer</summary>

Rules:

- Only static members. An instance member is a compile error.
- No instance constructors. A static constructor is allowed.
- It is sealed. In compiled IL, it is marked `abstract` and `sealed` together.
- It cannot implement interfaces.
- Extension methods must live in a non-generic, non-nested static class.

A **non-static** class can also have static members. Those are shared by all its objects.

</details>

**Follow-ups:**
- Static class vs singleton: when would you choose each?
- Can a static class have a static constructor? (Yes.)

**Avoid saying:** "A static class is faster." The main reason to use it is design, not speed.

### Q2. What is the difference between a static class and a singleton?

**Say this first:** A static class has no object at all, so it cannot implement an interface or be passed as a parameter. A singleton is a normal class with exactly one object. It can implement an interface, be injected with DI and be replaced with a fake in tests.

<details>
<summary>Deeper answer</summary>

| | Static class | Singleton |
| --- | --- | --- |
| Object | None | Exactly one |
| Implements interfaces | No | Yes |
| Can be injected with DI | No | Yes, with `AddSingleton` |
| Easy to fake in tests | No | Yes |
| Lazy creation | Static constructor runs on first use | Can use `Lazy<T>` |

In ASP.NET Core, prefer `AddSingleton<IRateCache, RateCache>()` over a hand-written singleton. See [Dependency injection](../05-aspnet-core/dependency-injection.md).

</details>

**Follow-ups:**
- How do you make a hand-written singleton thread-safe?
- Why are static classes hard to unit test?

**Avoid saying:** "They are the same." Only the singleton is an object.

### Q3. What is the danger of a static field in an ASP.NET app?

**Say this first:** A static field has one copy for the whole application. Every request and every user shares it. If you store user data in it, one user can see another user's data, and parallel requests can corrupt it.

<details>
<summary>Deeper answer</summary>

```csharp
public class CartController : Controller
{
    private static List<CartItem> _items = new List<CartItem>(); // BUG: shared by all users
}
```

Two users add items, and both see both carts. `List<T>` is also not thread-safe, so parallel requests can throw or lose items.

Fixes: keep per-user data in session, a database or a distributed cache like Azure Cache for Redis. If you really need shared data, make it read-only or use thread-safe types like `ConcurrentDictionary`.

</details>

**Follow-ups:**
- What happens to static data when IIS recycles the app pool? (It is lost.)
- What is the problem with static data when you run on two servers? (Each server has its own copy.)

**Avoid saying:** "Static fields are fine for caching user data." They are shared by all users.

### Q4. What is a partial class? What are its rules?

**Say this first:** A partial class is one class split across several files with the `partial` keyword. The compiler joins the parts into one class. It is used mostly when a tool generates part of the class, so your code stays in a separate file.

<details>
<summary>Deeper answer</summary>

Rules:

- Every part uses `partial`.
- All parts are in the same assembly and the same namespace.
- Parts must not disagree. For example, two different base classes is an error.
- If any part is `sealed` or `abstract`, the whole class is.
- Interfaces listed on different parts all apply.

Real uses: WebForms and WinForms designer files, EF6 Database First entities, WCF service references, and source generators in modern .NET.

</details>

**Follow-ups:**
- Can a partial class span two projects? (No. One assembly only.)
- Can you have partial structs and interfaces? (Yes.)

**Avoid saying:** "Partial classes are for splitting big classes." That hides a design problem. Split the class into smaller classes instead.

### Q5. What is a partial method?

**Say this first:** A partial method is declared in one part of a partial class and written in another. The classic kind returns `void` and has no access modifier. If nobody writes its body, the compiler removes the method and every call to it.

<details>
<summary>Deeper answer</summary>

Classic partial methods (C# 3) were made for generated code. A generator adds hooks like `partial void OnNameChanged();`. You write a body only if you need it, and there is no cost if you do not.

Since C# 9, a partial method can have an access modifier, a return value or `out` parameters. Then a body is required. Source generators use this kind, like `[GeneratedRegex]` in .NET 7.

</details>

**Follow-ups:**
- Why can a classic partial method not return a value? (If it is removed, there would be nothing to return.)
- What is a source generator?

**Avoid saying:** "A partial method is a method split across two files." The declaration is in one part and the whole body is in another.

### Q6. What is a nested class? When would you use one?

**Say this first:** A nested class is a class declared inside another class. It is `private` by default and can use the outer class's private members. Use it for a helper that only the outer class needs.

<details>
<summary>Deeper answer</summary>

Examples:

- `List<T>.Enumerator` in .NET is a nested struct.
- A builder: `Order.Builder` creates `Order` objects step by step.
- A private `Line` class inside `ReportBuilder`, as in the example.

A nested class does not get an outer object by itself. To read an outer instance field, pass the outer object in. This is different from Java inner classes, which hold an outer reference by default.

</details>

**Follow-ups:**
- Can the outer class read the nested class's private members? (No.)
- Is a nested class inherited? (Yes, as a member, if its access allows.)

**Avoid saying:** "A nested class is created whenever the outer object is created." They are separate. You create each one yourself.

### Q7. What is an anonymous type? What are its limits?

**Say this first:** An anonymous type is a small class the compiler makes from `new { Name = "Asha", Total = 500 }`. Its properties are read-only, and equality compares values. You use it inside one method, mainly in LINQ projections.

<details>
<summary>Deeper answer</summary>

Limits:

- You cannot write its name, so you must use `var`.
- You cannot return it with a real type from a method. You can only return `object` or `dynamic`, and that loses type checks.
- It can have only properties. No methods or events.
- It is `internal`, so another assembly cannot use it with types.

Equality has one trap:

```csharp
var a = new { Id = 1 };
var b = new { Id = 1 };
Console.WriteLine(a.Equals(b)); // True: Equals compares values
Console.WriteLine(a == b);      // False: == compares references for anonymous types
```

</details>

**Follow-ups:**
- Why do anonymous types work well with EF queries? (EF selects only those columns.)
- Can you change a property after creation? (No. Use `with` in C# 10 to make a copy.)

**Avoid saying:** "Anonymous types are dynamic." They are fully typed at compile time. Only the name is hidden.

### Q8. Anonymous type vs tuple vs record: when do you use each?

**Say this first:** Use an anonymous type for a short-lived shape inside one method, like a LINQ projection. Use a tuple to return two or three values from a private method. Use a record for a named data type that crosses method or API boundaries.

<details>
<summary>Deeper answer</summary>

| | Anonymous type | Value tuple | Record |
| --- | --- | --- | --- |
| Kind | Class | Struct | Class, or struct with `record struct` |
| Has a name | No | No | Yes |
| Can be returned with a type | No | Yes, `(string Name, int Count)` | Yes |
| Changeable | No | Yes, fields can change | Usually no |
| Works in EF queries | Yes | Limited | Yes, as a projection target |
| Version | C# 3 | C# 7.0 | C# 9 |

On .NET Framework 4.6.1, value tuples need the `System.ValueTuple` NuGet package. From .NET Framework 4.7, they are built in.

</details>

**Follow-ups:**
- Why should a public API not return a tuple?
- What is the difference between `Tuple<T1,T2>` and `(T1, T2)`?

**Avoid saying:** "Tuples and anonymous types are the same." Tuples are structs with changeable fields and can be returned with a type.

## Mistakes in real projects

1. **User data in static fields.** One user sees another's data. Fix: use session, a database or Azure Cache for Redis.
2. **Static classes for services with dependencies.** A static `EmailHelper` that reads config and calls SMTP cannot be faked in tests. Fix: make it a normal class behind an interface and inject it.
3. **Editing a generated partial file.** The tool overwrites your changes on the next run. Fix: put your code in a separate partial file.
4. **Returning anonymous types as `object` or `dynamic`.** The caller loses type checks, and typos fail at run time. Fix: create a small DTO or record.
5. **Deep nesting of types.** `A.B.C.D` is hard to read and find. Fix: nest only small private helpers.

## Compare with

| | Static class | Partial class | Nested class | Anonymous type |
| --- | --- | --- | --- | --- |
| Can use `new` | No | Yes | Yes | Yes, as `new { ... }` |
| Main use | Stateless helpers, extension methods | Generated code plus your code | Private helper for one class | Short-lived data in one method |
| Has a name you can type | Yes | Yes | Yes, `Outer.Inner` | No |
| Since | C# 2 | C# 2 | C# 1 | C# 3 |

## Where I used this

- Which static helper classes are in your project? Do any hold state that could cause bugs?
- Did you work with WebForms `.designer.cs` files or EF6 generated entities? Where did you put your own code?
- Did you ever use an anonymous type in a LINQ query? What did the screen need?
- Did you ever see a bug caused by a static field shared across requests?

## Remember this

- Static class: no `new`, only static members, sealed, no interfaces.
- Static fields in ASP.NET are shared by all users and all requests.
- Partial: one class, many files, same assembly. Used for generated code.
- Nested: `private` by default, can use the outer class's private members.
- Anonymous: read-only, value equality with `Equals`, but `==` compares references.
