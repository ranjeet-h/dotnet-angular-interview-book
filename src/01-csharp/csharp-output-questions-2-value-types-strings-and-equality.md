# C# output questions 2: value types, strings and equality

> Type: C · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

These puzzles test how C# copies values, how strings behave, and what "equal" really means. They come up in almost every .NET interview in India. Write your answer first, then open it.

Each program uses top-level statements, so it runs as `Program.cs` in .NET 6 or later. On .NET Framework 4.6.1, put the statements inside `static void Main()`. Also add `using System;` and `using System.Collections.Generic;` at the top. Puzzle 6 needs C# 9 or later. Puzzle 7 prints one line differently on .NET Framework, and the answer explains why.

## Puzzle 1: struct copy vs class copy

What does this print?

## The code

```csharp
var s1 = new PointStruct { X = 1 };
var s2 = s1;
s2.X = 99;

var c1 = new PointClass { X = 1 };
var c2 = c1;
c2.X = 99;

Console.WriteLine($"{s1.X} {s2.X}");
Console.WriteLine($"{c1.X} {c2.X}");

struct PointStruct { public int X; }
class PointClass { public int X; }
```

## The answer

<details>
<summary>Show the answer</summary>

```text
1 99
99 99
```

</details>

## Step by step

1. `PointStruct` is a struct, which is a **value type**. `var s2 = s1;` copies the whole value. `s1` and `s2` are two separate points.
2. `s2.X = 99` changes only `s2`. So `s1.X` stays `1`. The first line is `1 99`.
3. `PointClass` is a class, which is a **reference type**. `var c2 = c1;` copies only the reference, like copying a house address. Both variables point to the same object.
4. `c2.X = 99` changes that one object. So `c1.X` is also `99`. The second line is `99 99`.

## What it tests

The difference between value types and reference types when you assign one variable to another.

## Why people get it wrong

People forget that a struct is copied on every assignment. Or they say "structs live on the stack, classes on the heap" and stop there. Where it lives is not the point. The copy is the point.

## Remember this

- Assigning a struct copies the data. Assigning a class copies the reference.
- Change through one class variable, and every variable that points there sees it.

## Puzzle 2: a struct in a method, a list and an array

What does this print?

## The code

```csharp
var p = new Point { X = 1 };
Mover.Move(p);
Console.WriteLine(p.X);
Mover.MoveByRef(ref p);
Console.WriteLine(p.X);

var list = new List<Point> { new Point { X = 1 } };
var item = list[0];
item.X = 50;
Console.WriteLine(list[0].X);

var array = new[] { new Point { X = 1 } };
array[0].X = 50;
Console.WriteLine(array[0].X);

struct Point { public int X; }

static class Mover
{
    public static void Move(Point p) => p.X = 100;
    public static void MoveByRef(ref Point p) => p.X = 100;
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
1
100
1
50
```

</details>

## Step by step

1. `Move(p)` gets a copy of the struct. It changes the copy, and the copy is thrown away. So `p.X` is still `1`.
2. `MoveByRef(ref p)` gets a reference to the caller's variable. It changes the real `p`. So `p.X` is now `100`.
3. `list[0]` calls the list's indexer, which is a method. A method returns a copy of the struct. `item` is that copy, so changing `item` does not touch the list. It prints `1`.
4. `array[0]` is different. An array element is a real storage place, not a method result. So `array[0].X = 50` changes the item inside the array. It prints `50`.

If you write `list[0].X = 50;`, the code does not compile. The error is CS1612: you cannot change the return value because it is not a variable. The compiler stops you because the change would be lost.

## What it tests

That structs are copied when passed to methods, returned from methods and read from a `List<T>`. It also tests `ref`, and the special case of arrays.

## Why people get it wrong

People think `List<T>` and arrays behave the same. For classes they do. For structs, the list indexer hands back a copy, but the array gives direct access.

## Remember this

- Passing a struct without `ref` passes a copy.
- `list[i]` returns a copy of a struct. `array[i]` is the item itself.
- To change a struct in a list: read it, change it, and write it back with `list[i] = item;`.

## Puzzle 3: strings do not change

What does this print?

## The code

```csharp
using System.Text;

string a = "hello";
string b = a;
b += " world";
Console.WriteLine(a);
Console.WriteLine(b);

string name = "ravi";
name.ToUpper();
Console.WriteLine(name);

Changer.Change(name);
Console.WriteLine(name);

var builder = new StringBuilder("ravi");
Changer.AddMark(builder);
Console.WriteLine(builder);

static class Changer
{
    public static void Change(string text) => text = "changed";
    public static void AddMark(StringBuilder sb) => sb.Append('!');
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
hello
hello world
ravi
ravi
ravi!
```

</details>

## Step by step

1. `b = a` makes both variables point to the same string `"hello"`.
2. `b += " world"` cannot change that string, because strings are **immutable**: once created, they never change. It creates a new string `"hello world"` and points `b` to it. `a` still points to `"hello"`.
3. `name.ToUpper()` returns a new string `"RAVI"`. Nobody stores it, so it is lost. `name` is still `"ravi"`.
4. `Change(name)` gets a copy of the reference. Inside, `text = "changed"` points only the local copy to a new string. The caller's `name` does not change.
5. `StringBuilder` is a normal, mutable class. `AddMark` changes the same object the caller holds. So it prints `ravi!`.

## What it tests

String immutability, and the difference between changing an object and changing a variable.

## Why people get it wrong

People expect `name.ToUpper()` to change `name`, as some methods do in other languages. In C#, every string method returns a new string. Also, people think "strings are reference types, so the method can change them". The method can only change its own copy of the reference.

## Remember this

- String methods never change the string. Store the result: `name = name.ToUpper();`.
- Assigning a parameter inside a method does not change the caller's variable, unless it is `ref`.
- Use `StringBuilder` when you build a string in many steps, like inside a loop.

## Puzzle 4: string equality and interning

What does this print?

## The code

```csharp
string a = "hello";
string b = "hel" + "lo";
string c = new string(new[] { 'h', 'e', 'l', 'l', 'o' });
object oa = a;
object oc = c;

Console.WriteLine(a == c);
Console.WriteLine(a.Equals(c));
Console.WriteLine(object.ReferenceEquals(a, b));
Console.WriteLine(object.ReferenceEquals(a, c));
Console.WriteLine(oa == oc);
Console.WriteLine(oa.Equals(oc));
Console.WriteLine(object.ReferenceEquals(a, string.Intern(c)));
```

## The answer

<details>
<summary>Show the answer</summary>

```text
True
True
True
False
False
True
True
```

</details>

## Step by step

1. `a == c`: both variables are declared as `string`. The `string` type has its own `==` that compares the text. The text is the same, so `True`.
2. `a.Equals(c)` also compares the text. `True`.
3. `"hel" + "lo"` is two constants joined together. The compiler joins them at compile time into the literal `"hello"`. Every literal with the same text points to one shared copy. This is called **interning**. So `a` and `b` are the same object. `True`.
4. `c` was built at run time from a char array. It is a new object with the same text. So `ReferenceEquals(a, c)` is `False`.
5. `oa == oc`: now both are declared as `object`. For `object`, `==` compares references. They are different objects, so `False`. The compiler picks `==` from the declared type, not the real type.
6. `oa.Equals(oc)`: `Equals` is a virtual method. The real object is a string, so the string version runs and compares the text. `True`.
7. `string.Intern(c)` returns the shared interned copy of `"hello"`, which is `a` itself. `True`.

## What it tests

The difference between `==`, `Equals` and `ReferenceEquals`. Also, how the declared type picks the `==` operator, and how string literals are shared.

## Why people get it wrong

People learn "`==` compares references, `Equals` compares values" as a fixed rule. For strings, `==` compares values too. But once the variable is declared as `object`, `==` goes back to comparing references.

## Remember this

- For `string` variables, `==` and `Equals` both compare text.
- `==` is chosen at compile time from the declared type. `Equals` is virtual and uses the real type.
- Same literals share one object. Strings built at run time do not, unless you call `string.Intern`.

## Puzzle 5: boxing makes a copy

What does this print?

## The code

```csharp
int n = 5;
object boxed = n;
n = 10;
Console.WriteLine(boxed);

object x = 5;
object y = 5;
Console.WriteLine(x == y);
Console.WriteLine(x.Equals(y));

try
{
    long big = (long)boxed;
    Console.WriteLine(big);
}
catch (InvalidCastException)
{
    Console.WriteLine("InvalidCastException");
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
5
False
True
InvalidCastException
```

</details>

## Step by step

1. `object boxed = n;` is **boxing**. The runtime creates a new object on the heap and copies the value `5` into it.
2. `n = 10` changes only the variable `n`. The box still holds `5`. It prints `5`.
3. `object x = 5;` and `object y = 5;` create two separate boxes. For `object` variables, `==` compares references. Two boxes are two objects, so `False`.
4. `x.Equals(y)` is virtual. It runs `int.Equals`, which compares the numbers. `True`.
5. `(long)boxed` is **unboxing** to the wrong type. A boxed value can only be unboxed to its exact type, which is `int` here. So the runtime throws `InvalidCastException`. The fix is `(long)(int)boxed`.

## What it tests

What boxing and unboxing really do: copy the value into an object, and copy it back out. It also tests the "exact type" rule for unboxing.

## Why people get it wrong

People think the box is linked to the original variable. It is a copy. People also expect `(long)boxed` to work, because an `int` converts to a `long`. That conversion works on an `int`, not on a boxed `int`.

## Remember this

- Boxing copies a value type into a new heap object. Later changes to the variable do not reach the box.
- Two boxes of the same number are not `==` as objects.
- Unbox to the exact type first, then convert: `(long)(int)boxed`.

## Puzzle 6: record equality and with

What does this print? This needs C# 9 or later.

## The code

```csharp
var r1 = new PersonRecord("Asha", "Pune");
var r2 = new PersonRecord("Asha", "Pune");
var c1 = new PersonClass("Asha");
var c2 = new PersonClass("Asha");

Console.WriteLine(r1 == r2);
Console.WriteLine(object.ReferenceEquals(r1, r2));
Console.WriteLine(c1 == c2);
Console.WriteLine(r1);

var r3 = r1 with { City = "Mumbai" };
Console.WriteLine($"{r1.City} {r3.City}");

record PersonRecord(string Name, string City);

class PersonClass
{
    public string Name { get; }
    public PersonClass(string name) => Name = name;
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
True
False
False
PersonRecord { Name = Asha, City = Pune }
Pune Mumbai
```

</details>

## Step by step

1. A **record** is a class where the compiler writes value equality for you. `==` on two records compares every property. Both have the same `Name` and `City`, so `True`.
2. They are still two separate objects in memory. `ReferenceEquals` is `False`.
3. `PersonClass` is a normal class. It has no custom `==`, so `==` compares references. `False`.
4. The compiler also writes `ToString()` for a record. It prints the type name and every property in braces.
5. `with` makes a **copy** of `r1` and changes only `City` in the copy. `r1` does not change. So it prints `Pune Mumbai`.

## What it tests

Records and value equality, the generated `ToString()`, and non-destructive changes with `with`.

## Why people get it wrong

People think records are value types, because they compare by value. A `record` is a reference type. Only `record struct`, from C# 10, is a value type.

## Remember this

- `record` = class with value equality, `ToString()` and `with` written for you.
- `with` creates a new object. The original stays the same.
- Records are good for DTOs and other data that should not change after it is created.

## Puzzle 7: numbers that surprise

What does this print? Assume an English culture, so the decimal point is a dot.

## The code

```csharp
Console.WriteLine(0.1 + 0.2 == 0.3);
Console.WriteLine(0.1m + 0.2m == 0.3m);
Console.WriteLine(7 / 2);
Console.WriteLine(7 / 2.0);

int max = int.MaxValue;
Console.WriteLine(max + 1);

Console.WriteLine(0.1 + 0.2);
```

## The answer

<details>
<summary>Show the answer</summary>

On .NET Core 3.0 and later, including .NET 8 and .NET 10:

```text
False
True
3
3.5
-2147483648
0.30000000000000004
```

On .NET Framework 4.x, the last line prints `0.3`. All other lines are the same.

</details>

## Step by step

1. `double` stores numbers in binary. `0.1` and `0.2` cannot be stored exactly in binary, so their sum is a tiny bit more than `0.3`. The comparison is `False`.
2. `decimal`, written with the `m` suffix, stores numbers in base 10. `0.1m + 0.2m` is exactly `0.3m`. `True`.
3. `7 / 2` divides two `int` values. Integer division drops the fraction. It prints `3`.
4. `7 / 2.0` has one `double`, so the division is done in `double`. It prints `3.5`.
5. `max + 1` goes past the largest `int`. C# is **unchecked** by default, so the value wraps around to the smallest `int`. No exception is thrown. It prints `-2147483648`.
6. The last line prints the real sum. .NET Core 3.0 changed `double.ToString()` to print the shortest text that gives back the exact same `double`. So it shows `0.30000000000000004`. .NET Framework rounds to 15 digits by default, so it shows `0.3`.

## What it tests

Floating-point rounding, `decimal` vs `double`, integer division and overflow. Also a real version difference in number formatting.

## Why people get it wrong

The screen on .NET Framework shows `0.3`, so people think the sum is exactly `0.3`. It never was. The old formatting only hid the error.

## Remember this

- Never use `==` on `double` values. Compare with a small tolerance, like `Math.Abs(a - b) < 0.0001`.
- Use `decimal` for money. SQL Server `DECIMAL` columns map to C# `decimal`.
- Integer overflow wraps silently. Use `checked { }` or `checked(...)` when it must throw.

## Puzzle 8: nullable value types

What does this print? The output has an empty first line. We show it as `(empty line)`.

## The code

```csharp
int? a = null;
int? b = 5;

Console.WriteLine(a + b);
Console.WriteLine(a > b);
Console.WriteLine(a <= b);
Console.WriteLine(a == null);
Console.WriteLine(a ?? -1);
Console.WriteLine(a.GetValueOrDefault());
Console.WriteLine(b.HasValue);
```

## The answer

<details>
<summary>Show the answer</summary>

```text
(empty line)
False
False
True
-1
0
True
```

</details>

## Step by step

1. `int?` is short for `Nullable<int>`. It can hold a number or `null`.
2. `a + b`: if either side is `null`, the result of math is `null`. These are called **lifted operators**. `Console.WriteLine` gets `null`, so it prints an empty line.
3. `a > b`: a comparison with `null` is always `false`. So `False`.
4. `a <= b` is also `False`. Watch this one. `a > b` and `a <= b` are both false. With `null`, "not greater" does not mean "less or equal".
5. `a == null` is `True`. Equality is the one comparison that works with `null`.
6. `a ?? -1` gives the right side when the left side is `null`. It prints `-1`.
7. `GetValueOrDefault()` returns the default of `int`, which is `0`.
8. `b.HasValue` is `True`, because `b` holds `5`.

## What it tests

How math and comparison work with `Nullable<T>`. This matters when you read nullable columns from SQL Server.

## Why people get it wrong

People expect an exception for `a + b`, or they expect `0`. The answer is `null`. People also assume `a <= b` must be `true` when `a > b` is `false`. With `null`, both are `false`.

## Remember this

- Math with `null` gives `null`. Comparisons with `null` give `false`, except `==` and `!=`.
- Use `??` or `GetValueOrDefault()` to give a safe default.
- This is like SQL Server, where `NULL + 5` is `NULL`. But SQL uses three-valued logic, and C# returns plain `false`.
