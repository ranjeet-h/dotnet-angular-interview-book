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
