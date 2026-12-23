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

## Problem 5: Isomorphic strings

Two strings are **isomorphic** if each letter of one maps to exactly one letter of the other. `"egg"` and `"add"` are isomorphic. `"foo"` and `"bar"` are not.

## What the interviewer is checking

Whether you check the mapping in both directions.

## Think before you code

One dictionary from the first string to the second is not enough. In `"ab"` and `"cc"`, both `a` and `b` would map to `c`. Keep a second dictionary for the reverse direction.

## Solution

```csharp
public static bool IsIsomorphic(string a, string b)
{
    if (a.Length != b.Length) return false;

    var forward = new Dictionary<char, char>();
    var backward = new Dictionary<char, char>();

    for (int i = 0; i < a.Length; i++)
    {
        char x = a[i], y = b[i];
        if (forward.TryGetValue(x, out var mapped) && mapped != y) return false;
        if (backward.TryGetValue(y, out var source) && source != x) return false;
        forward[x] = y;
        backward[y] = x;
    }
    return true;
}
```

Time O(n), space O(k), where k is the number of different characters.

## Dry run

For `"egg"` and `"add"`: e maps to a, and g maps to d. The second g already maps to d, so it passes. Return true.

## Edge cases

- Different lengths: false at once.
- Two empty strings: true.
- A letter may map to itself.

## Follow-up versions

- Check if a sentence follows a pattern such as `"abba"` with words.

## Remember this

- A one-to-one rule needs checks in both directions.

## Problem 6: Find duplicate records

A list of employees was imported twice by mistake. Return the email addresses that appear more than once. Ignore case.

## What the interviewer is checking

Whether you can apply hashing to a work problem and choose the right comparer.

## Think before you code

Keep a set of emails you have seen. `HashSet<T>.Add` returns `false` when the value is already there. Keep the duplicates in a second set, so each is reported once.

## Solution

```csharp
public class Employee
{
    public string Name { get; set; }
    public string Email { get; set; }
}

public static List<string> DuplicateEmails(IEnumerable<Employee> people)
{
    // the comparer makes "A@x.com" equal to "a@x.com"
    var seen = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
    var repeated = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

    foreach (var person in people)
    {
        var email = person.Email?.Trim();
        if (string.IsNullOrEmpty(email)) continue; // missing data is not a duplicate

        if (!seen.Add(email)) repeated.Add(email);
    }
    return repeated.ToList();
}
```

Time O(n) on average, space O(n).

The LINQ version is shorter: group by email and keep the groups with more than one item.

```csharp
var result = people
    .Where(p => !string.IsNullOrWhiteSpace(p.Email))
    .GroupBy(p => p.Email.Trim(), StringComparer.OrdinalIgnoreCase)
    .Where(g => g.Count() > 1)
    .Select(g => g.Key)
    .ToList();
```

## Dry run

Emails: `a@x.com`, `b@x.com`, `A@x.com`, `a@x.com`. The third one fails to add, so it goes to `repeated`. The fourth also fails, but the set already holds it. The result has one email.

## Edge cases

- Empty list: empty result.
- `null` or blank email: skipped.
- Spaces around the email: `Trim` removes them.

## Follow-up versions

- The data is in SQL Server: use `GROUP BY Email HAVING COUNT(*) > 1`.
- Keep the newest record and remove the others. Ask what "newest" means.

## Remember this

- Pass a comparer to the collection. Do not call `ToLower` on every key.

## Interview questions

### Q1. How does a dictionary find a key?

**Say this first:** It takes the hash code of the key and picks a bucket. Then it uses `Equals` to find the exact key in that bucket.

<details>
<summary>Deeper answer</summary>

Two different keys can have the same hash code. This is a **collision**. The dictionary keeps both and compares them with `Equals`. Many collisions make lookups slow.

</details>

**Follow-ups:**
- What happens when the dictionary is full?

**Avoid saying:** "Hash codes are unique." They are not.

### Q2. What must you do when you use your own class as a key?

**Say this first:** I override `Equals` and `GetHashCode` together, or pass an `IEqualityComparer<T>`. Equal objects must give equal hash codes.

<details>
<summary>Deeper answer</summary>

The default for a class compares references. Two objects with the same data are then two different keys. Records in C# 9 and later compare by value. Never change a field used by the hash while the object is a key.

</details>

**Follow-ups:**
- What happens if only `Equals` is overridden?

**Avoid saying:** "`GetHashCode` is optional here."

### Q3. When is `ConcurrentDictionary` needed?

**Say this first:** I need it when several threads read and write the same dictionary. A plain `Dictionary` is not safe for concurrent writes.

<details>
<summary>Deeper answer</summary>

`ConcurrentDictionary` is in .NET Framework 4 and later. Use `GetOrAdd` and `AddOrUpdate` for combined steps. The value factory may run more than once under contention.

</details>

**Follow-ups:**
- How would you cache an expensive value per key?

**Avoid saying:** "A lock is never needed with it." Several calls in a row are still not one atomic step.

### Q4. How would you count words in a large text file?

**Say this first:** I read it line by line and count in a dictionary. I do not load the whole file into memory.

<details>
<summary>Deeper answer</summary>

`File.ReadLines` reads lazily, one line at a time. `File.ReadAllLines` loads everything. Decide how to treat punctuation and capital letters.

</details>

**Follow-ups:**
- What if the file does not fit on one machine?

**Avoid saying:** "I read the full text into one string."

## Common mistakes

- Using `dictionary[key]` for a key that may be missing. It throws `KeyNotFoundException`. Use `TryGetValue`.
- Calling `Add` twice for one key. It throws. Use the indexer to overwrite.
- Depending on the order of items in a `Dictionary`.
- Using `ContainsKey` and then the indexer. `TryGetValue` does it in one lookup.

## More questions they may ask

| Question | Hint | Cost |
|---|---|---|
| Does the array have a duplicate? | `HashSet.Add` returns `false` | O(n) time, O(n) space |
| Are two words anagrams? | Count letters up for one, down for the other | O(n), O(k) |
| Common items in two lists | Put one list in a set | O(n + m), O(n) |
| Most frequent item | Count, then take the largest count | O(n), O(k) |
| Count pairs with a given difference | For each x, look for x plus the difference | O(n), O(n) |
| Join orders to customers in memory | Build a dictionary by customer id | O(n + m), O(m) |

## Choosing the right type

| Need | Use |
|---|---|
| Only "have I seen it?" | `HashSet<T>` |
| A value for each key | `Dictionary<TKey,TValue>` |
| Keys in sorted order | `SortedDictionary<TKey,TValue>` |
| Several values for one key | `Dictionary<TKey,List<T>>` or `ToLookup` |
| Many threads | `ConcurrentDictionary<TKey,TValue>` |

`ToLookup` builds the groups at once. A missing key gives an empty group, not an exception. That makes read code shorter.
