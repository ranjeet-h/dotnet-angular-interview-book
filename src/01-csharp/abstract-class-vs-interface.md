# Abstract class vs interface

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A team builds payment providers on an abstract class `PaymentBase`. Later, the `UpiPayment` class must also inherit from `AuditableEntity`. It cannot, because C# allows only one base class.

Another team uses an interface `IReportService` with twelve classes that implement it. They add one new method to the interface. Now all twelve classes fail to compile.

Both problems come from one choice: abstract class or interface. This page shows how to choose, and what changed in C# 8 and later.

## The idea in plain words

Think of buying a flat from a builder. A **semi-furnished flat** comes with walls, wiring and plumbing already done. You only finish the kitchen and the wardrobes. You can live in only one flat as your home. That is an **abstract class**: shared work already done, a few parts left for you, and only one per class.

Now think of certificates. A person can hold a driving licence, a swimming certificate and a first-aid certificate at the same time. Each one says "this person can do X". It does not give you a house or furniture. That is an **interface**: a promise of what you can do, and you can hold many.

- An **abstract class** is a base class that cannot be created with `new`. It can hold code, fields, constructors and abstract members.
- An **interface** is a contract. It lists members that a class must provide. A class can implement many interfaces.

## How it works

1. **An abstract class is a real parent.** A child inherits from it with `: PaymentBase`. The child gets its fields, constructors run in order, and the child must override every abstract member.
2. **An interface is a promise.** A class implements it with `: IPayment`. The class must provide every member that has no body.
3. **One parent, many promises.** A class can have one base class and any number of interfaces: `class UpiPayment : PaymentBase, IAuditable, IDisposable`.
4. **Interfaces cannot hold state.** They cannot have instance fields or instance constructors. An abstract class can.
5. **C# 8 changed interfaces.** On .NET Core 3.0 and later, an interface member can have a **default body**. Classes that do not write that member get the default. This lets you add a member without breaking old classes.

| Feature | Abstract class | Interface |
| --- | --- | --- |
| How many per class | One | Many |
| Instance fields | Yes | No |
| Constructors | Yes | No |
| Method bodies | Yes | Only default methods, since C# 8 |
| Access modifiers on members | Any | Public by default; others allowed since C# 8 |
| Static members | Yes | Since C# 8; `static abstract` since C# 11 |
| Works for structs | No, structs cannot inherit | Yes, structs can implement interfaces |
| Best for | Shared code and state in a family of classes | A capability that unrelated classes share |

```mermaid
flowchart TD
    Q{Do the classes share code or state?}
    Q -->|Yes, and they are one family| A[Abstract class]
    Q -->|No, only a capability| I[Interface]
    A --> B{Do callers need a contract too?}
    B -->|Yes, for DI or tests| Both[Interface plus an abstract base class]
```

## Code you would write at work

Both together. The interface is what callers and the DI container use. The abstract class holds shared code. This works on .NET Framework 4.6.1 and modern .NET:

```csharp
public interface IPaymentProvider
{
    string Name { get; }
    Task<PaymentResult> PayAsync(decimal amount, string orderId);
}

public abstract class PaymentProviderBase : IPaymentProvider
{
    private readonly ILogger _logger;                 // state: only an abstract class can hold this
    protected PaymentProviderBase(ILogger logger) => _logger = logger;

    public abstract string Name { get; }

    public async Task<PaymentResult> PayAsync(decimal amount, string orderId)
    {
        if (amount <= 0) throw new ArgumentOutOfRangeException(nameof(amount));
        _logger.LogInformation("Paying {Amount} with {Provider}", amount, Name);
        return await ChargeAsync(amount, orderId);    // each provider does only this part
    }

    protected abstract Task<PaymentResult> ChargeAsync(decimal amount, string orderId);
}
```

A default interface method. This needs C# 8 and .NET Core 3.0 or later. It does not work on .NET Framework:

```csharp
public interface IAppLogger
{
    void Log(string level, string message);

    // Added later. Old classes still compile, because this has a body.
    void LogError(string message) => Log("ERROR", message);
}

public class ConsoleLogger : IAppLogger
{
    public void Log(string level, string message) => Console.WriteLine($"{level}: {message}");
}

var logger = new ConsoleLogger();
// logger.LogError("Disk full");            // compile error: the class does not have LogError
IAppLogger appLogger = logger;
appLogger.LogError("Disk full");            // works: called through the interface type
```

Explicit interface implementation, for two interfaces with the same member name:

```csharp
public interface IFileExport { void Export(); }
public interface IEmailExport { void Export(); }

public class Report : IFileExport, IEmailExport
{
    void IFileExport.Export() => Console.WriteLine("Saved to file");  // no access modifier allowed
    void IEmailExport.Export() => Console.WriteLine("Sent by email");
}

var r = new Report();
((IFileExport)r).Export();  // Saved to file
((IEmailExport)r).Export(); // Sent by email
// r.Export();              // compile error: only reachable through the interface
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x (C# up to 7.3) | Interfaces have only signatures: methods, properties, events, indexers. All members are public. No bodies, no static members. | "In our 4.6.1 project, interfaces were pure contracts. Shared code went into an abstract base class." |
| .NET Core 3.0 and later (C# 8) | Default interface methods, static members, private and protected members in interfaces. Needs runtime support, so not on .NET Framework. | "C# 8 lets me add a method to an interface with a default body, so old classes do not break." |
| .NET 7 and later (C# 11) | `static abstract` and `static virtual` members in interfaces. Used for generic math, like `INumber<T>`. | "A generic method can now call a static member on `T`, like `T.Parse`." |
| .NET 8 to .NET 10 and later | No big change to the choice. | "The rule is the same: interface for a capability, abstract class for shared code and state." |

## Interview questions

### Q1. What is the difference between an abstract class and an interface?

**Say this first:** An abstract class is a base class that can hold code, fields and constructors, and a class can inherit only one. An interface is a contract, and a class can implement many. Interfaces cannot hold instance fields or constructors. Since C# 8, interfaces can have default method bodies.

<details>
<summary>Deeper answer</summary>

Use the table in "How it works" as your answer. Then add the design view. An abstract class says "is-a": a `UpiProvider` is a `PaymentProviderBase`. An interface says "can-do": a `Report` can be exported, can be disposed, can be compared.

Abstract classes are good when a family of classes shares real code. Interfaces are good for DI, for unit tests with fakes, and for unrelated classes with one shared ability.

</details>

**Follow-ups:**
- When would you use both?
- Do default interface methods make interfaces the same as abstract classes?

**Avoid saying:** "An interface cannot have any method body." That was true until C# 8. Say which version you mean.

### Q2. When do you choose an abstract class, and when an interface?

**Say this first:** I choose an interface for a capability that many unrelated classes share, or for anything I inject with DI. I choose an abstract class when related classes share code or state. Often I use both: an interface for callers and an abstract base class for shared code.

<details>
<summary>Deeper answer</summary>

Questions to ask:

- Do the classes share fields or a constructor? Use an abstract class.
- Does a class need to have this ability along with another base class? Use an interface.
- Will a struct need it? Use an interface.
- Is this a public library that will grow? Abstract classes are easier to extend safely on .NET Framework. Default interface methods help on modern .NET.

`Stream` in .NET is an abstract class, because all streams share real code. `IDisposable` and `IEnumerable<T>` are interfaces, because many unrelated types have those abilities.

</details>

**Follow-ups:**
- Why is `Stream` an abstract class and not an interface?
- How does this choice affect unit testing?

**Avoid saying:** "Always use interfaces." The best answer depends on shared code and state.

### Q3. What can an interface contain?

**Say this first:** Methods, properties, events and indexers. Since C# 8 it can also have default method bodies, static members, and private members. It cannot have instance fields or instance constructors.

<details>
<summary>Deeper answer</summary>

A property in an interface is not a field. `string Name { get; }` only says "there is a getter". The class decides where the data is stored.

Interface members are public by default. Since C# 8, you can mark members `private` (only for helpers used by default methods), `protected` or `internal`. Static fields are allowed since C# 8, but instance fields are not.

</details>

**Follow-ups:**
- Can an interface have a constructor? (No.)
- Can an interface inherit from another interface? (Yes, from many.)

**Avoid saying:** "An interface can have fields if they are public." Instance fields are never allowed.

### Q4. What are default interface methods? Do they make interfaces the same as abstract classes?

**Say this first:** A default interface method is an interface member with a body, added in C# 8. Classes that do not write it get the default. They were added so you can add members to a public interface without breaking every class. They do not make interfaces the same as abstract classes, because interfaces still cannot hold instance state.

<details>
<summary>Deeper answer</summary>

Key points:

- They need runtime support. They work on .NET Core 3.0 and later, not on .NET Framework.
- The class does not get the method as its own member. You can call it only through a variable of the interface type, as in the `IAppLogger` example.
- A class can still write its own version, and that version wins.
- If two interfaces give two defaults for the same member, the class must pick one by writing its own. Otherwise it does not compile.

</details>

**Follow-ups:**
- Why can you not call a default method on the class variable?
- What happens with the diamond problem and default methods?

**Avoid saying:** "Now I can use interfaces instead of abstract classes everywhere." Interfaces still have no fields and no constructors.

### Q5. Can an abstract class implement an interface without writing all its members?

**Say this first:** Yes. An abstract class can implement an interface and mark some members as `abstract`. Then the first concrete child class must write them.

<details>
<summary>Deeper answer</summary>

```csharp
public interface IShape { double Area(); string Name { get; } }

public abstract class ShapeBase : IShape
{
    public string Name => GetType().Name;   // shared code
    public abstract double Area();          // passed down to children
}

public class Circle : ShapeBase
{
    public double Radius { get; set; }
    public override double Area() => Math.PI * Radius * Radius;
}
```

This is the "interface plus abstract base class" pattern from "Code you would write at work".

</details>

**Follow-ups:**
- Can an interface inherit from an abstract class? (No. Interfaces can inherit only from interfaces.)
- Can an abstract class have a constructor? (Yes.)

**Avoid saying:** "An abstract class must write every interface member." It can pass them down as abstract.

### Q6. What is explicit interface implementation, and when do you use it?

**Say this first:** It means writing the member with the interface name, like `void IFileExport.Export()`. The member is then reachable only through the interface type. Use it when two interfaces have the same member name, or to hide a member from the class's normal public surface.

<details>
<summary>Deeper answer</summary>

An explicit member has no access modifier. It is not public on the class.

A real .NET example: `List<T>` implements the non-generic `IList` explicitly. So `list.Add(object)` does not show up when you use `List<T>` directly. That keeps the class clean and type-safe.

When a struct is used through an interface, it gets boxed. **Boxing** means copying the value into a new object on the heap. Keep this in mind for explicit members on structs.

</details>

**Follow-ups:**
- How do you call an explicit member? (Cast to the interface.)
- Can an explicit member be `virtual`? (No.)

**Avoid saying:** "Explicit implementation makes the method private." It is reachable through the interface. It is just not part of the class's own members.

### Q7. A class implements two interfaces that both have `void Save()`. What happens?

**Say this first:** One public `Save()` method in the class satisfies both interfaces. If the two need different behaviour, write explicit implementations: `void IA.Save()` and `void IB.Save()`.

<details>
<summary>Deeper answer</summary>

With one public method, a call through either interface runs that same method. With explicit implementations, the call through `IA` runs `IA.Save` and the call through `IB` runs `IB.Save`. You can also have both: a public `Save()` for the class, and one explicit version for a single interface.

</details>

**Follow-ups:**
- What if one interface returns `int` and the other returns `void`? (You must use explicit implementation for at least one.)
- How would this work with default interface methods?

**Avoid saying:** "It is a compile error." It compiles fine with one public method.

### Q8. On .NET Framework 4.6.1, how do you add a method to an interface without breaking every class?

**Say this first:** There are no default interface methods there. So you have three choices. Add a new, separate interface. Add an extension method on the interface. Or put the shared code in an abstract base class.

<details>
<summary>Deeper answer</summary>

- **A new interface.** Create `IReportServiceV2 : IReportService` with the new member. Only classes that need it implement it.
- **An extension method.** It works if the new method can be built from existing members. See [Extension methods](extension-methods.md).
- **An abstract base class.** If all classes inherit from `ReportServiceBase`, add a virtual method with a default body there.

This is the main reason .NET Framework libraries often shipped abstract base classes next to interfaces.

</details>

**Follow-ups:**
- Why can default interface methods not run on .NET Framework? (They need runtime changes that only .NET Core 3.0 and later have.)
- What is the interface segregation principle?

**Avoid saying:** "Just add the method and fix all classes." That breaks other teams and NuGet users.

## Mistakes in real projects

1. **Putting state on an interface by habit.** Adding `string ConnectionString { get; set; }` to an interface leaks a detail. Fix: keep config inside the class and inject it.
2. **Huge interfaces.** One interface with 30 members forces every class to write all 30. Fix: split it into small interfaces.
3. **An abstract base class only for DI.** Callers depend on the base class, so tests must inherit from it. Fix: add an interface for callers and keep the base class for shared code.
4. **Calling a default interface method on the class variable.** It does not compile, and developers think the method is missing. Fix: call it through the interface type.
5. **Using default interface methods in a library that also targets .NET Framework.** The build fails for that target. Fix: use an extension method or an abstract class there.

## Compare with

| | Abstract class | Interface |
| --- | --- | --- |
| Meaning | "is-a" with shared code | "can-do" contract |
| Per class | One | Many |
| State (fields) | Yes | No instance fields |
| Constructor | Yes | No |
| Default code | Yes, any member | Default methods since C# 8, not on .NET Framework |
| Struct can use it | No | Yes |
| Real .NET examples | `Stream`, `DbContext`, `ControllerBase` | `IDisposable`, `IEnumerable<T>`, `ILogger<T>` |

## Where I used this

- Which abstract base classes are in your project? What shared code do they hold?
- Which interfaces did you inject through DI? Did any have more than one implementation?
- Did you ever need to add a method to an interface used by many classes? What did you do?
- Did you ever use explicit interface implementation? Why?

## Remember this

- Abstract class: one per class, can hold fields, constructors and code.
- Interface: many per class, a contract, no instance fields or constructors.
- C# 8 default interface methods need .NET Core 3.0 or later. Not on .NET Framework.
- A default method is called through the interface type, not the class variable.
- Common pattern: interface for callers, abstract base class for shared code.
