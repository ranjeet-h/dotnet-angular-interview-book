# Arrays and strings

> Type: B · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

Most coding rounds start here. Learn these four problems well. See also [time and space complexity](time-and-space-complexity.md).

## Problem 1: Reverse the words

Given `"  I love  coding "`, return `"coding love I"`. Extra spaces must go.

## What the interviewer is checking

Whether you handle spaces correctly and know that strings are immutable (they cannot change).

## Think before you code

Split on spaces and drop empty parts. Reverse the parts and join them with one space. Ask if built-in methods are allowed.

## Solution

```csharp
public static string ReverseWords(string text)
{
    if (string.IsNullOrWhiteSpace(text)) return string.Empty;

    // RemoveEmptyEntries drops the gaps made by double spaces
    var words = text.Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
    Array.Reverse(words);
    return string.Join(" ", words);
}
```

Time O(n), space O(n).

## Dry run

Input `" I love "`. Split gives `["I", "love"]`. Reverse gives `["love", "I"]`. Join gives `"love I"`.

## Edge cases

- `null`, empty or only spaces: return an empty string.
- One word: return it without spaces around it.
- Tabs and new lines: this code splits only on spaces. Ask what they want.

## Follow-up versions

- Reverse without `Split`: walk from the end and build each word with a `StringBuilder`.
- Reverse the letters of each word but keep the word order.

## Remember this

- Strings are immutable, so you always create a new one.
- `RemoveEmptyEntries` handles double spaces.

## Problem 2: Move zeros to the end

Given `[0, 1, 0, 3, 12]`, change it to `[1, 3, 12, 0, 0]`. Keep the order. Do it in place.

## What the interviewer is checking

Whether you can change an array without a second array.

## Think before you code

Keep a write position. Copy every non-zero value there. Fill the rest with zeros.

## Solution

```csharp
public static void MoveZeros(int[] nums)
{
    int write = 0;
    foreach (var n in nums)
        if (n != 0) nums[write++] = n; // safe: write never passes the read position

    while (write < nums.Length)
        nums[write++] = 0;
}
```

Time O(n), space O(1).

## Dry run

For `[0, 1, 0, 3]`: we write 1 at index 0 and 3 at index 1. Then indexes 2 and 3 become 0. Result `[1, 3, 0, 0]`.

## Edge cases

- Empty array: nothing happens.
- No zeros: the array stays the same.
- All zeros: they are written again.

## Follow-up versions

- Move zeros to the front: walk from the right instead.
- Remove a given value and return the new length.

## Remember this

- One write pointer solves many in-place problems.

## Problem 3: Rotate an array

Rotate `[1, 2, 3, 4, 5]` to the right by `k = 2`. The result is `[4, 5, 1, 2, 3]`.

## What the interviewer is checking

Whether you handle large `k` and can use constant space.

## Think before you code

Reverse the whole array. Then reverse the first `k` items. Then reverse the rest.

## Solution

```csharp
public static void Rotate(int[] nums, int k)
{
    if (nums.Length == 0) return;
    k %= nums.Length; // k can be bigger than the length; assume k is not negative

    Array.Reverse(nums);
    Array.Reverse(nums, 0, k);
    Array.Reverse(nums, k, nums.Length - k);
}
```

Time O(n), space O(1).

## Dry run

Start `[1,2,3,4,5]`, k = 2. Full reverse: `[5,4,3,2,1]`. First two: `[4,5,3,2,1]`. Rest: `[4,5,1,2,3]`.

## Edge cases

- `k = 0` or `k` equal to the length: no change.
- Empty array: return early, or `%` would divide by zero.
- Negative `k`: ask. You can add the length after `%`.

## Follow-up versions

- Rotate to the left: rotate right by `length - k`.
- Solve with an extra array: `result[(i + k) % n] = nums[i]`.

## Remember this

- Three reverses give rotation in place.
- Always take `k %= length` first.

## Problem 4: Maximum subarray sum

Given `[-2, 1, -3, 4, -1, 2, 1, -5, 4]`, find the largest sum of a continuous part. The answer is 6, from `[4, -1, 2, 1]`.

## What the interviewer is checking

Whether you know Kadane's algorithm and handle all negative numbers.

## Think before you code

At each number, decide: continue the old run, or start a new run here. Keep the best total seen.

## Solution

```csharp
public static int MaxSubArray(int[] nums)
{
    if (nums == null || nums.Length == 0)
        throw new ArgumentException("Need at least one number.", nameof(nums));

    int current = nums[0], best = nums[0]; // start with a real value, not 0
    for (int i = 1; i < nums.Length; i++)
    {
        current = Math.Max(nums[i], current + nums[i]);
        best = Math.Max(best, current);
    }
    return best;
}
```

Time O(n), space O(1).

## Dry run

For `[4, -1, 2]`: start current 4, best 4. At -1, current is 3. At 2, current is 5 and best is 5.

## Edge cases

- All negative, such as `[-3, -1]`: the answer is -1.
- One element: return it.
- Very large values: the sum may overflow `int`. Use `long`.

## Follow-up versions

- Return the start and end indexes too.
- Find the maximum product subarray. You must track the smallest product as well.

## Remember this

- Start `best` with the first item, not zero.
- Ask: extend the run or start again?
