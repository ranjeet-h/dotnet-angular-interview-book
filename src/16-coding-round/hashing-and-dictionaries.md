# Hashing and dictionaries

> Type: B · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

A **hash table** finds a key in O(1) on average. In C#, use `Dictionary<TKey,TValue>` and `HashSet<T>`. See [collections](../01-csharp/collections-list-dictionary-hashset.md).

## Problem 1: Two sum

Given `[2, 7, 11, 15]` and target 9, return the indexes `[0, 1]`.

## What the interviewer is checking

Whether you can replace a nested loop with a dictionary.

## Think before you code

For each number you need `target - number`. Store the numbers you have already seen with their index.

## Solution

```csharp
public static int[] TwoSum(int[] nums, int target)
{
    var seen = new Dictionary<int, int>(); // value -> index
    for (int i = 0; i < nums.Length; i++)
    {
        if (seen.TryGetValue(target - nums[i], out var j))
            return new[] { j, i };

        seen[nums[i]] = i; // add after the check, so an item cannot pair with itself
    }
    return new int[0]; // no pair found
}
```

Time O(n), space O(n). `out var` needs C# 7 or later.

## Dry run

Target 9. At index 0, need 7, not seen, store 2. At index 1, need 2, found at 0. Return `[0, 1]`.

## Edge cases

- No pair: return an empty array or ask what to return.
- Same value twice, such as `[3, 3]` and target 6: it works.
- Negative numbers work too.

## Follow-up versions

- Array is sorted: use [two pointers](two-pointers-and-sliding-window.md) with O(1) space.
- Return all pairs, without repeats.

## Remember this

- Check first, then add.

## Problem 2: First non-repeating character

For `"swiss"`, the answer is `'w'`.

## What the interviewer is checking

Whether you can count with a dictionary and keep the original order.

## Think before you code

Count every character in one pass. Read the string again and return the first with count 1.

## Solution

```csharp
public static char? FirstUnique(string s)
{
    var count = new Dictionary<char, int>();
    foreach (var c in s)
    {
        count.TryGetValue(c, out var n); // n is 0 when the key is missing
        count[c] = n + 1;
    }

    foreach (var c in s)           // walk the string, not the dictionary
        if (count[c] == 1) return c;

    return null;
}
```

Time O(n), space O(k), where k is the number of different characters.

## Dry run

`"swiss"` counts: s 3, w 1, i 1. The second pass sees s (3), then w (1). Return `'w'`.

## Edge cases

- Empty string: return `null`.
- All characters repeat: return `null`.
- Capital and small letters are different. Ask if they should match.

## Follow-up versions

- Return the index instead of the character.
- Do it for a stream of characters.

## Remember this

- Do not depend on the order of a `Dictionary`.

## Problem 3: Group anagrams

Anagrams use the same letters. Group `["eat", "tea", "tan", "nat", "bat"]`. The groups are eat/tea, tan/nat and bat.

## What the interviewer is checking

Whether you can design a good dictionary key.

## Think before you code

Sort the letters of each word. Words that are anagrams get the same sorted key.

## Solution

```csharp
public static List<List<string>> GroupAnagrams(string[] words)
{
    var groups = new Dictionary<string, List<string>>();
    foreach (var word in words)
    {
        var chars = word.ToCharArray();
        Array.Sort(chars);
        var key = new string(chars); // "tea" and "eat" both become "aet"

        if (!groups.TryGetValue(key, out var list))
            groups[key] = list = new List<string>();
        list.Add(word);
    }
    return groups.Values.ToList();
}
```

For n words of length m: time O(n × m log m), space O(n × m).

## Dry run

`eat` gives key `aet` and a new list. `tea` gives `aet` and joins it. `tan` gives `ant` and a new list.

## Edge cases

- Empty array: return an empty list.
- Empty word: its key is an empty string.

## Follow-up versions

- Only lowercase English letters: build the key from 26 counts instead of sorting.

## Remember this

- A good key turns a hard grouping problem into one loop.

## Problem 4: Longest consecutive sequence

For `[100, 4, 200, 1, 3, 2]`, the longest run is 1, 2, 3, 4. Return 4.

## What the interviewer is checking

Whether you can reach O(n) without sorting.

## Think before you code

Put all numbers in a set. Start counting only from a number that has no smaller neighbour.

## Solution

```csharp
public static int LongestConsecutive(int[] nums)
{
    var set = new HashSet<int>(nums);
    int best = 0;

    foreach (var n in set)
    {
        if (set.Contains(n - 1)) continue; // not the start of a run

        int length = 1;
        while (set.Contains(n + length)) length++;
        best = Math.Max(best, length);
    }
    return best;
}
```

Time O(n) on average, space O(n). Each number is visited by the inner loop only once.

## Dry run

At 100 the run length is 1. At 4, 3 exists, so skip. At 1, count 2, 3, 4. Best is 4.

## Edge cases

- Empty array: return 0.
- Duplicates: the set removes them.
- Values near `int.MinValue` or `int.MaxValue` wrap around. Mention this and use `long` if needed.

## Follow-up versions

- Sort first and count: simpler, but O(n log n).
- Return the numbers in the run, not just the length.

## Remember this

- A `HashSet` answers "is it there?" fast.
- Start a run only at its first number.
