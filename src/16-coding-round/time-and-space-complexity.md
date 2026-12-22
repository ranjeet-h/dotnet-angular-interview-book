# Time and space complexity

> Type: A · Level: Basic · Asked in: backend, frontend, full stack · Checked on: 2026-12-22

## Why this exists

Your code works with 100 rows in testing. In production the table has 10 lakh rows and the request times out.

You need a way to predict this before it happens. Interviewers ask for it after almost every solution.

## The idea in plain words

Think of finding a name in a paper register. Reading every line takes longer as the register grows. Opening a sorted register in the middle is far faster.

**Time complexity** says how the work grows as the input grows. **Space complexity** says how the extra memory grows.

## How it works

1. Call the input size `n`.
2. Count how many times the main step runs as `n` grows.
3. Drop fixed numbers. `O(2n)` is written `O(n)`.
4. Keep only the biggest term. `O(n² + n)` is written `O(n²)`.
5. For space, count only the extra memory you create.

| Cost | Name | Example |
|---|---|---|
| O(1) | constant | read `array[5]` |
| O(log n) | logarithmic | binary search |
| O(n) | linear | one loop over a list |
| O(n log n) | linearithmic | a good sort |
| O(n²) | quadratic | two nested loops |
| O(2^n) | exponential | all subsets of a set |

The list goes from best to worst.

## Code you would write at work

```csharp
// O(n * m): for every order, Any() scans the whole customer list
var slow = orders.Where(o => customers.Any(c => c.Id == o.CustomerId)).ToList();

// O(n + m): build a set once, then each lookup is O(1) on average
var ids = new HashSet<int>(customers.Select(c => c.Id));
var fast = orders.Where(o => ids.Contains(o.CustomerId)).ToList();
```

The second version uses more memory to save time. That trade is common.

Cost of common .NET operations:

| Operation | Typical cost |
|---|---|
| `List<T>` read by index | O(1) |
| `List<T>.Add` | O(1) on average; O(n) when it must grow |
| `List<T>.Contains` | O(n) |
| `List<T>.Insert(0, x)` | O(n) |
| `Dictionary<K,V>` lookup | O(1) on average; O(n) in the worst case |
| `SortedDictionary<K,V>` lookup | O(log n) |
| `Array.Sort`, `List<T>.Sort` | O(n log n) on average |

## Version notes

| Version | How it works there | What to say in the interview |
|---|---|---|
| .NET Framework 4.x to .NET 10 and later | The growth rules of the main collections are the same | "Complexity does not depend on the runtime version." |
| .NET Core 3.0 and later | Many runtime paths became faster, but growth stays the same | "A newer runtime changes the constant, not the Big O." |

## Interview questions

### Q1. What is Big O?

**Say this first:** Big O describes how time or memory grows when input grows. It is an upper bound that ignores fixed numbers.

<details>
<summary>Deeper answer</summary>

It compares growth, not seconds. An O(n) method can be slower than an O(n²) method for a tiny input.

</details>

**Follow-ups:**
- What is the cost of your last solution?

**Avoid saying:** "It tells how many milliseconds the code takes."

### Q2. What is the difference between best, average and worst case?

**Say this first:** Best is the luckiest input, worst is the hardest input, and average is the typical one. In interviews, people usually mean worst or average.

<details>
<summary>Deeper answer</summary>

A dictionary lookup is O(1) on average. With many hash collisions it can become O(n).

</details>

**Follow-ups:**
- When does quicksort become O(n²)?

**Avoid saying:** "Dictionary is always O(1)."

### Q3. What is amortised O(1)?

**Say this first:** Most operations are cheap and a few are expensive. Spread over many calls, each one costs O(1).

<details>
<summary>Deeper answer</summary>

`List<T>.Add` sometimes creates a bigger array and copies all items. The capacity doubles, so this happens rarely.

</details>

**Follow-ups:**
- How can you avoid the resizing?

**Avoid saying:** "Add is always constant." One call can be O(n).

### Q4. What is the cost of recursion in memory?

**Say this first:** Each call adds a frame to the call stack. So a recursion of depth n uses O(n) space.

<details>
<summary>Deeper answer</summary>

Deep recursion can throw a stack overflow, which you cannot catch in .NET. A loop with your own `Stack<T>` avoids it.

</details>

**Follow-ups:**
- What is the depth for a balanced tree?

**Avoid saying:** "Recursion uses no extra memory because I created no list."

### Q5. How do you find the cost of two loops?

**Say this first:** Nested loops multiply, and loops one after another add. Two nested loops over n give O(n²).

<details>
<summary>Deeper answer</summary>

If the inner loop halves the range each time, the total is O(n log n). If two inputs differ, say O(n × m).

</details>

**Follow-ups:**
- What if the inner loop runs a fixed 10 times?

**Avoid saying:** "Two loops always mean O(n²)."

### Q6. Does LINQ change the cost?

**Say this first:** LINQ hides loops, so I still count them. `OrderBy` is O(n log n) and `Count()` may walk the whole sequence.

<details>
<summary>Deeper answer</summary>

Deferred queries run again each time you enumerate them. Call `ToList()` once if you use the result many times.

</details>

**Follow-ups:**
- What happens with `IQueryable` and a database?

**Avoid saying:** "LINQ is optimised, so cost does not matter."

## Mistakes in real projects

- `list.Contains` inside a loop. Fix: use a `HashSet<T>`.
- Calling the database inside a loop (the N+1 problem). Fix: load related data in one query.
- Sorting again inside every iteration. Fix: sort once before the loop.
- Joining strings with `+` in a large loop. Fix: use `StringBuilder`.

## Compare with

| Idea | What it measures |
|---|---|
| Big O | How cost grows with input |
| Benchmark | Real time on a real machine |
| Profiler | Where a running app spends time |

## Where I used this

- A screen or report that became slow as data grew.
- A loop you replaced with a dictionary. What was the gain?
- A query where an index changed the cost.

## Remember this

- Drop constants, keep the biggest term.
- Nested loops multiply; separate loops add.
- Dictionary and HashSet give O(1) on average.
- Recursion uses stack space.
