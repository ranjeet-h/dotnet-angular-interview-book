# Generics and constraints

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A team writes `CustomerRepository`, `OrderRepository` and `ProductRepository`. Each one has the same `GetById`, `Add` and `Delete` code. Only the type name is different. A bug fix in one must be copied to the other two, and someone always forgets.

Before generics, the other choice was to use `object` everywhere. That lost type checks, needed casts, and boxed value types. **Generics** let you write the code once with a placeholder type. The compiler still checks every type. **Constraints** let you say what the placeholder type must be able to do.

## The idea in plain words

Think of a **steel tiffin box** from a shop. The same box design holds rice, dal or sabzi. The shop does not make a separate "rice box" and "dal box". You decide what goes in when you pack it.

- The tiffin box design is the generic class, like `Box<T>`.
- `T` is "whatever food you put in". It is called a **type parameter**.
- `Box<Rice>` is one real box. It is called a **closed type** or **constructed type**.
- A **constraint** is a rule on the box, like "only dry food". In C#, it looks like `where T : IFood`.

**Generics** let a class, interface, method or delegate work with any type you choose, while the compiler still checks types.

## How it works

1. You write a type parameter in angle brackets: `class Box<T>` or `T Max<T>(T a, T b)`.
2. Inside, you use `T` like a normal type.
3. When someone writes `Box<int>`, the compiler checks that every use is correct for `int`.
4. At run time, .NET keeps the real type. `typeof(T)` gives `int`. This is called **reified generics**. Java is different: it removes the type at run time, which is called **type erasure**.
5. For value types like `int` and `decimal`, the JIT makes separate machine code for each type. The **JIT** is the part of .NET that turns your compiled code into machine code at run time. So `List<int>` stores real `int` values, with no boxing.
6. For reference types like `string` and `Customer`, all closed types share one copy of machine code. That works because every reference has the same size.
7. A **constraint** tells the compiler what `T` can do. Without one, you can only use what every `object` has, like `ToString()` and `Equals()`.

The constraints you can use:

| Constraint | Meaning | Since |
| --- | --- | --- |
| `where T : class` | `T` must be a reference type | C# 2 |
| `where T : struct` | `T` must be a non-nullable value type | C# 2 |
| `where T : new()` | `T` must have a public parameterless constructor | C# 2 |
| `where T : BaseClass` | `T` must be `BaseClass` or inherit from it | C# 2 |
| `where T : IInterface` | `T` must implement the interface | C# 2 |
| `where T : U` | `T` must be `U` or inherit from `U` | C# 2 |
| `where T : unmanaged` | `T` must be a value type with no references inside | C# 7.3 |
| `where T : Enum` or `Delegate` | `T` must be an enum or a delegate type | C# 7.3 |
| `where T : notnull` | `T` must not be nullable | C# 8 |
| `where T : class?` | `T` is a reference type that may be null | C# 8 |
| `allows ref struct` | `T` may be a `ref struct`, like `Span<T>` | C# 13 |

Order rules: put `class`, `struct`, `unmanaged`, `notnull` or a base class first. Put interfaces next. Put `new()` last.

## Code you would write at work

**A generic API response wrapper.** Works on every version, .NET Framework 2.0 and later:

```csharp
public class ApiResponse<T>
{
    public bool Success { get; set; }
    public T Data { get; set; }          // the caller decides what T is
    public string Error { get; set; }

    public static ApiResponse<T> Ok(T data) => new ApiResponse<T> { Success = true, Data = data };
    public static ApiResponse<T> Fail(string error) => new ApiResponse<T> { Success = false, Error = error };
}

// ApiResponse<CustomerDto> and ApiResponse<List<OrderDto>> share one class.
```

**A generic repository with constraints.** EF needs `T : class`, and the interface gives us `Id`:

```csharp
public interface IEntity { int Id { get; } }

public class Repository<T> where T : class, IEntity   // class first, then the interface
{
    private readonly DbContext _db;
    public Repository(DbContext db) => _db = db;

    // EF6 returns Task<T>, EF Core returns ValueTask<T>. "await" works with both.
    public async Task<T> GetByIdAsync(int id) => await _db.Set<T>().FindAsync(id);

    public void Add(T entity) => _db.Set<T>().Add(entity);
}
```

**A generic method with an interface constraint.** `IComparable<T>` lets us compare two `T` values:

```csharp
public static T Max<T>(T a, T b) where T : IComparable<T>
{
    return a.CompareTo(b) >= 0 ? a : b;   // CompareTo is allowed because of the constraint
}

int bigger = Max(3, 7);           // T is inferred as int
string later = Max("apple", "mango");
```

**The new() constraint** for a factory:

```csharp
public static T CreateWithDefaults<T>() where T : ISettings, new()
{
    var settings = new T();     // allowed only because of new()
    settings.ApplyDefaults();
    return settings;
}
```

**Register an open generic in DI.** One line covers every entity type (ASP.NET Core):

```csharp
builder.Services.AddScoped(typeof(IRepository<>), typeof(Repository<>));
// Asking for IRepository<Order> now gives Repository<Order>.
```

**Generic math** with static abstract interface members (C# 11, .NET 7 and later):

```csharp
using System.Numerics;   // INumber<T> lives here

public static T Sum<T>(IEnumerable<T> items) where T : INumber<T>
{
    T total = T.Zero;                  // a static member on the type parameter
    foreach (var item in items) total += item;  // + works because INumber<T> defines it
    return total;
}

decimal a = Sum(new[] { 1.5m, 2.5m }); // 4.0
int b = Sum(new[] { 1, 2, 3 });        // 6
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 1.x | No generics. Collections use `object`, with boxing and casts. | "Before 2.0, we had `ArrayList` and casts everywhere." |
| .NET Framework 2.0 to 4.8 | Generics since 2.0 (C# 2). Constraints: `class`, `struct`, `new()`, base class, interface, `T : U`. On 4.x projects the default C# version is 7.3, which adds `unmanaged`, `Enum` and `Delegate` constraints. | "On 4.6.1 with C# 7.3 I can use the `Enum` constraint." |
| C# 4 (.NET Framework 4.0) | `in` and `out` variance on generic interfaces and delegates. | "Variance came in C# 4. That is why `IEnumerable<string>` works as `IEnumerable<object>`." |
| C# 8 (.NET Core 3.0 and later) | Nullable reference types add `notnull` and `class?` constraints. | "With nullable on, `where T : notnull` stops null type arguments." |
| C# 11 (.NET 7 and later) | Static abstract members in interfaces. This gives **generic math** with `INumber<T>`. | "Since .NET 7 I can write one `Sum<T>` for every number type." |
| C# 13 (.NET 9 and later) | `allows ref struct` lets `T` be a type like `Span<T>`. | "This is mostly for library authors." |

## Interview questions

### Q1. What are generics, and why do we use them?

**Say this first:** Generics let you write a class or method once with a placeholder type, like `List<T>`. You get type safety at compile time, no casts and no boxing for value types. You also get code reuse.

<details>
<summary>Deeper answer</summary>

Compare `ArrayList` and `List<int>`. `ArrayList` stores `object`, so each `int` is boxed and you cast on every read. A wrong cast fails only at run time. `List<int>` stores real `int` values. The compiler stops you from adding a `string`.

Generics work on classes, structs, interfaces, methods and delegates. `Func<T, TResult>` and `Task<T>` are generic delegates and classes you use every day.

</details>

**Follow-ups:**
- What is the difference between a generic class and a generic method?
- Can a non-generic class have a generic method? (yes)

**Avoid saying:** "Generics are C++ templates, copied for each type." .NET shares one copy of code for all reference types.

### Q2. What constraints can you put on a type parameter?

**Say this first:** The common ones are `class`, `struct`, `new()`, a base class, an interface, and another type parameter. C# 7.3 added `unmanaged`, `Enum` and `Delegate`. C# 8 added `notnull`.

<details>
<summary>Deeper answer</summary>

A constraint does two things. It limits which types callers may pass. It also lets your code use members of that type. Without `where T : IComparable<T>`, you cannot call `a.CompareTo(b)`.

Order matters: the main constraint first (`class`, `struct`, base class), then interfaces, then `new()`. You cannot use `class` and `struct` together. `struct` already includes `new()`, so you cannot write both.

`where T : struct` excludes `Nullable<T>`. So `int?` is not allowed there.

</details>

**Follow-ups:**
- Why does EF's `DbSet<T>` need `where T : class`? (entities are reference types that EF tracks)
- Can you have several constraints on one type parameter? (yes, comma separated)

**Avoid saying:** "You can add a constraint like `where T : int`." You cannot use a sealed type or a value type as a constraint.

### Q3. What does the new() constraint do? Can it take parameters?

**Say this first:** `new()` means the type must have a public constructor with no parameters. Then you can write `new T()` inside the generic code. It cannot take parameters, so `new T(id)` is not allowed.

<details>
<summary>Deeper answer</summary>

If you need constructor arguments, there are three common ways:

- Pass a factory delegate: `Func<int, T> create`, then call `create(id)`.
- Use `Activator.CreateInstance(typeof(T), id)`. This uses reflection, so it is slower and errors show only at run time.
- Use `new()` and set properties after creating the object.

`new()` must be the last constraint in the list.

</details>

**Follow-ups:**
- What is `Activator.CreateInstance`?
- Is `new T()` fast? (it was slow in old versions because it used reflection inside; newer runtimes made it much faster)

**Avoid saying:** "new() lets you call any constructor." Only the public parameterless one.

### Q4. How do generics work at run time in .NET?

**Say this first:** .NET keeps the real type at run time, so `typeof(T)` works. For value types, the JIT creates separate machine code for each type, so there is no boxing. For reference types, all closed types share one copy of the code.

<details>
<summary>Deeper answer</summary>

This is why `List<int>` is fast: its inside array is `int[]`, not `object[]`. `List<string>` and `List<Customer>` share machine code, because every reference is the same size.

Java uses type erasure. At run time, a Java `List<String>` is a plain `List`. In .NET, `List<string>` and `List<int>` are truly different types. You can check `obj is List<int>`.

</details>

**Follow-ups:**
- What is an open generic type? (`List<>`, with no type argument)
- How would you get `T` inside a method? (`typeof(T)`)

**Avoid saying:** "Generics are only a compile-time feature." They exist at run time too.

### Q5. If a generic class has a static field, how many copies are there?

**Say this first:** One copy for each closed type. `Counter<int>.Count` and `Counter<string>.Count` are two separate fields. They do not share a value.

<details>
<summary>Deeper answer</summary>

```csharp
class Counter<T> { public static int Count; }

Counter<int>.Count++;
Counter<string>.Count++;
Counter<int>.Count++;

Console.WriteLine(Counter<int>.Count);    // 2
Console.WriteLine(Counter<string>.Count); // 1
```

This is useful for a per-type cache. For example, `static readonly PropertyInfo[] Props = typeof(T).GetProperties();` runs once per type. Each type keeps its own result.

</details>

**Follow-ups:**
- How would you share one static value across all `T`? (put it in a non-generic base class)
- When does the static constructor of `Counter<int>` run? (once, before first use of that closed type)

**Avoid saying:** "All closed types share one static field." Each closed type has its own.

### Q6. Why can't I use == to compare two values of type T?

**Say this first:** The compiler does not know if `T` has an `==` operator. So `a == b` does not compile for an unconstrained `T`. Use `EqualityComparer<T>.Default.Equals(a, b)`, or add a constraint like `IEquatable<T>`.

<details>
<summary>Deeper answer</summary>

`EqualityComparer<T>.Default` picks the best way. It uses `IEquatable<T>` if the type has it, else `Object.Equals`. It also avoids boxing for value types that implement `IEquatable<T>`.

With `where T : class`, `a == b` compiles. But it compares references only, even for `string`. That can surprise you.

You can compare to `null` without a constraint: `if (value == null)`. For a value type, that is always false.

From C# 11, generic math interfaces like `IEqualityOperators<T, T, bool>` allow `==` on `T`.

</details>

**Follow-ups:**
- How do you sort a list of `T`? (constraint `IComparable<T>`, or pass an `IComparer<T>`)
- What does `default(T)` return? (`null` for reference types, zero for numbers)

**Avoid saying:** "Use `a.Equals(b)`, it is the same." It throws if `a` is null and boxes value types without `IEquatable<T>`.

### Q7. Is a generic repository a good idea?

**Say this first:** It removes repeated CRUD code, so it is useful for simple entities. But each feature often needs special queries. So I use a small generic base for common methods, and specific repositories for real business queries.

<details>
<summary>Deeper answer</summary>

Many teams point out that `DbContext` is already a unit of work and `DbSet<T>` is already a generic repository. A generic repository on top can hide useful EF features, like `Include` and projections. A common middle way:

- `IRepository<T> where T : class, IEntity` with `GetByIdAsync`, `Add` and `Remove`.
- `IOrderRepository : IRepository<Order>` adds `GetPendingOrdersAsync()`.

Register the generic one once with an open generic: `AddScoped(typeof(IRepository<>), typeof(Repository<>))`.

</details>

**Follow-ups:**
- Do you return `IQueryable<T>` from a repository? (it leaks EF to callers; many teams return lists or use specifications)
- What is the specification pattern?

**Avoid saying:** "A generic repository is always best practice." Interviewers often want to hear the trade-off.

### Q8. What is generic math in .NET 7?

**Say this first:** C# 11 lets interfaces have static abstract members. .NET 7 used this to add interfaces like `INumber<T>`. So you can write one method like `Sum<T>` that works for `int`, `decimal` and `double`, using `+` and `T.Zero`.

<details>
<summary>Deeper answer</summary>

Before this, you could not use `+` on `T`. People wrote one method per number type, or used `dynamic`, which is slow.

Now the operators are part of interfaces such as `IAdditionOperators<TSelf, TOther, TResult>`. `INumber<T>` includes many of them. This feature needs .NET 7 or later. It is not available on .NET Framework.

</details>

**Follow-ups:**
- What is a static abstract interface member?
- Would you use this in business code? (rarely; it is mostly for libraries)

**Avoid saying:** "You can use + on any T since C# 2." It needs generic math interfaces in .NET 7 and later.

## Mistakes in real projects

1. **Using `object` or `dynamic` instead of generics.** You lose type checks and get boxing. Fix: add a type parameter.
2. **Comparing `T` values with `==` under `where T : class`.** It compares references, so two equal strings built at run time may not match. Fix: use `EqualityComparer<T>.Default.Equals`.
3. **Too many type parameters.** `Service<TIn, TOut, TKey, TContext>` is hard to read and use. Fix: make the design simpler, or split it.
4. **Expecting one shared static field across all `T`.** Each closed type has its own. Fix: move the field to a non-generic class.
5. **A generic repository that hides EF features.** Every query ends up loading too much. Fix: add specific repository methods for real queries.

## Compare with

| | Generics | `object` | `dynamic` |
| --- | --- | --- | --- |
| Type check | At compile time | Only with casts, at run time | At run time only |
| Boxing for value types | No | Yes | Yes |
| Speed | Fast | Slower for value types | Slowest |
| IntelliSense | Full | Only `object` members | None |
| Typical use | Collections, repositories, wrappers | Very old code | COM, JSON without a model, interop |

## Where I used this

- Did you write a generic class or method at work, like an API response wrapper, a repository or a paging helper?
- Which constraints did you use, and why did you need them?
- Did you register open generic types in a DI container?
- Did you replace repeated code with one generic version? What did it save?

## Remember this

- Generics = write once, any type, compile-time checks, no boxing.
- Constraint order: `class` or `struct` or base class, then interfaces, then `new()` last.
- `new()` means public parameterless constructor only.
- Each closed type has its own static fields. Value types get their own JIT code.
- Compare `T` with `EqualityComparer<T>.Default`. Generic math needs .NET 7.
