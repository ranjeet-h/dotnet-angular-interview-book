# Extension methods

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

You want to check if a string is a valid Indian mobile number. You would like to write `phone.IsValidMobile()`. But you cannot add a method to `string`. It is Microsoft's class, and it is sealed.

So the team writes `StringHelper.IsValidMobile(phone)`. It works, but it reads badly, and new developers do not know the helper exists. **Extension methods** let you write the helper once and call it as if it were part of `string`.

## The idea in plain words

Think of a phone cover with a card holder. You add a new feature to your phone without opening it. The cover can only use what is outside the phone, like the buttons and the camera hole. It cannot reach the battery inside. If the phone already has a built-in card slot, you use that one instead.

- The phone is the existing type, like `string`.
- The cover is the **extension method**.
- "Only the outside" means the method can use only public members.
- "Built-in wins" means a real method on the type is always picked first.

An **extension method** is a static method that you can call with instance syntax, like `phone.IsValidMobile()`. It adds a method to a type without changing the type or inheriting from it.

## How it works

1. **Make a static class.** It must be non-generic and not nested inside another class.
2. **Write a static method.** Put `this` before the first parameter. That parameter's type is the type you are extending.
3. **Import the namespace.** The caller must have a `using` for the namespace of your static class.
4. **The compiler rewrites the call.** `phone.IsValidMobile()` becomes `StringExtensions.IsValidMobile(phone)` at compile time. Nothing changes at run time.
5. **Real methods win.** If the type already has an instance method with a matching signature, the compiler picks that one.
6. **The choice is made at compile time.** The compiler looks at the variable's type, not the real object's type. So extension methods are not polymorphic.

```mermaid
flowchart LR
    A["phone.IsValidMobile()"] --> B{Does string have an instance method IsValidMobile?}
    B -->|Yes| C[Call the instance method]
    B -->|No| D{Is an extension in an imported namespace?}
    D -->|Yes| E["Call StringExtensions.IsValidMobile(phone)"]
    D -->|No| F[Compile error]
```

All of LINQ is built this way. `Where`, `Select` and `OrderBy` are extension methods on `IEnumerable<T>` in the `System.Linq.Enumerable` class. That is why they appear only after you write `using System.Linq;`.

## Code you would write at work

A string extension. This works on .NET Framework 4.6.1 and modern .NET:

```csharp
using System.Text.RegularExpressions;

namespace MyApp.Extensions
{
    public static class StringExtensions
    {
        // "this string value" makes it callable as value.IsValidMobile()
        public static bool IsValidMobile(this string value) =>
            value != null && Regex.IsMatch(value, @"^[6-9]\d{9}$"); // 10 digits, starts with 6 to 9
    }
}

// Caller
using MyApp.Extensions;
bool ok = "9876543210".IsValidMobile(); // true
```

An extension to keep ASP.NET Core `Program.cs` short. This is a very common pattern in .NET 6 and later:

```csharp
public static class OrderModuleExtensions
{
    public static IServiceCollection AddOrderModule(this IServiceCollection services)
    {
        services.AddScoped<IOrderRepository, SqlOrderRepository>();
        services.AddScoped<IOrderService, OrderService>();
        return services; // return it so calls can be chained
    }
}

// Program.cs
builder.Services.AddOrderModule();
```

A paging extension on `IQueryable<T>`. It works with EF6 and EF Core, and the paging runs in SQL Server:

```csharp
public static class QueryableExtensions
{
    public static IQueryable<T> Page<T>(this IQueryable<T> query, int page, int size) =>
        query.Skip((page - 1) * size).Take(size); // EF6 needs OrderBy before Skip, or it throws
}

// Caller: EF Core turns Skip and Take into OFFSET ... FETCH in SQL Server
var rows = db.Orders.OrderBy(o => o.Id).Page(2, 20).ToList();
```

Extension members in C# 14 (.NET 10 and later). An `extension` block can add properties, not only methods:

```csharp
public static class StringExtensions
{
    extension(string value)
    {
        public bool IsBlank => string.IsNullOrWhiteSpace(value); // an extension property
    }
}

// Caller
bool empty = "   ".IsBlank; // true
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 3.5 (C# 3) | Extension methods arrive with LINQ. | "Extension methods came in C# 3, mainly to make LINQ possible." |
| .NET Framework 4.x (C# up to 7.3) | Same rules. Extension methods on `IEnumerable<T>`, `IQueryable<T>`, `HtmlHelper` in MVC and `HttpConfiguration` in Web API are common. | "In MVC 5 we wrote `HtmlHelper` extensions for reusable view pieces." |
| .NET Core and .NET 5 (C# 9) | `foreach` can use an extension `GetEnumerator` method. ASP.NET Core is set up with extension methods like `AddControllers` and `UseRouting`. | "All the `AddXxx` and `UseXxx` calls in ASP.NET Core are extension methods." |
| .NET 10 and later (C# 14) | **Extension members:** `extension` blocks can add extension properties and static extension members. Old extension methods still work. | "C# 14 lets me add extension properties, not only methods." |

## Interview questions

### Q1. What is an extension method? What are its rules?

**Say this first:** An extension method is a static method that you call like an instance method. It adds behaviour to an existing type without changing or inheriting it. It must be in a static, non-generic, non-nested class, and its first parameter has the `this` keyword.

<details>
<summary>Deeper answer</summary>

Full rules:

- The class is `static`, not generic and not nested.
- The method is `static`.
- The first parameter starts with `this` and names the extended type.
- The caller needs a `using` for the namespace.
- The method can use only the public (or, in the same assembly, internal) members of the type.

You can still call it the normal way: `StringExtensions.IsValidMobile(phone)`. Both calls compile to the same code.

</details>

**Follow-ups:**
- Why is the class required to be static?
- Can you write an extension method for an interface? (Yes. LINQ does that for `IEnumerable<T>`.)

**Avoid saying:** "An extension method changes the class." The class does not change. The compiler only rewrites the call.

### Q2. What happens if the type already has a method with the same name?

**Say this first:** The instance method always wins. The compiler looks for an instance method first, and uses an extension method only if none fits. So your extension can silently stop being called if a later version of the type adds the same method.

<details>
<summary>Deeper answer</summary>

This can bite after a library upgrade. Suppose you wrote `list.Chunk(10)` as your own extension. Then .NET 6 added `Enumerable.Chunk`. If two extension methods match equally, the compiler reports an **ambiguous call** error. You fix it by calling one with its class name or by renaming yours.

If the type adds a real instance method with the same signature, your extension is never called again, and there is no warning.

</details>

**Follow-ups:**
- How do you choose between two extension methods with the same name? (Call it as a static method with the class name, or import only one namespace.)
- What happens after a NuGet upgrade adds a method with your name?

**Avoid saying:** "The extension method overrides the class method." Extension methods never override anything.

### Q3. Can an extension method access private members?

**Say this first:** No. An extension method is a normal static method in another class. It can use only the members it could use if you passed the object as a plain parameter. That means public members, and internal ones in the same assembly.

<details>
<summary>Deeper answer</summary>

This is a feature, not a limit. Extension methods cannot break the type's **encapsulation**. If you need private data, the method belongs inside the class. See [Encapsulation and properties](encapsulation-and-properties-get-set-init-required.md).

</details>

**Follow-ups:**
- When would you add a method to the class instead of writing an extension?
- Can extension methods use reflection to read private fields? (They can, like any code, but that is a bad idea.)

**Avoid saying:** "Extension methods are part of the class, so they see everything."

### Q4. Can you call an extension method on `null`?

**Say this first:** Yes. The call is really a static method call with `null` as the first argument, so no `NullReferenceException` happens at the call. It only fails if the method itself uses the null value. That is why `IsNullOrEmpty`-style extensions work.

<details>
<summary>Deeper answer</summary>

```csharp
public static bool IsBlank(this string value) => string.IsNullOrWhiteSpace(value);

string name = null;
bool blank = name.IsBlank(); // true, no exception
```

This surprises readers, because `name.Something()` usually throws on null. So name such methods clearly. For extensions that need a value, check for null and throw `ArgumentNullException` at the start.

</details>

**Follow-ups:**
- Is it good practice to rely on this? (Only when the method's name makes it clear, like `IsNullOrBlank`.)
- What does LINQ do with a null source? (It throws `ArgumentNullException`.)

**Avoid saying:** "It throws `NullReferenceException`, like any method call." It does not, unless the body dereferences the value.

### Q5. Are extension methods polymorphic? Can you override them?

**Say this first:** No. The compiler picks the extension method from the variable's type at compile time. It does not look at the real object at run time. You cannot override an extension method, because it is static.

<details>
<summary>Deeper answer</summary>

```csharp
public class Animal { }
public class Dog : Animal { }

public static class AnimalExtensions
{
    public static string Who(this Animal a) => "Animal";
    public static string Who(this Dog d) => "Dog";
}

Animal pet = new Dog();
Console.WriteLine(pet.Who());       // Animal: the variable type is Animal
Console.WriteLine(new Dog().Who()); // Dog
```

If you need behaviour that changes with the real object, use a `virtual` method on the class. See [Polymorphism](polymorphism-overloading-overriding-hiding-early-and-late-binding.md).

</details>

**Follow-ups:**
- What is early binding?
- How would you get run-time behaviour here?

**Avoid saying:** "The `Dog` version runs because the object is a `Dog`." Extension methods use the compile-time type.

### Q6. Where does .NET itself use extension methods?

**Say this first:** LINQ is the biggest example: `Where`, `Select` and `OrderBy` on `IEnumerable<T>` and `IQueryable<T>`. ASP.NET Core setup is another: `AddControllers`, `AddDbContext`, `UseAuthentication`. Logging calls like `logger.LogInformation` are also extension methods.

<details>
<summary>Deeper answer</summary>

Other examples:

- In MVC 5 views, `Html.TextBoxFor` and `Html.ActionLink` are extension methods on `HtmlHelper`.
- `ILogger.LogInformation` is an extension. The real interface method is `ILogger.Log`.
- `IConfiguration.GetConnectionString` is an extension.

Knowing this helps when a method "is missing". The fix is often a missing `using` or a missing NuGet package.

</details>

**Follow-ups:**
- Why does `Where` disappear when you remove `using System.Linq`?
- What is the difference between `Enumerable.Where` and `Queryable.Where`?

**Avoid saying:** "LINQ methods are built into `List<T>`." They are extension methods on `IEnumerable<T>`.

### Q7. How do you unit test code that calls an extension method?

**Say this first:** You cannot mock an extension method with Moq, because it is static. You mock the interface method it calls inside. For example, `LogInformation` calls `ILogger.Log`, so you verify `Log` on the mock.

<details>
<summary>Deeper answer</summary>

Extension methods that only work on their input, like `IsValidMobile`, are easy to test directly. They are pure functions.

Extensions that hide I/O, like one that reads a file or calls a web API, make tests hard. Move that work into a class behind an interface, and inject it. Keep extension methods small and free of side effects.

</details>

**Follow-ups:**
- What is a pure function?
- How would you test `AddOrderModule`? (Build a `ServiceCollection`, call it, then check the registrations.)

**Avoid saying:** "Use `Setup(x => x.LogInformation(...))` in Moq." Moq throws, because it cannot set up a non-virtual static method.

### Q8. What changed with extension members in C# 14?

**Say this first:** C# 14, with .NET 10, adds `extension` blocks. Inside one, you can write extension properties and static extension members, not only methods. Old `this`-parameter extension methods still work.

<details>
<summary>Deeper answer</summary>

The `extension(string value)` block in "Code you would write at work" adds a property `IsBlank`. The block names the receiver once, and every member inside uses it. The rules about real members winning and compile-time binding still apply.

Check the official C# docs for the full rules, since this is a new feature.

</details>

**Follow-ups:**
- Can you add a field with an extension? (No. Extensions cannot add state.)
- Will old extension methods break? (No.)

**Avoid saying:** "C# 14 lets you add fields to any class." Extensions still cannot store data on the object.

## Mistakes in real projects

1. **One giant `Extensions` class.** Hundreds of unrelated methods in one file. Fix: group them by the type they extend, like `StringExtensions` and `QueryableExtensions`.
2. **Extensions on `object`.** Every type in the project now shows the method in IntelliSense. Fix: extend the narrowest type that works.
3. **Hiding I/O inside extensions.** A `user.SendWelcomeEmail()` extension calls SMTP and cannot be faked. Fix: put the work in an injected service.
4. **Name clashes after an upgrade.** A new .NET or NuGet version adds a method with your name. Fix: choose specific names and run tests after upgrades.
5. **`IEnumerable<T>` extension on an EF query.** The query loads all rows first, then filters in memory. Fix: write the extension on `IQueryable<T>` so the filter runs in SQL Server.

## Compare with

| | Extension method | Instance method | Static helper class |
| --- | --- | --- | --- |
| How you call it | `value.Method()` | `value.Method()` | `Helper.Method(value)` |
| Needs to own the type | No | Yes | No |
| Can use private members | No | Yes | No |
| Polymorphic | No | Yes, if virtual | No |
| Easy to mock | No | Yes, through an interface | No |
| Shows in IntelliSense on the type | Yes, with the `using` | Yes | No |

## Where I used this

- Which extension methods did you write? On which types, and why?
- Did you write `IServiceCollection` extensions to organise DI in ASP.NET Core?
- Did you ever have a method "go missing" because of a missing `using`?
- Did you ever hit a clash or a surprise after a .NET or NuGet upgrade?

## Remember this

- Static method in a static, non-generic, non-nested class, with `this` on the first parameter.
- The compiler rewrites `x.M()` to `Ext.M(x)`. Nothing changes at run time.
- Real instance methods win. The choice uses the variable's compile-time type.
- Works on null, cannot see private members, cannot be mocked.
- C# 14 (.NET 10) adds `extension` blocks with extension properties.
