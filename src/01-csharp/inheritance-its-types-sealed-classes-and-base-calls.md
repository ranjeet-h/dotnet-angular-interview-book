# Inheritance, its types, sealed classes and base calls

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An HR app has three classes: `Employee`, `Manager` and `Intern`. Each one has its own copy of `Id`, `Name`, `JoiningDate` and `CalculateLeave()`. A bug is found in the leave rule. The developer fixes it in `Employee` and forgets the other two.

**Inheritance** removes this copy-paste. Shared members live once in a base class. Each child class adds only what is different.

## The idea in plain words

Think of a car company that builds a new model on an existing platform. The new model gets the same chassis, engine mounts and wiring. The team adds new features, like a bigger screen. They may also change some parts, like the suspension tuning.

- The platform is the **base class** (also called the parent class).
- The new model is the **derived class** (also called the child class).
- New features are **new members** in the child.
- Changed parts are **overridden members**.
- A "final" model that no one may build on is a **sealed class**.

**Inheritance** lets a class reuse and extend the members of another class. It models an **"is-a"** relationship: a `Manager` is an `Employee`.

## How it works

1. **Declare the parent.** Write `class Manager : Employee`. The colon means "inherits from".
2. **The child gets the parent's members.** It gets fields, properties, methods and events. It does not get constructors, static constructors or finalizers.
3. **Private members are inherited but hidden.** They exist inside the child object, but the child's code cannot use them by name.
4. **The parent's constructor runs first.** Every child constructor calls a parent constructor before its own body. If the parent has no parameterless constructor, the child must call one with `: base(...)`.
5. **The child can call the parent's version.** Inside an override, `base.Method()` runs the parent's code.
6. **Everything ends at `System.Object`.** Every class inherits from `object`, even when you do not write it. That is why every object has `ToString()`, `Equals()` and `GetHashCode()`.

The common types of inheritance:

| Type | Shape | Allowed in C# for classes? |
| --- | --- | --- |
| Single | `B : A` | Yes |
| Multilevel | `C : B`, `B : A` | Yes |
| Hierarchical | `B : A`, `C : A` | Yes |
| Multiple | `C : A, B` (two classes) | No. Use interfaces. |
| Hybrid | A mix of the above | Only with interfaces for the "multiple" part |

```mermaid
flowchart TD
    O[System.Object] --> E[Employee]
    E --> M[Manager]
    E --> I[Intern - sealed]
    M --> S[SeniorManager]
```

A **sealed class** cannot be a parent. Write `sealed class Intern : Employee`. A **sealed override** stops further overriding of one method, lower down the chain.

## Code you would write at work

A base class, a child that calls `base`, and a sealed class. This works on .NET Framework 4.6.1 (C# 7.3) and on modern .NET:

```csharp
public class Employee
{
    public int Id { get; }
    public string Name { get; }

    public Employee(int id, string name)
    {
        Id = id;
        Name = name;
    }

    public virtual int YearlyLeave() => 18;           // children may change the rule
    public override string ToString() => $"{Id} - {Name}";
}

public class Manager : Employee
{
    public int TeamSize { get; }

    // Employee has no parameterless constructor, so we must pass values up.
    public Manager(int id, string name, int teamSize) : base(id, name)
    {
        TeamSize = teamSize;
    }

    public override int YearlyLeave() => base.YearlyLeave() + 6; // reuse the parent rule, then add
}

public sealed class Intern : Employee   // no class can inherit from Intern
{
    public Intern(int id, string name) : base(id, name) { }
    public override int YearlyLeave() => 12;
}
```

A sealed override. Classes below `SeniorManager` cannot change the leave rule again:

```csharp
public class SeniorManager : Manager
{
    public SeniorManager(int id, string name, int teamSize) : base(id, name, teamSize) { }

    public sealed override int YearlyLeave() => base.YearlyLeave() + 2; // 18 + 6 + 2 = 26
}
```

Constructor order. The parent's constructor body runs before the child's:

```csharp
class A { public A() { Console.WriteLine("A constructor"); } }
class B : A { public B() { Console.WriteLine("B constructor"); } }

new B();
// Output:
// A constructor
// B constructor
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x (C# up to 7.3) | Single class inheritance, `virtual`, `override`, `sealed`, `base`. Multiple inheritance only through interfaces. | "The rules are the same as in modern .NET. Only one base class." |
| .NET Core 3.0 and later (C# 8) | Interfaces can have default method bodies. A class can now get code from several interfaces. | "Default interface methods give a small form of multiple inheritance of behaviour, but not of state." |
| .NET 5 and later (C# 9) | Records can inherit from other records only. Overrides may return a more specific type (**covariant return types**). | "A record can inherit only from a record, not from a class." |
| .NET 8 and later (C# 12) | Primary constructors for classes: `class Manager(int id, string name) : Employee(id, name)`. | "With primary constructors, I pass base values right in the class header." |
| .NET 10 | The inheritance rules have not changed. | "Same rules. Sealing internal classes is now a common code-analysis suggestion." |
| .NET 11 and later (C# 15) | `closed` classes: only types in the same assembly can derive. A `switch` over them can be complete without a default arm. | "`closed` sits between `sealed` and open. Check the docs for your version." |

## Interview questions

### Q1. What is inheritance, and why do we use it?

**Say this first:** Inheritance lets a child class reuse and extend a parent class. It models an "is-a" relationship, like "a Manager is an Employee". We use it to share common code and to allow polymorphism through overriding.

<details>
<summary>Deeper answer</summary>

The child gets the parent's members and can add new ones or override virtual ones. Code that works with `Employee` also works with `Manager`. This is the **Liskov substitution principle**: a child must be usable anywhere the parent is expected, without surprises.

Use inheritance only for a true "is-a". For "has-a" or "uses-a", use **composition**: keep the other object in a field.

</details>

**Follow-ups:**
- What is the difference between inheritance and composition?
- What is the Liskov substitution principle?

**Avoid saying:** "Inheritance is for reusing code." Reuse is a side effect. The relationship must be a real "is-a".

### Q2. What are the types of inheritance? Does C# support multiple inheritance?

**Say this first:** Single, multilevel, hierarchical, multiple and hybrid. C# supports single, multilevel and hierarchical for classes. It does not allow multiple class inheritance. A class can implement many interfaces instead.

<details>
<summary>Deeper answer</summary>

C# avoids multiple class inheritance because of the **diamond problem**. Suppose `B` and `C` both inherit from `A` and both override `Show()`. If `D` inherited from both `B` and `C`, which `Show()` should `D` use? C++ allows this and needs extra rules. C# and Java chose to allow only one base class.

```csharp
public class Document : IPrintable, IExportable, IDisposable // one class, many interfaces
{
    // ...
}
```

With C# 8 default interface methods, the diamond can appear again. C# then needs the most specific implementation, or the code does not compile.

</details>

**Follow-ups:**
- What is the diamond problem?
- How do default interface methods handle it?

**Avoid saying:** "C# supports multiple inheritance through interfaces." Say "C# gives you multiple interface implementation". Interfaces do not give you fields or constructors.

### Q3. What is a sealed class? Why would you seal a class?

**Say this first:** A sealed class cannot be inherited. You seal a class when its design is not meant to be extended, or when a child class could break its rules. `string` is a sealed class in .NET.

<details>
<summary>Deeper answer</summary>

Reasons to seal:

- **Safety.** A child cannot change the behaviour of a security or money class.
- **Clear design.** It says "this class is complete".
- **A small speed gain.** The JIT compiler knows no child can override a method, so it can call it directly.

You can also seal one override with `sealed override`. Structs are always sealed. Static classes are sealed too.

`string` is sealed so that its behaviour can be trusted everywhere. No one can make a "string" that changes after creation.

</details>

**Follow-ups:**
- Can a sealed class inherit from another class? (Yes. It only cannot be a parent.)
- Can you seal a method that is not an override? (No. `sealed` on a method needs `override`.)

**Avoid saying:** "A sealed class cannot be created." That is an abstract class. A sealed class can be created but not inherited.

### Q4. In what order do constructors run in inheritance? Are constructors inherited?

**Say this first:** The parent's constructor runs first, then the child's. Constructors are not inherited. Each child must write its own and call a parent constructor, either automatically or with `: base(...)`.

<details>
<summary>Deeper answer</summary>

For `new SeniorManager(...)`, the bodies run in this order: `object`, then `Employee`, then `Manager`, then `SeniorManager`. If you write no `: base(...)`, the compiler calls the parent's parameterless constructor. If the parent has none, you get a compile error.

One detail for senior rounds: field initializers run in the opposite order. The child's field initializers run first, then the parent's constructor starts. See [Constructors and destructors](constructors-and-destructors.md) for the full order.

</details>

**Follow-ups:**
- What happens if the parent has only a constructor with parameters?
- What does `: this(...)` do?

**Avoid saying:** "The child constructor runs first and then calls the parent." The parent's body finishes before the child's body starts.

### Q5. What does the `base` keyword do?

**Say this first:** `base` refers to the parent class. `base.Method()` calls the parent's version of a method, usually inside an override. `: base(...)` after a constructor calls a parent constructor.

<details>
<summary>Deeper answer</summary>

```csharp
public override int YearlyLeave() => base.YearlyLeave() + 6; // parent rule plus extra
```

Calling `base` is important in framework code. When you override `Dispose(bool disposing)`, `OnModelCreating` in EF or a WebForms page event like `OnLoad`, call the base version. If you forget, the parent's work does not happen.

You cannot use `base` in a static method, because `base` needs an object.

</details>

**Follow-ups:**
- Can you call the grandparent's method directly? (No. `base` goes up one level only.)
- What is the difference between `this` and `base`?

**Avoid saying:** "`base` creates a parent object." There is only one object. `base` reaches the parent's part of it.

### Q6. Are private members inherited?

**Say this first:** Yes, they are part of the child object, but the child's code cannot use them by name. The child can reach them only through the parent's public or protected members.

<details>
<summary>Deeper answer</summary>

If `Employee` has `private decimal _salary`, every `Manager` object has room for `_salary` in memory. Code in `Manager` cannot write `_salary`. If the parent exposes `protected decimal Salary`, the child can use that. See [Access modifiers](access-modifiers.md).

</details>

**Follow-ups:**
- What is the difference between `private` and `protected`?
- Can a child override a private method? (No. It is not visible.)

**Avoid saying:** "Private members are not inherited at all." The data is there. Only the access is blocked.

### Q7. When should you not use inheritance?

**Say this first:** When the relationship is not a true "is-a", or when you only want to reuse a few methods. In those cases, use composition: keep the helper as a field and call it. "Prefer composition over inheritance" is a common design rule.

<details>
<summary>Deeper answer</summary>

Problems with too much inheritance:

- **Deep chains.** Five levels make it hard to know where a method comes from.
- **Fragile base class.** A small change in the parent breaks many children.
- **Wrong "is-a".** `class CustomerList : List<Customer>` exposes `Clear()` and `RemoveAt()` to everyone. A class that holds a private `List<Customer>` is safer.

```csharp
public class OrderService
{
    private readonly IEmailSender _email; // composition: OrderService has an email sender
    public OrderService(IEmailSender email) => _email = email;
}
```

</details>

**Follow-ups:**
- How deep should an inheritance chain be? (Two or three levels is usually enough.)
- How does DI help composition?

**Avoid saying:** "Inheritance is always bad." It is right for a true "is-a" with shared behaviour.

### Q8. Can a struct inherit from a class? Can a static class be inherited?

**Say this first:** No to both. A struct cannot inherit from a class or another struct, but it can implement interfaces. A static class is sealed, so it cannot be a parent.

<details>
<summary>Deeper answer</summary>

Every struct inherits from `System.ValueType`, which inherits from `object`. That is fixed by the runtime. A static class also cannot inherit from any class except `object`.

</details>

**Follow-ups:**
- Why can structs not inherit?
- Can a record inherit from a class? (No. A record class can inherit only from another record class.)

**Avoid saying:** "Structs cannot implement interfaces." They can, and `int` implements several.

## Mistakes in real projects

1. **Inheriting to reuse one method.** The child gets many members it should not have. Fix: use composition.
2. **Calling a virtual method from the parent constructor.** The child's override runs before the child's constructor body. Its fields may still be empty. Fix: do not call virtual methods from constructors.
3. **Forgetting `base` in a framework override.** For example, overriding `Dispose(bool)` and not calling `base.Dispose(disposing)`. Fix: call the base version unless you really mean to replace it.
4. **Deep inheritance chains.** Changes in the top class break code far below. Fix: keep chains short and seal classes not designed for extension.

## Compare with

| | Inheritance | Composition |
| --- | --- | --- |
| Relationship | "is-a" | "has-a" or "uses-a" |
| Fixed when | At compile time | Can change at run time, through DI |
| Coupling | Tight: child depends on parent's inside | Loose: depends on an interface |
| How many | One base class | Many helpers |
| Testing | Harder to fake the parent | Easy to pass fakes |

## Where I used this

- Which base classes does your project have? For example, a `BaseController`, `BaseEntity` or a WebForms `BasePage`.
- Did you ever change a base class and break a child class? What happened?
- Did you ever replace inheritance with composition? Why?
- Which classes in your project are sealed, and why?

## Remember this

- Inheritance = "is-a". Child reuses and extends the parent.
- One base class only. Many interfaces.
- Parent constructor runs first. Constructors are not inherited. Use `: base(...)` to pass values up.
- `sealed class` = no children. `sealed override` = no more overrides below.
- Prefer composition when the relationship is not a true "is-a".
