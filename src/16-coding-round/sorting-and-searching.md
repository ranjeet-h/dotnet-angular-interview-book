# Sorting and searching

> Type: B · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

At work you call `Array.Sort`, `List<T>.Sort` or `OrderBy`. `OrderBy` is **stable** (equal items keep their order). `Array.Sort` and `List<T>.Sort` are not guaranteed to be stable.

## Problem 1: Binary search

Find 7 in sorted `[1, 3, 5, 7, 9]`. Return its index, or -1.

## What the interviewer is checking

Whether you get the loop limits right.

## Think before you code

Look at the middle. Throw away the half that cannot hold the value.

## Solution

```csharp
public static int BinarySearch(int[] sorted, int target)
{
    int low = 0, high = sorted.Length - 1;
    while (low <= high)
    {
        int mid = low + (high - low) / 2; // avoids overflow of low + high
        if (sorted[mid] == target) return mid;
        if (sorted[mid] < target) low = mid + 1;
        else high = mid - 1;
    }
    return -1;
}
```

Time O(log n), space O(1). The built-in is `Array.BinarySearch`.

## Dry run

Mid is index 2, value 5, so low becomes 3. Mid is index 3, value 7. Return 3.

## Edge cases

- Empty array: -1.
- Duplicates: any matching index may be returned.

## Follow-up versions

- Find the first and last position of a value.

## Remember this

- Use `<=`, then move past `mid`.

## Problem 2: First position of a value

In `[1, 2, 2, 2, 5]`, find the first index of 2.

## What the interviewer is checking

Whether you can change binary search to find a boundary.

## Think before you code

Find the first index where the value is not smaller than the target. This is the **lower bound**.

## Solution

```csharp
public static int FirstIndex(int[] sorted, int target)
{
    int low = 0, high = sorted.Length; // high is one past the end
    while (low < high)
    {
        int mid = low + (high - low) / 2;
        if (sorted[mid] < target) low = mid + 1;
        else high = mid;               // mid may still be the answer
    }
    return low < sorted.Length && sorted[low] == target ? low : -1;
}
```

Time O(log n), space O(1).

## Dry run

low 0, high 5. Mid 2 holds 2, so high is 2. Mid 1 holds 2, so high is 1. Mid 0 holds 1, so low is 1.

## Edge cases

- Value not present: -1.
- All equal: returns 0.

## Follow-up versions

- Last position: find the first index of a larger value, then subtract one.
- Count how many times a value appears.

## Remember this

- For boundaries, keep `mid` as a candidate.

## Problem 3: Merge sort

Sort an array without the built-in sort.

## What the interviewer is checking

Whether you understand divide and conquer.

## Think before you code

Split the array in halves. Sort each half. Merge the two sorted halves.

## Solution

```csharp
public static int[] MergeSort(int[] a)
{
    if (a.Length <= 1) return a;

    int mid = a.Length / 2;
    var left = MergeSort(a.Take(mid).ToArray());
    var right = MergeSort(a.Skip(mid).ToArray());

    var result = new int[a.Length];
    int i = 0, j = 0, k = 0;
    while (i < left.Length && j < right.Length)
        result[k++] = left[i] <= right[j] ? left[i++] : right[j++]; // <= keeps it stable

    while (i < left.Length) result[k++] = left[i++];
    while (j < right.Length) result[k++] = right[j++];
    return result;
}
```

Time O(n log n) in every case. Space O(n).

## Dry run

`[3, 1, 2]` splits into `[3]` and `[1, 2]`. Merge takes 1, then 2, then 3.

## Edge cases

- Empty or one item: already sorted.
- Duplicates are fine.

## Follow-up versions

- Explain quicksort: average O(n log n), worst O(n²).
- Merge two sorted arrays in place from the back.

## Remember this

- Merge sort is stable and predictable.

## Problem 4: Search in a rotated sorted array

Find 0 in `[4, 5, 6, 7, 0, 1, 2]`. The array was sorted, then rotated. Values are different.

## What the interviewer is checking

Whether you can adapt binary search.

## Think before you code

One half of the range is always sorted. Check if the target lies inside that half.

## Solution

```csharp
public static int SearchRotated(int[] a, int target)
{
    int low = 0, high = a.Length - 1;
    while (low <= high)
    {
        int mid = low + (high - low) / 2;
        if (a[mid] == target) return mid;

        if (a[low] <= a[mid]) // left half is sorted
        {
            if (target >= a[low] && target < a[mid]) high = mid - 1;
            else low = mid + 1;
        }
        else                  // right half is sorted
        {
            if (target > a[mid] && target <= a[high]) low = mid + 1;
            else high = mid - 1;
        }
    }
    return -1;
}
```

Time O(log n), space O(1).

## Dry run

Mid is 7. The left half is sorted and 0 is not in it, so low is 4. Mid is 1. The left half is 0 to 1 and holds 0. Then mid is index 4, value 0.

## Edge cases

- Not rotated: works as normal binary search.
- Duplicates: the sorted half test can fail. You may need O(n).

## Follow-up versions

- Find the smallest item in a rotated array.

## Remember this

- Find the sorted half first.

## Problem 5: Integer square root

Return the largest whole number whose square is not bigger than `n`. For 10 the answer is 3. Do not use `Math.Sqrt`.

## What the interviewer is checking

Whether you can use binary search on an answer, not on an array.

## Think before you code

The answer lies between 0 and `n`. If `mid * mid` is too big, all larger numbers are too big. So half the range can go.

## Solution

```csharp
public static int SquareRoot(int n)
{
    if (n < 0) throw new ArgumentOutOfRangeException(nameof(n));

    long low = 0, high = n, answer = 0;
    while (low <= high)
    {
        long mid = low + (high - low) / 2;
        if (mid * mid <= n) // long avoids overflow
        {
            answer = mid;
            low = mid + 1;
        }
        else high = mid - 1;
    }
    return (int)answer;
}
```

Time O(log n), space O(1).

## Dry run

n is 10. Mid 5 gives 25, too big, so high is 4. Mid 2 gives 4, so answer is 2 and low is 3. Mid 3 gives 9, so answer is 3 and low is 4. Mid 4 gives 16, so high is 3. Return 3.

## Edge cases

- 0 and 1 return themselves.
- `int.MaxValue` returns 46340. Without `long`, the multiply would overflow.

## Follow-up versions

- Smallest ship capacity to move all parcels in D days.
- Minimum speed to finish work in H hours. Search on the speed.

## Remember this

- If "yes" turns into "no" once, you can binary search the answer.

## Problem 6: Find a peak element

A **peak** is bigger than its neighbours. Return the index of any one peak in `[1, 2, 3, 1]`. Here the answer is 2.

## What the interviewer is checking

Whether you see that binary search can work on unsorted data.

## Think before you code

Compare `mid` with the item to its right. If the right side goes up, a peak exists on the right. Otherwise one exists at `mid` or on the left. Assume neighbours are never equal.

## Solution

```csharp
public static int FindPeak(int[] nums)
{
    int low = 0, high = nums.Length - 1;
    while (low < high)
    {
        int mid = low + (high - low) / 2;
        if (nums[mid] < nums[mid + 1]) low = mid + 1; // climb up
        else high = mid;                              // mid may be the peak
    }
    return low;
}
```

Time O(log n), space O(1). The array must not be empty.

## Dry run

low 0, high 3. Mid 1 holds 2 and the next is 3, so low is 2. Mid 2 holds 3 and the next is 1, so high is 2. Return 2.

## Edge cases

- One item: index 0.
- Always increasing: the last index.
- Always decreasing: index 0.

## Follow-up versions

- Find the top of a mountain array, then search each side.

## Remember this

- Ask what rule lets you drop half. It does not have to be sorting.

## Interview questions

### Q1. What is a stable sort and when does it matter?

**Say this first:** A stable sort keeps equal items in their old order. It matters when you sort by one field after another.

<details>
<summary>Deeper answer</summary>

In LINQ, `OrderBy` is stable, and `ThenBy` adds a second key. `List<T>.Sort` is not guaranteed to be stable.

</details>

**Follow-ups:**
- How do you sort by department, then by name?

**Avoid saying:** "Calling `OrderBy` twice does both keys." The second call replaces the first order.

### Q2. How do you sort your own objects?

**Say this first:** I pass a comparison to `Sort`, or use `OrderBy` with a key. A class can also implement `IComparable<T>`.

<details>
<summary>Deeper answer</summary>

```csharp
employees.Sort((a, b) => a.Salary.CompareTo(b.Salary));           // changes the list
var sorted = employees.OrderBy(e => e.Salary).ToList();           // new list
```

Do not subtract two numbers to compare them. The result can overflow.

</details>

**Follow-ups:**
- What does `IComparer<T>` add?

**Avoid saying:** "Sort and `OrderBy` both change the list."

### Q3. Where should sorting happen for a large table?

**Say this first:** In the database, with an index that matches the order. Then page the result.

<details>
<summary>Deeper answer</summary>

Loading all rows and sorting in C# wastes memory and network. In EF Core, call `OrderBy`, `Skip` and `Take` before `ToListAsync`.

</details>

**Follow-ups:**
- What is keyset paging?

**Avoid saying:** "I call `ToList()` first, then sort."

### Q4. Can you write quicksort in words?

**Say this first:** Pick a pivot and move smaller items before it and larger items after it. Then sort both sides the same way.

<details>
<summary>Deeper answer</summary>

A poor pivot, such as the first item of sorted data, gives O(n²). A random pivot makes that very unlikely.

</details>

**Follow-ups:**
- Why is it often fast in practice?

**Avoid saying:** "Quicksort is always the fastest."

## Common mistakes

- Using `(low + high) / 2`, which can overflow.
- Writing `low = mid` in a `low <= high` loop, which can loop forever.
- Using binary search on unsorted data.
- Calling `OrderBy` twice instead of `ThenBy`.

## Which sort does what

| Sort | Average | Worst | Stable | Extra space |
|---|---|---|---|---|
| Bubble or insertion | O(n²) | O(n²) | Yes | O(1) |
| Merge | O(n log n) | O(n log n) | Yes | O(n) |
| Quick | O(n log n) | O(n²) | No | O(log n) on average |
| Heap | O(n log n) | O(n log n) | No | O(1) |
| Counting | O(n + k) | O(n + k) | Can be | O(k) |

Insertion sort is quick for tiny or nearly sorted lists. Counting sort needs whole numbers in a small range `k`.

## More questions they may ask

| Question | Hint |
|---|---|
| Kth largest item | A small min-heap, or sort and index |
| Sort 0s and 1s | One write pointer |
| Count how often a value appears in sorted data | First and last position |
| Find the missing number in sorted data | Binary search on value minus index |
| Merge overlapping meetings | Sort by start time, then join |
