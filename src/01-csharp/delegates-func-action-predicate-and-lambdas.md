# Delegates, Func, Action, Predicate and lambdas

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

You write a method that retries a failed HTTP call three times. Next week you need the same retry for a SQL call, and then for a file upload. The retry logic is the same. Only "the work to try" is different.

You need a way to pass **a piece of code** into a method, like you pass a number or a string. In C#, that is a **delegate**. `Func`, `Action` and `Predicate` are ready-made delegates. A **lambda** like `x => x * 2` is the short way to write the code you pass. You use them every day in LINQ, events, callbacks and ASP.NET Core setup.

## The idea in plain words

Think of a **visiting card** with a phone number.

- The card does not do the work. It tells you **who to call** when you need the work done.
- You can give the card to someone else. They call the number later.
- The card says what kind of call it is, like "plumber, takes an address, gives a price". That is the **signature**: the parameter types and the return type.

A **delegate** is a type that holds a reference to a method with a matching signature. You can store it, pass it and call it later. A **lambda** is a short way to write a small method right where you need it.

## How it works

1. You declare a delegate type: `public delegate decimal PriceRule(decimal amount);`. This is a new type, like a class.
2. You create a delegate from any method with the same parameters and return type. That method can be static or an instance method.
3. You call the delegate like a method: `rule(500m)`. The call goes to the method it holds.
4. In real code, you rarely declare your own type. .NET has generic ones:
   - **`Func<T1, ..., TResult>`** takes 0 to 16 inputs and returns a value. The last type is the return type.
   - **`Action<T1, ...>`** takes 0 to 16 inputs and returns nothing (`void`).
   - **`Predicate<T>`** takes one input and returns `bool`. `List<T>.Find` and `RemoveAll` use it.
5. A delegate can hold **several methods**. This is a **multicast delegate**. `+=` adds a method and `-=` removes one. Calling it runs them all, in order.
6. A **lambda** is written `(parameters) => body`. The compiler turns it into a method, and then into a delegate.
7. A lambda can use local variables from the method around it. This is a **closure**. The compiler moves those variables into a hidden object on the heap, so they live as long as the lambda.

```mermaid
flowchart LR
    L["Lambda: o => o.Total > 1000"] --> C[Compiler makes a hidden method]
    C --> D["Delegate: Func of Order, bool"]
    D -->|passed to| W["Where(...)"]
    W -->|calls it for each order| R[Filtered orders]
```

## Code you would write at work

**Func, Action and Predicate.** Works on .NET Framework 3.5 and later:

```csharp
Func<decimal, decimal> addGst = amount => amount * 1.18m;          // one input, returns a value
Func<int, int, int> add = (a, b) => a + b;                         // two inputs
Action<string> log = message => Console.WriteLine($"[LOG] {message}"); // returns nothing
Predicate<Order> isLarge = o => o.Total > 10000m;                  // returns bool

decimal withTax = addGst(1000m);        // 1180.00
log("Order saved");
List<Order> large = orders.FindAll(isLarge);   // List<T>.FindAll takes a Predicate<T>
```

**A retry helper that takes the work as a Func.** C# 6 exception filters work on .NET Framework 4.6.1:

```csharp
public static async Task<T> RetryAsync<T>(Func<Task<T>> work, int attempts = 3)
{
    for (int i = 1; ; i++)
    {
        try
        {
            return await work();                    // run the code the caller passed in
        }
        catch (HttpRequestException) when (i < attempts) // retry only if tries are left
        {
            await Task.Delay(TimeSpan.FromSeconds(i));    // wait a bit longer each time
        }
    }
}

// The same helper works for any work that returns a Task<T>.
var rates = await RetryAsync(() => _http.GetStringAsync("https://api.example.com/rates"));
```

**A strategy picked at run time.** A dictionary of delegates replaces a long `switch`:

```csharp
private static readonly Dictionary<string, Func<decimal, decimal>> Discounts =
    new Dictionary<string, Func<decimal, decimal>>
    {
        ["NONE"] = amount => amount,
        ["FESTIVE10"] = amount => amount * 0.90m,
        ["FLAT200"] = amount => Math.Max(0, amount - 200m)
    };

public decimal Apply(string code, decimal amount) =>
    Discounts.TryGetValue(code, out var rule) ? rule(amount) : amount;
```

**Func vs Expression with Entity Framework.** This decides if the filter runs in SQL Server or in C#:

```csharp
Expression<Func<Order, bool>> bigInSql = o => o.Total > 10000m; // a data tree EF can read
Func<Order, bool> bigInMemory = o => o.Total > 10000m;          // compiled code EF cannot read

var a = db.Orders.Where(bigInSql).ToList();    // WHERE Total > 10000 runs in SQL Server
var b = db.Orders.Where(bigInMemory).ToList(); // loads ALL orders, then filters in C#
```

**Newer lambda features** (C# 10 and later, .NET 6 and later):

```csharp
var square = (int x) => x * x;              // C# 10: the compiler infers Func<int, int>
var greet = static (string name) => $"Hi {name}"; // C# 9: static lambda cannot capture variables
var addOne = (int a, int b = 1) => a + b;   // C# 12: default parameter values in lambdas
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| C# 1 (.NET Framework 1.0) | Custom delegate types only, created with `new MyDelegate(MyMethod)`. | "In the first version you declared every delegate type yourself." |
| C# 2 (.NET Framework 2.0) | Anonymous methods: `delegate (int x) { return x * 2; }`. Generic `Predicate<T>` and `Action<T>`. | "Anonymous methods came before lambdas." |
| C# 3 (.NET Framework 3.5) | Lambdas, `Func<>`, more `Action<>` types, expression trees and LINQ. | "Lambdas came with LINQ in .NET 3.5." |
| C# 5 (.NET Framework 4.5) | A `foreach` loop variable is new on each pass, so closures capture each value. A `for` loop variable is still shared. | "The foreach closure bug was fixed in C# 5. The for loop still shares one variable." |
| C# 7 (Visual Studio 2017, also on .NET Framework 4.6.1) | **Local functions**: a named method inside a method. | "I use a local function for recursion or iterator helpers." |
| C# 9 and 10 (.NET 5 and .NET 6) | Static lambdas, discard parameters `(_, _) => ...`, natural type for lambdas, lambda attributes. | "Since C# 10, `var f = (int x) => x * 2;` works." |
| C# 12 (.NET 8 and later) | Default parameter values and `params` in lambdas. | "Lambdas can now have default values." |
| .NET Core and .NET 5 and later | `BeginInvoke` and `EndInvoke` on delegates throw `PlatformNotSupportedException`. | "In .NET Core, use `Task.Run` instead of `BeginInvoke`." |

## Interview questions

### Q1. What is a delegate?

**Say this first:** A delegate is a type-safe reference to a method. It holds a method with a fixed signature, and you can pass it around and call it later. Callbacks, events and LINQ all use delegates.

<details>
<summary>Deeper answer</summary>

"Type-safe" means the compiler checks that the method's parameters and return type match the delegate. That is the main difference from a raw function pointer in C.

Every delegate type is a class that inherits from `System.MulticastDelegate`. A delegate object stores the method and, for instance methods, the object to call it on. Delegates cannot change after they are made. `+=` creates a new delegate with one more method in its list.

</details>

**Follow-ups:**
- What is the difference between a delegate and an event?
- Can a delegate point to a static method? (yes)

**Avoid saying:** "A delegate is a pointer to memory." It is a type-checked object.

### Q2. What is the difference between Func, Action and Predicate?

**Say this first:** `Func` returns a value, and its last type parameter is the return type. `Action` returns nothing. `Predicate<T>` takes one value and returns `bool`. All three are built-in generic delegates.

<details>
<summary>Deeper answer</summary>

- `Func<int, string>`: takes an `int`, returns a `string`.
- `Action<int, string>`: takes an `int` and a `string`, returns nothing.
- `Predicate<Order>`: takes an `Order`, returns `bool`. Same shape as `Func<Order, bool>`, but a different type.

LINQ methods like `Where` use `Func<T, bool>`. Older `List<T>` methods like `Find`, `FindAll`, `Exists` and `RemoveAll` use `Predicate<T>`. You cannot assign a `Func<T, bool>` variable to a `Predicate<T>` variable. But one lambda can be passed to either.

</details>

**Follow-ups:**
- How many parameters can `Func` take? (up to 16 inputs)
- Why would you declare your own delegate type today? (for a clear name, or for `ref` and `out` parameters)

**Avoid saying:** "Predicate is the same type as `Func<T, bool>`." Same shape, different types.

### Q3. What is a multicast delegate?

**Say this first:** A delegate that holds more than one method. You add methods with `+=` and remove them with `-=`. When you call it, every method runs in the order it was added. Events are built on this.

<details>
<summary>Deeper answer</summary>

Two details interviewers like:

- If the methods return a value, you get **only the last one's** result.
- If one method throws, the rest **do not run**.

To get every result, or to keep going after an error, loop over `GetInvocationList()`:

```csharp
Func<int> all = () => 1;
all += () => 2;
Console.WriteLine(all());   // 2: only the last result

foreach (Func<int> f in all.GetInvocationList())
{
    try { Console.WriteLine(f()); }   // 1, then 2
    catch (Exception ex) { Log(ex); } // one failure does not stop the others
}
```

</details>

**Follow-ups:**
- What does `-=` remove if the same method was added twice? (the last one added)
- Why are delegates immutable?

**Avoid saying:** "A multicast delegate returns a list of results." It returns the last one.

### Q4. What is the difference between a lambda, an anonymous method and a local function?

**Say this first:** An anonymous method is the C# 2 syntax: `delegate (int x) { return x * 2; }`. A lambda is the shorter C# 3 syntax: `x => x * 2`. A local function is a named method inside another method, from C# 7.

<details>
<summary>Deeper answer</summary>

- **Lambda:** short, can become a delegate or an expression tree. This is the normal choice.
- **Anonymous method:** can only become a delegate. You can leave out the parameter list completely, which lambdas cannot. You see it only in old code.
- **Local function:** has a name, so it can call itself (recursion) and use `yield return`. If it is not turned into a delegate, it does not need a heap object for its captured variables. So it can be a bit faster.

```csharp
int Factorial(int n) => n <= 1 ? 1 : n * Factorial(n - 1); // local function, recursive
```

</details>

**Follow-ups:**
- When would you prefer a local function over a lambda?
- What is an expression lambda vs a statement lambda? (one expression vs a block in braces)

**Avoid saying:** "Lambdas are faster than methods." They become normal methods. Captured variables can even add a heap object.

### Q5. What is a closure? What does this code print?

**Say this first:** A closure is a lambda that uses a variable from outside it. The lambda captures the **variable itself**, not a copy of its value. So if the variable changes later, the lambda sees the new value.

<details>
<summary>Deeper answer</summary>

```csharp
var actions = new List<Action>();
for (int i = 0; i < 3; i++)
{
    actions.Add(() => Console.Write(i + " "));
}
foreach (var a in actions) a();   // prints: 3 3 3
```

There is only one `i`. All three lambdas share it. When they run, the loop has ended and `i` is 3.

Fix: copy it into a new variable inside the loop.

```csharp
for (int i = 0; i < 3; i++)
{
    int copy = i;                          // a new variable on each pass
    actions.Add(() => Console.Write(copy + " "));
}
// prints: 0 1 2
```

With `foreach`, C# 5 and later make a new loop variable on each pass. So `foreach` prints `0 1 2` without the copy.

</details>

**Follow-ups:**
- Where does a captured variable live? (in a hidden class on the heap)
- Can a closure cause a memory leak? (yes, if a long-lived delegate captures a big object)

**Avoid saying:** "Lambdas copy the value when they are created." They capture the variable.

### Q6. What is the difference between Func&lt;T, bool&gt; and Expression&lt;Func&lt;T, bool&gt;&gt;?

**Say this first:** A `Func` is compiled code that runs in .NET. An `Expression<Func<...>>` is a data tree that describes the code. Entity Framework reads the tree and turns it into SQL. So `IQueryable` methods take expressions.

<details>
<summary>Deeper answer</summary>

If you pass a `Func` to `Where` on a `DbSet`, C# picks `Enumerable.Where`, not `Queryable.Where`. EF then loads every row from SQL Server, and the filter runs in memory. That is a common performance bug.

An expression can be compiled into a `Func` with `.Compile()`. A `Func` cannot be turned back into an expression.

Only expression lambdas can become expression trees. A lambda with a block body in braces cannot.

</details>

**Follow-ups:**
- How do you build a dynamic filter for EF? (combine expressions, or chain `Where` calls)
- What is the difference between `IEnumerable` and `IQueryable`?

**Avoid saying:** "They are the same, Expression is just a wrapper." One runs in C#, the other can be translated to SQL.

### Q7. When would you use a delegate instead of an interface?

**Say this first:** I use a delegate when the caller passes one small piece of behaviour, like a filter or a callback. I use an interface when the behaviour has several methods, needs state, or should be registered in DI.

<details>
<summary>Deeper answer</summary>

A delegate is light: one lambda, no new class. An interface gives a clear name, can hold many methods, is easy to mock, and fits DI. Example: a sort key is a `Func<T, TKey>`. A payment gateway is an `IPaymentGateway`.

</details>

**Follow-ups:**
- How would you unit test code that takes a `Func`? (pass a fake lambda)

**Avoid saying:** "Delegates are old, always use interfaces." Both are normal, for different needs.

### Q8. What is the difference between a delegate and an event?

**Say this first:** An event is a delegate with protection. Outside the class, code can only add or remove handlers with `+=` and `-=`. Only the class that owns the event can raise it or clear it.

<details>
<summary>Deeper answer</summary>

With a public delegate field, any outside code could call `field = null` and remove every handler. It could also call the delegate and fake the event. The `event` keyword stops both. See the page [Events](events.md) for more.

</details>

**Follow-ups:**
- What is `EventHandler<TEventArgs>`?

**Avoid saying:** "Events and delegates are unrelated." An event is built on a delegate.

### Q9. Can you call a delegate asynchronously with BeginInvoke?

**Say this first:** On .NET Framework, yes, but it is an old pattern. On .NET Core and .NET 5 and later, `BeginInvoke` throws `PlatformNotSupportedException`. Today we use `Task.Run` and `async` and `await`.

<details>
<summary>Deeper answer</summary>

`BeginInvoke` and `EndInvoke` are part of the old **APM** pattern (Asynchronous Programming Model). It used `IAsyncResult` and callbacks. If you move .NET Framework code to .NET Core, search for `BeginInvoke` on delegates. Replace it with `Task.Run(() => work())`.

</details>

**Follow-ups:**
- What is the difference between APM, EAP and TAP? (old callback pattern, event pattern, Task pattern)

**Avoid saying:** "BeginInvoke works the same in .NET Core." It throws there.

## Mistakes in real projects

1. **Loop variable captured in a `for` loop.** All callbacks see the last value. Fix: copy the variable inside the loop.
2. **Passing a `Func` to `Where` on a `DbSet`.** The whole table is loaded into memory. Fix: use an `Expression<Func<T, bool>>` or write the lambda inline in `Where`.
3. **Expecting all results from a multicast delegate.** You only get the last one. Fix: loop over `GetInvocationList()`.
4. **A long-lived delegate capturing a big object.** For example, a static cache of lambdas holding a `DbContext`. The object never gets freed. Fix: capture only what you need, or use a `static` lambda.
5. **`BeginInvoke` left in code moved to .NET Core.** It throws at run time. Fix: use `Task.Run`.

## Compare with

| | `Func<..., TResult>` | `Action<...>` | `Predicate<T>` | Custom delegate |
| --- | --- | --- | --- | --- |
| Returns | A value | Nothing | `bool` | Whatever you declare |
| Inputs | 0 to 16 | 0 to 16 | Exactly 1 | Any, including `ref` and `out` |
| Used by | LINQ, retry helpers, factories | Callbacks, logging | `List<T>.Find`, `RemoveAll` | Events in old code, special signatures |
| Typical lambda | `x => x * 2` | `x => Console.WriteLine(x)` | `o => o.IsPaid` | Same lambdas |

## Where I used this

- Did you write a helper that takes a `Func` or `Action`, like retry, logging or timing?
- Did you replace a long `switch` with a dictionary of delegates or a strategy class?
- Did you ever hit the `Func` vs `Expression` bug with Entity Framework? How did you find it?
- Did you fix a closure or loop variable bug?

## Remember this

- Delegate = type-safe reference to a method. Lambda = short way to write that method.
- `Func` returns a value (last type is the result). `Action` returns nothing. `Predicate<T>` returns `bool`.
- Multicast: all handlers run in order; you get only the last return value; one exception stops the rest.
- Closures capture the variable, not the value. `for` loops share one variable.
- `Expression<Func<>>` can become SQL. `Func<>` runs in memory.
