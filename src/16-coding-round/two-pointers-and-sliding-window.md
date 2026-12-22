# Two pointers and sliding window

> Type: B · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

**Two pointers** means two indexes that move through the data. A **sliding window** is a range between two pointers that grows and shrinks.

## Problem 1: Valid palindrome

A palindrome reads the same both ways. Check `"A man, a plan, a canal: Panama"`. Ignore case and anything that is not a letter or digit.

## What the interviewer is checking

Whether you can skip characters safely without building a new string.

## Think before you code

Start one pointer at each end. Skip the characters that do not count. Compare and move inwards.

## Solution

```csharp
public static bool IsPalindrome(string s)
{
    int left = 0, right = s.Length - 1;
    while (left < right)
    {
        if (!char.IsLetterOrDigit(s[left])) { left++; continue; }
        if (!char.IsLetterOrDigit(s[right])) { right--; continue; }

        if (char.ToLowerInvariant(s[left]) != char.ToLowerInvariant(s[right]))
            return false;
        left++;
        right--;
    }
    return true;
}
```

Time O(n), space O(1).

## Dry run

For `"ab,a"`: a equals a. Then left is b and right is a comma, so skip it. Left meets right. Return true.

## Edge cases

- Empty string or only symbols: true.
- One character: true.

## Follow-up versions

- Allow removing at most one character. On the first mismatch, try skipping either side.

## Remember this

- `continue` keeps the loop condition safe after each skip.

## Problem 2: Pair with target in a sorted array

In sorted `[1, 3, 4, 6, 8, 11]`, find two values that add to 10. The answer is 4 and 6.

## What the interviewer is checking

Whether you use the sorted order instead of extra memory.

## Think before you code

Add the smallest and largest. If the sum is too small, move the left pointer. If too big, move the right pointer.

## Solution

```csharp
public static int[] PairWithSum(int[] sorted, int target)
{
    int left = 0, right = sorted.Length - 1;
    while (left < right)
    {
        int sum = sorted[left] + sorted[right];
        if (sum == target) return new[] { left, right };
        if (sum < target) left++; else right--;
    }
    return new int[0];
}
```

Time O(n), space O(1).

## Dry run

1+11 is 12, too big. 1+8 is 9, too small. 3+8 is 11, too big. 3+6 is 9, too small. 4+6 is 10.

## Edge cases

- Fewer than two items: return empty.
- Unsorted input: this method is wrong. Sort first or use a dictionary.

## Follow-up versions

- Three numbers that add to zero: fix one, then run this on the rest.

## Remember this

- Sorted input is a hint to use two pointers.

## Problem 3: Maximum sum of k items in a row

For `[2, 1, 5, 1, 3, 2]` and `k = 3`, the best sum is 9, from `[5, 1, 3]`.

## What the interviewer is checking

Whether you reuse the previous sum instead of adding again.

## Think before you code

Add the first `k` items. Then slide: add the new item and subtract the old one.

## Solution

```csharp
public static int MaxSumOfK(int[] nums, int k)
{
    if (k <= 0 || k > nums.Length) throw new ArgumentOutOfRangeException(nameof(k));

    int window = 0;
    for (int i = 0; i < k; i++) window += nums[i];

    int best = window;
    for (int i = k; i < nums.Length; i++)
    {
        window += nums[i] - nums[i - k]; // one item in, one item out
        best = Math.Max(best, window);
    }
    return best;
}
```

Time O(n), space O(1).

## Dry run

First window 2+1+5 is 8. Next 7, then 9, then 6. Best is 9.

## Edge cases

- `k` equal to the length: the sum of all.
- `k` too large or zero: throw a clear error.
- Negative numbers: the code still works.

## Follow-up versions

- Smallest window with a sum of at least S, for positive numbers.

## Remember this

- Fixed window: add one, remove one.

## Problem 4: Longest substring without repeating characters

For `"abcabcbb"`, the answer is 3 (`"abc"`).

## What the interviewer is checking

Whether you can use a window that changes size.

## Think before you code

Move the right end one step at a time. Remember where each character was last seen. Jump the left end past a repeat.

## Solution

```csharp
public static int LongestUnique(string s)
{
    var last = new Dictionary<char, int>(); // character -> last index
    int start = 0, best = 0;

    for (int i = 0; i < s.Length; i++)
    {
        // only a repeat inside the current window matters
        if (last.TryGetValue(s[i], out var prev) && prev >= start)
            start = prev + 1;

        last[s[i]] = i;
        best = Math.Max(best, i - start + 1);
    }
    return best;
}
```

Time O(n), space O(k), where k is the number of different characters.

## Dry run

`"abba"`: a gives 1, b gives 2. Second b moves start to 2. The last a was at 0, before start, so ignore it. Best is 2.

## Edge cases

- Empty string: 0.
- All same characters: 1.

## Follow-up versions

- Return the substring, not only its length.
- Longest window with at most two different characters.

## Remember this

- Check `prev >= start`, or the window can move backwards.
