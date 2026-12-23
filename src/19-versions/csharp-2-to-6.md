# C# 2 to 6

> Type: Guide · Checked on: 2026-12-22

## In one line

These versions gave C# the tools you use every day: generics, LINQ, async and short null checks.

## Release facts

| C# | Year | Main additions |
| --- | --- | --- |
| 2 | 2005 | Generics, `Nullable<T>`, `yield`, anonymous methods, partial classes |
| 3 | 2007 | LINQ, lambdas, extension methods, `var`, anonymous types, auto properties |
| 4 | 2010 | `dynamic`, named and optional arguments, variance for generic interfaces |
| 5 | 2012 | `async`, `await`, caller info attributes |
| 6 | 2015 | `?.`, `nameof`, `$""` strings, expression-bodied members, exception filters |

## What changed that matters

```csharp
// C# 6 features you can use on .NET Framework
var city = order?.Customer?.City ?? "Unknown";   // no nested null checks

if (name == null)
    throw new ArgumentNullException(nameof(name)); // safe when you rename

try { await SaveAsync(); }
catch (SqlException ex) when (ex.Number == 1205)   // 1205 is a deadlock
{
    log.Warn($"Deadlock: {ex.Message}");
}
```

A **generic** type lets you write one class that works with many types, safely.

### Before and after, version by version

**C# 2 generics.** One class works for many types, with no casts.

```csharp
public class Result<T>
{
    public T Value { get; set; }
    public string Error { get; set; }
}
```

**C# 3 LINQ.** A loop with a temporary list becomes one query.

```csharp
// before
var names = new List<string>();
foreach (var c in customers)
    if (c.City == "Pune") names.Add(c.Name);

// after
var pune = customers.Where(c => c.City == "Pune").Select(c => c.Name).ToList();
```

**C# 4 optional and named arguments** reduce long chains of overloads.

```csharp
void Send(string to, string subject = "Notice", bool urgent = false) { }
Send("ops@example.com", urgent: true);
```

**C# 5 async.** The thread is free while the database works.

```csharp
public async Task<Order> GetAsync(int id)
{
    return await _db.Orders.FindAsync(id);
}
```

**C# 6 small wins** remove lines that hid bugs, such as repeated null checks.

```csharp
public string Full => $"{First} {Last}";          // expression-bodied property
OrderChanged?.Invoke(this, EventArgs.Empty);      // safe event raise
```

### Traps these versions brought

- A LINQ query runs when you read it, not when you write it.
- `dynamic` turns compile errors into run-time errors.
- Optional argument values are copied into the caller at compile time.
- `async void` hides exceptions from the caller.

## What interviewers ask

### Q1. What did generics fix?

**Say this first:** Before generics, lists held `object`. That meant casts, boxing and errors at run time.

<details>
<summary>Deeper answer</summary>

`List<int>` stores integers directly. The compiler stops you adding a string.

</details>

**Follow-ups:**
- What is boxing?

### Q2. What are extension methods?

**Say this first:** They are static methods that you call like instance methods. LINQ is built on them.

<details>
<summary>Deeper answer</summary>

The first parameter has `this` before the type. An instance method with the same signature always wins.

</details>

### Q3. What does `nameof` give you?

**Say this first:** It gives the name of a variable or member as a string. Renaming tools keep it correct.

<details>
<summary>Deeper answer</summary>

Use it in argument exceptions and in logging.

</details>

**Avoid saying:** "It reads the value of the variable." It only reads the name.

### Q4. What is deferred execution?

**Say this first:** A LINQ query is only a plan until you read it. `ToList`, `Count` or `foreach` run it.

<details>
<summary>Deeper answer</summary>

```csharp
var open = orders.Where(o => o.IsOpen);
orders.Add(new Order { IsOpen = true });
Console.WriteLine(open.Count()); // includes the new order
```

With a database, each read sends the query again.

</details>

**Follow-ups:**
- How can this cause two database calls?

### Q5. What is the danger of optional parameters in a shared library?

**Say this first:** The default value is baked into the calling code. If you change it, old callers keep the old value until rebuilt.

<details>
<summary>Deeper answer</summary>

In a library used by other teams, an overload is often safer than a default value.

</details>

**Follow-ups:**
- Does the same apply to `const`?

### Q6. When would you use `dynamic`?

**Say this first:** Rarely. It helps with COM calls, some interop and loose JSON. I prefer a typed class.

<details>
<summary>Deeper answer</summary>

`dynamic` skips compile-time checks. A spelling mistake fails only when that line runs. In MVC 5, `ViewBag` is dynamic, which is why view models are safer.

</details>

**Follow-ups:**
- How is `dynamic` different from `var`?

### Q7. What is an exception filter, and why is it better than catch and rethrow?

**Say this first:** `when` checks a condition before the catch runs. If it is false, the exception keeps going and the stack is untouched.

<details>
<summary>Deeper answer</summary>

Without it, you catch, test, and `throw;`. That works, but it is longer and easy to get wrong. `throw ex;` loses the original stack trace.

</details>

**Follow-ups:**
- What is the difference between `throw` and `throw ex`?

## Common mistakes

- Saying `var` is dynamic typing. The type is fixed at compile time.
- Saying LINQ runs when the query is written.
- Using `async void` outside event handlers.
- Saying generics exist only for collections. Methods, interfaces and classes use them.
- Mixing up `?.` and `??`. The first stops on null. The second gives a fallback.

## Remember this

- 2: generics. 3: LINQ.
- 4: `dynamic` and optional arguments.
- 5: `async` and `await`.
- 6: `?.`, `nameof`, interpolation.
