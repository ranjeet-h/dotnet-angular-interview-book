# Reflection and attributes

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your team needs an "Export to CSV" button on 30 different screens. Each screen shows a different class: orders, customers, invoices. Writing 30 export methods, one per class, is slow and boring. Every new column means another code change.

You want one method that works for any class. It must find the properties, read their values and pick nice column headers. **Reflection** lets code look at a class at run time. **Attributes** let you add notes to the class, like "use this header for this column".

## The idea in plain words

Think of a parcel at a courier office.

- The parcel has a label on top: weight, "Fragile", "This side up". The label does not change what is inside. It tells the staff how to handle it. That label is an **attribute**.
- A staff member reads the label and the packing list without opening your gift. That is **reflection**: reading the details of a type, its properties, methods and attributes, while the program runs.

**Reflection** is the .NET feature that lets code read information about types at run time, and use them. It can create objects, read properties and call methods by name. This information is called **metadata**. The compiler stores it in every .NET assembly (DLL).

An **attribute** is a class that adds extra information to code. You write it in square brackets, like `[Required]` or `[HttpGet]`. It does nothing by itself. Some other code, like ASP.NET or EF, reads it with reflection and acts on it.

## How it works

1. When you compile C#, the DLL holds your code and also metadata. Metadata is a full list of every type, property, method and attribute.
2. At run time, a `Type` object gives you this metadata. You get it with `typeof(Order)`, `order.GetType()`, or `Type.GetType("MyApp.Order")`.
3. From the `Type`, you get members: `GetProperties()` gives `PropertyInfo` objects, and `GetMethods()` gives `MethodInfo` objects.
4. You use them: `prop.GetValue(order)` reads a value, and `method.Invoke(order, args)` calls a method.
5. You read attributes with `GetCustomAttribute<T>()`. It returns the attribute object, or null if it is not there.
6. Frameworks do this all the time. ASP.NET finds `[HttpGet]` on actions. EF reads `[Key]` and `[Table]`. The JSON serializer reads `[JsonPropertyName]`.

```mermaid
flowchart LR
    C[C# code with attributes] -->|compile| D[DLL: code + metadata]
    D -->|run time| T[Type object]
    T --> P[PropertyInfo: read and set values]
    T --> M[MethodInfo: call methods]
    T --> A[Attributes: read the labels]
```

## Code you would write at work

A custom attribute for CSV headers. This works on .NET Framework 4.5 and later, and all .NET Core versions:

```csharp
[AttributeUsage(AttributeTargets.Property, AllowMultiple = false)] // only on properties, once each
public sealed class CsvColumnAttribute : Attribute
{
    public string Header { get; }
    public CsvColumnAttribute(string header) => Header = header;
}

public class OrderRow
{
    [CsvColumn("Order No")]      public int Id { get; set; }
    [CsvColumn("Customer Name")] public string Customer { get; set; }
    public decimal Total { get; set; }   // no attribute: use the property name
}
```

One export method for any class, using reflection:

```csharp
public static string ToCsv<T>(IEnumerable<T> rows)
{
    PropertyInfo[] props = typeof(T).GetProperties(); // read once, not once per row

    var headers = props.Select(p => p.GetCustomAttribute<CsvColumnAttribute>()?.Header ?? p.Name);
    var sb = new StringBuilder(string.Join(",", headers)).AppendLine();

    // real code must also quote values that contain commas, quotes or new lines
    foreach (var row in rows)
        sb.AppendLine(string.Join(",", props.Select(p => p.GetValue(row))));

    return sb.ToString();
}
```

Registering every class that implements an interface, by scanning the assembly. This is how many apps wire up handlers:

```csharp
var handlerTypes = typeof(Program).Assembly.GetTypes()
    .Where(t => t.IsClass && !t.IsAbstract && typeof(IReportHandler).IsAssignableFrom(t));

foreach (var type in handlerTypes)
    builder.Services.AddScoped(typeof(IReportHandler), type); // every handler, no manual list
```

A custom validation attribute for model validation. This works in MVC 5, Web API 2 and ASP.NET Core:

```csharp
public sealed class NotInFutureAttribute : ValidationAttribute
{
    public override bool IsValid(object value) =>
        value is not DateTime date || date <= DateTime.Now;  // null or not a date: let [Required] handle it
}

public class LeaveRequest
{
    [Required, NotInFuture] public DateTime? AppliedOn { get; set; }
}
```

On .NET Framework with C# 7.3, write `!(value is DateTime date) || date <= DateTime.Now`. The `is not` pattern needs C# 9.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | Full reflection: `Type`, `PropertyInfo`, `MethodInfo`, `Activator`, `Assembly.LoadFrom`. `GetCustomAttribute<T>()` came in 4.5. Plugins can load into a separate `AppDomain`. | "On 4.6.1 we use reflection for export, mapping and plugin loading." |
| .NET Core 1.0 and later | Same reflection API. No new AppDomains. Plugins use `AssemblyLoadContext` instead. | "In .NET Core, we load plugins with AssemblyLoadContext, not AppDomains." |
| .NET 7 and C# 11 | **Generic attributes**: `class ValidatorAttribute<T> : Attribute`, used as `[Validator<OrderValidator>]`. Native AOT for console apps. | "Since C# 11, attributes can be generic." |
| .NET 8 and later | Native AOT for ASP.NET Core minimal APIs. Reflection on types the trimmer removed can fail, so source generators replace much reflection. `[UnsafeAccessor]` reads private members without reflection. | "For AOT apps we avoid reflection and use source generators, like the System.Text.Json one." |

## Interview questions

### Q1. What is reflection, and where is it used?

**Say this first:** Reflection lets code read information about types while the program runs. It can list properties and methods, read values, create objects and call methods by name. Frameworks use it a lot: dependency injection, model binding, EF, JSON serializers and unit test runners.

<details>
<summary>Deeper answer</summary>

In my own code, I use reflection for generic tasks that work on any class. Examples are CSV or Excel export, audit logs of changed properties, and scanning an assembly to register services. Business logic should not need reflection. If you know the type at compile time, call it directly. Direct code is faster, safer and easier to find with "Find all references".

</details>

**Follow-ups:**
- What is late binding? (choosing the method to call at run time, by name)
- How does ASP.NET find your controllers? (It scans assemblies for classes that are controllers.)

**Avoid saying:** "Reflection is for hacking private code." That is one rare use, not the main one.

### Q2. What is the difference between typeof, GetType() and Type.GetType()?

**Say this first:** `typeof(Order)` gives the type when you know it at compile time. `order.GetType()` gives the real type of an object at run time. `Type.GetType("MyApp.Order")` finds a type from a string name.

<details>
<summary>Deeper answer</summary>

```csharp
object o = new SpecialOrder();
Console.WriteLine(typeof(Order).Name);  // Order
Console.WriteLine(o.GetType().Name);    // SpecialOrder: the real object type
var t = Type.GetType("MyApp.Models.Order, MyApp"); // full name, then the assembly name
```

`Type.GetType` with only the type name looks in the calling assembly and in the core library. For a type in another assembly, add the assembly name after a comma. It returns null if it cannot find the type.

</details>

**Follow-ups:**
- What does `nameof` do? (It gives the name as a string at compile time. It is not reflection.)
- What is `IsAssignableFrom`? (It checks if one type can be assigned to another, for example if a class implements an interface.)

**Avoid saying:** "They are three names for the same thing."

### Q3. Why is reflection slow, and how do you make it faster?

**Say this first:** Reflection looks up members by name and checks types at run time, and calls go through extra layers. It can be many times slower than a direct call. To speed it up, cache the `PropertyInfo` and `MethodInfo` objects, or turn them into delegates once.

<details>
<summary>Deeper answer</summary>

Options, from simple to advanced:

- **Cache.** Call `GetProperties()` once per type, not once per row. A static `ConcurrentDictionary<Type, PropertyInfo[]>` works well.
- **Delegates.** `MethodInfo.CreateDelegate` gives a delegate that is nearly as fast as a direct call.
- **Compiled expression trees.** Build `Expression` code once and call `Compile()`. Many mappers do this.
- **Source generators.** The compiler writes the code at build time, so there is no reflection at run time. System.Text.Json, logging and regex have them in modern .NET.

Measure with BenchmarkDotNet before you optimise. For a few calls per request, plain reflection is fine.

</details>

**Follow-ups:**
- What is a source generator?
- Does `dynamic` use reflection? (It uses the dynamic language runtime, which caches calls, but it is still slower than direct calls.)

**Avoid saying:** "Never use reflection, it is too slow." With caching, it is fast enough for most jobs.

### Q4. What is an attribute? How do you create a custom one?

**Say this first:** An attribute is a class that adds extra information to code, like a label. You create one by inheriting from `System.Attribute`. Then you put it on a class, method or property in square brackets. It does nothing until some code reads it with reflection.

<details>
<summary>Deeper answer</summary>

By convention the class name ends with `Attribute`, like `CsvColumnAttribute`. When you use it, you can drop the suffix: `[CsvColumn("Name")]`. Constructor parameters become the required values. Public properties can be set by name. If the attribute had an `Order` property, you could write `[CsvColumn("Name", Order = 2)]`. Attribute values must be compile-time constants: numbers, strings, enums, `typeof(...)`, or arrays of these. You cannot pass `DateTime.Now` or a `new` object.

</details>

**Follow-ups:**
- What does `[AttributeUsage]` control?
- Name some built-in attributes you use. (`[Obsolete]`, `[Required]`, `[HttpGet]`, `[Authorize]`, `[JsonIgnore]`, `[Flags]`)

**Avoid saying:** "An attribute runs code when the method is called." Only code that reads it can act on it.

### Q5. What does AttributeUsage control?

**Say this first:** `[AttributeUsage]` sits on your attribute class. It says where the attribute can go, with `AttributeTargets`, and whether it can be used more than once, with `AllowMultiple`. It also says whether child classes inherit it, with `Inherited`.

<details>
<summary>Deeper answer</summary>

```csharp
[AttributeUsage(AttributeTargets.Class | AttributeTargets.Method, AllowMultiple = true, Inherited = false)]
public sealed class AuditAttribute : Attribute { }
```

If you put this attribute on a property, the compiler gives an error. The defaults are: all targets, `AllowMultiple = false`, `Inherited = true`. Make attribute classes `sealed` when you can. It makes lookups a little faster and the design clearer.

</details>

**Follow-ups:**
- How do you read all attributes of one type when `AllowMultiple` is true? (`GetCustomAttributes<T>()`)

**Avoid saying:** "Any attribute can go anywhere." The target list limits it.

### Q6. How do ASP.NET attributes like [Authorize] or [HttpGet] work?

**Say this first:** They are just attributes on controllers and actions. At startup, ASP.NET uses reflection to read them. It builds the route table from the route and HTTP method attributes. It adds the authorization check where it finds `[Authorize]`. The attribute is the instruction, and the framework does the work.

<details>
<summary>Deeper answer</summary>

Some attributes are also **filters**. A filter is code that runs before or after an action. For example, a class that inherits `ActionFilterAttribute` can override `OnActionExecuting` to log or validate. This works in MVC 5 and in ASP.NET Core, with different namespaces. In ASP.NET Core, a filter that needs services from DI is usually added with `[ServiceFilter]` or `[TypeFilter]`. You can also register it globally, instead of putting logic in the attribute itself.

</details>

**Follow-ups:**
- What is the order of filters in ASP.NET Core? (authorization, resource, action, exception, result)
- How do you inject a service into a filter? (`[ServiceFilter(typeof(MyFilter))]`)

**Avoid saying:** "[Authorize] contains the login code." It only marks the action; middleware and filters do the check.

### Q7. Can reflection read private members? Is that a problem?

**Say this first:** Yes. With `BindingFlags.NonPublic | BindingFlags.Instance`, reflection can read and set private fields and call private methods. So `private` is not a security boundary. It is a design rule. Use this only in rare cases, like tests of old code you cannot change.

<details>
<summary>Deeper answer</summary>

```csharp
var field = typeof(Order).GetField("_status", BindingFlags.NonPublic | BindingFlags.Instance);
var status = field?.GetValue(order);   // reads a private field
```

Code that depends on private names breaks when someone renames the field. In .NET 8 and later, `[UnsafeAccessor]` gives fast access to a private member without reflection. It still has the same "breaks on rename" risk.

</details>

**Follow-ups:**
- How do you test a private method? (Test it through the public method that uses it. Use `InternalsVisibleTo` for internal members.)

**Avoid saying:** "Private members are fully hidden at run time."

### Q8. What problems does reflection cause with trimming and Native AOT?

**Say this first:** Trimming removes code the build thinks is unused. Native AOT compiles the app to machine code ahead of time. Reflection finds members by name at run time, so the build cannot see that they are used. Those members may be removed, and the app fails at run time. So AOT apps use source generators instead.

<details>
<summary>Deeper answer</summary>

The build gives trim warnings, often with codes that start with IL2, where reflection is unsafe. You can mark code with `[DynamicallyAccessedMembers]` to tell the trimmer what to keep. For JSON, the fix is a `JsonSerializerContext` source generator. For a normal ASP.NET Core API on Azure App Service, without AOT, none of this matters.

</details>

**Follow-ups:**
- Why would you use Native AOT? (faster startup and less memory, useful for Azure Functions and containers)

**Avoid saying:** "Reflection works the same everywhere." AOT and trimming change that.

### Q9. How do you create an object and call a method using reflection?

**Say this first:** I get the `Type`, then call `Activator.CreateInstance` to make the object. I find the method with `GetMethod` and run it with `Invoke`. If the method throws, the error arrives wrapped in a `TargetInvocationException`.

<details>
<summary>Deeper answer</summary>

```csharp
Type type = Type.GetType("MyApp.Reports.SalesReport, MyApp");
object report = Activator.CreateInstance(type);              // needs a parameterless constructor
MethodInfo run = type.GetMethod("Run", new[] { typeof(int) }); // picks the overload that takes an int
try
{
    object result = run.Invoke(report, new object[] { 2026 });
}
catch (TargetInvocationException ex)
{
    _logger.LogError(ex.InnerException, "Report failed");     // the real error is inside
}
```

Check for null from `Type.GetType` and `GetMethod` before you use them. In real apps, an interface and DI are usually a better choice than creating by name.

</details>

**Follow-ups:**
- How do you create a generic type at run time? (`typeof(List<>).MakeGenericType(typeof(int))`)
- Why is a type name from user input dangerous?

**Avoid saying:** "Reflection calls are the same as normal calls." They skip compile checks and cost more.

## Mistakes in real projects

1. **Calling `GetProperties()` inside a loop over rows.** The export becomes slow. Fix: get the properties once per type, and cache them.
2. **Finding members by string names.** A rename breaks the code with no compile error. Fix: use `nameof(Order.Status)` to build the string.
3. **Reflection for normal business logic.** The code is hard to read and debug. Fix: use interfaces, generics or a strategy pattern.
4. **Putting logic and dependencies inside a filter attribute.** You cannot use constructor injection there. Fix: put the logic in a filter class and use `[ServiceFilter]`.
5. **`Type.GetType("Name")` returns null.** The type is in another assembly. Fix: use the full name with the assembly, `"MyApp.Order, MyApp"`.

## Compare with

| | Reflection | Direct code | Source generator |
| --- | --- | --- | --- |
| When types are known | At run time | At compile time | At build time |
| Speed | Slower; better with caching | Fastest | As fast as direct code |
| Compile-time checks | None; names are strings | Full | Full, on the generated code |
| Works with Native AOT | Often not | Yes | Yes |
| Typical use | Generic tools, old frameworks | Business logic | Modern serializers, logging, regex |

## Where I used this

- Did you write a generic export, mapper or audit log that works for any class? How did it find the properties?
- Did you create a custom attribute or validation attribute? What did it check?
- Did you write an action filter in MVC 5 or ASP.NET Core? What did it do: logging, timing, validation?
- Did you ever hit a slow page because of reflection or AutoMapper? What fixed it?

## Remember this

- Reflection reads types at run time: `Type`, `PropertyInfo`, `MethodInfo`, `GetValue`, `Invoke`.
- Attributes are labels on code. They do nothing until something reads them.
- `typeof` = compile-time type. `GetType()` = real run-time type.
- Cache reflection results. Prefer source generators for hot paths and AOT.
- `[AttributeUsage]` sets targets, `AllowMultiple` and `Inherited`.
