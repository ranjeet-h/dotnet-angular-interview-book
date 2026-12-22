# const vs readonly vs static readonly

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your team keeps a shared library with `public const int MaxRetries = 3;`. Later you change it to 5 and deploy the new library DLL. But the main app still retries 3 times. Nobody understands why.

In another class, someone marks a list as `readonly` to protect it. Then a bug adds items to that list from three places. Both bugs come from not knowing what `const` and `readonly` really promise.

## The idea in plain words

Think of three kinds of numbers in an office.

- The number of days in a week is printed on every calendar. It never changes. That is a **const**.
- Each employee gets an employee ID on the joining day. It never changes after that, but each person has a different one. That is a **readonly** field.
- The company's registration number is decided once, when the company starts. Everyone shares the same one. That is a **static readonly** field.

In short:

- **const** is a value fixed when you compile the code.
- **readonly** is a value fixed when each object is created.
- **static readonly** is a value fixed once for the whole type, when the type is first used.

## How it works

1. **const**: you must give the value in the declaration. The compiler must know it at compile time. The compiler then copies the value into every place that uses it. A const is static by default, so you cannot add the `static` keyword.
2. **const types**: only numbers (including `decimal`), `bool`, `char`, `string`, enums, and `null` for other reference types. You cannot have a `const DateTime` or a `const List<int>`.
3. **readonly**: you can set it in the declaration or inside a constructor of the same class. After the constructor ends, nobody can change it. Each object can have a different value.
4. **static readonly**: you can set it in the declaration or in the **static constructor**. A static constructor runs once, before the type is first used. The value can come from run-time code, like reading a file or calling `DateTime.Now`.
5. **readonly on a reference type** fixes the reference, not the object. A `readonly List<string>` always points to the same list, but you can still add items to it.

```mermaid
flowchart LR
    A[You compile] -->|const value copied into callers| B[DLL built]
    B --> C[App starts]
    C -->|type first used: static readonly set once| D[Type ready]
    D -->|each new object: readonly set in constructor| E[Object ready]
```

## Code you would write at work

All three side by side. This works on every C# version, including .NET Framework 4.6.1:

```csharp
public class InvoiceService
{
    // const: truly fixed, known at compile time
    public const int MaxLineItems = 500;

    // static readonly: one value for the app, worked out at run time
    public static readonly TimeSpan CacheTime = TimeSpan.FromMinutes(10);
    public static readonly string[] AllowedCurrencies = { "INR", "USD" }; // the array itself can still change!

    // readonly: set once per object, in the constructor
    private readonly IInvoiceRepository _repository;
    private readonly DateTime _createdAt;

    public InvoiceService(IInvoiceRepository repository)
    {
        _repository = repository ?? throw new ArgumentNullException(nameof(repository));
        _createdAt = DateTime.UtcNow; // different for each object
    }
}
```

Protect a collection properly. `readonly` alone is not enough:

```csharp
public class Catalog
{
    private readonly List<string> _codes = new List<string> { "A1", "B2" };

    // Callers get a read-only view. They cannot Add or Remove.
    public IReadOnlyList<string> Codes => _codes.AsReadOnly();

    // For values shared by everyone, use an immutable type (System.Collections.Immutable)
    public static readonly ImmutableArray<string> Regions = ImmutableArray.Create("North", "South");
}
```

Where only `const` works, because the compiler needs the value:

```csharp
// ASP.NET MVC 5 controller
public const string AdminRole = "Admin";
public const int DefaultPageSize = 20;

[Authorize(Roles = AdminRole)]          // attribute arguments must be constants
public ActionResult Delete(int id, int pageSize = DefaultPageSize) // default values must be constants
{
    switch (Request.HttpMethod)
    {
        case "POST": break;             // case labels must be constants
    }
    return View();
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| C# 1 to 7.3 (.NET Framework 4.x) | `const`, `readonly` and `static readonly` work as described above. No changes. | "The rules are the same on .NET Framework and .NET Core." |
| C# 7.2 | `readonly struct`: every field of the struct must be readonly. `in` parameters pass structs by read-only reference. | "A readonly struct is fully immutable, and the compiler avoids hidden copies." |
| C# 8 (.NET Core 3.0) | `readonly` members on a struct: a method that promises not to change the struct. | "I can mark one struct method as readonly." |
| .NET Core 3.0 and later | Changing a `static readonly` field through reflection, after the type is ready, throws `FieldAccessException`. The JIT can often treat a `static readonly` value like a constant. | "Do not rely on reflection to change readonly fields. In modern .NET, static readonly is also very fast." |
| C# 9 (.NET 5) | `init` accessors can set readonly fields, during object creation. | "With `init`, I can set values in an object initializer and keep them fixed." |
| C# 10 (.NET 6) | A `const string` can use interpolation, if all parts are const strings: `const string Url = $"{Base}/api";`. | "Since C# 10, const strings can be built with `$`." |
| C# 11 to 14 (.NET 7 to .NET 10) | No change to these keywords. | "Same rules today." |

## Interview questions

### Q1. What is the difference between const and readonly?

**Say this first:** A const value is fixed at compile time and must be given in the declaration. A readonly field is fixed at run time, and can be set in the declaration or in the constructor. Each object can have a different readonly value, but a const is the same everywhere.

<details>
<summary>Deeper answer</summary>

| | const | readonly |
| --- | --- | --- |
| When the value is fixed | compile time | run time, in the constructor |
| Where you set it | declaration only | declaration or any constructor of that class |
| Static | always, by default | no, unless you add `static` |
| Allowed types | numbers, bool, char, string, enum, null | any type |
| Can be a local variable | yes | no |

</details>

**Follow-ups:**
- Can you write `static const`? (No. A const is already static.)
- Can a readonly field be set twice inside the constructor? (Yes. It is fixed only after the constructor ends.)

**Avoid saying:** "readonly can never be changed after you declare it." The constructor can change it.

### Q2. Why can changing a public const in a library cause a bug?

**Say this first:** The compiler copies a const value into every calling assembly at compile time. If I change the const in a library and deploy only the library DLL, the old callers still use the old value. They must be recompiled. A static readonly field does not have this problem.

<details>
<summary>Deeper answer</summary>

```csharp
// Library.dll, version 1
public class Limits { public const int MaxRetries = 3; public static readonly int Timeout = 30; }

// App.exe, compiled against version 1
var r = Limits.MaxRetries; // compiler wrote 3 here, not a link to Limits
var t = Limits.Timeout;    // reads the field from Library.dll at run time
```

If Library.dll version 2 has `MaxRetries = 5` and `Timeout = 60`, App.exe sees 3 and 60. This is the **versioning problem** with const. Rule: use `public const` only for values that never change, like `Math.PI`. For values that might change, use `static readonly` or configuration.

</details>

**Follow-ups:**
- When is `public const` safe? (Inside one project, or for values that are fixed forever.)
- Where should a value like a tax rate live? (In configuration, read through `IOptions<T>` or `web.config`.)

**Avoid saying:** "const is better because it is faster." The speed gain is tiny, and the versioning bug is real.

### Q3. What is the difference between readonly and static readonly?

**Say this first:** A readonly field belongs to each object. It is set in the instance constructor, and each object can have its own value. A static readonly field belongs to the type. It is set once, in the declaration or the static constructor, and everyone shares it.

<details>
<summary>Deeper answer</summary>

```csharp
public class Order
{
    public static readonly string Prefix;          // one value for all orders
    public readonly string Number;                 // one value per order

    static Order() { Prefix = ConfigurationManager.AppSettings["OrderPrefix"]; } // runs once
    public Order(int id) { Number = Prefix + id; }
}
```

The static constructor runs once, before the first use of the type. The runtime makes it thread-safe. If it throws, the type becomes unusable and every later use throws `TypeInitializationException`.

</details>

**Follow-ups:**
- When does a static constructor run?
- What is `TypeInitializationException`?

**Avoid saying:** "static readonly is the same as const." It is set at run time and can hold any type.

### Q4. If a List is readonly, can you add items to it?

**Say this first:** Yes. `readonly` fixes only the reference. You cannot point the field to a new list, but you can call `Add`, `Remove` and `Clear` on the same list. To stop changes, expose `IReadOnlyList<T>`, use `AsReadOnly()`, or use an immutable collection.

<details>
<summary>Deeper answer</summary>

```csharp
private readonly List<int> _ids = new List<int>();

void Test()
{
    _ids.Add(1);              // allowed: same list, new item
    // _ids = new List<int>(); // compile error: cannot assign to a readonly field
}
```

The same is true for arrays. `public static readonly string[] Codes` can be changed with `Codes[0] = "X"`. This is a common security and data bug. `ImmutableArray<T>` or `ReadOnlyCollection<T>` fixes it.

</details>

**Follow-ups:**
- What is the difference between `ReadOnlyCollection<T>` and `ImmutableList<T>`? (The first is a view over a list that can still change underneath. The second can never change.)
- How does `readonly struct` differ?

**Avoid saying:** "readonly makes the whole object immutable." It only protects the field.

### Q5. Where can you use const but not static readonly?

**Say this first:** Anywhere the compiler needs the value: attribute arguments, `case` labels in a `switch`, default values of optional parameters, and other const expressions. A static readonly value is only known at run time, so the compiler cannot use it there.

<details>
<summary>Deeper answer</summary>

```csharp
public static readonly int PageSize = 20;
public void List(int size = PageSize) { } // compile error: default value must be a compile-time constant

public const int PageSizeConst = 20;
public void List2(int size = PageSizeConst) { } // OK
```

Enum members are also constants. That is why you can use them in `case` labels and attributes.

</details>

**Follow-ups:**
- Why can you not have a `const DateTime`?
- Can a `decimal` be const? (Yes.)

**Avoid saying:** "You can use static readonly anywhere a const works."

### Q6. Can you change a readonly field using reflection?

**Say this first:** For instance readonly fields, reflection with `FieldInfo.SetValue` often works, but you should never rely on it. For static readonly fields, .NET Core 3.0 and later throw `FieldAccessException` once the type is ready. Treat readonly as a promise in your design.

<details>
<summary>Deeper answer</summary>

The JIT may treat a static readonly value as a constant once the type is ready. So even if a write worked, code that already ran could keep the old value. That is why newer .NET blocks it. Serializers like `System.Text.Json` and `Newtonsoft.Json` set values through constructors instead.

</details>

**Follow-ups:**
- How does a JSON serializer fill an immutable object? (Through a constructor with matching parameter names.)

**Avoid saying:** "readonly is checked at run time too, so it is impossible to change." It is mainly a compiler rule.

## Mistakes in real projects

1. **Public const for a value that changes.** Old callers keep the old value after a library update. Fix: use `static readonly`, or move the value to configuration.
2. **Thinking `readonly` makes a collection safe.** Other code adds or clears items. Fix: expose `IReadOnlyList<T>`, or use `ImmutableArray<T>`.
3. **`public static readonly string[]`.** Any caller can change an item, and every user of the class sees it. Fix: use `ImmutableArray<T>` or return a copy.
4. **Hard-coding settings like a connection string as `static readonly`.** You must rebuild to change it, and secrets end up in source control. Fix: read it from configuration or Azure Key Vault.
5. **Heavy work in a static constructor.** If it throws, the type is broken until the app restarts. Fix: keep static constructors small, or use `Lazy<T>` for expensive values.

## Compare with

| | C# `const` | C# `readonly` field | C# `static readonly` | TypeScript `const` | TypeScript `readonly` property |
| --- | --- | --- | --- | --- | --- |
| Fixed when | compile time | object creation | first use of the type | the line runs | object creation |
| Belongs to | the type | each object | the type | a local variable | each object |
| Object inside can change | not possible (simple types only) | yes | yes | yes | yes |
| Checked at run time | value is baked in | mostly a compiler rule | mostly a compiler rule | yes, JavaScript enforces it | no, compile time only |

Related pages: [Constructors and destructors](constructors-and-destructors.md) and [Concurrent and immutable collections](concurrent-and-immutable-collections.md).

## Where I used this

- Which values in your project were `const`? Were any of them in a shared library?
- Did you ever expose a `readonly` list that other code changed by mistake?
- Where did you keep settings like page size, retry count or tax rate: const, `web.config`, `appsettings.json` or Azure App Configuration?
- Did a static constructor ever fail and cause a `TypeInitializationException`?

## Remember this

- const: compile time, static by default, simple types only, copied into callers.
- readonly: set in declaration or constructor, one value per object.
- static readonly: set once per type, any type, worked out at run time.
- readonly fixes the reference, not the object inside.
- Use const only for values that never change. Use configuration for values that might.
