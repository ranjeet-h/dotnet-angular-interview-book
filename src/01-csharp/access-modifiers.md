# Access modifiers

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A team ships a class library used by three apps. One helper class, `PriceRounding`, is `public` by mistake. Another team starts using it. Now the library team cannot change it without breaking that team's app.

In the same project, a field `_discount` is `public`. A controller sets it directly and skips the discount rules. **Access modifiers** stop both problems. They decide which code can see and use each type and member.

## The idea in plain words

Think of a housing society.

- Your bedroom is **private**. Only you go in.
- Your family, including your children, can use the family car. That is **protected**: your class and its child classes.
- Every resident of the society can use the clubhouse. That is **internal**: any code in the same project (assembly).
- Anyone on the public road can see the society gate. That is **public**.
- **protected internal** means family members **or** any resident.
- **private protected** means family members who **also** live in this society.

An **access modifier** is a keyword that sets who can use a type or a member. An **assembly** is one compiled project, usually one `.dll` or `.exe` file.

## How it works

C# has seven access levels:

| Modifier | Who can use it | Since |
| --- | --- | --- |
| `public` | Any code, in any assembly | C# 1 |
| `private` | Only code inside the same type | C# 1 |
| `protected` | The same type and its child types, in any assembly | C# 1 |
| `internal` | Any code in the same assembly | C# 1 |
| `protected internal` | Same assembly **or** child types anywhere | C# 1 |
| `private protected` | Child types **that are also** in the same assembly | C# 7.2 |
| `file` | Only code in the same source file. Only for types | C# 11 |

Defaults, when you write no modifier:

| What | Default |
| --- | --- |
| Class, struct, interface, enum or delegate directly in a namespace | `internal` |
| Members of a class or struct (fields, methods, properties) | `private` |
| Nested types | `private` |
| Members of an interface | `public` |
| Members of an enum | `public` (you cannot change it) |

Rules to know:

1. **Top-level types** (not inside another type) can be only `public`, `internal` or `file`.
2. **A member cannot be more visible than its type.** A `public` method in an `internal` class is still only usable inside the assembly.
3. **Accessibility must be consistent.** A `public` method cannot return an `internal` type. The compiler gives an error.
4. **Accessors can be narrower.** `public string Name { get; private set; }` has a public getter and a private setter.
5. **Overrides keep the same access.** A `public virtual` method must stay `public` in the child.

```mermaid
flowchart TD
    Q{Who needs this?}
    Q -->|Only this class| P[private]
    Q -->|This class and children| PR[protected]
    Q -->|This project only| I[internal]
    Q -->|Children in this project only| PP[private protected]
    Q -->|Other projects too| PU[public]
```

## Code you would write at work

A class library that exposes a small public surface. This works on .NET Framework 4.6.1 (C# 7.3) and modern .NET:

```csharp
// Billing.dll
public class InvoiceService                     // other projects use this
{
    private readonly ITaxCalculator _tax;      // only this class
    internal int RetryCount { get; set; } = 3; // other classes in Billing.dll

    public InvoiceService(ITaxCalculator tax) => _tax = tax;

    public decimal Total(decimal amount) => amount + _tax.For(amount);

    protected virtual void OnInvoiceCreated() { } // child classes can react
}

internal class GstCalculator : ITaxCalculator  // hidden from other projects
{
    public decimal For(decimal amount) => amount * 0.18m;
}

public interface ITaxCalculator { decimal For(decimal amount); }
```

Let a unit test project see `internal` members. Put this in the main project:

```csharp
// Any .cs file in Billing, for example AssemblyInfo.cs
[assembly: System.Runtime.CompilerServices.InternalsVisibleTo("Billing.Tests")]
```

With the .NET 5 SDK or later, you can put this in the `.csproj` instead:

```xml
<ItemGroup>
  <InternalsVisibleTo Include="Billing.Tests" />
</ItemGroup>
```

`private` is per type, not per object. One object can read another object's private field if both are the same class:

```csharp
public class Money
{
    private readonly decimal _amount;
    public Money(decimal amount) => _amount = amount;

    public bool IsMoreThan(Money other) => _amount > other._amount; // allowed: same class
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x (C# up to 7.3) | `public`, `private`, `protected`, `internal`, `protected internal`. `private protected` needs C# 7.2, so it works with C# 7.3 on 4.6.1. Interface members are always public. | "On 4.6.1 we have six levels. `private protected` came in C# 7.2." |
| .NET Core 3.0 and later (C# 8) | Interface members can have access modifiers, like `private` helpers for default methods. | "Since C# 8, interface members are public by default, but you can change that." |
| .NET 7 and later (C# 11) | The `file` modifier limits a type to one source file. Useful for source generators. | "`file` is for helper types that should not clash with other files." |
| .NET 8 to .NET 10 and later | No change to the access levels. | "The same seven levels." |

## Interview questions

### Q1. What are the access modifiers in C#?

**Say this first:** `public`, `private`, `protected`, `internal`, `protected internal` and `private protected`. Since C# 11 there is also `file`, which is only for types. They control which code can see a type or member.

<details>
<summary>Deeper answer</summary>

Give the one-line meaning of each, from the table in "How it works". Then add why they matter: they protect **encapsulation** and keep a library's public surface small. Every `public` member is a promise to other teams, and it is hard to change later.

A good habit is to start with the most private level that works, and open it up only when needed.

</details>

**Follow-ups:**
- What is the default access of a class?
- What is the difference between `protected internal` and `private protected`?

**Avoid saying:** "There are four access modifiers." That was a common old answer. There are six for members, and `file` for types.

### Q2. What is the default access modifier of a class and of its members?

**Say this first:** A class declared directly in a namespace is `internal` by default. Its members are `private` by default. Interface members and enum members are `public` by default.

<details>
<summary>Deeper answer</summary>

```csharp
class ReportHelper        // internal
{
    int _count;           // private
    void Reset() { }      // private
    class Cache { }       // nested type: private
}
```

Many developers think a class is `public` by default. It is not. That is why a class in a library without `public` cannot be used by other projects.

</details>

**Follow-ups:**
- Can a top-level class be `private`? (No.)
- What is the default for a struct's members? (`private`.)

**Avoid saying:** "Classes are public by default." They are `internal`.

### Q3. What is the difference between `protected internal` and `private protected`?

**Say this first:** `protected internal` means the same assembly **or** child classes anywhere. `private protected` means child classes **and** only in the same assembly. The first one is wider. The second one is narrower.

<details>
<summary>Deeper answer</summary>

| Who is calling | `protected internal` | `private protected` |
| --- | --- | --- |
| Same class | Yes | Yes |
| Child class, same assembly | Yes | Yes |
| Other class, same assembly | Yes | No |
| Child class, other assembly | Yes | No |
| Other class, other assembly | No | No |

Use `private protected` in a library when you want child classes inside your library to use a member, but not child classes written by other teams.

</details>

**Follow-ups:**
- Which C# version added `private protected`? (C# 7.2.)
- When would you use `protected internal`?

**Avoid saying:** "`protected internal` means protected and internal." It means protected **or** internal.

### Q4. What is the difference between `internal` and `public`? How do unit tests reach `internal` code?

**Say this first:** `public` can be used from any assembly. `internal` can be used only inside its own assembly. To let a test project see internal members, add the `InternalsVisibleTo` attribute with the test project's name.

<details>
<summary>Deeper answer</summary>

`internal` is a good default for classes that are details of a library, like `GstCalculator` in the example. Other projects see only the public interface.

`InternalsVisibleTo` names one assembly that is allowed to see internals. If the assembly is strong-named, you also need its public key in the attribute. Mocking libraries like Moq create proxy classes in their own assembly, `DynamicProxyGenAssembly2`. To mock an internal interface, you add `InternalsVisibleTo` for that name too.

</details>

**Follow-ups:**
- Should you test private methods? (Usually no. Test them through public methods.)
- What is a "friend assembly"? (An assembly named in `InternalsVisibleTo`.)

**Avoid saying:** "`internal` means private to the namespace." It is about the assembly, not the namespace.

### Q5. Can a class be `private` or `protected`?

**Say this first:** A top-level class cannot. It can be only `public`, `internal` or `file`. A nested class, which is a class inside another class, can use any access modifier, including `private` and `protected`.

<details>
<summary>Deeper answer</summary>

```csharp
public class OrderProcessor
{
    private class Step { }          // only OrderProcessor can use it
    protected class Hook { }        // OrderProcessor and its children
}
```

A `private` top-level class would make no sense, because there is no outer type to be private to.

</details>

**Follow-ups:**
- What is the default access of a nested class? (`private`.)
- Can a nested class read the outer class's private fields? (Yes.)

**Avoid saying:** "Classes can be private." Only nested ones.

### Q6. Is `private` really private? Can one object read another object's private field?

**Say this first:** `private` is per type, not per object. Code in a class can read private fields of any object of the same class. And reflection can read private members at run time, so `private` is a design rule, not a security wall.

<details>
<summary>Deeper answer</summary>

The `Money.IsMoreThan` example reads `other._amount`. That is legal. Equality and comparison methods often do this.

Reflection example:

```csharp
var field = typeof(Money).GetField("_amount", BindingFlags.NonPublic | BindingFlags.Instance);
var value = field.GetValue(new Money(100m)); // 100, even though it is private
```

So never treat `private` as protection for secrets like passwords. Protect secrets with proper storage, like Azure Key Vault.

</details>

**Follow-ups:**
- Can a child class read the parent's private field? (No, not by name.)
- What is reflection used for in real projects?

**Avoid saying:** "Private fields cannot be read by anyone outside the object." The same class and reflection can.

### Q7. Can you change the access modifier when you override a method?

**Say this first:** No. The override must have the same access as the virtual method. A `public virtual` method stays `public`, and a `protected virtual` method stays `protected`.

<details>
<summary>Deeper answer</summary>

The only special case is `protected internal`. If you override it from another assembly, you write `protected`, because `internal` does not apply outside its own assembly.

Method hiding with `new` can use a different access level. But hiding is not overriding, and it does not give polymorphism. See [Polymorphism](polymorphism-overloading-overriding-hiding-early-and-late-binding.md).

</details>

**Follow-ups:**
- Can an interface implementation be `private`? (Not as a normal member. Explicit implementation has no modifier.)
- Can a property getter and setter have different access? (Yes.)

**Avoid saying:** "You can make an override more private to hide it." That does not compile.

### Q8. What is the `file` access modifier?

**Say this first:** `file` came in C# 11. A type marked `file` can be used only inside the same source file. It is used mainly by source generators, so their helper types never clash with your type names.

<details>
<summary>Deeper answer</summary>

```csharp
// OrderMapper.cs, C# 11 and later
file class MappingHelper { }   // invisible to every other file, even in the same project

public static class OrderMapper
{
    public static string Map() => nameof(MappingHelper);
}
```

You can only put `file` on types, not on members. Two files can each have their own `file class MappingHelper` with no conflict.

</details>

**Follow-ups:**
- Can you use `file` on a method? (No.)
- What is a source generator?

**Avoid saying:** "`file` is the same as `internal`." `internal` covers the whole assembly. `file` covers one file.

### Q9. Can a child class use a parent's protected member through any object of the parent type?

**Say this first:** No. A child can use a protected member only through itself or its own child types. It cannot use it through a plain parent reference or through a sibling class.

<details>
<summary>Deeper answer</summary>

```csharp
public class Account { protected decimal Balance; }

public class SavingsAccount : Account
{
    public void Compare(Account other, SavingsAccount same)
    {
        Balance = 10;          // OK: my own member
        same.Balance = 20;     // OK: another SavingsAccount
        // other.Balance = 30; // error CS1540: cannot access through an Account reference
    }
}
```

The reason is safety. The object behind `other` may be a `CurrentAccount`. `SavingsAccount` must not reach into the internals of a different branch of the family.

</details>

**Follow-ups:**
- How would you let the classes share this data? (Add a `protected` or `internal` method on the parent.)

**Avoid saying:** "Protected means any child can use the member on any parent object."

## Mistakes in real projects

1. **Everything `public` by habit.** The library's public surface grows, and every change breaks someone. Fix: make classes `internal` unless another project needs them.
2. **Public fields.** Callers skip the rules. Fix: private fields with properties or methods.
3. **Making a method `public` only to test it.** The design gets worse for tests. Fix: test through the public method, or use `internal` with `InternalsVisibleTo`.
4. **Using `protected` fields.** Child classes in other teams start to depend on internal data. Fix: keep fields `private` and expose `protected` properties or methods.
5. **Thinking `private` keeps secrets safe.** Reflection and memory dumps can read it. Fix: store secrets in Azure Key Vault or secure config, not in code.

## Compare with

| | `internal` | `protected` | `protected internal` | `private protected` |
| --- | --- | --- | --- | --- |
| Same assembly, any class | Yes | No | Yes | No |
| Same assembly, child class | Yes | Yes | Yes | Yes |
| Other assembly, child class | No | Yes | Yes | No |
| Other assembly, other class | No | No | No | No |

## Where I used this

- Which classes in your shared libraries are `public`, and which are `internal`? Who decided?
- Did you ever use `InternalsVisibleTo` for unit tests or for Moq?
- Did a public member ever become hard to change because another team used it?
- Did you ever find a bug caused by a public field or a public setter?

## Remember this

- Defaults: top-level class `internal`, members `private`, interface members `public`.
- `protected internal` = protected **or** internal. `private protected` = protected **and** same assembly.
- Top-level types: only `public`, `internal` or `file`.
- `private` is per type, not per object, and reflection can read it.
- Start with the most private level that works.
