# Polymorphism: overloading, overriding, hiding, early and late binding

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A reports screen can export to PDF, Excel and CSV. The code has a `switch (format)` with three cases. The same `switch` appears in five places: export, preview, file name, content type and email. The business asks for Word export. Now the developer must edit all five places, and misses one.

**Polymorphism** fixes this. Each format becomes a class that knows how to do its own work. The caller writes `exporter.Export(data)` once. Adding Word means adding one new class.

## The idea in plain words

Think of paying at a shop. The shopkeeper says "Pay 500 rupees". You may pay by UPI, card or cash. Each way works differently inside, but the shopkeeper only says "pay". That is **overriding**: one call, and the real object decides what happens.

Now think of a railway ticket counter. You can ask for a ticket by train number, or by station names and date. It is the same counter and the same request, "give me a ticket", with different details. That is **overloading**: one name, different inputs.

**Polymorphism** means "many forms". One name can have different behaviour. C# has two kinds:

- **Compile-time polymorphism:** method overloading and operator overloading. The compiler picks the method.
- **Run-time polymorphism:** method overriding with `virtual` and `override`. The running program picks the method from the real object.

## How it works

1. **Overloading.** You write several methods with the same name and different parameter lists. The compiler looks at the arguments and picks one while building. This is **early binding** (also called static binding).
2. **Overriding.** The parent marks a method `virtual` or `abstract`. The child writes it again with `override`. At run time, .NET looks at the real object, not the variable type. This is **late binding** (also called dynamic binding).
3. **How late binding works inside.** Each class has a **method table**, a list of addresses of its virtual methods. A call to a virtual method looks up the address in the real object's table.
4. **Hiding.** The child writes a method with the same name and the `new` keyword. It does not override. The compiler picks the method from the **variable's type**.
5. **Other late binding.** `dynamic` and reflection also pick members at run time, by name.

```mermaid
flowchart TD
    Call[a.Show is called] --> V{Is Show virtual in the variable's type?}
    V -->|No| Static[Use the variable type's method - early binding]
    V -->|Yes| Real[Look at the real object]
    Real --> O{Does its class override Show?}
    O -->|Yes, override| Child[Run the child's method - late binding]
    O -->|No, or it used new| Parent[Run the nearest overridden version]
```

## Code you would write at work

Overriding to remove a `switch`. This works on .NET Framework 4.6.1 and modern .NET:

```csharp
public abstract class ReportExporter
{
    public abstract string ContentType { get; }
    public abstract byte[] Export(IEnumerable<SaleRow> rows);
}

public class CsvExporter : ReportExporter
{
    public override string ContentType => "text/csv";
    public override byte[] Export(IEnumerable<SaleRow> rows)
    {
        var lines = rows.Select(r => $"{r.Date:yyyy-MM-dd},{r.Amount}");
        return Encoding.UTF8.GetBytes(string.Join("\n", lines));
    }
}

// The caller does not know the format. A new format needs no change here.
public byte[] Download(ReportExporter exporter, IEnumerable<SaleRow> rows) => exporter.Export(rows);
```

Overloading. The compiler picks a method from the argument types:

```csharp
public class Logger
{
    public void Log(string message) => Write("INFO", message);
    public void Log(string message, Exception ex) => Write("ERROR", message + " " + ex.Message);
    public void Log(int code, string message) => Write("CODE " + code, message);
    // public int Log(string message) { ... }  // compile error: return type alone is not enough

    private void Write(string level, string text) => Console.WriteLine($"{level}: {text}");
}
```

Overriding against hiding. This is the most common output question on this topic:

```csharp
class A { public virtual void Show() => Console.WriteLine("A"); }
class B : A { public override void Show() => Console.WriteLine("B"); }
class C : A { public new void Show() => Console.WriteLine("C"); }

A a1 = new B(); a1.Show(); // B  - override: the real object decides
A a2 = new C(); a2.Show(); // A  - new hides: the variable type A decides
C c  = new C(); c.Show();  // C  - variable type is C
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x (C# up to 7.3) | Overloading, `virtual`, `override`, `abstract`, `new`, `sealed`, `dynamic` (C# 4). An override must return the same type as the parent. | "The rules are the same in Framework and in Core. `dynamic` came in C# 4." |
| .NET 5 and later (C# 9) | **Covariant return types:** an override may return a more specific type. Needs the .NET 5 runtime or later. | "Since C# 9, `Clone()` in a child can return the child type, not the parent type." |
| .NET 7 and later (C# 11) | Static abstract members in interfaces allow polymorphism on static members in generic code. | "Generic math uses static abstract interface members, like `T.Zero`." |
| .NET 8 to .NET 10 and later | No change to how overloading and overriding work. | "The concept has not changed." |

## Interview questions

### Q1. What is polymorphism? What are its types?

**Say this first:** Polymorphism means one name with many forms of behaviour. C# has compile-time polymorphism, which is overloading, and run-time polymorphism, which is overriding. Overloading is picked by the compiler. Overriding is picked from the real object while the program runs.

<details>
<summary>Deeper answer</summary>

Run-time polymorphism is the one that matters most in design. It lets you write code against a base type or an interface, and each real object does its own thing. This removes `switch` statements on type and follows the **open/closed principle**: open for new classes, closed for edits.

Interface implementation is also run-time polymorphism. A call through `IPaymentGateway` runs the method of the real class behind it.

</details>

**Follow-ups:**
- Is operator overloading polymorphism? (Yes, compile-time.)
- How does polymorphism help testing?

**Avoid saying:** "Polymorphism is the same as inheritance." Inheritance is one way to get it. Interfaces are another.

### Q2. What is the difference between overloading and overriding?

**Say this first:** Overloading means same method name, different parameters, usually in the same class. Overriding means a child class gives a new body for a parent's `virtual` or `abstract` method, with the same signature. Overloading is decided at compile time. Overriding is decided at run time.

<details>
<summary>Deeper answer</summary>

| | Overloading | Overriding |
| --- | --- | --- |
| Where | Same class, or child adds an overload | Parent and child |
| Signature | Must differ in parameters | Must be the same |
| Keywords | None | `virtual` or `abstract` in parent, `override` in child |
| Decided | Compile time | Run time |
| Return type | Can differ, but cannot be the only difference | Same, or more specific since C# 9 |

</details>

**Follow-ups:**
- Can you overload a method in a child class? (Yes.)
- Can you override a non-virtual method? (No.)

**Avoid saying:** "Overloading is run-time polymorphism." It is compile-time.

### Q3. What makes two overloads different? Can you overload by return type?

**Say this first:** Overloads must differ in the number of parameters, their types or their order. A `ref`, `out` or `in` modifier also counts. Return type alone does not count, so you cannot overload by return type only.

<details>
<summary>Deeper answer</summary>

These are valid overloads:

```csharp
void Save(int id) { }
void Save(string code) { }
void Save(int id, string code) { }
void Save(string code, int id) { }
void Save(ref int id) { }
```

You cannot have one overload with `ref int` and another with `out int`. The compiler treats `ref` and `out` as the same for this rule. Parameter names and `params` alone also do not make a new overload.

When more than one overload fits, the compiler picks the most specific. `Print(null)` with `Print(string)` and `Print(object)` picks `Print(string)`.

</details>

**Follow-ups:**
- How do optional parameters interact with overloads?
- Which overload runs for `Print(5)` when you have `Print(long)` and `Print(double)`? (`long`, because `int` to `long` is the better conversion.)

**Avoid saying:** "Different return types are enough." The caller may ignore the return value, so the compiler could not choose.

### Q4. What is method hiding? How is `new` different from `override`?

**Say this first:** Method hiding means the child declares a member with the same name using `new`. It does not replace the parent's method in the method table. So when the variable type is the parent, the parent's method runs. With `override`, the child's method runs either way.

<details>
<summary>Deeper answer</summary>

Use the A, B, C example in "Code you would write at work". `A a2 = new C(); a2.Show();` prints "A", because `C.Show` only hides `A.Show`.

If you write the same method in a child without `new` or `override`, the code compiles. The compiler gives a warning and treats it as hiding. Hiding is rare in good code. It is used when a parent library adds a method with the same name as yours, and you cannot rename yours yet.

</details>

**Follow-ups:**
- What does the compiler do if you write neither `new` nor `override`?
- Can you hide a non-virtual method? (Yes. `new` works on any member.)

**Avoid saying:** "`new` and `override` do the same thing." The output is different when the variable type is the parent.

### Q5. What is early binding and late binding?

**Say this first:** Early binding means the method to call is fixed when the code compiles. Overloads and non-virtual methods use it. Late binding means the method is chosen while the program runs. Virtual methods, interface calls, `dynamic` and reflection use it.

<details>
<summary>Deeper answer</summary>

Early binding is checked by the compiler, so a wrong name is a compile error. It is also the fastest call.

Late binding with `virtual` is still type-safe. The compiler checks the method exists, and the runtime picks which override. Late binding with `dynamic` or reflection skips the compiler check. A wrong name fails only at run time:

```csharp
dynamic d = "hello";
Console.WriteLine(d.Length);   // 5, found at run time
// Console.WriteLine(d.Lenght); // compiles, but throws RuntimeBinderException at run time
```

</details>

**Follow-ups:**
- Is a virtual call slower? (Slightly. The JIT can often remove the cost when the class is sealed.)
- When did you use reflection or `dynamic` at work?

**Avoid saying:** "Late binding is only `dynamic`." Every virtual call is late bound.

### Q6. Can you override a static, private or non-virtual method?

**Say this first:** No. Only `virtual`, `abstract` or `override` members can be overridden. Static members belong to the type, not to an object, so there is nothing to look up at run time. Private members are not visible to the child.

<details>
<summary>Deeper answer</summary>

You can hide a static method with `new static` in the child. A call through the parent type still runs the parent's method. In C# 11 and later, interfaces can have `static abstract` members. That is a different feature, used through generic type parameters.

</details>

**Follow-ups:**
- Can you mark a constructor `virtual`? (No.)
- Can a property be virtual? (Yes.)

**Avoid saying:** "Static methods can be overridden with `override static`." That does not compile.

### Q7. When overriding, can you change the access modifier or the return type?

**Say this first:** You cannot change the access modifier. A `public virtual` method must be overridden as `public`. Since C# 9 you can return a more specific type, called a covariant return type. Before C# 9 the return type had to match exactly.

<details>
<summary>Deeper answer</summary>

```csharp
// C# 9 and later, .NET 5 runtime or later
public class Animal { public virtual Animal Clone() => new Animal(); }
public class Dog : Animal { public override Dog Clone() => new Dog(); } // returns Dog, not Animal
```

On .NET Framework 4.6.1, `Dog.Clone()` must return `Animal`. The caller then casts the result.

One rule about access: a `protected internal` member overridden from another assembly becomes `protected`. That is the only case where it looks different.

</details>

**Follow-ups:**
- Can the parameter types change in an override? (No.)
- What is `sealed override`?

**Avoid saying:** "An override can be less visible, like `protected`." That is a compile error.

### Q8. What happens when a parent constructor calls a virtual method?

**Say this first:** The child's override runs, even though the child's constructor body has not run yet. So the child's fields set in its constructor are still empty. This often causes a `NullReferenceException`.

<details>
<summary>Deeper answer</summary>

```csharp
class Parent
{
    public Parent() { Init(); }            // calls the override in Child
    protected virtual void Init() { }
}

class Child : Parent
{
    private readonly List<string> _items;
    public Child() { _items = new List<string>(); }
    protected override void Init() => _items.Add("x"); // _items is still null here
}
// new Child() throws NullReferenceException
```

A field initializer like `private readonly List<string> _items = new List<string>();` would work. Field initializers of the child run before the parent constructor. Code in the child's constructor body does not. The safe rule is: do not call virtual methods from constructors.

</details>

**Follow-ups:**
- In what order do field initializers and constructors run?
- How would you redesign this?

**Avoid saying:** "The parent's version runs, because the child is not built yet." That is true in C++, not in C#.

## Mistakes in real projects

1. **`switch` on type or on an enum in many places.** Every new type means editing every `switch`. Fix: move each case into its own class with an override.
2. **Forgetting `override`.** The child method only hides the parent. Calls through the parent type run the wrong code. Fix: read compiler warnings and add `override`.
3. **Too many overloads.** Five overloads of `Search` with mixed optional parameters confuse callers. Fix: use one method with a small options object.
4. **Using `dynamic` to avoid writing types.** Typos become run-time errors. Fix: use interfaces or generics, and keep `dynamic` for COM or JSON edge cases.

## Compare with

| | Overriding (`override`) | Hiding (`new`) |
| --- | --- | --- |
| Needs `virtual` in parent | Yes | No |
| Which method runs | The real object's | The variable type's |
| Binding | Late, at run time | Early, at compile time |
| Polymorphism | Yes | No |
| Common use | Normal design | Rare, for name clashes with a library |

## Where I used this

- Where did you replace a `switch` or `if-else` chain with classes that override a method?
- Which overloaded methods did you write, for example in a logger or a helper?
- Did you ever hit a bug where `new` hid a method by mistake?
- Did you use `dynamic` or reflection at work? Why, and what went wrong?

## Remember this

- Overloading = same name, different parameters, picked at compile time.
- Overriding = `virtual` plus `override`, picked from the real object at run time.
- `new` hides: the variable's type decides which method runs.
- Return type alone cannot make an overload. Access cannot change in an override.
- Covariant return types need C# 9 and .NET 5 or later.
