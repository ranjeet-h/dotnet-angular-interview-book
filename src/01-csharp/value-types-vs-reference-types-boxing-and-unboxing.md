# Value types vs reference types, boxing and unboxing

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A developer passes a `Customer` object to a method. The method changes the name. Back in the caller, the name has changed too. Then the developer does the same with a `Point` struct, and nothing changes. The team spends an hour on this "bug".

Another team stores numbers in an old `ArrayList`. The app slows down and memory use grows. The reason is boxing, which most of the team has never heard of.

This topic explains both cases. Almost every C# interview asks about it, from freshers to seniors.

## The idea in plain words

Think of a photocopy and a home address.

- If you give a friend a **photocopy** of a document, they can scribble on it. Your original stays clean. This is a **value type**. Assigning it copies the data.
- If you give a friend your **home address**, they can go and paint your door. You both point to the same house. This is a **reference type**. Assigning it copies only the address.

A **value type** holds its data directly in the variable. A **reference type** holds a reference, which is an address that points to an object on the heap.

**Boxing** means putting a value type inside an object on the heap, so it can be treated as `object`. **Unboxing** means taking the value back out.

## How it works

1. **Value types** are `int`, `double`, `decimal`, `bool`, `char`, `DateTime`, every `enum` and every `struct`. When you assign one variable to another, C# copies all the data.
2. **Reference types** are `class`, `string`, arrays, `interface` types, `delegate` and `record` (a record class). When you assign one variable to another, C# copies only the reference. Both variables now point to one object.
3. **Where they live.** The **stack** is a small, fast memory area for one method call. It is cleaned up when the method returns. The **heap** is a big memory area for objects. The **garbage collector** cleans it, which is the part of .NET that frees memory nobody uses.
4. **The stack rule is not exact.** A value type lives where it is declared. A local `int` usually sits on the stack. An `int` field inside a class object lives on the heap, inside that object.
5. **Boxing.** When you assign a value type to `object` or to an interface, .NET creates a new object on the heap. It copies the value into it. This costs memory and time.
6. **Unboxing.** When you cast the `object` back, .NET checks the type and copies the value out. The cast must use the exact original type, or you get an `InvalidCastException`.

```mermaid
flowchart LR
    subgraph Stack
        A[int age = 30]
        B[Customer c = address 0x1A]
        O[object o = address 0x2B]
    end
    subgraph Heap
        C[Customer object: Name = Asha]
        X[Box: int 30]
    end
    B --> C
    O --> X
```

In this picture, `age` holds 30 directly. `c` holds an address that points to the `Customer` object. `object o = age;` created a box on the heap with a copy of 30.

## Code you would write at work

Copy versus shared object (any C# version):

```csharp
public struct Point { public int X; public int Y; }
public class Customer { public string Name { get; set; } }

var p1 = new Point { X = 1, Y = 2 };
var p2 = p1;            // full copy of the data
p2.X = 100;
Console.WriteLine(p1.X); // 1, the original is untouched

var c1 = new Customer { Name = "Asha" };
var c2 = c1;            // copy of the address only
c2.Name = "Ravi";
Console.WriteLine(c1.Name); // Ravi, both point to one object
```

Boxing in old code, and the fix with generics:

```csharp
// .NET Framework 1.x style: ArrayList stores object, so every int is boxed
var oldList = new System.Collections.ArrayList();
oldList.Add(42);              // boxing: a new heap object
int first = (int)oldList[0];  // unboxing: type check plus copy

// .NET Framework 2.0 and later: List<int> stores ints directly, no boxing
var ids = new List<int>();
ids.Add(42);
int firstId = ids[0];
```

Passing to a method. The method gets a copy of the variable, not the variable itself:

```csharp
void Rename(Customer customer)
{
    customer.Name = "Changed";        // changes the shared object, the caller sees it
    customer = new Customer();         // changes only the local copy of the address
    customer.Name = "Lost";            // the caller never sees this
}
// Use "ref Customer customer" if the method must replace the caller's object.
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 1.x | No generics. `ArrayList` and `Hashtable` store `object`, so value types are boxed. | "Old collections boxed every number. That is why they are slow for value types." |
| .NET Framework 2.0 to 4.8 | Generics arrive. `List<T>` and `Dictionary<TKey, TValue>` store value types without boxing. | "In our 4.6.1 code we use generic collections, so there is no boxing there." |
| C# 7.2 (.NET Framework and .NET Core) | `readonly struct`, `in` parameters and `ref struct` arrive. A `ref struct`, like `Span<T>`, can never be boxed or moved to the heap. | "`in` passes a large struct by reference without letting the method change it." |
| C# 9 and 10 (.NET 5 and 6) | `record` (C# 9) is a reference type with value-like equality. `record struct` (C# 10) is a value type. | "A record class is still a reference type. Only `record struct` is a value type." |
| C# 10 (.NET 6) | String interpolation uses a new handler. `$"{number}"` no longer boxes the number when it builds a string. | "Modern interpolation avoids boxing for value types." |
| .NET 7 to .NET 10 and later | The rules are the same. The JIT avoids boxing in more cases, but you should not depend on it. | "The value and reference rules have not changed since .NET 1.0." |

## Interview questions

### Q1. What is the difference between a value type and a reference type?

**Say this first:** A value type holds its data directly, and assigning it makes a full copy. A reference type holds an address to an object on the heap, and assigning it copies only the address. So two reference variables can point to the same object.

<details>
<summary>Deeper answer</summary>

| | Value type | Reference type |
| --- | --- | --- |
| Examples | `int`, `bool`, `DateTime`, `enum`, `struct` | `class`, `string`, array, `interface`, `delegate` |
| Variable holds | The data | An address |
| Assignment | Copies the data | Copies the address |
| Can be `null` | No, unless `Nullable<T>`, like `int?` | Yes |
| Base type | `System.ValueType` | `System.Object` |
| Inheritance | Cannot inherit from other structs | Classes can inherit |

All value types derive from `System.ValueType`, which derives from `System.Object`. So a value type is still an object in the type system. That is why boxing is possible.

</details>

**Follow-ups:**
- Is `string` a value type or a reference type? (Reference, but it behaves like a value because it is immutable.)
- Is an array of `int` a value type? (No. Every array is a reference type, even if its items are value types.)

**Avoid saying:** "Value types are always on the stack." A value type field inside a class lives on the heap with the class object.

### Q2. What is boxing and unboxing? Why does it matter?

**Say this first:** Boxing wraps a value type in a new heap object so it can be used as `object` or as an interface. Unboxing is the explicit cast that copies the value back out. It matters because each box is a heap allocation, so a loop with boxing creates garbage and slows the app.

<details>
<summary>Deeper answer</summary>

```csharp
int count = 5;
object boxed = count;        // boxing: heap object created, 5 copied in
count = 10;
Console.WriteLine(boxed);    // 5, the box has its own copy
int back = (int)boxed;       // unboxing
```

Common hidden boxing:

- Adding value types to `ArrayList` or `Hashtable`.
- Passing a value type to a parameter of type `object`, like `string.Format("{0}", count)` in older code.
- Assigning a struct to an interface variable, like `IComparable c = 5;`.
- Calling `GetType()` on a value type.

You avoid it with generics. A generic method like `Max<T>(T a, T b) where T : IComparable<T>` works on `int` without boxing.

</details>

**Follow-ups:**
- How would you find boxing in a hot path? (A memory profiler shows many small `System.Int32` objects.)
- Does `List<int>` box? (No.)

**Avoid saying:** "Boxing converts a value to a string." It wraps the value in an object; it does not change the type to `string`.

### Q3. What happens here: `object o = 5; long l = (long)o;`?

**Say this first:** It throws an `InvalidCastException` at run time. The box holds an `int`, and you must unbox to the exact type that was boxed. The fix is `long l = (int)o;` or `(long)(int)o`.

<details>
<summary>Deeper answer</summary>

Unboxing is not a number conversion. It is a type check and a copy. The runtime checks, "Is this box really an `int`?" If you ask for a `long`, the check fails.

```csharp
object o = 5;
long a = (int)o;          // fine: unbox to int, then implicit int to long
long b = Convert.ToInt64(o); // also fine: Convert reads the boxed int
// long c = (long)o;      // InvalidCastException
```

This comes up when you read values from an old `DataRow` or from `ExecuteScalar()`. `ExecuteScalar()` returns `object`. For a SQL Server `INT` column, the box holds an `int`. For `BIGINT`, it holds a `long`.

</details>

**Follow-ups:**
- What does `ExecuteScalar()` return for `SELECT COUNT(*)`? (A boxed `int`. `COUNT_BIG` gives a `long`.)
- What happens when you box a `null` `int?`? (You get a `null` reference, not a box.)

**Avoid saying:** "The cast will convert 5 to a long." Unboxing does not convert.

### Q4. If you pass an object to a method and change it, does the caller see the change?

**Say this first:** If the method changes a property of the object, yes. Both variables point to the same object. If the method assigns a new object to the parameter, no. The parameter is a copy of the address, so only the local copy changes.

<details>
<summary>Deeper answer</summary>

C# passes everything **by value** by default. For a reference type, the value that is copied is the address. So:

- `customer.Name = "X"` changes the shared object. The caller sees it.
- `customer = new Customer()` points the local copy somewhere else. The caller does not see it.

If you need the method to replace the caller's variable, use `ref`. For a struct, the method gets a full copy of the data. Changes inside the method are lost unless you use `ref`, or return the new value.

</details>

**Follow-ups:**
- What is the difference between `ref` and `out`?
- Is a reference type passed "by reference" by default? (No, the reference is passed by value.)

**Avoid saying:** "Reference types are passed by reference." The address is passed by value. `ref` is what passes by reference.

### Q5. When would you create a struct instead of a class?

**Say this first:** I use a struct for small, simple values that act like a number. Good examples are a money amount with currency, a coordinate or a date range. The struct should be small, about 16 bytes or less, and ideally immutable. For anything else I use a class.

<details>
<summary>Deeper answer</summary>

Microsoft's design guidelines say to consider a struct when the type:

- Logically represents a single value, like `int` or `DateTime`.
- Is small. The guide says under 16 bytes.
- Is immutable, so copies cannot get out of sync.
- Will not be boxed often.

Large structs are slow, because every assignment and every method call copies all the data. Mutable structs cause surprise bugs, because you often change a copy and not the original. Since C# 7.2, you can mark a struct `readonly` so the compiler stops accidental changes.

</details>

**Follow-ups:**
- Can a struct inherit from another struct? (No. It can implement interfaces.)
- Why does `list[0].X = 5` not build when the list holds structs? (The indexer returns a copy, so the change would be lost. The compiler stops it with error CS1612.)

**Avoid saying:** "Structs are always faster." Big or often-boxed structs can be slower than classes.

### Q6. How does equality work for value types and reference types?

**Say this first:** For reference types, `==` checks by default if both variables point to the same object. For value types, `Equals` compares the data inside. `string` is a special reference type: its `==` compares the text.

<details>
<summary>Deeper answer</summary>

```csharp
var a = new Customer { Name = "Asha" };
var b = new Customer { Name = "Asha" };
Console.WriteLine(a == b);              // False: two different objects
Console.WriteLine(a.Equals(b));         // False: class Equals compares references by default

var p1 = new Point { X = 1, Y = 2 };
var p2 = new Point { X = 1, Y = 2 };
Console.WriteLine(p1.Equals(p2));       // True: struct Equals compares fields
// p1 == p2 does not build unless Point defines the == operator

string s1 = "hi", s2 = "hi";
Console.WriteLine(s1 == s2);            // True: string overloads ==
```

The default `ValueType.Equals` can use reflection, which is slow. For a struct used as a dictionary key, override `Equals` and `GetHashCode`, or use a `record struct`. `ReferenceEquals(a, b)` always checks if two references point to the same object.

</details>

**Follow-ups:**
- How do you give a class value equality? (Override `Equals` and `GetHashCode`, or use a `record`.)
- Why must you override `GetHashCode` when you override `Equals`?

**Avoid saying:** "`==` and `Equals` are always the same." They can differ by type.

### Q7. Where does a value type live: on the stack or the heap?

**Say this first:** It depends on where it is declared. A local value type usually lives on the stack. A value type field inside a class lives on the heap, as part of that object. A boxed value always lives on the heap.

<details>
<summary>Deeper answer</summary>

Some locals move to the heap too. If a lambda captures a local variable, the compiler moves it into a hidden class on the heap. Local variables in `async` methods and iterator methods (`yield return`) also move into a hidden object, so they survive across `await` or `yield`.

The stack and heap are details of the runtime. The real difference to remember is **copy semantics**. Value types copy the data. Reference types copy the address.

</details>

**Follow-ups:**
- What is a `ref struct`, and why can it not be boxed? (It must stay on the stack, like `Span<T>`.)
- Who cleans up the heap? (The garbage collector.)

**Avoid saying:** "An int field in a class is on the stack." It lives on the heap, inside the class object.

## Mistakes in real projects

1. **Changing a struct inside a collection.** `foreach (var p in points) p.X = 1;` does not build, and `var p = list[0]; p.X = 1;` changes only a copy. Fix: make the struct immutable and replace the whole item, or use a class.
2. **Using `ArrayList` or `Hashtable` in new code.** Every number is boxed. Fix: use `List<T>` and `Dictionary<TKey, TValue>`.
3. **Wrong unboxing from `ExecuteScalar`.** `(long)cmd.ExecuteScalar()` throws for an `INT` column. Fix: unbox to the right type, or use `Convert.ToInt64`.
4. **Expecting a method to replace the caller's object.** The method assigns a new object to the parameter, and the caller never sees it. Fix: return the new object, or use `ref`.
5. **Big mutable structs.** A 100-byte struct is copied on every call and every assignment. Fix: use a class, or make it a `readonly struct` and pass it with `in`.

## Compare with

| | `struct` (value type) | `class` (reference type) |
| --- | --- | --- |
| Assignment | Copies all data | Copies the address |
| Default value | All fields zero | `null` |
| Inheritance | No (only interfaces) | Yes |
| Memory | Inline where declared | Object on the heap |
| Boxing | Yes, when used as `object` or an interface | Never needed |
| Best for | Small, immutable values | Entities, services, anything with identity |

## Where I used this

- Did you ever see a bug where a change "did not stick"? Was a struct being copied?
- Did you replace `ArrayList`, `Hashtable` or `DataTable` code with generic lists in your .NET Framework project? What changed?
- Have you read a value from `ExecuteScalar` or a `DataRow`? How did you cast it?
- Did you ever create your own struct? Why did you choose a struct over a class?

## Remember this

- Value type: copy of the data. Reference type: copy of the address.
- A value type lives where it is declared. A field in a class lives on the heap.
- Boxing makes a heap object. Unbox to the exact type, or get `InvalidCastException`.
- Generics like `List<int>` avoid boxing. `ArrayList` boxes every number.
- C# passes the reference by value. Use `ref` to replace the caller's variable.
