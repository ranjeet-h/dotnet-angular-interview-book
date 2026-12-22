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
