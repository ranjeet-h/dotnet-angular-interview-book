# Must-do problems 26 to 50

> Type: Guide · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

These use the `ListNode` class from [linked lists](linked-lists.md) and the `TreeNode` class from [trees and graphs](trees-and-graphs.md). Problems 1 to 25 are in [the first set](must-do-problems-1-to-25.md).

## Linked lists and design

### 26. Remove the nth node from the end

Keep a gap of n nodes between two pointers.

```csharp
var dummy = new ListNode(0, head);
ListNode fast = dummy, slow = dummy;
for (int i = 0; i < n; i++) fast = fast.Next;
while (fast.Next != null) { fast = fast.Next; slow = slow.Next; }
slow.Next = slow.Next.Next;
return dummy.Next;
```

O(length) time. Assume `n` is valid.

### 27. Add two numbers stored as lists

Digits are stored in reverse order. Carry like on paper.

```csharp
var dummy = new ListNode(0);
var tail = dummy;
int carry = 0;
while (a != null || b != null || carry > 0)
{
    int sum = carry + (a?.Value ?? 0) + (b?.Value ?? 0);
    carry = sum / 10;
    tail = tail.Next = new ListNode(sum % 10);
    a = a?.Next;
    b = b?.Next;
}
return dummy.Next;
```

O(max of both lengths) time.

### 28. Palindrome linked list

The simple way copies values into a list. Then use two pointers.

```csharp
var v = new List<int>();
for (var p = head; p != null; p = p.Next) v.Add(p.Value);
for (int i = 0, j = v.Count - 1; i < j; i++, j--)
    if (v[i] != v[j]) return false;
return true;
```

O(n) time and space. Follow-up: reverse the second half for O(1) space.

### 29. Intersection of two lists

Each pointer walks both lists, so both travel the same distance.

```csharp
ListNode p = a, q = b;
while (p != q)
{
    p = p == null ? b : p.Next;
    q = q == null ? a : q.Next;
}
return p; // null when they never meet
```

O(n + m) time, O(1) space.

### 30. LRU cache

Remove the least recently used item when full. A dictionary finds nodes and a linked list keeps order.

```csharp
public class LruCache
{
    private readonly int _capacity;
    private readonly Dictionary<int, LinkedListNode<KeyValuePair<int, int>>> _map =
        new Dictionary<int, LinkedListNode<KeyValuePair<int, int>>>();
    private readonly LinkedList<KeyValuePair<int, int>> _order =
        new LinkedList<KeyValuePair<int, int>>();

    public LruCache(int capacity) => _capacity = capacity; // at least 1

    public int Get(int key)
    {
        if (!_map.TryGetValue(key, out var node)) return -1;
        _order.Remove(node);
        _order.AddFirst(node); // now the most recent
        return node.Value.Value;
    }

    public void Put(int key, int value)
    {
        if (_map.TryGetValue(key, out var old)) _order.Remove(old);
        else if (_map.Count == _capacity)
        {
            _map.Remove(_order.Last.Value.Key);
            _order.RemoveLast();
        }
        _map[key] = _order.AddFirst(new KeyValuePair<int, int>(key, value));
    }
}
```

Both calls are O(1) on average. It is not thread safe.

## Trees

### 31. Invert a binary tree

```csharp
TreeNode Invert(TreeNode n)
{
    if (n == null) return null;
    var left = n.Left;
    n.Left = Invert(n.Right);
    n.Right = Invert(left);
    return n;
}
```

O(n) time.

### 32. Symmetric tree

Compare the left side with the mirror of the right side.

```csharp
bool Mirror(TreeNode a, TreeNode b)
{
    if (a == null || b == null) return a == b;
    return a.Value == b.Value && Mirror(a.Left, b.Right) && Mirror(a.Right, b.Left);
}
// answer: root == null || Mirror(root.Left, root.Right)
```

O(n) time.

### 33. Lowest common ancestor in a BST

Walk down until the two values split.

```csharp
while (root != null)
{
    if (p < root.Value && q < root.Value) root = root.Left;
    else if (p > root.Value && q > root.Value) root = root.Right;
    else return root;
}
return null;
```

O(height) time. Assume both values are in the tree.

### 34. Diameter of a binary tree

The longest path, counted in edges.

```csharp
int Diameter(TreeNode root)
{
    int best = 0;
    int Height(TreeNode n)
    {
        if (n == null) return 0;
        int l = Height(n.Left), r = Height(n.Right);
        best = Math.Max(best, l + r);
        return 1 + Math.Max(l, r);
    }
    Height(root);
    return best;
}
```

O(n) time. Local functions need C# 7.

### 35. Kth smallest in a BST

An in-order walk visits values from small to large.

```csharp
var stack = new Stack<TreeNode>();
var node = root;
while (node != null || stack.Count > 0)
{
    while (node != null) { stack.Push(node); node = node.Left; }
    node = stack.Pop();
    if (--k == 0) return node.Value;
    node = node.Right;
}
throw new ArgumentOutOfRangeException(nameof(k));
```

O(height + k) time.

### 36. Right side view

Use level order and keep the last node of each level.

```csharp
var res = new List<int>();
var q = new Queue<TreeNode>();
if (root != null) q.Enqueue(root);
while (q.Count > 0)
{
    int size = q.Count;
    for (int i = 0; i < size; i++)
    {
        var n = q.Dequeue();
        if (i == size - 1) res.Add(n.Value);
        if (n.Left != null) q.Enqueue(n.Left);
        if (n.Right != null) q.Enqueue(n.Right);
    }
}
return res;
```

O(n) time.

### 37. Path sum

Is there a root to leaf path with this total?

```csharp
bool HasPath(TreeNode n, int target)
{
    if (n == null) return false;
    if (n.Left == null && n.Right == null) return n.Value == target;
    return HasPath(n.Left, target - n.Value) || HasPath(n.Right, target - n.Value);
}
```

O(n) time.

## Graphs

### 38. Course schedule

Can you finish all courses? This fails only when there is a cycle. Each pair is `[course, prerequisite]`.

```csharp
var next = new List<int>[n];
var needs = new int[n];
for (int i = 0; i < n; i++) next[i] = new List<int>();
foreach (var p in pairs) { next[p[1]].Add(p[0]); needs[p[0]]++; }

var q = new Queue<int>(Enumerable.Range(0, n).Where(i => needs[i] == 0));
int done = 0;
while (q.Count > 0)
{
    var c = q.Dequeue();
    done++;
    foreach (var d in next[c])
        if (--needs[d] == 0) q.Enqueue(d);
}
return done == n;
```

O(courses + pairs) time.

### 39. Clone a graph

Keep a map from old node to new node, so loops do not repeat.

```csharp
// class Node { int Value; List<Node> Neighbors = new List<Node>(); }
var map = new Dictionary<Node, Node>();
Node Clone(Node n)
{
    if (n == null) return null;
    if (map.TryGetValue(n, out var copy)) return copy;
    map[n] = copy = new Node { Value = n.Value };
    foreach (var x in n.Neighbors) copy.Neighbors.Add(Clone(x));
    return copy;
}
```

O(nodes + edges) time.

### 40. Rotting oranges

0 is empty, 1 is fresh, 2 is rotten. Spread from all rotten ones at once.

```csharp
var q = new Queue<int[]>();
int fresh = 0, minutes = 0;
for (int r = 0; r < g.Length; r++)
    for (int c = 0; c < g[r].Length; c++)
    {
        if (g[r][c] == 2) q.Enqueue(new[] { r, c });
        if (g[r][c] == 1) fresh++;
    }
var dirs = new[] { new[] { 1, 0 }, new[] { -1, 0 }, new[] { 0, 1 }, new[] { 0, -1 } };
while (q.Count > 0 && fresh > 0)
{
    minutes++;
    for (int size = q.Count; size > 0; size--)
    {
        var cell = q.Dequeue();
        foreach (var d in dirs)
        {
            int r = cell[0] + d[0], c = cell[1] + d[1];
            if (r < 0 || r >= g.Length || c < 0 || c >= g[r].Length || g[r][c] != 1) continue;
            g[r][c] = 2;
            fresh--;
            q.Enqueue(new[] { r, c });
        }
    }
}
return fresh == 0 ? minutes : -1;
```

O(rows × columns) time.

## Searching and backtracking

### 41. Kth largest element

Sorting is O(n log n). A small heap is O(n log k) on .NET 6 and later.

```csharp
var heap = new PriorityQueue<int, int>(); // smallest comes out first
foreach (var n in nums)
{
    heap.Enqueue(n, n);
    if (heap.Count > k) heap.Dequeue();
}
return heap.Peek();
```

On .NET Framework, use `nums.OrderByDescending(x => x).ElementAt(k - 1)`.

### 42. Smallest item in a rotated array

Compare the middle with the right end. Values are different.

```csharp
int lo = 0, hi = a.Length - 1;
while (lo < hi)
{
    int mid = lo + (hi - lo) / 2;
    if (a[mid] > a[hi]) lo = mid + 1;
    else hi = mid;
}
return a[lo];
```

O(log n) time.

### 43. Search a 2D matrix

Each row is sorted and starts after the previous row ends. Treat it as one array.

```csharp
int rows = m.Length, cols = m[0].Length, lo = 0, hi = rows * cols - 1;
while (lo <= hi)
{
    int mid = lo + (hi - lo) / 2;
    int v = m[mid / cols][mid % cols];
    if (v == target) return true;
    if (v < target) lo = mid + 1; else hi = mid - 1;
}
return false;
```

O(log(rows × cols)) time.

### 44. Koko eating bananas

Find the slowest speed that finishes all piles in `h` hours. Binary search the speed.

```csharp
int lo = 1, hi = piles.Max();
while (lo < hi)
{
    int mid = lo + (hi - lo) / 2;
    long hours = piles.Sum(p => (p + (long)mid - 1) / mid); // round up
    if (hours <= h) hi = mid;
    else lo = mid + 1;
}
return lo;
```

O(n log max) time. Assume `h` is at least the number of piles.

### 45. Permutations

Pick each unused item, go deeper, then undo.

```csharp
var res = new List<int[]>();
var cur = new List<int>();
var used = new bool[nums.Length];
void Go()
{
    if (cur.Count == nums.Length) { res.Add(cur.ToArray()); return; }
    for (int i = 0; i < nums.Length; i++)
    {
        if (used[i]) continue;
        used[i] = true; cur.Add(nums[i]);
        Go();
        used[i] = false; cur.RemoveAt(cur.Count - 1);
    }
}
Go();
return res;
```

O(n × n!) time.

### 46. Combination sum

Each number may be used again. All numbers are positive.

```csharp
var res = new List<int[]>();
var cur = new List<int>();
void Go(int start, int left)
{
    if (left == 0) { res.Add(cur.ToArray()); return; }
    for (int i = start; i < nums.Length; i++)
    {
        if (nums[i] > left) continue;
        cur.Add(nums[i]);
        Go(i, left - nums[i]); // i, not i + 1, allows reuse
        cur.RemoveAt(cur.Count - 1);
    }
}
Go(0, target);
return res;
```

Exponential time.

### 47. Generate parentheses

Add `(` while you can. Add `)` only when it has a partner.

```csharp
var res = new List<string>();
void Go(string s, int open, int close)
{
    if (s.Length == 2 * n) { res.Add(s); return; }
    if (open < n) Go(s + "(", open + 1, close);
    if (close < open) Go(s + ")", open, close + 1);
}
Go("", 0, 0);
return res;
```

Exponential time. For n = 3 there are 5 results.

## Dynamic programming

### 48. Longest increasing subsequence

For each item, extend the best earlier smaller item.

```csharp
var len = new int[nums.Length];
int best = 0;
for (int i = 0; i < nums.Length; i++)
{
    len[i] = 1;
    for (int j = 0; j < i; j++)
        if (nums[j] < nums[i]) len[i] = Math.Max(len[i], len[j] + 1);
    best = Math.Max(best, len[i]);
}
return best;
```

O(n²) time. Follow-up: binary search gives O(n log n).

### 49. Longest common subsequence

Fill a table. Equal letters extend the diagonal value.

```csharp
var dp = new int[a.Length + 1, b.Length + 1];
for (int i = 1; i <= a.Length; i++)
    for (int j = 1; j <= b.Length; j++)
        dp[i, j] = a[i - 1] == b[j - 1]
            ? dp[i - 1, j - 1] + 1
            : Math.Max(dp[i - 1, j], dp[i, j - 1]);
return dp[a.Length, b.Length];
```

O(n × m) time and space.

### 50. Word break

Can the string be split into dictionary words?

```csharp
var set = new HashSet<string>(words);
var ok = new bool[s.Length + 1];
ok[0] = true;
for (int end = 1; end <= s.Length; end++)
    for (int start = 0; start < end && !ok[end]; start++)
        ok[end] = ok[start] && set.Contains(s.Substring(start, end - start));
return ok[s.Length];
```

About O(n²) checks, plus the cost of each substring.
