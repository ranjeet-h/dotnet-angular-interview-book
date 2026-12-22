# C# output questions 3: async, exceptions and LINQ

> Type: C · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

These puzzles test the order in which code runs. That order is not always top to bottom. `finally` blocks, exception filters, LINQ queries and `await` all run code at times you may not expect. Write your answer first, then open it.

Each program uses top-level statements, so it runs as `Program.cs` in .NET 6 or later. The `await` at the top level works because the compiler makes `Main` async. On .NET Framework 4.6.1, use `static async Task Main()`, which needs C# 7.1 or later. Also add `using System;`, `using System.Linq;`, `using System.Collections.Generic;` and `using System.Threading.Tasks;`.

## Puzzle 1: return inside try, change inside finally

What does this print?

## The code

```csharp
Console.WriteLine(GetNumber());
Console.WriteLine(GetList().Count);

static int GetNumber()
{
    int x = 1;
    try
    {
        return x;
    }
    finally
    {
        x = 2;
        Console.WriteLine("finally runs");
    }
}

static List<int> GetList()
{
    var list = new List<int> { 1 };
    try
    {
        return list;
    }
    finally
    {
        list.Add(2);
    }
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
finally runs
1
2
```

</details>

## Step by step

1. `GetNumber` reaches `return x;`. At this moment, C# reads `x` and saves the value `1` as the return value.
2. Before the method really returns, the `finally` block runs. It sets `x = 2` and prints `finally runs`.
3. The saved return value is still `1`. Changing `x` does not change it. So the caller prints `1`.
4. `GetList` reaches `return list;`. It saves the return value, which is a **reference** to the list.
5. `finally` adds `2` to that same list object. The saved reference still points to it.
6. The caller gets a list with two items. It prints `2`.

## What it tests

That `finally` always runs, even after `return`. It also tests that the return value is saved before `finally` runs. For a value type, that is a copy. For a reference type, it is a reference to the same object.

## Why people get it wrong

Some people think `return` skips `finally`. Others think `finally` changes the returned number. Both are wrong. The value is fixed first, then `finally` runs.

## Remember this

- `finally` runs after `return`, but it cannot change a returned value type.
- It can still change an object that a returned reference points to.
- You cannot write `return` inside `finally`. That is a compile error.

## Puzzle 2: exception filter vs finally

What does this print?

## The code

```csharp
try
{
    try
    {
        throw new InvalidOperationException("boom");
    }
    finally
    {
        Console.WriteLine("inner finally");
    }
}
catch (Exception e) when (Log(e))
{
    Console.WriteLine("outer catch");
}

static bool Log(Exception e)
{
    Console.WriteLine("filter: " + e.Message);
    return true;
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
filter: boom
inner finally
outer catch
```

</details>

## Step by step

1. The inner `try` throws. It has no `catch`, so the runtime looks outward for a handler.
2. .NET handles exceptions in **two passes**. In the first pass, it only searches for a `catch` that will handle the exception. It runs `when` filters during this search.
3. The outer `catch` has a filter: `when (Log(e))`. The runtime runs `Log` now, before any `finally`. It prints `filter: boom` and returns `true`.
4. Now the runtime knows who will handle it. In the second pass, it **unwinds** the stack: it leaves each inner block and runs its `finally`. It prints `inner finally`.
5. Last, the outer `catch` body runs. It prints `outer catch`.

## What it tests

Exception filters (`catch ... when`, from C# 6) and the two-pass way .NET handles exceptions. Senior interviewers like this one.

## Why people get it wrong

People expect `inner finally` first, because the `finally` is "closer" to the throw. That is true for the `catch` body. But a filter runs during the search, before any `finally`.

## Remember this

- Filters run first, then inner `finally` blocks, then the `catch` body.
- A filter that returns `false` does not catch. The exception moves on, and the stack is not unwound yet.
- Logging in a filter that returns `false` is a known trick. You log the exception with its full stack, without catching it.

## Puzzle 3: LINQ runs late

What does this print?

## The code

```csharp
var numbers = new List<int> { 1, 2, 3 };
var query = numbers.Where(n => n > 1);
var snapshot = numbers.Where(n => n > 1).ToList();

numbers.Add(4);

Console.WriteLine(string.Join(",", query));
Console.WriteLine(string.Join(",", snapshot));

numbers.Add(5);
Console.WriteLine(query.Count());
```

## The answer

<details>
<summary>Show the answer</summary>

```text
2,3,4
2,3
4
```

</details>

## Step by step

1. `numbers.Where(...)` does not filter anything yet. It only builds a query that remembers "filter `numbers` by `n > 1`". This is called **deferred execution**.
2. `.ToList()` runs the query at once. `snapshot` holds `2, 3`, a fixed copy.
3. `numbers.Add(4)` changes the source list.
4. `string.Join` walks through `query`. Only now does the filter run, on the list as it is today: `1, 2, 3, 4`. It prints `2,3,4`.
5. `snapshot` was filled before the `4` was added. It prints `2,3`.
6. After adding `5`, `query.Count()` runs the filter again, on `1, 2, 3, 4, 5`. Four numbers are greater than 1. It prints `4`.

## What it tests

Deferred execution in LINQ, and how `ToList()` or `ToArray()` force the query to run at once.

## Why people get it wrong

People think `var query = ...Where(...)` holds the results. It holds only the recipe. The results come each time you walk through it.

## Remember this

- `Where`, `Select`, `OrderBy` and most other operators are deferred.
- `ToList`, `ToArray`, `Count`, `First`, `Sum` and `foreach` run the query.
- With EF, each run of a deferred query sends SQL to SQL Server again.

## Puzzle 4: how many times does Select run?

What does this print?

## The code

```csharp
int calls = 0;
var query = new[] { 1, 2, 3 }.Select(n =>
{
    calls++;
    return n * 10;
});

Console.WriteLine(calls);

var first = query.First();
Console.WriteLine($"{first} {calls}");

var all = query.ToList();
Console.WriteLine($"{all.Count} {calls}");

var again = query.ToList();
Console.WriteLine($"{again.Count} {calls}");
```

## The answer

<details>
<summary>Show the answer</summary>

```text
0
10 1
3 4
3 7
```

</details>

## Step by step

1. Creating the query runs nothing. `calls` is `0`.
2. `First()` needs only one item. It runs the lambda once, for `1`, and stops. `first` is `10`, and `calls` is `1`.
3. `ToList()` runs the whole query again from the start. The lambda runs 3 more times. `calls` is now `4`.
4. The second `ToList()` runs it all again. 3 more calls. `calls` is now `7`.

## What it tests

That a deferred query runs again every time you use it. Any side effect inside the lambda, like a counter, a log line or a database call, repeats too.

## Why people get it wrong

People think the query is run once and then cached. LINQ to Objects never caches results. Each `First`, `ToList` or `foreach` starts over.

## Remember this

- Each use of a deferred query runs it again, with all its side effects.
- If you need the results more than once, call `ToList()` once and reuse the list.
- Keep lambdas inside `Select` and `Where` free of side effects.

## Puzzle 5: lambdas inside loops

What does this print?

## The code

```csharp
var actions = new List<Action>();
for (int i = 0; i < 3; i++)
{
    actions.Add(() => Console.Write(i + " "));
}
foreach (var action in actions) action();
Console.WriteLine();

actions.Clear();
foreach (var j in new[] { 0, 1, 2 })
{
    actions.Add(() => Console.Write(j + " "));
}
foreach (var action in actions) action();
Console.WriteLine();
```

## The answer

<details>
<summary>Show the answer</summary>

```text
3 3 3
0 1 2
```

</details>

## Step by step

1. A lambda **captures** a variable, not its value. It keeps a link to the variable itself. This is called a **closure**.
2. A `for` loop has only one `i` for the whole loop. All three lambdas capture that same `i`.
3. The lambdas run after the loop ends. By then, `i` is `3`, because the loop stops when `i < 3` is false. So each prints `3`.
4. A `foreach` loop gets a **new** `j` on every pass, since C# 5. Each lambda captures its own `j`.
5. So the second loop prints `0 1 2`.

## What it tests

Closures, and the C# 5 change to `foreach`. Before C# 5 (Visual Studio 2010 and older), the second loop also printed the last value for every lambda.

## Why people get it wrong

People think a lambda copies the value when it is created. It does not. It reads the variable when it runs. And many people do not know that `for` and `foreach` behave differently here.

## Remember this

- Lambdas capture variables, not values.
- `for` shares one loop variable. `foreach` gets a fresh one each pass, since C# 5.
- In a `for` loop, copy first: `int copy = i;` and capture `copy`.

## Puzzle 6: the order of async code

What does this print?

## The code

```csharp
Console.WriteLine("1");
Task task = DoWorkAsync();
Console.WriteLine("3");
await task;
Console.WriteLine("5");

static async Task DoWorkAsync()
{
    Console.WriteLine("2");
    await Task.Delay(100);
    Console.WriteLine("4");
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
1
2
3
4
5
```

</details>

## Step by step

1. It prints `1`.
2. `DoWorkAsync()` is called. An async method runs **synchronously**, on the same thread, until it reaches its first `await` on a task that is not finished. It prints `2`.
3. `Task.Delay(100)` is not finished. So `DoWorkAsync` pauses and returns an unfinished `Task` to the caller.
4. The caller has not awaited yet. It prints `3`.
5. `await task` pauses the caller until `DoWorkAsync` is done.
6. After 100 ms, `DoWorkAsync` continues. It prints `4`, and its task completes.
7. The caller continues after its `await`. It prints `5`.

## What it tests

That calling an async method starts it at once, and that `await` is where the method can pause. It also tests that you can start a task now and await it later.

## Why people get it wrong

People think an async method runs on a new thread, so `3` might print before `2`. It does not. The part before the first `await` runs on the caller's thread. `async` alone never creates a thread.

## Remember this

- An async method runs on the caller's thread until the first `await` of an unfinished task.
- Calling an async method starts it. `await` waits for it.
- Start several tasks first, then await them, to run them at the same time.

## Puzzle 7: where does an async exception go?

What does this print?

## The code

```csharp
Task task = FailAsync();
Console.WriteLine("after the call");

try
{
    await task;
}
catch (InvalidOperationException e)
{
    Console.WriteLine("caught: " + e.Message);
}

try
{
    Task direct = FailNow();
    Console.WriteLine("never printed");
}
catch (InvalidOperationException e)
{
    Console.WriteLine("thrown at once: " + e.Message);
}

static async Task FailAsync()
{
    Console.WriteLine("inside FailAsync");
    throw new InvalidOperationException("bad");
}

static Task FailNow()
{
    throw new InvalidOperationException("bad");
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
inside FailAsync
after the call
caught: bad
thrown at once: bad
```

</details>

## Step by step

1. `FailAsync()` runs. It prints `inside FailAsync` and then throws.
2. Because the method is `async`, the exception does not fly out of the call. The compiler catches it and stores it in the returned `Task`. The task is now **faulted**.
3. So the call returns normally, and it prints `after the call`.
4. `await task` sees the faulted task and throws the stored exception again. The `catch` prints `caught: bad`.
5. `FailNow()` is not `async`. It is a normal method that returns a `Task`. Its `throw` goes straight to the caller, during the call.
6. So `never printed` is skipped, and the `catch` prints `thrown at once: bad`.

The compiler gives warning CS1998 for `FailAsync`, because it is `async` but has no `await`. The code still runs as shown.

## What it tests

How async methods store exceptions in the task. It also tests the difference between an `async` method and a normal method that returns `Task`.

## Why people get it wrong

People expect the exception at the call line, as with normal code. With `async`, you only see it when you `await` the task. If nobody awaits it, nobody sees the exception.

## Remember this

- An `async` method puts its exceptions in the returned `Task`. You see them at `await`.
- A non-async method that returns `Task` throws at the call itself.
- Always `await` your tasks. A task that is never awaited hides its errors.

## Puzzle 8: Task.WhenAll with two failures

What does this print?

## The code

```csharp
Task all = Task.WhenAll(
    FailAfterAsync(50, "first"),
    FailAfterAsync(200, "second"));

try
{
    await all;
}
catch (Exception e)
{
    Console.WriteLine(e.GetType().Name + ": " + e.Message);
    Console.WriteLine(all.Exception!.InnerExceptions.Count);
}

static async Task FailAfterAsync(int ms, string message)
{
    await Task.Delay(ms);
    throw new InvalidOperationException(message);
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
InvalidOperationException: first
2
```

</details>

## Step by step

1. Both tasks start at once. The first fails after 50 ms. The second fails after 200 ms.
2. `Task.WhenAll` waits for **all** tasks to finish, even after one has failed. So it waits the full 200 ms.
3. Both failed. `WhenAll` puts both exceptions inside its task, in an `AggregateException`.
4. `await` throws only the **first** inner exception, not the `AggregateException`. So the catch sees `InvalidOperationException: first`.
5. `all.Exception` is the `AggregateException`. Its `InnerExceptions` holds both errors. It prints `2`.

## What it tests

How `await` unwraps an `AggregateException`, and that `WhenAll` does not stop at the first failure.

## Why people get it wrong

People expect the catch to receive an `AggregateException`, as with `task.Wait()` or `task.Result`. `await` unwraps it and gives you one exception. The other errors are still there, but only on the task.

## Remember this

- `await Task.WhenAll(...)` throws one exception. Read `task.Exception.InnerExceptions` for all of them.
- `.Wait()` and `.Result` throw `AggregateException`. `await` throws the inner exception.
- `WhenAll` waits for every task. It does not cancel the others when one fails.
