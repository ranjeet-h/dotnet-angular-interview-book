# Loops, break and continue

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A developer loops over a list of orders and removes the cancelled ones inside the loop. The app crashes with "Collection was modified". Another developer creates button click handlers inside a `for` loop. Every button shows the same number.

Loops look like the easiest part of C#. But they hide real bugs, and interviewers know it. They ask about `break` versus `continue`, `for` versus `foreach`, and what happens when you change a list while looping over it.

## The idea in plain words

Think of a dabbawala on a delivery route with ten offices.

- He visits the offices one by one. This is a **loop**.
- At one office, the person is on leave. He skips that office and goes to the next one. This is **`continue`**.
- At the fifth office, his bag is empty. He stops the route and goes home. This is **`break`**.

A **loop** runs the same block of code many times. **`break`** stops the loop completely. **`continue`** skips the rest of the current round and moves to the next one.

## How it works

C# has four loops:

1. **`for`** runs while a condition is true, with a counter. Use it when you need the index, or when you loop a fixed number of times.
2. **`foreach`** runs once for each item in a collection. Use it to read every item. You cannot change the loop variable itself.
3. **`while`** checks the condition first, then runs the body. If the condition is false at the start, the body never runs.
4. **`do ... while`** runs the body first, then checks the condition. The body always runs at least once.

Four keywords change the flow inside a loop:

- **`break`** leaves the nearest loop, or the nearest `switch`.
- **`continue`** jumps to the next round of the nearest loop.
- **`return`** leaves the whole method, and so every loop in it.
- **`goto`** jumps to a label. It is legal but rarely used.

```mermaid
flowchart TD
    S[Start round] --> C{Condition true?}
    C -->|no| E[Loop ends]
    C -->|yes| B[Run body]
    B --> K{continue?}
    K -->|yes| S
    K -->|no| R{break?}
    R -->|yes| E
    R -->|no| S
```

## Code you would write at work

All four loops (any C# version):

```csharp
int[] marks = { 72, 45, 88, 30, 91 };

for (int i = 0; i < marks.Length; i++)       // need the index
    Console.WriteLine($"Student {i + 1}: {marks[i]}");

foreach (int mark in marks)                   // need only the value
    Console.WriteLine(mark);

int attempts = 0;
while (!TryConnect() && attempts < 3)        // may run zero times
    attempts++;

string input;
do
{
    input = Console.ReadLine();               // always ask at least once
} while (string.IsNullOrWhiteSpace(input));
```

`break` and `continue` in real code:

```csharp
foreach (var order in orders)
{
    if (order.Status == OrderStatus.Cancelled)
        continue;                 // skip this order, go to the next one

    if (processed >= batchSize)
        break;                    // stop the loop, the batch is full

    Process(order);
    processed++;
}
```

Removing items safely. Never remove from a `List<T>` inside its own `foreach`:

```csharp
// Option 1: loop backwards with for, so removing does not shift the items you still need
for (int i = orders.Count - 1; i >= 0; i--)
{
    if (orders[i].Status == OrderStatus.Cancelled)
        orders.RemoveAt(i);
}

// Option 2: one call, clear and fast (.NET Framework 2.0 and later)
orders.RemoveAll(o => o.Status == OrderStatus.Cancelled);
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| C# 1 to 4 (.NET Framework 1.0 to 4.0) | All four loops exist. A lambda inside `foreach` captured one shared loop variable. So all lambdas saw the last item. | "In very old C#, `foreach` with lambdas had a capture bug." |
| C# 5 (.NET Framework 4.5, Visual Studio 2012) | `foreach` creates a fresh variable for each round. Lambdas now see the right item. `for` did **not** change. | "Since C# 5, `foreach` is safe with lambdas. A `for` loop still shares one counter." |
| C# 8 (.NET Core 3.0) | `await foreach` loops over `IAsyncEnumerable<T>`, which gives items one by one as they arrive. | "We use `await foreach` to stream rows without loading all of them." |
| .NET Core 3.0 and later | `Dictionary<TKey, TValue>.Remove` no longer breaks a running `foreach`. Adding an item still throws. | "On .NET Framework, removing from a dictionary inside `foreach` throws. On .NET Core 3.0 and later it is allowed." |
| .NET 9 and later | LINQ has `Index()`, which gives each item with its position: `foreach (var (i, item) in list.Index())`. | "On older versions, I use a `for` loop or `Select((item, i) => ...)`." |
| .NET 10 | No change to loop rules. | "Loops work the same as before." |
| .NET 11 and later (C# 15) | **Labeled `break` and `continue`**: `outer: for (...)` then `break outer;` or `continue outer;`. | "C# 15 can leave two loops at once. On older versions, I use a method and `return`." |

## Interview questions

### Q1. What is the difference between break and continue?

**Say this first:** `break` stops the loop completely and runs the code after the loop. `continue` stops only the current round and jumps to the next one. Both act on the nearest loop only.

<details>
<summary>Deeper answer</summary>

```csharp
for (int i = 1; i <= 5; i++)
{
    if (i == 2) continue;   // skip 2
    if (i == 4) break;      // stop at 4
    Console.Write(i + " ");
}
// Output: 1 3
```

In a `for` loop, `continue` still runs the update part, `i++`. In a `while` loop, `continue` jumps straight to the condition. So if your counter update is at the bottom of a `while` body, `continue` skips it. That can make an endless loop.

</details>

**Follow-ups:**
- What does `break` do inside a `switch` that is inside a loop? (It leaves only the `switch`.)
- Can you use `continue` in a `switch`? (Only if the `switch` is inside a loop. It continues the loop.)

**Avoid saying:** "`break` exits the method." That is `return`.

### Q2. How do you break out of two nested loops?

**Say this first:** Before C# 15, C# has no labeled `break`, so `break` leaves only the inner loop. The cleanest way is to move the loops into a method and use `return`. Other options are a `bool` flag, or `goto`. C# 15 adds `break outer;`.

<details>
<summary>Deeper answer</summary>

```csharp
// Best: a method with return
private (int Row, int Col)? FindSeat(bool[,] booked)
{
    for (int r = 0; r < booked.GetLength(0); r++)
        for (int c = 0; c < booked.GetLength(1); c++)
            if (!booked[r, c])
                return (r, c);   // leaves both loops at once
    return null;
}

// Also valid: a flag
bool found = false;
for (int r = 0; r < rows && !found; r++)
    for (int c = 0; c < cols; c++)
        if (grid[r, c] == target) { found = true; break; }
```

`goto` works too, and it is one of the few fair uses of it. But many teams ban `goto` in code reviews, so I use a method.

</details>

**Follow-ups:**
- Does Java-style `break outer;` work in C#? (Yes, from C# 15 with .NET 11. Not on .NET 10 or older.)
- What does `return` inside a `foreach` do to the enumerator? (The `foreach` still disposes it, through a hidden `finally`.)

**Avoid saying:** "`break` exits all loops." It exits only the nearest one.

### Q3. What is the difference between for and foreach?

**Say this first:** `for` uses a counter, so I use it when I need the index or want to change the list. `foreach` reads each item in order, so I use it for normal reading. `foreach` works on any collection, even ones without an index, like `HashSet` or a LINQ query.

<details>
<summary>Deeper answer</summary>

| | `for` | `foreach` |
| --- | --- | --- |
| Needs an index | Yes | No |
| Works on | Arrays, lists, anything with an indexer | Anything with `GetEnumerator()` |
| Change the loop variable | Yes | No, it is read-only |
| Remove items | Yes, if you loop backwards | No, `List<T>` throws |
| Speed | Fast | About the same for arrays and lists |

`foreach` does not need `IEnumerable`. It needs only a public `GetEnumerator()` method. This is called **duck typing**. For arrays, the compiler turns `foreach` into a plain index loop, so there is no speed cost.

</details>

**Follow-ups:**
- What happens when you `foreach` over an EF query twice? (It runs the SQL query twice, because of deferred execution.)
- Is `List<T>.ForEach` the same as `foreach`? (No. It is a method with a lambda. You cannot `break` inside it.)

**Avoid saying:** "`foreach` is always slower." For arrays and `List<T>` the difference is tiny.

### Q4. What happens if you remove an item from a list inside foreach?

**Say this first:** It throws an `InvalidOperationException` that says "Collection was modified; enumeration operation may not execute". The list tracks a version number, and the enumerator checks it on every step. The fix is to loop backwards with `for`, use `RemoveAll`, or loop over a copy with `ToList()`.

<details>
<summary>Deeper answer</summary>

```csharp
var ids = new List<int> { 1, 2, 3, 4 };
foreach (var id in ids)
{
    if (id % 2 == 0)
        ids.Remove(id);   // InvalidOperationException on the next step
}

// Fixes
ids.RemoveAll(id => id % 2 == 0);                 // best for a list
foreach (var id in ids.ToList())                  // loop over a copy, change the original
    if (id % 2 == 0) ids.Remove(id);
```

Why loop backwards? When you remove item 2 going forwards, item 3 moves into slot 2. Then `i++` skips it. Going backwards, the items that move are ones you have already checked.

For `Dictionary`, the rule changed. On .NET Framework, `Remove` inside `foreach` throws. On .NET Core 3.0 and later, `Remove` is allowed, but `Add` still throws.

</details>

**Follow-ups:**
- How would you remove items in a multi-threaded case? (Use a concurrent collection, or a lock.)
- Why does `ToList()` fix it? (You loop over a copy, and change the original.)

**Avoid saying:** "It works fine if you remove only one item." It still throws when the loop takes its next step. It only "works" if you `break` straight after the remove.

### Q5. What does this print? `for (int i = 0; i < 3; i++) actions.Add(() => Console.Write(i));`

**Say this first:** It prints `333`. The lambdas capture the variable `i`, not its value at that moment. There is only one `i` for the whole `for` loop, and it ends at 3. A `foreach` loop would print `012`, because since C# 5 it makes a fresh variable each round.

<details>
<summary>Deeper answer</summary>

When a lambda uses a local variable from outside, it **captures** that variable. All the lambdas share it. They run later, after the loop has finished.

```csharp
var actions = new List<Action>();
for (int i = 0; i < 3; i++)
{
    int copy = i;                      // a new variable each round
    actions.Add(() => Console.Write(copy));
}
foreach (var a in actions) a();        // 012
```

Before C# 5, `foreach` had the same bug. That is why old code often has `var copy = item;` lines inside `foreach` loops.

</details>

**Follow-ups:**
- Where would you meet this bug in real code? (Starting tasks or timers in a loop, or adding event handlers.)
- Does the same thing happen in JavaScript? (Yes with `var`. `let` makes a fresh variable each round.)

**Avoid saying:** "It prints 012." Not for a `for` loop.

### Q6. When would you use do-while instead of while?

**Say this first:** When the body must run at least once. A `do ... while` loop runs the body first, then checks. A good example is asking the user for input until it is valid. A retry loop that always makes the first call is another example.

<details>
<summary>Deeper answer</summary>

```csharp
int attempt = 0;
bool success;
do
{
    attempt++;
    success = TrySendSms(phone);      // always try once
    if (!success) Thread.Sleep(1000 * attempt); // wait longer each time
} while (!success && attempt < 3);
```

In real projects, I use a library like Polly for retries instead of hand-written loops. Polly gives back-off, jitter and logging. But interviewers like this example, because it shows the "at least once" rule.

</details>

**Follow-ups:**
- How do you write an endless loop? (`while (true)` or `for (;;)`, with a `break` inside.)
- Why is `Thread.Sleep` bad in ASP.NET? (It blocks a thread. Use `await Task.Delay` in async code.)

**Avoid saying:** "`do while` is faster than `while`." Speed is the same. Only the order of the check differs.

### Q7. Why is calling the database inside a loop a problem?

**Say this first:** Each round sends one query to SQL Server. For 500 orders, you make 500 round trips, which is slow. This is called the **N+1 problem**. The fix is to load all the data in one query before the loop.

<details>
<summary>Deeper answer</summary>

```csharp
// Bad: one query per order
foreach (var order in orders)
    order.Customer = db.Customers.Find(order.CustomerId);

// Better: one query for all customers, then a fast in-memory lookup
var ids = orders.Select(o => o.CustomerId).Distinct().ToList();
var customers = db.Customers.Where(c => ids.Contains(c.Id))
                            .ToDictionary(c => c.Id);
foreach (var order in orders)
    order.Customer = customers[order.CustomerId];
```

In EF, you can also use `Include` to load related data in the same query. In plain ADO.NET, you can pass a list of IDs with a table-valued parameter.

</details>

**Follow-ups:**
- How would you find N+1 queries? (SQL Server Profiler, Extended Events, or EF logging.)
- Is there a limit on items in `Contains`? (SQL Server allows about 2,100 parameters per query. EF Core 8 and 9 send the list as one JSON parameter by default. EF Core 10 uses separate parameters again by default. Check the docs for your version.)

**Avoid saying:** "It is fine because SQL Server is fast." The network round trips are the cost, not the query.

## Mistakes in real projects

1. **Removing from a list inside `foreach`.** It throws at run time. Fix: use `RemoveAll`, or loop backwards with `for`.
2. **Lambdas that capture a `for` counter.** Every handler or task sees the last value. Fix: copy the counter into a new local inside the loop.
3. **`continue` in a `while` loop that skips the counter update.** The loop never ends. Fix: update the counter before any `continue`, or use a `for` loop.
4. **Database or API calls inside a loop.** The page takes seconds. Fix: load data in one query, then loop over it in memory.
5. **Deep nested loops with flags everywhere.** The code is hard to follow. Fix: move the inner part into a method and use `return`.

## Compare with

| | `for` | `foreach` | `while` | `do ... while` |
| --- | --- | --- | --- | --- |
| Best for | Index or fixed count | Reading every item | Unknown count, check first | Unknown count, run once first |
| Minimum runs | 0 | 0 | 0 | 1 |
| Can remove items | Yes, backwards | No | Yes, with care | Yes, with care |
| Typical use | Arrays, grids | Lists, query results | Reading a stream or queue | Input prompts, retries |

## Where I used this

- Did you ever see "Collection was modified" in your logs? What was the loop doing, and how did you fix it?
- Did you ever fix a slow page that called SQL Server inside a loop? How much faster was it after?
- Where in your code do you use `break` to stop early, for example when you find the first match?
- Did you ever hit the lambda capture bug with `for`, for example when starting tasks or timers?

## Remember this

- `break` leaves the loop. `continue` skips to the next round. `return` leaves the method.
- `do ... while` runs at least once. `while` can run zero times.
- Never remove from a `List<T>` inside its `foreach`. Use `RemoveAll` or a backward `for`.
- `for` loop lambdas share one counter. `foreach` makes a fresh variable since C# 5.
- No queries inside loops. Load once, then loop in memory.
