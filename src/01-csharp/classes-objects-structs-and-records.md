# Classes, objects, structs and records

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A team writes a `Money` type as a class. Two `Money` objects both hold ₹500, but `==` says they are different. A test fails, and someone writes a long `Equals` method by hand.

Another team sends API responses as classes with `get; set;` everywhere. A service changes a response object by mistake after it was cached. Every user now sees the wrong data.

C# has three ways to define your own type: `class`, `struct` and `record`. Each one fits a different job. Interviewers ask about all three to see if you choose on purpose.

## The idea in plain words

Think of a building plan for flats in a housing society.

- The **class** is the architect's plan. It says every flat has a door number, rooms and an owner.
- An **object** is one real flat built from that plan. Flat 101 and flat 102 come from one plan, but they are separate flats.
- A **struct** is like a printed visiting card. When you give one to a friend, they get their own copy, not your card.
- A **record** is like a property sale agreement. Two agreements with exactly the same details count as the same agreement. To change one detail, you make a new copy with that detail changed.

A **class** is a template that describes data and behaviour. An **object** is one instance of a class, created with `new`. A **struct** is a value type version of a class. A **record** is a type built for data, where equality compares the values inside.

## How it works

1. **A class defines members.** Members are fields (data), properties (controlled access to data), methods (actions), constructors (setup code) and events.
2. **`new` creates an object.** For a class, .NET reserves memory on the heap, runs the constructor and gives you a reference.
3. **A struct is a value type.** Assigning it copies all its data. It cannot inherit from another struct or class, but it can implement interfaces.
4. **A record adds value features to a type.** The compiler writes `Equals`, `GetHashCode`, `==`, `!=` and `ToString` for you. Equality compares every property value.
5. **A record supports `with`.** The expression `order with { Status = "Paid" }` makes a copy and changes only `Status`. This is called **non-destructive mutation**, because the original stays the same.
6. **A positional record** is a one-line record, like `record Point(int X, int Y);`. The compiler creates the constructor, the properties and a `Deconstruct` method.
7. **Records come in two kinds.** `record` (or `record class`) is a reference type. `record struct` is a value type.

```mermaid
flowchart TD
    Q{What is the type for?} -->|Has identity and behaviour, like Customer or OrderService| C[class]
    Q -->|Small value, copied, like Point or Money amount| S[struct or readonly record struct]
    Q -->|Data that is compared by value, like a DTO or an event| R[record]
    R --> RC[record class: reference type]
    R --> RS[record struct: value type]
```

## Code you would write at work

A normal class for an entity with behaviour (C# 6 and later, so .NET Framework 4.6 is fine):

```csharp
public class Order
{
    private readonly List<OrderLine> _lines = new List<OrderLine>();

    public int Id { get; set; }                 // EF maps this to the primary key
    public string Status { get; private set; } = "Pending"; // only the class changes it
    public IReadOnlyList<OrderLine> Lines => _lines;

    public void AddLine(OrderLine line)
    {
        if (Status != "Pending") throw new InvalidOperationException("Order is locked");
        _lines.Add(line);   // the rule lives with the data
    }
}

var order = new Order { Id = 7 };   // object initializer, C# 3 and later
```

A small value as a `readonly struct` (C# 7.2 and later):

```csharp
public readonly struct GeoPoint
{
    public GeoPoint(double lat, double lng) { Lat = lat; Lng = lng; }
    public double Lat { get; }   // readonly struct: no property can change after creation
    public double Lng { get; }
}
```

Records for API data (C# 9 and later, .NET 5 and later):

```csharp
public record OrderDto(int Id, string Customer, decimal Total);  // positional record

var a = new OrderDto(1, "Asha", 500m);
var b = new OrderDto(1, "Asha", 500m);
Console.WriteLine(a == b);            // True: records compare values
Console.WriteLine(a);                 // OrderDto { Id = 1, Customer = Asha, Total = 500 }

var paid = a with { Total = 450m };   // new object; a is unchanged
var (id, customer, total) = paid;     // Deconstruct comes free with positional records

public readonly record struct Money(decimal Amount, string Currency); // C# 10, value type
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| C# 1 to 2 (.NET Framework 1.0 to 2.0) | `class` and `struct`. A struct cannot declare its own parameterless constructor or field initializers. | "Classes and structs have existed since C# 1." |
| C# 3 (.NET Framework 3.5) | Object initializers `new Order { Id = 7 }` and auto-properties `{ get; set; }`. | "Most of our .NET Framework DTOs are classes with auto-properties." |
| C# 6 (.NET Framework 4.6) | Auto-property initializers, like `= "Pending"`, and get-only auto-properties. | "In C# 6 we can make properties read-only and set them in the constructor." |
| C# 7.2 | `readonly struct` makes every field read-only. | "I mark small structs `readonly`, so nobody changes a copy by mistake." |
| C# 9 (.NET 5) | `record` arrives, with value equality, `with` and `init` setters. Target-typed `new()`. | "Records need C# 9. On .NET Framework they are not officially supported." |
| C# 10 (.NET 6) | `record struct` and `record class`. Structs may declare a parameterless constructor and field initializers. `with` works on any struct. | "Since C# 10, a record can be a value type too." |
| C# 11 (.NET 7) | `required` members. Structs no longer need every field set in the constructor; missing fields become default. | "`required` forces callers to set a property in the object initializer." |
| C# 12 (.NET 8) | **Primary constructors** for classes and structs: `class OrderService(IOrderRepository repo)`. The parameters are not properties. | "In a class, primary constructor parameters are only in scope. In a record, they become properties." |
| C# 13 and 14 (.NET 9 and 10) | No change to the class, struct and record rules. C# 14 adds the `field` keyword for property bodies. | "The basics are the same in .NET 10." |

## Interview questions

### Q1. What is the difference between a class and an object?

**Say this first:** A class is the template. It describes what data and behaviour a type has. An object is one real instance of that class in memory, created with `new`. One class can have many objects, and each object has its own data.

<details>
<summary>Deeper answer</summary>

```csharp
public class Customer { public string Name { get; set; } }

var c1 = new Customer { Name = "Asha" };  // object 1
var c2 = new Customer { Name = "Ravi" };  // object 2, same class
```

Every class in C# derives from `System.Object`, directly or indirectly. So every object has these methods: `ToString()`, `Equals()`, `GetHashCode()` and `GetType()`. Two protected methods, `MemberwiseClone()` and `Finalize()`, are there too.

A class also controls access with modifiers like `public` and `private`. That idea is called **encapsulation**. It is covered on the page "Encapsulation and properties".

</details>

**Follow-ups:**
- What does `new` do? (Reserves memory, sets fields to default, runs the constructor and returns a reference.)
- What does the default `ToString()` return? (The full type name, like `MyApp.Customer`.)

**Avoid saying:** "A class and an object are the same thing." A class is the plan; an object is the thing built from it.

### Q2. What is the difference between a class and a struct?

**Say this first:** A class is a reference type, so assigning it copies the reference. A struct is a value type, so assigning it copies all the data. A class supports inheritance; a struct does not. I use structs only for small, immutable values like a coordinate.

<details>
<summary>Deeper answer</summary>

| | `class` | `struct` |
| --- | --- | --- |
| Kind | Reference type | Value type |
| Assignment | Copies the reference | Copies the data |
| Default | `null` | All fields default |
| Inheritance | Yes | No, but can implement interfaces |
| Parameterless constructor | Yes | Only from C# 10 |
| Finalizer (destructor) | Allowed | Not allowed |
| Typical size | Any | Small, about 16 bytes or less |

A struct always has a zero value, `default(T)`. That value does not run your constructor. For example, `new GeoPoint[10]` creates ten points with all fields 0. So a struct must make sense with every field at zero.

</details>

**Follow-ups:**
- Can a struct have methods and properties? (Yes, just like a class.)
- Can a struct be `null`? (Only as `Nullable<T>`, like `GeoPoint?`.)

**Avoid saying:** "Structs are for small classes." A struct is a different kind of type, with copy rules, not just a smaller class.

### Q3. What is a record? Why would you use one?

**Say this first:** A record is a type built to hold data. The compiler gives it value equality, a useful `ToString`, and `with` expressions for making changed copies. I use records for DTOs, API responses, messages and value objects, where two objects with the same data should be equal.

<details>
<summary>Deeper answer</summary>

What the compiler writes for a record:

- `Equals`, `GetHashCode`, `==` and `!=` that compare every property.
- `ToString()` that prints the type name and every property.
- A copy constructor and support for `with`.
- For positional records: a constructor, `init`-only properties and `Deconstruct`.

Records are immutable by default when you use positional syntax, because the properties are `init`-only. **init** means the property can be set only while the object is being created. You can still add `set` properties to a record, but that loses the main benefit.

Records can inherit from other records, but not from classes. Equality also checks the type. So a `Manager` record is never equal to an `Employee` record with the same values.

</details>

**Follow-ups:**
- What does `init` mean? (Settable only during creation, in the constructor or an object initializer.)
- Can a record have methods? (Yes. It is a full type.)

**Avoid saying:** "A record is a struct." By default, a record is a reference type. Only `record struct` is a value type.

### Q4. What is the difference between record, record struct and readonly record struct?

**Say this first:** `record`, also written `record class`, is a reference type. `record struct` is a value type, and its positional properties can be changed. `readonly record struct` is a value type where nothing can change after creation. All three get value equality and `with`.

<details>
<summary>Deeper answer</summary>

```csharp
public record PersonRecord(string Name);              // reference type, init-only property
public record struct PointRecord(int X, int Y);       // value type, X and Y have get; set;
public readonly record struct Money(decimal Amount, string Currency); // value type, init-only

var p = new PointRecord(1, 2);
p.X = 10;                       // allowed: positional record struct properties are mutable
var m = new Money(500m, "INR");
// m.Amount = 600m;             // build error: readonly record struct
```

My choice: a `record` for most DTOs and events. A `readonly record struct` for tiny values that are created often, like money or a date range. I rarely use a plain `record struct`, because mutable value types cause copy bugs.

</details>

**Follow-ups:**
- Which C# version added `record struct`? (C# 10, with .NET 6.)
- Why is a mutable struct risky? (You often change a copy, and the original stays the same.)

**Avoid saying:** "All records are immutable." A plain `record struct` has settable positional properties.

### Q5. What does the with expression do? Is it a deep copy?

**Say this first:** `with` creates a new copy of a record with some properties changed. The original object does not change. It is a **shallow copy**. Reference-type properties, like a `List`, are shared between the old and the new object.

<details>
<summary>Deeper answer</summary>

```csharp
public record Cart(string User, List<string> Items);

var c1 = new Cart("asha", new List<string> { "pen" });
var c2 = c1 with { User = "ravi" };   // new Cart object

c2.Items.Add("book");
Console.WriteLine(c1.Items.Count);    // 2: both carts share one List
```

If you need full independence, copy the list too: `c1 with { Items = new List<string>(c1.Items) }`. Better still, use an immutable type for the property, like `IReadOnlyList<string>` built once, or `ImmutableList<string>`.

Since C# 10, `with` also works on any struct and on anonymous types.

</details>

**Follow-ups:**
- How does `with` work inside? (It calls a hidden copy method, then sets the changed properties.)
- What is the difference between shallow and deep copy? (Shallow copies references; deep copies the objects they point to as well.)

**Avoid saying:** "`with` changes the original record." It always returns a new object.

### Q6. Should you use records as Entity Framework entities?

**Say this first:** No. I use classes for EF entities, and records for DTOs and view models. EF tracks entities by object identity and changes their properties in place. Records compare by value and are meant to be immutable, so they fight with how EF works. Microsoft's C# docs on records say the same.

<details>
<summary>Deeper answer</summary>

Two problems come up:

- **Equality.** If two entities have the same values, a record says they are equal. EF's change tracker and some collections can get confused.
- **Immutability.** EF sets properties when it loads data and when you update. `init`-only properties and `with` copies work against that.

A clean split in a typical API:

```csharp
public class Customer { public int Id { get; set; } public string Name { get; set; } } // EF entity

public record CustomerDto(int Id, string Name);   // what the API returns to Angular

var dto = await db.Customers
    .Where(c => c.Id == id)
    .Select(c => new CustomerDto(c.Id, c.Name))   // projection: EF builds the SQL SELECT
    .SingleOrDefaultAsync();
```

On .NET Framework 4.x with EF6, records are not an option anyway without raising the C# version.

</details>

**Follow-ups:**
- How do you map entities to DTOs? (Manual mapping, `Select` projections, or a library like AutoMapper or Mapster.)
- Why project to a DTO instead of returning the entity? (You hide internal fields and avoid loading extra columns.)

**Avoid saying:** "Records are faster entities." EF does not get any speed from records.

### Q7. Can a struct have a parameterless constructor? Can it have field initializers?

**Say this first:** Before C# 10, no to both. A struct always had a hidden parameterless constructor that set every field to zero. Since C# 10, you can write your own parameterless constructor and field initializers. But `default(T)` and new arrays still skip your constructor and give all-zero values.

<details>
<summary>Deeper answer</summary>

```csharp
// C# 10 and later
public struct Settings
{
    public int Retries = 3;      // field initializer: needs a declared constructor in C# 10
    public Settings() { }        // explicit parameterless constructor
}

var s1 = new Settings();          // Retries = 3, the constructor runs
var s2 = default(Settings);       // Retries = 0, no constructor runs
var arr = new Settings[2];        // both have Retries = 0
```

This difference surprises people. So even in modern C#, design a struct so that all-zero fields are a valid value.

</details>

**Follow-ups:**
- What did C# 11 change for struct constructors? (Fields you do not set in a constructor become default automatically, instead of a build error.)
- Can a struct have a finalizer? (No.)

**Avoid saying:** "`new MyStruct()` and `default(MyStruct)` are always the same." Since C# 10, they can differ.

### Q8. What is a primary constructor in C# 12?

**Say this first:** A primary constructor puts constructor parameters right after the class name, like `class OrderService(IOrderRepository repo)`. The parameters are in scope in the whole class body. In a class, they do not become public properties. In a record, they do.

<details>
<summary>Deeper answer</summary>

```csharp
// C# 12 (.NET 8 and later)
public class OrderService(IOrderRepository repository, ILogger<OrderService> logger)
{
    public Task<Order> GetAsync(int id)
    {
        logger.LogInformation("Loading order {Id}", id);
        return repository.GetAsync(id);   // parameter used directly, no field needed
    }
}
```

This is short for DI, because you skip the field and the constructor body. But the parameters are not `readonly`. Code in the class could assign a new value to `repository`. Some teams still prefer a `private readonly` field for that reason.

</details>

**Follow-ups:**
- What is the difference from a positional record? (A record turns the parameters into public `init` properties.)
- Can you add other constructors? (Yes, but they must call the primary constructor with `this(...)`.)

**Avoid saying:** "Primary constructor parameters are properties." In a class, they are not.

## Mistakes in real projects

1. **Value types written as classes.** Two `Money` objects with the same amount are not equal, and the team writes `Equals` by hand. Fix: use a `record` or a `readonly record struct`.
2. **Big or mutable structs.** Code changes a copy, and the real value stays the same. Fix: keep structs small and `readonly`, or use a class.
3. **Records as EF entities.** Change tracking acts strangely. Fix: classes for entities, records for DTOs.
4. **Thinking `with` makes a deep copy.** Two records share one list, and a change to one shows in both. Fix: copy collections yourself, or use immutable collections.
5. **Public setters on everything.** Any code can put an object in a wrong state. Fix: use `private set`, `init`, or methods that check the rules.

## Compare with

| | `class` | `struct` | `record` (class) | `readonly record struct` |
| --- | --- | --- | --- | --- |
| Kind | Reference | Value | Reference | Value |
| Equality by default | Same reference | Field values | Property values | Property values |
| `with` support | No | Yes, from C# 10 | Yes | Yes |
| Inheritance | Yes | No | From other records only | No |
| Changeable | Yes | Yes | Usually not (`init`) | No |
| Best for | Entities, services | Tiny values | DTOs, messages, events | Tiny values compared by value |
| Since | C# 1 | C# 1 | C# 9 | C# 10 |

## Where I used this

- Which types in your project are DTOs? Are they classes or records, and why?
- Did you ever write `Equals` and `GetHashCode` by hand? Would a record have saved that work?
- Did you ever create your own struct? What was it for, and was it `readonly`?
- If your project moved from .NET Framework 4.6.1 to .NET 8, which classes would you turn into records first?

## Remember this

- Class is the plan; object is one built instance.
- Class: reference type, copies the reference. Struct: value type, copies the data.
- Record: compared by value, prints nicely, supports `with`. `record` is a class; `record struct` is a value type.
- `with` is a shallow copy. Lists inside are shared.
- Classes for EF entities. Records for DTOs and messages.
