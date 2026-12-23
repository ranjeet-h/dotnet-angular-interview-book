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

## Problem 5: Shortest window with a sum of at least S

For positive numbers `[2, 3, 1, 2, 4, 3]` and `S = 7`, the answer is 2, from `[4, 3]`.

## What the interviewer is checking

Whether you can grow a window and then shrink it while it still works.

## Think before you code

Add items on the right until the sum reaches S. Then remove items on the left while the sum stays big enough. Record the smallest length.

## Solution

```csharp
public static int MinLength(int[] positive, int s)
{
    int left = 0, sum = 0, best = int.MaxValue;

    for (int right = 0; right < positive.Length; right++)
    {
        sum += positive[right];
        while (sum >= s) // the window works, so try a shorter one
        {
            best = Math.Min(best, right - left + 1);
            sum -= positive[left++];
        }
    }
    return best == int.MaxValue ? 0 : best; // 0 means no window exists
}
```

Time O(n), space O(1). Each item enters and leaves the window once.

## Dry run

Add 2, 3, 1, 2 to reach 8. The length is 4. Remove 2 and the sum is 6. Add 4 to get 10. Shrink to `[1, 2, 4]`, then to `[2, 4]`, which is 6. Add 3 to get 9. Shrink to `[4, 3]`, which is 7. The best length is 2.

## Edge cases

- The total is smaller than S: return 0.
- One item is already at least S: the answer is 1.
- Negative numbers break this method. The sum no longer grows as the window grows.

## Follow-up versions

- With negative numbers, use prefix sums with a different structure. Say this limit out loud.

## Remember this

- The variable window needs positive numbers for sum problems.

## Problem 6: Longest run of ones with k flips

For `[1, 1, 0, 0, 1, 1, 1, 0, 1]` and `k = 1`, you may turn one 0 into 1. The longest run is 5.

## What the interviewer is checking

Whether you can restate the question as a window rule.

## Think before you code

The question is the same as this: find the longest window with at most `k` zeros. Count the zeros inside the window. When there are too many, move the left end.

## Solution

```csharp
public static int LongestOnes(int[] bits, int k)
{
    int left = 0, zeros = 0, best = 0;

    for (int right = 0; right < bits.Length; right++)
    {
        if (bits[right] == 0) zeros++;

        while (zeros > k)
        {
            if (bits[left] == 0) zeros--;
            left++;
        }
        best = Math.Max(best, right - left + 1);
    }
    return best;
}
```

Time O(n), space O(1).

## Dry run

The window grows over 1, 1, 0 to length 3. The next 0 makes two zeros, so left moves past the first 0. It grows over 1, 1, 1 to length 4 from index 3. Then 0 makes two zeros again. Left moves past index 3. The final window is indexes 4 to 8, length 5.

## Edge cases

- `k = 0`: the longest run of ones.
- `k` is at least the number of zeros: the whole array.
- Empty array: 0.

## Follow-up versions

- Longest substring with at most k different letters. Keep a count per letter.

## Remember this

- "At most k" problems fit a window that shrinks when the rule breaks.

## Interview questions

### Q1. How do you know a problem fits a sliding window?

**Say this first:** It asks about a continuous part of an array or string. Words like longest, shortest or maximum sum of a part are hints.

<details>
<summary>Deeper answer</summary>

The window must also behave in one direction. Adding items should move you towards breaking or meeting the rule. Removing items should move you back.

</details>

**Follow-ups:**
- What if the part need not be continuous?

**Avoid saying:** "Any array problem can use a window."

### Q2. Why is a while loop inside a for loop still O(n)?

**Say this first:** The left pointer only moves forward. In total it moves at most n times across all steps.

<details>
<summary>Deeper answer</summary>

So the right pointer does n moves and the left pointer does at most n moves. That is at most 2n, which is O(n). This is a form of amortised cost.

</details>

**Follow-ups:**
- What would make it O(n²)?

**Avoid saying:** "Nested loops are always O(n²)."

### Q3. Two pointers or a dictionary for a pair sum?

**Say this first:** If the data is sorted, two pointers use O(1) space. If it is not sorted, a dictionary gives O(n) time.

<details>
<summary>Deeper answer</summary>

Sorting first costs O(n log n). It also loses the original indexes unless you keep them.

</details>

**Follow-ups:**
- Which would you pick if memory is tight?

**Avoid saying:** "Sorting is free."

## Common mistakes

- Using `if` where `while` is needed to shrink the window.
- Forgetting to update the best value after shrinking.
- Using two pointers on unsorted data.
- Off-by-one in the length. The length is `right - left + 1`.

## The three shapes to remember

| Shape | How the pointers move | Typical question |
|---|---|---|
| Opposite ends | Towards each other | Pair sum in sorted data, palindrome |
| Same direction, one writes | Read moves always, write sometimes | Move zeros, remove duplicates |
| Window | Right grows, left shrinks | Longest or shortest part |

Decide the shape first. The code follows from it.

## More questions they may ask

| Question | Hint |
|---|---|
| Is one string a subsequence of another? | Two read pointers, move the second always |
| Merge two sorted arrays from the back | Fill the largest free place first |
| Longest window with at most two letters | Count letters in the window |
| Does a permutation of a word appear in a text? | Fixed window with letter counts |
| Three numbers close to a target | Sort, fix one, move two pointers |

For the subsequence question, move the pointer in the small word only on a match.

```csharp
public static bool IsSubsequence(string small, string big)
{
    int i = 0;
    for (int j = 0; j < big.Length && i < small.Length; j++)
        if (small[i] == big[j]) i++;
    return i == small.Length;
}
```

This runs in O(n) time and O(1) space.
