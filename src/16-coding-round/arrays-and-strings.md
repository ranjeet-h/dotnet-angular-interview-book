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

## Problem 5: Sort 0s, 1s and 2s

Given `[2, 0, 2, 1, 1, 0]`, change it to `[0, 0, 1, 1, 2, 2]`. Do it in one pass, without the built-in sort.

## What the interviewer is checking

Whether you can keep three areas inside one array. This is often called the Dutch national flag problem.

## Think before you code

Counting each value and writing them back is a fine first answer. It reads the array twice. For one pass, keep three pointers:

- Everything before `low` is 0.
- Everything after `high` is 2.
- `mid` is the item you are looking at.

## Solution

```csharp
public static void SortColours(int[] nums)
{
    int low = 0, mid = 0, high = nums.Length - 1;
    while (mid <= high)
    {
        if (nums[mid] == 0) Swap(nums, low++, mid++);
        else if (nums[mid] == 2) Swap(nums, mid, high--); // do not move mid here
        else mid++;                                        // a 1 is already in place
    }
}

private static void Swap(int[] a, int i, int j)
{
    var temp = a[i];
    a[i] = a[j];
    a[j] = temp;
}
```

Time O(n), space O(1).

## Dry run

Start `[2,0,1]` with low 0, mid 0 and high 2. The 2 swaps with the last item, giving `[1,0,2]`, and high is 1. The 1 stays, so mid is 1. The 0 swaps with index 0, giving `[0,1,2]`.

## Edge cases

- Empty array: the loop does not run.
- All the same value: the array stays the same.
- A value other than 0, 1 or 2: this code treats it as 1. Ask if you must validate.

## Follow-up versions

- Sort only 0s and 1s: one write pointer is enough.
- Split numbers into negative, zero and positive: the same three areas work.

## Remember this

- After a swap with `high`, look at the same index again.
- Say what each pointer means before you code.

## Problem 6: Leaders in an array

A **leader** is bigger than every item to its right. For `[16, 17, 4, 3, 5, 2]`, the leaders are 17, 5 and 2.

## What the interviewer is checking

Whether you can remove a nested loop by reading from the other end.

## Think before you code

The slow way compares each item with all later items. That is O(n²). Walk from the right and remember the biggest value so far.

## Solution

```csharp
public static List<int> Leaders(int[] nums)
{
    var result = new List<int>();
    bool first = true;
    int max = 0;

    for (int i = nums.Length - 1; i >= 0; i--)
    {
        if (first || nums[i] > max) // the last item is always a leader
        {
            result.Add(nums[i]);
            max = nums[i];
            first = false;
        }
    }
    result.Reverse(); // keep the order of the input
    return result;
}
```

Time O(n), space O(1) apart from the result.

## Dry run

Read 2: it is a leader. Read 5: bigger than 2, so it is a leader. Read 3 and 4: smaller than 5. Read 17: a leader. Read 16: smaller. Reversed, the result is 17, 5, 2.

## Edge cases

- Empty array: empty list.
- Equal values, such as `[5, 5]`: only the last 5 is a leader with `>`.
- All negative values: the `first` flag avoids a wrong start value of 0.

## Follow-up versions

- Replace each item with the biggest item to its right.
- Best profit from one buy and one sell: remember the biggest future price.

## Remember this

- "Bigger than everything on the right" means read from the right.

## Interview questions

### Q1. Why are strings immutable in .NET, and why does it matter in a loop?

**Say this first:** A string never changes after it is created. Each `+` builds a new string, so a big loop should use `StringBuilder`.

<details>
<summary>Deeper answer</summary>

Immutability makes strings safe to share between threads and safe to use as dictionary keys. The cost is copying. Joining n pieces with `+` in a loop can copy O(n²) characters in total.

</details>

**Follow-ups:**
- When is `+` still fine?
- What does `string.Join` do better?

**Avoid saying:** "`+` changes the string." It creates a new one.

### Q2. When do you use an array and when a `List<T>`?

**Say this first:** An array has a fixed size. A `List<T>` grows as you add items, and it uses an array inside.

<details>
<summary>Deeper answer</summary>

Use an array when you know the size. Use a list when you do not. When a list is full, it creates a bigger array and copies the items. You can pass a capacity to the constructor to avoid repeated copies.

</details>

**Follow-ups:**
- What is the cost of `Insert` at position 0?

**Avoid saying:** "A list is a linked list." `List<T>` is backed by an array.

### Q3. What does "in place" mean?

**Say this first:** It means I change the input and use only a few extra variables. The extra space is O(1).

<details>
<summary>Deeper answer</summary>

Ask before you change the input. The caller may still need the old values. At work, an in-place change can surprise other code that holds the same array.

</details>

**Follow-ups:**
- Is a recursive solution in place?

**Avoid saying:** "In place means no variables."

### Q4. What does `ref` change when you pass an array to a method?

**Say this first:** Without `ref`, the method can change the items but cannot replace the array. With `ref`, it can point the caller to a new array.

<details>
<summary>Deeper answer</summary>

An array is a reference type. The method gets a copy of the reference. `Array.Resize` takes `ref` because it creates a new array.

</details>

**Follow-ups:**
- What happens if the method assigns a new array without `ref`?

**Avoid saying:** "Arrays are passed by value, so changes are lost."

## Common mistakes

- Using `<=` with `Length` and reading past the end of the array.
- Forgetting empty and `null` inputs.
- Comparing letters without deciding about capital and small letters.
- Using `Substring` inside a loop and creating many short strings.
- Changing a list while you loop over it with `foreach`. This throws an exception.

## More questions they may ask

Try each one on paper before you read the hint.

| Question | Hint | Cost |
|---|---|---|
| Is a string a palindrome? | Compare from both ends | O(n) time, O(1) space |
| Second largest number | Keep the best two while you read | O(n), O(1) |
| Find the missing number from 1 to n | Compare the expected sum with the real sum | O(n), O(1) |
| Count vowels and consonants | One pass with a set of vowels | O(n), O(1) |
| Remove duplicates from a sorted array | A write pointer, as in move zeros | O(n), O(1) |
| Merge two sorted arrays | Two read pointers | O(n + m), O(n + m) |
| Is one string a rotation of another? | Search for it in the text joined with itself | Check lengths first |

For the missing number, use `long` for the sum when n is large.

## Warm-up programs often asked

Many first rounds start with a tiny program. Write it cleanly, then name the edge cases.

```csharp
// Reverse a string without using a built-in reverse
public static string ReverseText(string s)
{
    var chars = new char[s.Length];
    for (int i = 0; i < s.Length; i++) chars[i] = s[s.Length - 1 - i];
    return new string(chars);
}

public static bool IsPrime(int n)
{
    if (n < 2) return false;                 // 0, 1 and negatives are not prime
    for (int d = 2; (long)d * d <= n; d++)   // stop at the square root
        if (n % d == 0) return false;
    return true;
}

public static List<long> Fibonacci(int count)
{
    var list = new List<long>();
    long a = 0, b = 1;
    for (int i = 0; i < count; i++)
    {
        list.Add(a);
        (a, b) = (b, a + b);                 // swap without a temporary, C# 7 and later
    }
    return list;
}

public static bool IsNumberPalindrome(int n)
{
    if (n < 0) return false;                 // the minus sign breaks the mirror
    long reversed = 0;                       // long avoids overflow
    for (int rest = n; rest > 0; rest /= 10)
        reversed = reversed * 10 + rest % 10;
    return reversed == n;
}

public static string FizzBuzz(int i) =>
    i % 15 == 0 ? "FizzBuzz" : i % 3 == 0 ? "Fizz" : i % 5 == 0 ? "Buzz" : i.ToString();
```

- **Reverse text:** emoji and other two-part characters break. Say so if the input can hold them.
- **Prime:** the cost is O(√n), not O(n).
- **Fibonacci:** the loop is O(n). Plain recursion is exponential.
- **FizzBuzz:** test 15 first, or it never prints `FizzBuzz`.

## How to talk while you code

Say the meaning of each variable as you create it. "This is the next place to write." It shows the interviewer your plan.

Say when you use a built-in method. Then offer to write it by hand if they want.

After the last line, do not wait to be asked. Run your example by hand and name the edge cases.
