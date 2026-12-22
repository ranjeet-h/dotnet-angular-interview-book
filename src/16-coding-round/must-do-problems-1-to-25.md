# Must-do problems 1 to 25

> Type: Guide · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

Try each problem alone for 15 minutes before you read the code. Say the cost out loud. The code assumes `using System; using System.Collections.Generic; using System.Linq;`.

## Arrays and hashing

### 1. Two sum

Find two indexes that add to the target. Keep seen values in a dictionary. Full answer in [hashing](hashing-and-dictionaries.md). O(n) time.

### 2. Best time to buy and sell stock

Buy once, sell later, for the most profit.

```csharp
int min = int.MaxValue, best = 0;
foreach (var p in prices)
{
    min = Math.Min(min, p);
    best = Math.Max(best, p - min);
}
```

O(n) time, O(1) space.

### 3. Contains duplicate

`Add` returns false when the value is already in the set.

```csharp
var seen = new HashSet<int>();
bool hasDuplicate = nums.Any(n => !seen.Add(n));
```

O(n) time, O(n) space.

### 4. Valid anagram

Count up for one word and down for the other.

```csharp
if (a.Length != b.Length) return false;
var count = new Dictionary<char, int>();
for (int i = 0; i < a.Length; i++)
{
    count.TryGetValue(a[i], out var x); count[a[i]] = x + 1;
    count.TryGetValue(b[i], out var y); count[b[i]] = y - 1;
}
return count.Values.All(v => v == 0);
```

O(n) time.

### 5. Product of array except self

No division. Multiply what is on the left, then what is on the right.

```csharp
var result = new int[nums.Length];
int left = 1;
for (int i = 0; i < nums.Length; i++) { result[i] = left; left *= nums[i]; }
int right = 1;
for (int i = nums.Length - 1; i >= 0; i--) { result[i] *= right; right *= nums[i]; }
return result;
```

O(n) time, O(1) extra space.

### 6. Maximum subarray

Kadane's algorithm: extend the run or start again. See [arrays](arrays-and-strings.md). O(n) time.

### 7. Missing number

Numbers 0 to n, one is missing. XOR cancels every pair.

```csharp
int x = nums.Length;
for (int i = 0; i < nums.Length; i++) x ^= i ^ nums[i];
return x;
```

O(n) time, O(1) space.

### 8. Merge sorted array

`a` has `m` values and free space for `b`. Fill from the back.

```csharp
int i = m - 1, j = n - 1, k = m + n - 1;
while (j >= 0)
    a[k--] = (i >= 0 && a[i] > b[j]) ? a[i--] : b[j--];
```

O(m + n) time.

### 9. Remove duplicates from a sorted array

Write each new value once and return the new length.

```csharp
if (nums.Length == 0) return 0;
int w = 1;
for (int r = 1; r < nums.Length; r++)
    if (nums[r] != nums[w - 1]) nums[w++] = nums[r];
return w;
```

O(n) time, O(1) space.

### 10. Majority element

One value appears more than n/2 times. This is the Boyer-Moore vote.

```csharp
int candidate = 0, votes = 0;
foreach (var n in nums)
{
    if (votes == 0) candidate = n;
    votes += n == candidate ? 1 : -1;
}
return candidate;
```

O(n) time, O(1) space. If a majority may not exist, check the count after.

### 11. Top K frequent elements

Group, sort by count, take k.

```csharp
return nums.GroupBy(n => n)
           .OrderByDescending(g => g.Count())
           .Take(k)
           .Select(g => g.Key)
           .ToArray();
```

O(n log n) in the worst case. Follow-up: use buckets for O(n).

### 12. Subarray sum equals K

Count earlier prefix sums equal to `sum - k`.

```csharp
var seen = new Dictionary<int, int> { [0] = 1 };
int sum = 0, count = 0;
foreach (var n in nums)
{
    sum += n;
    if (seen.TryGetValue(sum - k, out var c)) count += c;
    seen.TryGetValue(sum, out var s);
    seen[sum] = s + 1;
}
return count;
```

O(n) time. It works with negative numbers.

## Two pointers, strings and matrix

### 13. Three sum

Find unique triples with sum zero. Sort, fix one, move two pointers.

```csharp
Array.Sort(nums);
var res = new List<int[]>();
for (int i = 0; i < nums.Length - 2; i++)
{
    if (i > 0 && nums[i] == nums[i - 1]) continue;
    int l = i + 1, r = nums.Length - 1;
    while (l < r)
    {
        int s = nums[i] + nums[l] + nums[r];
        if (s < 0) l++;
        else if (s > 0) r--;
        else
        {
            res.Add(new[] { nums[i], nums[l++], nums[r--] });
            while (l < r && nums[l] == nums[l - 1]) l++; // skip repeats
        }
    }
}
return res;
```

O(n²) time.

### 14. Container with most water

Move the shorter wall, because the taller one cannot help.

```csharp
int l = 0, r = h.Length - 1, best = 0;
while (l < r)
{
    best = Math.Max(best, (r - l) * Math.Min(h[l], h[r]));
    if (h[l] < h[r]) l++; else r--;
}
return best;
```

O(n) time.

### 15. Merge intervals

Sort by start, then extend the last interval when they overlap.

```csharp
var result = new List<int[]>();
foreach (var i in intervals.OrderBy(x => x[0]))
{
    var last = result.Count > 0 ? result[result.Count - 1] : null;
    if (last != null && i[0] <= last[1]) last[1] = Math.Max(last[1], i[1]);
    else result.Add(new[] { i[0], i[1] });
}
return result;
```

O(n log n) time.

### 16. Longest common prefix

Shorten the prefix until every word starts with it.

```csharp
if (words.Length == 0) return "";
var prefix = words[0];
foreach (var w in words)
    while (!w.StartsWith(prefix, StringComparison.Ordinal))
        prefix = prefix.Substring(0, prefix.Length - 1);
return prefix;
```

O(total characters × prefix length) in the worst case.

### 17. String compression

Turn `aaabcc` into `a3b1c2`.

```csharp
var sb = new StringBuilder();
for (int i = 0, j; i < s.Length; i = j)
{
    for (j = i; j < s.Length && s[j] == s[i]; j++) { }
    sb.Append(s[i]).Append(j - i);
}
return sb.ToString();
```

O(n) time. It needs `using System.Text;`.

### 18. Is one string a rotation of another?

A rotation of `a` appears inside `a + a`.

```csharp
return a.Length == b.Length && (a + a).Contains(b);
```

Say that `Contains` does the search for you.

### 19. Intersection of two arrays

Put one array in a set, then check the other.

```csharp
var set = new HashSet<int>(a);
var result = b.Where(set.Remove).ToArray(); // Remove stops repeats
```

O(n + m) time.

### 20. Longest palindromic substring

Grow outwards from each centre, for odd and even lengths.

```csharp
int start = 0, length = 0;
for (int c = 0; c < 2 * s.Length - 1; c++)
{
    int l = c / 2, r = l + c % 2;
    while (l >= 0 && r < s.Length && s[l] == s[r]) { l--; r++; }
    if (r - l - 1 > length) { start = l + 1; length = r - l - 1; }
}
return s.Substring(start, length);
```

O(n²) time, O(1) space.

### 21. Trapping rain water

Move the side with the lower wall and add the water there.

```csharp
int l = 0, r = h.Length - 1, leftMax = 0, rightMax = 0, water = 0;
while (l < r)
{
    if (h[l] < h[r]) { leftMax = Math.Max(leftMax, h[l]); water += leftMax - h[l++]; }
    else { rightMax = Math.Max(rightMax, h[r]); water += rightMax - h[r--]; }
}
return water;
```

O(n) time, O(1) space.

### 22. Spiral order of a matrix

Keep four borders and shrink them.

```csharp
var res = new List<int>();
int top = 0, bottom = m.Length - 1, left = 0, right = m[0].Length - 1;
while (top <= bottom && left <= right)
{
    for (int c = left; c <= right; c++) res.Add(m[top][c]);
    top++;
    for (int r = top; r <= bottom; r++) res.Add(m[r][right]);
    right--;
    if (top <= bottom) { for (int c = right; c >= left; c--) res.Add(m[bottom][c]); bottom--; }
    if (left <= right) { for (int r = bottom; r >= top; r--) res.Add(m[r][left]); left++; }
}
return res;
```

O(rows × columns) time.

### 23. Rotate a matrix by 90 degrees

Clockwise: reverse the row order, then swap across the diagonal.

```csharp
Array.Reverse(m);
for (int r = 0; r < m.Length; r++)
    for (int c = r + 1; c < m.Length; c++)
    {
        int t = m[r][c]; m[r][c] = m[c][r]; m[c][r] = t;
    }
```

The matrix is square. O(n²) time, O(1) space.

## Stack and window

### 24. Daily temperatures

Days until a warmer day. Keep waiting indexes on a stack.

```csharp
var res = new int[t.Length];
var stack = new Stack<int>();
for (int i = 0; i < t.Length; i++)
{
    while (stack.Count > 0 && t[stack.Peek()] < t[i])
    {
        int j = stack.Pop();
        res[j] = i - j;
    }
    stack.Push(i);
}
return res;
```

O(n) time.

### 25. Sliding window maximum

Keep indexes in a linked list, with larger values at the front.

```csharp
var q = new LinkedList<int>();
var res = new List<int>();
for (int i = 0; i < nums.Length; i++)
{
    if (q.Count > 0 && q.First.Value <= i - k) q.RemoveFirst();
    while (q.Count > 0 && nums[q.Last.Value] <= nums[i]) q.RemoveLast();
    q.AddLast(i);
    if (i >= k - 1) res.Add(nums[q.First.Value]);
}
return res;
```

O(n) time, O(k) space. Assume `k` is at least 1.

## Next

Go on to [problems 26 to 50](must-do-problems-26-to-50.md).
