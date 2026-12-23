# Constructors and destructors

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An `Order` object is created with `new Order()`. Nobody sets the customer or the item list. Ten lines later, `order.Items.Add(...)` throws a `NullReferenceException`. The object was born in a broken state.

A **constructor** stops this. It runs when the object is created, and it can demand the values the object needs. Then every `Order` is valid from the first line.

The opposite problem happens at the end of an object's life. A class opens a file or a database connection and never closes it. The app runs out of handles under load. C# has **finalizers** (old name: destructors) and the `IDisposable` pattern for clean-up.

## The idea in plain words

Think of opening a bank account. The bank will not open it until you fill the form and give your KYC documents. Once it is open, the account is always valid. That is a **constructor** with required parameters.

Now think of rubbish at home. The municipal truck comes and takes it, but you do not control when. That is the **finalizer**: the garbage collector runs it at some time you cannot predict. If something smells, you take it out yourself, right now. That is **`Dispose`**.

- A **constructor** is a special method that runs once when an object is created. It has the same name as the class and no return type.
- A **finalizer** is a special method, written `~ClassName()`, that the garbage collector may run before it frees the object's memory.
- The **garbage collector (GC)** is the part of .NET that finds objects no one uses and frees their memory.

## How it works

C# has these kinds of constructors:

| Kind | What it is | Example |
| --- | --- | --- |
| Default | A public parameterless constructor the compiler adds if you write none | `new Customer()` |
| Parameterized | Takes values, so the object is valid from the start | `new Customer("Asha")` |
| Static | Runs once per type, before first use. No parameters, no access modifier | `static Customer() { ... }` |
| Private | Stops outside code from using `new` | Singleton, factory methods |
| Copy | A constructor that takes another object of the same type. C# does not make one for classes; you write it | `new Address(other)` |
| Primary (C# 12) | Parameters in the class header | `class Customer(string name)` |

Steps when you write `new Child()`:

1. If this is the first use of `Child`, its **static constructor** runs.
2. `Child`'s **field initializers** run. These are lines like `private List<Item> _items = new List<Item>();`.
3. `Child`'s constructor calls the parent constructor, with `: base(...)` or automatically.
4. If this is the first use of `Parent`, the parent's static constructor runs.
5. The parent's field initializers run, then the parent's constructor body.
6. `Child`'s constructor body runs.

The exact moment of the parent's static constructor is a runtime detail. .NET 10 runs it just before the child's field initializers. Many older articles show it just after them. Never write code that depends on this.

```mermaid
flowchart LR
    S1[Child static ctor] --> S2[Parent static ctor]
    S2 --> F1[Child field initializers]
    F1 --> F2[Parent field initializers]
    F2 --> B1[Parent ctor body]
    B1 --> B2[Child ctor body]
```

Steps at the end of an object's life:

1. Your code stops using the object. No variable points to it.
2. The GC notices this during a collection. This can be seconds or minutes later.
3. If the class has a finalizer, the GC does not free it yet. It puts the object in a queue.
4. A special **finalizer thread** runs the finalizer later.
5. A later GC frees the memory. So objects with finalizers live longer and cost more.

## Code you would write at work

Constructor chaining with `: this(...)`. One constructor holds the real rules, and the others call it. This works on .NET Framework 4.6.1 and modern .NET:

```csharp
public class Customer
{
    public string Name { get; }
    public string City { get; }

    public Customer(string name) : this(name, "Unknown") { } // reuse the main constructor

    public Customer(string name, string city)
    {
        if (string.IsNullOrWhiteSpace(name)) throw new ArgumentException("Name is required.", nameof(name));
        Name = name;
        City = city;
    }
}
```

A private constructor for a singleton. `Lazy<T>` makes the first creation thread-safe:

```csharp
public sealed class AppSettings
{
    private static readonly Lazy<AppSettings> _instance =
        new Lazy<AppSettings>(() => new AppSettings());

    public static AppSettings Instance => _instance.Value;

    private AppSettings() { /* read settings once */ } // no one outside can call new
}
```

`IDisposable` with a finalizer as a safety net. You need a finalizer only when the class owns an unmanaged resource directly, like memory from `Marshal.AllocHGlobal`:

```csharp
public class NativeBuffer : IDisposable
{
    private IntPtr _buffer = Marshal.AllocHGlobal(1024); // the GC does not know this memory
    private bool _disposed;

    ~NativeBuffer() => Dispose(false);      // runs only if someone forgot Dispose

    public void Dispose()
    {
        Dispose(true);
        GC.SuppressFinalize(this);          // already cleaned, so skip the finalizer
    }

    protected virtual void Dispose(bool disposing)
    {
        if (_disposed) return;
        // if (disposing) { dispose managed objects here, like streams }
        Marshal.FreeHGlobal(_buffer);       // free unmanaged memory in both paths
        _disposed = true;
    }
}

// Caller: "using" calls Dispose at the end, even if an exception is thrown.
using (var buffer = new NativeBuffer()) { /* use it */ }
```

In real code, prefer a `SafeHandle` over a raw `IntPtr`. `SafeHandle` already has a correct finalizer.

Primary constructor (C# 12, .NET 8 and later). The parameters are in scope in the whole class:

```csharp
public class OrderService(IOrderRepository repository, ILogger<OrderService> logger)
{
    public Task<Order?> GetAsync(int id)
    {
        logger.LogInformation("Loading order {Id}", id);
        return repository.FindAsync(id);
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x (C# up to 7.3) | All constructor kinds except primary. Finalizers run on the finalizer thread. When the app exits, the runtime tries to run pending finalizers. Structs cannot have a parameterless constructor. | "We wrote constructor chaining and the Dispose pattern by hand." |
| .NET Core and .NET 5 and later | Finalizers are **not** run when the process exits. | "On .NET Core, never rely on a finalizer for clean-up at shutdown. Use Dispose." |
| .NET 5 and later (C# 9) | Records. A record gets a compiler-made copy constructor, which the `with` expression uses. | "Records copy with `with`, using a copy constructor the compiler writes." |
| .NET 6 and later (C# 10) | Structs can declare a parameterless constructor. | "Since C# 10, a struct can have its own parameterless constructor." |
| .NET 8 and later (C# 12) | Primary constructors for classes and structs. | "I use primary constructors for DI in services. The parameters are not properties." |
| .NET 10 and later | No change to the core rules. | "Same rules as before." |

## Interview questions

### Q1. What is a constructor? What types of constructors does C# have?

**Say this first:** A constructor is a special method that runs when an object is created. It has the class name and no return type. C# has default, parameterized, static, private and copy constructors, and since C# 12, primary constructors.

<details>
<summary>Deeper answer</summary>

The main job of a constructor is to make the object valid from the start. Put required values in its parameters and check them there.

The compiler adds a default parameterless constructor only if you write no constructor at all. If you write `Customer(string name)`, then `new Customer()` stops compiling. For an abstract class, the compiler-made constructor is `protected`.

</details>

**Follow-ups:**
- Can a constructor return a value? (No.)
- Can a constructor be `virtual`? (No.)

**Avoid saying:** "C# gives every class a default constructor." Only when you write none.

### Q2. What is a static constructor? When does it run?

**Say this first:** A static constructor sets up static data for a type. It runs once, automatically, before the first object is created or the first static member is used. It has no parameters and no access modifier, and you cannot call it yourself.

<details>
<summary>Deeper answer</summary>

```csharp
public static class TaxRates
{
    public static readonly decimal Gst;
    static TaxRates() { Gst = LoadFromConfig(); } // runs once, before first use
    private static decimal LoadFromConfig() => 0.18m;
}
```

The runtime makes it thread-safe: only one thread runs it. If it throws, every later use of the type throws `TypeInitializationException`. The type stays broken until the process restarts. So keep static constructors small and safe.

</details>

**Follow-ups:**
- Can a class have both a static and an instance constructor? (Yes.)
- What happens if the static constructor throws?

**Avoid saying:** "A static constructor runs when the app starts." It runs on first use of that type.

### Q3. What is a private constructor used for?

**Say this first:** It stops outside code from writing `new`. We use it for the singleton pattern, for factory methods like `Money.FromRupees(100)`, and in classes that hold only static members.

<details>
<summary>Deeper answer</summary>

A class with only private constructors cannot be inherited from outside, because a child must call a parent constructor. Code inside the class can still create objects. That is how the `AppSettings` singleton creates its one object.

Before C# 2 added static classes, a private constructor was how you stopped people creating a "helper" class.

</details>

**Follow-ups:**
- How do you make a singleton thread-safe? (`Lazy<T>` or a static readonly field.)
- Singleton class vs `AddSingleton` in DI: which is better? (DI, because it is easy to test.)

**Avoid saying:** "A private constructor makes the class static." It only blocks `new` from outside.

### Q4. What is constructor chaining?

**Say this first:** One constructor calls another constructor of the same class with `: this(...)`, or a parent constructor with `: base(...)`. It keeps the real setup and checks in one place.

<details>
<summary>Deeper answer</summary>

In the `Customer` example, `Customer(string name)` calls `Customer(name, "Unknown")`. The called constructor runs first, then the body of the caller.

Optional parameters can replace some chaining: `Customer(string name, string city = "Unknown")`. But changing a default value later needs callers to recompile, because the default is copied into the caller's code.

</details>

**Follow-ups:**
- Can you call both `this(...)` and `base(...)` on one constructor? (No, only one.)
- Which runs first, the chained constructor or the caller's body? (The chained one.)

**Avoid saying:** "You can call a constructor like a method from inside another method." You can only chain in the constructor header.

### Q5. In what order do static constructors, field initializers and constructors run with inheritance?

**Say this first:** For the first `new Child()`, static constructors run first: child, then parent. Then child field initializers, parent field initializers, parent body and child body. Field setup starts in the child. Constructor bodies run from parent to child.

<details>
<summary>Deeper answer</summary>

```csharp
class Parent
{
    static Parent() { Console.WriteLine("Parent static"); }
    public Parent()  { Console.WriteLine("Parent instance"); }
}
class Child : Parent
{
    static Child() { Console.WriteLine("Child static"); }
    public Child()  { Console.WriteLine("Child instance"); }
}

new Child();
// Child static
// Parent static
// Parent instance
// Child instance
```

Why is "Child static" first? `new Child()` is the first use of `Child`, so its static constructor runs first. Creating a child also needs the parent, so `Parent`'s static constructor runs next. On a second `new Child()`, only the two instance lines print.

If both classes also have field initializers, the child's run before the parent's. That is why a virtual method called from a parent constructor can see child fields already set. The child's constructor body has not run yet, though.

</details>

**Follow-ups:**
- What prints for a second `new Child()`?
- Why is calling a virtual method from a parent constructor risky?

**Avoid saying:** "Parent static runs first because the parent is created first." The order of static constructors is decided by first use.

### Q6. Does C# have a copy constructor?

**Say this first:** Not for classes. C# does not generate one, but you can write a constructor that takes another object of the same type. Records do get a compiler-made copy constructor, which `with` uses.

<details>
<summary>Deeper answer</summary>

```csharp
public class Address
{
    public string Street { get; set; }
    public string City { get; set; }

    public Address(Address other) // hand-written copy constructor
    {
        Street = other.Street;
        City = other.City;
    }
}
```

A copy is **shallow** if it copies references to the same inner objects. It is **deep** if it copies the inner objects too. Record `with` is shallow. If a record holds a `List<T>`, both copies share the same list.

</details>

**Follow-ups:**
- What is the difference between a shallow copy and a deep copy?
- What does `MemberwiseClone` do? (A shallow copy.)

**Avoid saying:** "Assigning `b = a` copies the object." For a class, it copies the reference. Both variables point to the same object.

### Q7. What is a destructor or finalizer? How is it different from `Dispose`?

**Say this first:** A finalizer, written `~ClassName()`, is run by the garbage collector at some time you cannot predict. `Dispose` is a method you call yourself, usually with `using`, to free resources right now. Use `Dispose` for clean-up. Use a finalizer only as a safety net for unmanaged resources.

<details>
<summary>Deeper answer</summary>

Facts about finalizers:

- A class can have only one. It has no parameters and no access modifier. Structs cannot have one.
- The compiler turns it into an override of `Object.Finalize`, wrapped in a `try` and `finally` that calls the parent's finalizer.
- It runs on the finalizer thread, not your thread.
- An object with a finalizer survives at least one extra GC. That costs memory and time.
- On .NET Core and .NET 5 and later, finalizers do not run when the process exits.

`Dispose` is **deterministic**: you know exactly when it runs. `GC.SuppressFinalize(this)` inside `Dispose` tells the GC to skip the finalizer, because clean-up is already done.

</details>

**Follow-ups:**
- What is the Dispose pattern, with `Dispose(bool disposing)`?
- What is the difference between managed and unmanaged resources?

**Avoid saying:** "The destructor runs when the object goes out of scope, like in C++." In C#, nobody knows exactly when it runs.

### Q8. Why does the Dispose pattern have a `Dispose(bool disposing)` method?

**Say this first:** Because clean-up can come from two places. When `disposing` is `true`, your code called `Dispose`, so it is safe to dispose other managed objects. When it is `false`, the finalizer called it, and other managed objects may already be finalized, so you free only unmanaged resources.

<details>
<summary>Deeper answer</summary>

The method is `protected virtual` so that child classes can add their own clean-up. A child overrides it, frees its own resources, and then calls `base.Dispose(disposing)`.

Most classes in business apps do not need a finalizer at all. If your class only holds a `DbConnection` or a `FileStream`, implement `IDisposable` and call their `Dispose`. Those classes already handle their own unmanaged parts.

</details>

**Follow-ups:**
- What is `IAsyncDisposable` and `await using`? (C# 8, for async clean-up like flushing a stream.)
- Should `Dispose` be safe to call twice? (Yes. Use a `_disposed` flag.)

**Avoid saying:** "Every class that implements `IDisposable` needs a finalizer." Only classes that own unmanaged resources directly.

### Q9. What are primary constructors in C# 12?

**Say this first:** They let you put constructor parameters in the class header, like `class OrderService(IOrderRepository repository)`. The parameters can be used anywhere in the class. They are handy for DI in services.

<details>
<summary>Deeper answer</summary>

For a normal class, the parameters do not become public properties. They are not `readonly` either, so the class could change them. Some teams assign them to `private readonly` fields to keep that safety.

For a `record`, positional parameters do become public properties. That is the main difference to remember.

If a class has a primary constructor, any other constructor must call it with `: this(...)`.

</details>

**Follow-ups:**
- Are primary constructor parameters `readonly`? (No.)
- Can you use primary constructors on .NET Framework 4.6.1? (No. They need C# 12.)

**Avoid saying:** "Primary constructors create properties for every parameter." Only records do that.

### Q10. Are constructors inherited? What happens if the parent has no parameterless constructor?

**Say this first:** No, constructors are not inherited. A child must write its own. If the parent has only a constructor with parameters, the child must call it with `: base(...)`, or the code does not compile.

<details>
<summary>Deeper answer</summary>

```csharp
public class Person
{
    public Person(string name) => Name = name;   // no parameterless constructor
    public string Name { get; }
}

public class Employee : Person
{
    // public Employee() { }                  // compile error: Person has no parameterless constructor
    public Employee(string name) : base(name) { }  // correct
}
```

When you write no `: base(...)`, the compiler inserts `: base()`. That is why the parameterless constructor must exist. A child with no constructor at all gets a compiler-made one, which also calls `base()`.

</details>

**Follow-ups:**
- Can a child hide the parent's constructor? (No. Constructors are not members you can override or hide.)
- Can an abstract class have a public constructor? (Yes, but only children can call it, so `protected` says it better.)

**Avoid saying:** "The child inherits all parent constructors." It inherits fields and methods, not constructors.

## Mistakes in real projects

1. **Heavy work in a constructor.** A constructor that calls a database or an API makes the object slow and hard to test. DI also creates objects often. Fix: keep constructors to simple checks and assignments.
2. **Not disposing.** `new SqlConnection(...)` without `using` leaks connections, and the pool runs out under load. Fix: wrap it in `using`.
3. **Writing a finalizer for a class with only managed fields.** It slows the GC and adds no value. Fix: implement `IDisposable` and remove the finalizer.
4. **A static constructor that can throw.** A config read fails once, and the type is broken until restart. Fix: load config in normal code with clear error handling.
5. **Calling a virtual method in a constructor.** The child's override runs before the child is ready. Fix: do not call virtual methods from constructors.

## Compare with

| | Finalizer (`~Class`) | `Dispose()` |
| --- | --- | --- |
| Who calls it | The GC, on the finalizer thread | Your code, or `using` |
| When | Unknown time, maybe never at exit on .NET Core | Exactly when you call it |
| What it frees | Only unmanaged resources | Managed and unmanaged |
| Cost | Object lives longer, extra GC work | Cheap |
| Use it for | A safety net | Normal clean-up |

## Where I used this

- Which classes in your project use constructor chaining or validation in the constructor?
- Did you ever fix a connection or file handle leak? How did you find it, and what was the fix?
- Did you write a singleton by hand, or use `AddSingleton` in DI? Why?
- Did you use a static constructor? What did it set up?

## Remember this

- Constructor: runs once at creation, same name as class, no return type.
- Static constructor: once per type, before first use, no parameters, no modifiers.
- First `new Child()`: child static, parent static, child fields, parent fields, parent body, child body.
- Finalizer runs at an unknown time. `Dispose` runs now. Prefer `using`.
- C# 12 primary constructor parameters are not properties and not `readonly`.
