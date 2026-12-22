# Covariance and contravariance

> Type: A · Level: Senior · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

You have a method `PrintPayslips(List<Employee> staff)`. You also have a `List<Manager>`, and `Manager` inherits from `Employee`. You call `PrintPayslips(managers)`, and it does not compile. Every manager is an employee, so why does C# say no?

Change the parameter to `IEnumerable<Employee>`, and the same call compiles. The difference is **variance**. It decides when a generic type made with a child class can be used as one made with a parent class. Senior interviews ask this to see if you understand type safety, not only syntax.

## The idea in plain words

Think about a **fruit seller** and a **fruit juice shop**.

- A shop that **gives out** mangoes can stand in for "a shop that gives out fruit". You asked for fruit, and you got a mango. That is safe. This is **covariance**: it works in the **same** direction as inheritance.
- A juicer that **takes in** any fruit can stand in for "a juicer that takes in mangoes". You give it a mango, and it can handle any fruit. That is safe. This is **contravariance**: it works in the **opposite** direction.
- A **basket** that you can both take from and put into cannot do either. If a mango basket was treated as a fruit basket, someone could put a banana in it. This is **invariance**.

**Covariance** (`out`) means you may use `Thing<Child>` where `Thing<Parent>` is expected. **Contravariance** (`in`) means you may use `Thing<Parent>` where `Thing<Child>` is expected.

## How it works

1. C# 4 (.NET Framework 4.0) added the `out` and `in` keywords for type parameters. They work only on **generic interfaces** and **generic delegates**.
2. `out T` means `T` is only given out. It appears only as a return type. So the type is covariant. Example: `IEnumerable<out T>`.
3. `in T` means `T` is only taken in. It appears only as a method parameter. So the type is contravariant. Example: `IComparer<in T>`.
4. If `T` is both taken in and given out, the type must be **invariant**. That means no conversion either way. Example: `IList<T>` has both `Add(T)` and `T this[int]`.
5. The compiler checks this rule. If you mark `T` as `out` and then use it as a parameter, you get a compile error.
6. Variance works only for **reference types**. `IEnumerable<string>` converts to `IEnumerable<object>`. `IEnumerable<int>` does not, because `int` would need boxing.
7. Classes and structs are always invariant. `List<T>`, `Task<T>` and `Dictionary<TKey, TValue>` have no variance.

Common variant types in .NET:

| Type | Variance | Why |
| --- | --- | --- |
| `IEnumerable<out T>`, `IEnumerator<out T>` | Covariant | You only read items |
| `IReadOnlyList<out T>`, `IReadOnlyCollection<out T>` | Covariant | Read-only |
| `IQueryable<out T>`, `IGrouping<out TKey, out TElement>` | Covariant | You only read items |
| `Func<out TResult>` | Covariant in the result | It returns a value |
| `Action<in T>`, `Predicate<in T>` | Contravariant | They take a value |
| `Func<in T, out TResult>` | Contravariant in, covariant out | Takes `T`, returns `TResult` |
| `IComparer<in T>`, `IEqualityComparer<in T>`, `IComparable<in T>` | Contravariant | They take values to compare |
| `List<T>`, `IList<T>`, `ICollection<T>`, `Task<T>` | Invariant | Read and write, or a class |

```mermaid
flowchart LR
    subgraph Covariance - out
    A["IEnumerable of Manager"] -->|can be used as| B["IEnumerable of Employee"]
    end
    subgraph Contravariance - in
    C["IComparer of Employee"] -->|can be used as| D["IComparer of Manager"]
    end
```

## Code you would write at work

**Covariance with IEnumerable.** Works on .NET Framework 4.0 and later:

```csharp
public class Employee { public string Name { get; set; } }
public class Manager : Employee { public int TeamSize { get; set; } }

// Take IEnumerable, not List, so callers can pass a list of any Employee type.
public void PrintPayslips(IEnumerable<Employee> staff)
{
    foreach (var e in staff) Console.WriteLine(e.Name);
}

var managers = new List<Manager> { new Manager { Name = "Asha" } };
PrintPayslips(managers);                 // OK: IEnumerable<Manager> -> IEnumerable<Employee>

// List<Employee> list = managers;       // compile error: List<T> is invariant
```

**Contravariance with IComparer.** One comparer for the parent works for every child:

```csharp
public class ByName : IComparer<Employee>
{
    public int Compare(Employee x, Employee y) =>
        string.Compare(x?.Name, y?.Name, StringComparison.OrdinalIgnoreCase);
}

var managers = new List<Manager> { new Manager { Name = "Ravi" }, new Manager { Name = "Asha" } };
managers.Sort(new ByName());   // Sort wants IComparer<Manager>; IComparer<Employee> is accepted
```

**Contravariance with delegates.** A handler for a parent type fits a child type:

```csharp
Action<Employee> logEmployee = e => Console.WriteLine($"Employee: {e.Name}");
Action<Manager> logManager = logEmployee;   // OK: Action<in T> is contravariant
logManager(new Manager { Name = "Asha" });
```

**Your own variant interfaces.** The compiler checks each position:

```csharp
public interface IReader<out T>     // T only comes out
{
    T Read();
    // void Write(T item);          // compile error: out T cannot be a parameter
}

public interface IWriter<in T>      // T only goes in
{
    void Write(T item);
}
```

**Array covariance: the old, unsafe kind.** It compiles but can fail at run time:

```csharp
object[] items = new string[2];  // allowed since C# 1
items[0] = "ok";                 // fine
items[1] = 42;                   // compiles, but throws ArrayTypeMismatchException at run time
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| C# 1 (.NET Framework 1.0) | Arrays of reference types are covariant: `string[]` to `object[]`. Writes are checked at run time. | "Array covariance is old and not fully type-safe." |
| C# 2 (.NET Framework 2.0) | Method group variance for delegates. A method with a more general parameter or a more specific return type fits a delegate. | "Even before C# 4, a method could fit a delegate with related types." |
| C# 4 (.NET Framework 4.0) | `in` and `out` on generic interfaces and delegates. `IEnumerable<T>`, `Func`, `Action`, `IComparer<T>` were marked variant. | "Generic variance came in .NET 4.0, so it works on our 4.6.1 project." |
| .NET Framework 4.5 | `IReadOnlyList<out T>` and `IReadOnlyCollection<out T>` are added, both covariant. | "Return `IReadOnlyList<T>` if you want covariance and an index." |
| C# 9 (.NET 5 and later) | **Covariant return types**: an override may return a more specific type than the base method. | "Since C# 9, `Clone()` in a child class can return the child type." |
| .NET 6 to 10 | No change to the rules. | "The rules are the same in every modern version." |

## Interview questions

### Q1. What are covariance and contravariance?

**Say this first:** Covariance lets you use a more specific type where a more general one is expected, like `IEnumerable<Manager>` as `IEnumerable<Employee>`. Contravariance is the opposite, like `IComparer<Employee>` as `IComparer<Manager>`. In C#, `out` marks covariance and `in` marks contravariance.

<details>
<summary>Deeper answer</summary>

The rule comes from type safety. If a type only gives out `T`, giving out a child is safe. The caller expects a parent and gets a child, which is still a parent. If a type only takes in `T`, accepting a parent is safe. Any child you pass in is still a parent.

Variance works only on generic interfaces and delegates, and only with reference types.

</details>

**Follow-ups:**
- What is invariance?
- Give an example of each from the .NET base library.

**Avoid saying:** "Covariance means converting any `List<Child>` to `List<Parent>`." `List<T>` is invariant.

### Q2. Why can you pass a List&lt;Manager&gt; to IEnumerable&lt;Employee&gt; but not to List&lt;Employee&gt;?

**Say this first:** `IEnumerable<T>` is covariant, because you can only read from it. `List<T>` is a class, and classes are always invariant. Also, `List<T>` has `Add`, so allowing it would let someone add a plain `Employee` into a list of managers.

<details>
<summary>Deeper answer</summary>

If C# allowed it, this would happen:

```csharp
List<Manager> managers = new List<Manager>();
// List<Employee> staff = managers;     // imagine this compiled
// staff.Add(new Employee());           // now a non-manager is in the managers list
// Manager m = managers[0];             // and this would break
```

So the compiler stops it. `IList<T>` and `ICollection<T>` are invariant for the same reason. `IReadOnlyList<T>` is covariant, because it has no `Add`.

This is why many teams take `IEnumerable<T>` or `IReadOnlyList<T>` as method parameters.

</details>

**Follow-ups:**
- How would you convert a `List<Manager>` to a `List<Employee>`? (`managers.Cast<Employee>().ToList()` or `new List<Employee>(managers)`)
- Is `IList<T>` covariant? (no)

**Avoid saying:** "It is a limitation of C#." It is a safety rule.

### Q3. What do the in and out keywords mean on a generic type parameter?

**Say this first:** `out T` means `T` is only returned, so the type is covariant. `in T` means `T` is only passed in as a parameter, so the type is contravariant. The compiler checks that you keep this promise.

<details>
<summary>Deeper answer</summary>

```csharp
public interface IRepositoryReader<out T>
{
    T GetById(int id);              // OK: T is returned
    IEnumerable<T> GetAll();        // OK: IEnumerable<T> is also covariant
}

public interface IValidator<in T>
{
    bool IsValid(T item);           // OK: T is a parameter
}
```

You can use `in` and `out` only on interfaces and delegates, not on classes or structs. The same keywords also mean other things in C#. `out` on a method parameter and `in` for read-only `ref` parameters are not the same feature.

</details>

**Follow-ups:**
- Can a class have an `out T` parameter? (no)
- Can one interface have both? (yes, like `Func<in T, out TResult>`)

**Avoid saying:** "`out T` on an interface is the same as an `out` parameter." Same keyword, different feature.

### Q4. Give a real example of contravariance in .NET.

**Say this first:** `IComparer<in T>`. If I write one comparer for `Employee`, I can use it to sort a `List<Manager>`. `Action<in T>` is another example: an `Action<object>` can be used as an `Action<string>`.

<details>
<summary>Deeper answer</summary>

Another common case is a validator or an event handler written for a base type. One `IValidator<Entity>` can serve every entity type, if the interface is declared with `in T`.

`IEqualityComparer<in T>` works the same way. An `IEqualityComparer<Employee>` can be passed to a `HashSet<Manager>` constructor, which wants an `IEqualityComparer<Manager>`.

</details>

**Follow-ups:**
- Why is `Predicate<T>` contravariant? (it only takes `T` as input)
- Which way does contravariance go compared to inheritance? (opposite)

**Avoid saying:** "Contravariance means converting a parent object to a child object." No object is converted. Only the interface or delegate type is.

### Q5. What is array covariance, and why is it a problem?

**Say this first:** C# lets you treat a `string[]` as an `object[]`. That is array covariance, and it has existed since C# 1. It is unsafe, because writing a wrong type compiles but throws `ArrayTypeMismatchException` at run time.

<details>
<summary>Deeper answer</summary>

To catch this, the runtime checks the type on every write to an array of reference types. That costs a little time. Generic variance does not have this problem, because `out` types have no write methods. So the compiler catches every mistake.

Advice: do not depend on array covariance in new code. Use `IEnumerable<T>` or `IReadOnlyList<T>` instead.

</details>

**Follow-ups:**
- Does `int[]` convert to `object[]`? (no, only arrays of reference types)

**Avoid saying:** "Arrays are type-safe like generics." Array covariance is checked only at run time.

### Q6. Why can't IEnumerable&lt;int&gt; be used as IEnumerable&lt;object&gt;?

**Say this first:** Variance works only for reference types. An `int` would need boxing to become an `object`. Variance only reuses the same references, it never changes the data. Use `numbers.Cast<object>()` if you need it.

<details>
<summary>Deeper answer</summary>

For reference types, a `string` reference and an `object` reference are the same bits in memory. So `IEnumerable<string>` can be reused as `IEnumerable<object>` with no work. An `int` is stored as a raw value. To become an `object`, each value must be copied into a new box on the heap. That is a real conversion, so variance does not do it.

</details>

**Follow-ups:**
- What does `Cast<object>()` do here? (boxes each item lazily as you read)

**Avoid saying:** "It fails because int does not inherit from object." `int` does inherit from `object`. The issue is boxing.

### Q7. Is Task&lt;T&gt; covariant?

**Say this first:** No. `Task<T>` is a class, and classes cannot be variant. So `Task<Manager>` is not a `Task<Employee>`. You `await` it and then use the result as an `Employee`.

<details>
<summary>Deeper answer</summary>

```csharp
Task<Manager> GetManagerAsync() => Task.FromResult(new Manager());

// Task<Employee> t = GetManagerAsync();   // compile error

async Task<Employee> GetEmployeeAsync()
{
    return await GetManagerAsync();         // OK: Manager converts to Employee after await
}
```

This comes up when an interface method returns `Task<Employee>` and your class has a `Task<Manager>`. The `await` above solves it.

</details>

**Follow-ups:**
- Is `ValueTask<T>` covariant? (no, it is a struct)
- Is `Lazy<T>` covariant? (no, it is a class)

**Avoid saying:** "Task is covariant because it only returns T." The rule is about classes, which are never variant.

### Q8. What are covariant return types in C# 9?

**Say this first:** Since C# 9, an override method can return a more specific type than the base method. For example, `Animal.Clone()` returns `Animal`, and `Dog.Clone()` can return `Dog`. Before C# 9, the override had to return the same type.

<details>
<summary>Deeper answer</summary>

```csharp
public class Report { public virtual Report Copy() => new Report(); }
public class SalesReport : Report
{
    public override SalesReport Copy() => new SalesReport(); // C# 9, .NET 5 and later
}
```

This needs runtime support, so it works on .NET 5 and later. It does not work on .NET Framework. There, the override returns `Report`, and the caller casts.

</details>

**Follow-ups:**
- Does this work for interface methods? (no, only for class overrides)

**Avoid saying:** "C# 9 made `List<T>` covariant." Nothing changed for generic classes.

## Mistakes in real projects

1. **Taking `List<T>` as a parameter when the method only reads.** Callers with a `List<Child>` must copy their list. Fix: take `IEnumerable<T>` or `IReadOnlyList<T>`.
2. **Relying on array covariance.** A wrong write fails only in production. Fix: use generic read-only interfaces instead of `object[]`.
3. **Forgetting `in` or `out` on your own interfaces.** Callers cannot reuse your validators or readers across types. Fix: add `out` for read-only and `in` for input-only type parameters.
4. **Expecting variance with value types.** `IEnumerable<int>` will not pass as `IEnumerable<object>`. Fix: use `Cast<object>()`, or make the method generic.

## Compare with

| | Covariance (`out`) | Contravariance (`in`) | Invariance |
| --- | --- | --- | --- |
| Direction | Child to parent | Parent to child | Neither |
| `T` appears as | Return value only | Parameter only | Both |
| Example | `IEnumerable<Manager>` as `IEnumerable<Employee>` | `IComparer<Employee>` as `IComparer<Manager>` | `List<T>`, `IList<T>` |
| Everyday picture | A mango seller is a fruit seller | A fruit juicer can juice mangoes | A basket you put into and take from |

## Where I used this

- Did you change a method parameter from `List<T>` to `IEnumerable<T>` so callers could pass child types?
- Did you write one comparer, validator or handler for a base class and use it for child classes?
- Did you ever hit a compile error because `List<Child>` would not convert to `List<Parent>`? How did you fix it?
- Did you design an interface where `out T` or `in T` made sense?

## Remember this

- Covariance = `out` = child type where parent expected = only gives `T` out.
- Contravariance = `in` = parent type where child expected = only takes `T` in.
- Only interfaces and delegates. Only reference types. Classes like `List<T>` and `Task<T>` are invariant.
- Array covariance is old and unsafe: `ArrayTypeMismatchException` at run time.
- C# 9 covariant return types let overrides return a more specific type (.NET 5 and later).
