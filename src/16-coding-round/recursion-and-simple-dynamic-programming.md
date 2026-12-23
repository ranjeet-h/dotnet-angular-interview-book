# Recursion and simple dynamic programming

> Type: B · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

**Recursion** is a method that calls itself on a smaller input. **Dynamic programming** (DP) saves the answers to small problems so you solve each one once.

## Problem 1: Climbing stairs

You climb 1 or 2 steps at a time. In how many ways can you reach step `n`?

## What the interviewer is checking

Whether you see the pattern and avoid repeated work.

## Think before you code

The last move is 1 or 2 steps. So `ways(n) = ways(n-1) + ways(n-2)`. You only need the last two values.

## Solution

```csharp
public static long Ways(int n)
{
    if (n < 0) throw new ArgumentOutOfRangeException(nameof(n));

    long previous = 1, current = 1; // ways for step 0 and step 1
    for (int i = 2; i <= n; i++)
    {
        long next = previous + current;
        previous = current;
        current = next;
    }
    return current;
}
```

Time O(n), space O(1). Plain recursion would take exponential time.

## Dry run

For n = 4: values go 2, 3, 5. The answer is 5.

## Edge cases

- n = 0 or 1: the answer is 1.
- Large n overflows `long` near 92. Mention `BigInteger`.

## Follow-up versions

- Steps of 1, 2 or 3: add the last three values.
- Fibonacci numbers use the same shape.

## Remember this

- Write the formula first, then the code.

## Problem 2: Minimum coins

With coins `[1, 3, 4]`, make 6 with the fewest coins. The answer is 2 (3 + 3).

## What the interviewer is checking

Whether you know that a greedy choice can fail here.

## Think before you code

Greedy takes 4, 1 and 1, which is three coins. Instead, find the best answer for every amount from 1 upwards.

## Solution

```csharp
public static int MinCoins(int[] coins, int amount)
{
    var best = new int[amount + 1];
    for (int a = 1; a <= amount; a++)
    {
        best[a] = int.MaxValue; // not reachable yet
        foreach (var coin in coins)
            if (coin <= a && best[a - coin] != int.MaxValue)
                best[a] = Math.Min(best[a], best[a - coin] + 1);
    }
    return best[amount] == int.MaxValue ? -1 : best[amount];
}
```

Time O(amount × coins), space O(amount). Coins must be positive.

## Dry run

Amounts 1 to 6 need 1, 2, 1, 1, 2, 2 coins. The answer for 6 is 2.

## Edge cases

- Amount 0: 0 coins.
- No way to make it, such as coins `[2]` and amount 3: return -1.

## Follow-up versions

- Count the number of ways to make the amount.
- Print which coins were used.

## Remember this

- Test a greedy idea on a counter example.

## Problem 3: All subsets

For `[1, 2, 3]`, return all 8 subsets.

## What the interviewer is checking

Whether you know **backtracking** (choose, explore, undo).

## Think before you code

At each position, record the current set. Then try each later item, and remove it after.

## Solution

```csharp
public static List<List<int>> Subsets(int[] nums)
{
    var result = new List<List<int>>();
    Build(nums, 0, new List<int>(), result);
    return result;
}

private static void Build(int[] nums, int start, List<int> current, List<List<int>> result)
{
    result.Add(new List<int>(current)); // copy, because current will change

    for (int i = start; i < nums.Length; i++)
    {
        current.Add(nums[i]);                 // choose
        Build(nums, i + 1, current, result);  // explore
        current.RemoveAt(current.Count - 1);  // undo
    }
}
```

Time O(n × 2^n). The recursion depth is O(n), plus the output.

## Dry run

For `[1, 2]`: add empty, then `[1]`, then `[1, 2]`, then `[2]`.

## Edge cases

- Empty input: one subset, the empty one.
- Duplicate values give repeated subsets. Sort and skip equal neighbours at the same level.

## Follow-up versions

- All permutations of a string.
- Combinations that add up to a target.

## Remember this

- Choose, explore, undo.

## Problem 4: House robber

You cannot take money from two houses side by side. For `[2, 7, 9, 3, 1]` the best is 12.

## What the interviewer is checking

Whether you can turn a choice into a formula.

## Think before you code

At each house, either skip it, or take it and add the best from two houses back.

## Solution

```csharp
public static int Rob(int[] money)
{
    int twoBack = 0, oneBack = 0;
    foreach (var value in money)
    {
        int here = Math.Max(oneBack, twoBack + value); // skip or take
        twoBack = oneBack;
        oneBack = here;
    }
    return oneBack;
}
```

Time O(n), space O(1). Values must not be negative.

## Dry run

The best after each house is 2, 7, 11, 11, 12.

## Edge cases

- Empty array: 0.
- One house: its value.

## Follow-up versions

- Houses in a circle: solve without the first, then without the last, and take the larger.

## Remember this

- "Take or skip" is a very common DP shape.

## Problem 5: Unique paths in a grid

A robot starts at the top left of a 3 by 3 grid. It can only move right or down. How many paths reach the bottom right? The answer is 6.

## What the interviewer is checking

Whether you can build an answer from smaller answers and then save memory.

## Think before you code

You reach a cell from above or from the left. So the paths to a cell are the sum of those two. The first row and first column have one path each. You only need one row at a time.

## Solution

```csharp
public static long UniquePaths(int rows, int columns)
{
    if (rows <= 0 || columns <= 0) throw new ArgumentOutOfRangeException();

    var row = new long[columns];
    for (int c = 0; c < columns; c++) row[c] = 1; // first row

    for (int r = 1; r < rows; r++)
        for (int c = 1; c < columns; c++)
            row[c] += row[c - 1]; // old row[c] is "above", row[c - 1] is "left"

    return row[columns - 1];
}
```

Time O(rows × columns), space O(columns).

## Dry run

Start `[1, 1, 1]`. After the second row it is `[1, 2, 3]`. After the third row it is `[1, 3, 6]`. Return 6.

## Edge cases

- One row or one column: one path.
- Big grids overflow `long`. Mention `BigInteger`.

## Follow-up versions

- Some cells are blocked: set those to 0.
- Cheapest path: take the smaller neighbour and add the cell cost.

## Remember this

- Draw the grid and fill it by hand first.

## Problem 6: Split into two equal halves

Can `[1, 5, 11, 5]` be split into two groups with the same sum? Yes: `[1, 5, 5]` and `[11]`.

## What the interviewer is checking

Whether you can turn the question into "can some items add to half the total?"

## Think before you code

If the total is odd, the answer is no. Otherwise look for a subset with sum `total / 2`. Keep a table of sums that are reachable.

## Solution

```csharp
public static bool CanSplit(int[] nums)
{
    int total = 0;
    foreach (var n in nums) total += n;
    if (total % 2 != 0) return false;

    int target = total / 2;
    var reachable = new bool[target + 1];
    reachable[0] = true; // the empty group

    foreach (var n in nums)
        for (int s = target; s >= n; s--) // go down, so each item is used once
            if (reachable[s - n]) reachable[s] = true;

    return reachable[target];
}
```

Time O(n × target), space O(target). Numbers must be positive.

## Dry run

The total is 22, so the target is 11. After 1, sums are 0 and 1. After 5, add 5 and 6. After 11, add 11. So 11 is reachable and the answer is true.

## Edge cases

- One item: false.
- Empty array: true, since both groups are empty. Ask if that is wanted.
- Very large values make the table large.

## Follow-up versions

- Return the items in one group. Keep which item set each sum.
- Count the subsets with a given sum.

## Remember this

- Looping downwards stops an item from being used twice.

## Interview questions

### Q1. What two parts does every recursion need?

**Say this first:** A base case that stops, and a step that moves towards it. Without them the stack overflows.

<details>
<summary>Deeper answer</summary>

In .NET a stack overflow ends the process. You cannot catch it with `try`. For deep data, use a loop and your own stack.

</details>

**Follow-ups:**
- Does C# remove tail calls for you?

**Avoid saying:** "I will catch `StackOverflowException`."

### Q2. What is memoization?

**Say this first:** I save the result of each call in a dictionary or array. A repeated input then returns at once.

<details>
<summary>Deeper answer</summary>

Memoization works from the top down. A DP table works from the bottom up. Both solve each small problem once.

</details>

**Follow-ups:**
- Which one can save more memory?

**Avoid saying:** "It is the same as caching a whole page."

### Q3. When does a greedy choice work?

**Say this first:** Only when the best local choice always leads to the best total. I must be able to explain why.

<details>
<summary>Deeper answer</summary>

With coins 1, 3 and 4, taking the biggest first fails for 6. If you cannot prove the greedy idea, test a small counter example.

</details>

**Follow-ups:**
- Give one problem where greedy is right.

**Avoid saying:** "Greedy is faster, so I use it."

## Common mistakes

- Forgetting the base case for 0.
- Adding the list itself to the result instead of a copy.
- Using plain recursion where answers repeat many times.
- Looping upwards in a one-row table when each item may be used once.

## How to find a DP solution

1. Say what one small answer means, such as "ways to reach step i".
2. Write how it uses smaller answers.
3. Write the starting values.
4. Choose the order, so smaller answers come first.
5. Only then reduce the memory.

## More questions they may ask

| Question | Small answer to store |
|---|---|
| Ways to decode a number string | Ways for the first i digits |
| Longest increasing subsequence | Best length ending at i |
| Longest common subsequence | Best length for two prefixes |
| Can a string be split into dictionary words? | Whether the first i letters work |
| 0/1 knapsack | Best value for each weight |

Each one follows the five steps above. Start with the plain recursion if the formula is not clear.

### Q4. Where have you used recursion at work?

**Say this first:** For tree-shaped data, such as menus, folders or comment replies. I keep a depth limit.

<details>
<summary>Deeper answer</summary>

Give one real case from your project. Say how deep the data can get. If users control the data, explain how you stop loops.

</details>

**Follow-ups:**
- How would you do the same in T-SQL?

**Avoid saying:** "Never. Recursion is only for interviews."
