# C# output questions 1: classes and virtual methods

> Type: C · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

Interviewers in India love "what does this print?" questions. They show a short program and watch how you think. Read each program, write your answer on paper, then open the answer.

Each program uses top-level statements, so it runs as `Program.cs` in .NET 6 or later. On .NET Framework 4.6.1, put the statements inside `static void Main()` in a `Program` class, and add `using System;` at the top. The output is the same.

## Puzzle 1: override vs new

What does this print?

## The code

```csharp
Animal pet = new Dog();
Console.WriteLine(pet.Speak());
Console.WriteLine(pet.Describe());

Dog dog = (Dog)pet;
Console.WriteLine(dog.Speak());
Console.WriteLine(dog.Describe());

class Animal
{
    public virtual string Speak() => "Animal sound";
    public string Describe() => "I am an animal";
}

class Dog : Animal
{
    public override string Speak() => "Woof";
    public new string Describe() => "I am a dog";
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
Woof
I am an animal
Woof
I am a dog
```

</details>

## Step by step

1. `pet` has the declared type `Animal`, but the object is a `Dog`.
2. `Speak` is `virtual`, and `Dog` uses `override`. A virtual call looks at the real object at run time. The object is a `Dog`, so it prints `Woof`.
3. `Describe` is not virtual. `Dog` uses `new`, which **hides** the base method instead of replacing it. A non-virtual call looks only at the declared type. The declared type is `Animal`, so it prints `I am an animal`.
4. After the cast, the declared type is `Dog`. `Speak` is still `Woof`.
5. Now `Describe` is found on `Dog`, so it prints `I am a dog`.

## What it tests

The difference between **overriding** and **method hiding**. Overriding is late binding: the run-time type decides. Hiding is early binding: the compile-time type decides.

## Why people get it wrong

People think `new` and `override` do the same thing because both "change" the method. They do not. With `new`, the base method still exists and is still called through a base reference.

## Remember this

- `override` replaces the method for every caller. The object's real type wins.
- `new` only hides the method. The variable's declared type wins.

## Puzzle 2: static and instance constructor order

What does this print?

## The code

```csharp
new Derived();
Console.WriteLine("---");
new Derived();

class Base
{
    static Base() => Console.WriteLine("Base static");
    public Base() => Console.WriteLine("Base instance");
}

class Derived : Base
{
    static Derived() => Console.WriteLine("Derived static");
    public Derived() => Console.WriteLine("Derived instance");
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
Derived static
Base static
Base instance
Derived instance
---
Base instance
Derived instance
```

</details>

## Step by step

1. `new Derived()` is the first use of `Derived`. So the runtime runs the **static constructor** of `Derived` first. It prints `Derived static`.
2. Now the `Derived` instance constructor starts. Its first job is to call the `Base` constructor.
3. That is the first use of `Base`, so the `Base` static constructor runs. It prints `Base static`.
4. The `Base` instance constructor runs. It prints `Base instance`.
5. Control comes back to the `Derived` constructor body. It prints `Derived instance`.
6. The second `new Derived()` skips both static constructors. They run only once per type. So only the two instance lines print.

## What it tests

When static constructors run, and the order of base and derived constructors. A **static constructor** runs once per type, just before the type is first used.

## Why people get it wrong

Many people expect `Base static` first, because "base comes first". But the static constructor belongs to the type that is touched first. Here that is `Derived`.

## Remember this

- Static constructors run once, at the first use of that type.
- Instance constructors run base first, then derived.
- Static order follows first use: here, derived static comes before base static.

## Puzzle 3: virtual call inside a base constructor

What does this print?

## The code

```csharp
new Derived();

class Base
{
    public Base()
    {
        Console.WriteLine("Base constructor");
        Show();
    }

    public virtual void Show() => Console.WriteLine("Base.Show");
}

class Derived : Base
{
    private readonly string _fromInitializer = "initializer";
    private readonly string _fromConstructor;

    public Derived()
    {
        _fromConstructor = "constructor";
        Console.WriteLine("Derived constructor");
    }

    public override void Show() =>
        Console.WriteLine($"Derived.Show: {_fromInitializer}, {_fromConstructor ?? "null"}");
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
Base constructor
Derived.Show: initializer, null
Derived constructor
```

</details>

## Step by step

1. `new Derived()` first runs the **field initializers** of `Derived`. So `_fromInitializer` becomes `"initializer"`.
2. Next, the `Base` constructor runs. It prints `Base constructor`.
3. `Base` calls `Show()`. `Show` is virtual, and the object is already a `Derived`. So `Derived.Show` runs, even though the `Derived` constructor body has not run yet.
4. `_fromInitializer` is set, but `_fromConstructor` is still `null`. It prints `Derived.Show: initializer, null`.
5. Last, the `Derived` constructor body runs. It sets `_fromConstructor` and prints `Derived constructor`.

## What it tests

The exact order of object creation in C#: derived field initializers, then the base constructor, then the derived constructor body. It also tests that virtual calls work even inside a constructor.

## Why people get it wrong

People expect `Base.Show`, because "we are still in the base constructor". In C#, the object's type is `Derived` from the very start. Also, many people do not know that derived field initializers run before the base constructor.

## Remember this

- Order: derived field initializers, base constructor, derived constructor body.
- A virtual call in a base constructor runs the derived override, on a half-built object.
- Do not call virtual methods from a constructor. Code analysis rules warn about this.

## Puzzle 4: a new overload beats the override

What does this print?

## The code

```csharp
var d = new Derived();
d.Print(5);
((Base)d).Print(5);

class Base
{
    public virtual void Print(int x) => Console.WriteLine("Base.Print(int)");
}

class Derived : Base
{
    public override void Print(int x) => Console.WriteLine("Derived.Print(int)");
    public void Print(object x) => Console.WriteLine("Derived.Print(object)");
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
Derived.Print(object)
Derived.Print(int)
```

</details>

## Step by step

1. `d.Print(5)` uses the declared type `Derived`. The compiler must pick an overload.
2. C# has a rule for this. If a method that is **newly declared** in the derived class can take the argument, the compiler stops there. It does not look at base class methods.
3. An `override` does not count as newly declared. The compiler treats it as belonging to `Base`.
4. `Print(object)` is newly declared in `Derived`, and `5` can become an `object` by boxing. So the compiler picks `Print(object)`. It prints `Derived.Print(object)`.
5. `((Base)d).Print(5)` uses the declared type `Base`. Only `Print(int)` is there. It is virtual, so at run time the `Derived` override runs. It prints `Derived.Print(int)`.

## What it tests

How the compiler picks an overload across a class hierarchy. **Overload resolution** happens at compile time. **Overriding** happens at run time.

## Why people get it wrong

Everyone expects `Print(int)`, because `int` is an exact match. But the "derived class first" rule runs before the "best match" rule. This surprises even senior developers.

## Remember this

- The compiler looks at methods newly declared in the most derived class first.
- An override counts as a base class method for this choice.
- Avoid adding overloads in a derived class that clash with base methods.

## Puzzle 5: overloads are chosen at compile time

What does this print?

## The code

```csharp
object text = "hello";
Printer.Show(text);
Printer.Show("hello");
Printer.Show(null);
Printer.Show((dynamic)text);

static class Printer
{
    public static void Show(object value) => Console.WriteLine("object");
    public static void Show(string value) => Console.WriteLine("string");
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
object
string
string
string
```

</details>

## Step by step

1. `text` holds a string, but its declared type is `object`. Overloads are picked at compile time, from the declared type. So `Show(object)` runs. It prints `object`.
2. `"hello"` is a `string`. `Show(string)` is the exact match. It prints `string`.
3. `null` fits both `object` and `string`. The compiler picks the **more specific** one. `string` is more specific, because every string is an object. It prints `string`.
4. `(dynamic)text` delays the choice until run time. At run time the value is a `string`. So `Show(string)` runs. It prints `string`.

## What it tests

That overload choice uses the declared type, not the real object. It also tests the "most specific type" rule for `null`, and how `dynamic` changes the timing.

## Why people get it wrong

People mix up overloading with overriding. They expect the real type, `string`, to decide in line 1. Overloading never looks at the real type, unless you use `dynamic`.

## Remember this

- Overloading is decided at compile time, by declared types.
- `null` goes to the most specific overload. Two equally specific ones cause a compile error.
- `dynamic` moves the overload choice to run time.

## Puzzle 6: explicit interface implementation

What does this print?

## The code

```csharp
var greeter = new Greeter();
IGreeter asInterface = greeter;

Console.WriteLine(greeter.Hello());
Console.WriteLine(asInterface.Hello());
Console.WriteLine(((IGreeter)greeter).Hello());

interface IGreeter
{
    string Hello();
}

class Greeter : IGreeter
{
    public string Hello() => "Hello from the class";
    string IGreeter.Hello() => "Hello from the interface";
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
Hello from the class
Hello from the interface
Hello from the interface
```

</details>

## Step by step

1. `Greeter` has two `Hello` methods. One is a normal public method. The other is an **explicit interface implementation**: `string IGreeter.Hello()`. It has no access modifier and can only be called through the interface.
2. `greeter` is declared as `Greeter`. The call finds the public method. It prints `Hello from the class`.
3. `asInterface` is declared as `IGreeter`. The call goes to the explicit implementation. It prints `Hello from the interface`.
4. The cast to `IGreeter` does the same. It prints `Hello from the interface`.

## What it tests

Explicit interface implementation. You use it when two interfaces have methods with the same name, or to hide an interface method from normal callers.

## Why people get it wrong

People think a class can have only one `Hello()`. Or they think the public method always implements the interface. When an explicit one exists, the interface uses it.

## Remember this

- `string IGreeter.Hello()` is reachable only through an `IGreeter` reference.
- The explicit version wins for interface calls, even if a public method has the same name.

## Puzzle 7: new virtual in the middle of a chain

What does this print?

## The code

```csharp
A first = new D();
B second = new D();
C third = new D();
D fourth = new D();

Console.WriteLine(first.Who());
Console.WriteLine(second.Who());
Console.WriteLine(third.Who());
Console.WriteLine(fourth.Who());

class A { public virtual string Who() => "A"; }
class B : A { public override string Who() => "B>" + base.Who(); }
class C : B { public new virtual string Who() => "C"; }
class D : C { public override string Who() => "D>" + base.Who(); }
```

## The answer

<details>
<summary>Show the answer</summary>

```text
B>A
B>A
D>C
D>C
```

</details>

## Step by step

1. There are two separate virtual methods here. Think of them as two slots. Slot 1 starts in `A`. Slot 2 starts in `C`, because `new virtual` starts a new chain.
2. `B` overrides slot 1. `C` does not touch slot 1. `D` overrides slot 2.
3. `first` is declared as `A`, so the call uses slot 1. For a `D` object, the last override of slot 1 is in `B`. `B.Who` returns `"B>"` plus `A.Who`. It prints `B>A`.
4. `second` is declared as `B`. `B.Who` is in slot 1 too. Same result: `B>A`.
5. `third` is declared as `C`, so the call uses slot 2. `D` overrides it. `D.Who` returns `"D>"` plus `C.Who`, which is `"C"`. It prints `D>C`.
6. `fourth` is declared as `D`. `D.Who` is in slot 2. It prints `D>C`.

## What it tests

How `new virtual` breaks an override chain into two chains. It also tests that `base.Who()` calls the parent's version directly, without a virtual lookup.

## Why people get it wrong

People expect `D>C` for every line, because the object is a `D`. But `D` never overrides the first chain. A reference of type `A` or `B` cannot see the second chain.

## Remember this

- `new virtual` starts a new chain. Overrides below it do not reach the old chain.
- The declared type picks the chain. The real object picks the last override in that chain.
- `base.Method()` is never a virtual call. It always calls the direct parent's version.

## Puzzle 8: static fields in a generic class

What does this print?

## The code

```csharp
new Counter<int>();
new Counter<int>();
new Counter<string>();

Console.WriteLine(Counter<int>.Created);
Console.WriteLine(Counter<string>.Created);
Console.WriteLine(Counter<double>.Created);

class Counter<T>
{
    public static int Created;
    public Counter() => Created++;
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
2
1
0
```

</details>

## Step by step

1. `Counter<int>`, `Counter<string>` and `Counter<double>` are three different types at run time. Each **closed generic type** gets its own copy of every static field.
2. Two objects of `Counter<int>` were created. So `Counter<int>.Created` is `2`.
3. One object of `Counter<string>` was created. So `Counter<string>.Created` is `1`.
4. No `Counter<double>` was created. Its `Created` starts at the default value of `int`, which is `0`.

## What it tests

That static fields belong to each closed generic type, not to the generic class as a whole.

## Why people get it wrong

People think "one class, one static field", so they answer `3, 3, 3`. But `Counter<int>` and `Counter<string>` do not share static data.

## Remember this

- Every `Counter<T>` with a different `T` has its own static fields.
- This is useful for a per-type cache, such as `Cache<T>.Instance`.
- If you need one shared value, put it in a non-generic class.
