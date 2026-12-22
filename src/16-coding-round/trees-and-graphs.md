# Trees and graphs

> Type: B · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

A **tree** has one root, and each node has children. A **graph** is nodes joined by edges and may have loops. **DFS** goes deep first. **BFS** goes level by level.

```csharp
public class TreeNode
{
    public int Value;
    public TreeNode Left, Right;
    public TreeNode(int value) { Value = value; }
}
```

## Problem 1: Depth of a tree

Return the number of nodes on the longest path from root to leaf.

## What the interviewer is checking

Whether you can write clean recursion with a base case.

## Think before you code

An empty tree has depth 0. Otherwise it is 1 plus the deeper child.

## Solution

```csharp
public static int Depth(TreeNode node)
{
    if (node == null) return 0; // base case
    return 1 + Math.Max(Depth(node.Left), Depth(node.Right));
}
```

Time O(n). Space O(h), where h is the height. A one-sided tree gives h = n.

## Dry run

Root 1 with left child 2, which has child 3. Depth of 3 is 1, of 2 is 2, of 1 is 3.

## Edge cases

- Empty tree: 0.
- Very deep tree: recursion can overflow the stack. Use a queue or stack.

## Follow-up versions

- Check if a tree is balanced.

## Remember this

- Write the `null` case first.

## Problem 2: Level order traversal

Return the values level by level.

## What the interviewer is checking

Whether you know BFS with a queue.

## Think before you code

Put the root in a queue. Process exactly the nodes of one level, and add their children.

## Solution

```csharp
public static List<List<int>> Levels(TreeNode root)
{
    var result = new List<List<int>>();
    if (root == null) return result;

    var queue = new Queue<TreeNode>();
    queue.Enqueue(root);
    while (queue.Count > 0)
    {
        int size = queue.Count; // fix the size before adding children
        var level = new List<int>();
        for (int i = 0; i < size; i++)
        {
            var node = queue.Dequeue();
            level.Add(node.Value);
            if (node.Left != null) queue.Enqueue(node.Left);
            if (node.Right != null) queue.Enqueue(node.Right);
        }
        result.Add(level);
    }
    return result;
}
```

Time O(n), space O(n).

## Dry run

Root 1 with children 2 and 3. Level one is `[1]`. The queue then holds 2 and 3, giving `[2, 3]`.

## Edge cases

- Empty tree: empty list.

## Follow-up versions

- Zigzag order, or only the right side view.

## Remember this

- Save `queue.Count` to separate levels.

## Problem 3: Validate a binary search tree

In a **BST**, all left values are smaller and all right values are larger.

## What the interviewer is checking

Whether you check the whole subtree, not only the direct children.

## Think before you code

Pass down the allowed range. Each step narrows it.

## Solution

```csharp
public static bool IsBst(TreeNode root) => Check(root, long.MinValue, long.MaxValue);

private static bool Check(TreeNode node, long min, long max)
{
    if (node == null) return true;
    if (node.Value <= min || node.Value >= max) return false;

    return Check(node.Left, min, node.Value)
        && Check(node.Right, node.Value, max);
}
```

`long` limits let the tree hold `int.MinValue` and `int.MaxValue`. Time O(n), space O(h).

## Dry run

Root 5, right child 8, whose left child is 4. Node 4 must be between 5 and 8. It is not, so return false.

## Edge cases

- Duplicates: this code rejects them. Ask for the rule.
- Empty tree: valid.

## Follow-up versions

- Do an in-order walk and check that values only increase.

## Remember this

- A BST rule covers the whole subtree.

## Problem 4: Number of islands

In a grid of `'1'` (land) and `'0'` (water), count the islands. Cells join up, down, left and right.

## What the interviewer is checking

Whether you can treat a grid as a graph.

## Think before you code

Scan the grid. Each new land cell is a new island. Visit all its land and mark it.

## Solution

```csharp
public static int CountIslands(char[][] grid)
{
    int count = 0;
    for (int r = 0; r < grid.Length; r++)
        for (int c = 0; c < grid[r].Length; c++)
            if (grid[r][c] == '1')
            {
                count++;
                Sink(grid, r, c);
            }
    return count;
}

private static void Sink(char[][] g, int r, int c)
{
    if (r < 0 || r >= g.Length || c < 0 || c >= g[r].Length || g[r][c] != '1')
        return;

    g[r][c] = '0'; // mark as visited (this changes the input)
    Sink(g, r + 1, c);
    Sink(g, r - 1, c);
    Sink(g, r, c + 1);
    Sink(g, r, c - 1);
}
```

Time O(rows × columns). Space can be O(rows × columns) for the recursion.

## Dry run

Rows `110` and `001`. Cell (0,0) starts island one and removes (0,1). Cell (1,2) starts island two.

## Edge cases

- Empty grid: 0.
- Ask if you may change the input. If not, keep a `visited` array.

## Follow-up versions

- Largest island size: return the number of cells from the search.
- Course order with prerequisites: use topological sort.

## Remember this

- Always mark visited, or a graph search can loop forever.
