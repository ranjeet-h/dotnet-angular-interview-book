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

## Problem 5: Shortest path in an unweighted graph

Cities are joined by roads with no distances. Find the fewest roads from city 0 to city 3. Edges are 0-1, 0-2, 1-3 and 2-3. The answer is 2.

## What the interviewer is checking

Whether you know that BFS gives the shortest path when all edges cost the same.

## Think before you code

Visit cities level by level. The first time you reach the target is the shortest. Mark a city when you add it, not when you remove it.

## Solution

```csharp
public static int ShortestPath(List<int>[] neighbours, int start, int target)
{
    var distance = new int[neighbours.Length];
    for (int i = 0; i < distance.Length; i++) distance[i] = -1; // -1 means not seen

    var queue = new Queue<int>();
    distance[start] = 0;
    queue.Enqueue(start);

    while (queue.Count > 0)
    {
        int city = queue.Dequeue();
        if (city == target) return distance[city];

        foreach (var next in neighbours[city])
            if (distance[next] == -1)
            {
                distance[next] = distance[city] + 1; // mark now, so it is added once
                queue.Enqueue(next);
            }
    }
    return -1; // no road
}
```

Time O(cities + roads), space O(cities).

## Dry run

City 0 adds 1 and 2 with distance 1. City 1 adds 3 with distance 2. City 2 sees 3 is already marked. City 3 is removed and returns 2.

## Edge cases

- Start equals target: 0.
- No path: -1.
- Roads with different lengths: use Dijkstra's algorithm instead.

## Follow-up versions

- Return the cities on the path. Keep a `parent` array.
- Shortest path in a grid with walls.

## Remember this

- Equal costs means BFS.

## Problem 6: Build a tree from flat rows

A table stores a menu as rows with `Id` and `ParentId`. Turn the rows into a tree.

## What the interviewer is checking

Whether you can avoid searching the whole list for every row. Full stack rounds often ask this.

## Think before you code

First put every item in a dictionary by id. Then attach each item to its parent. Two passes are enough, in any row order.

## Solution

```csharp
public class MenuItem
{
    public int Id { get; set; }
    public int? ParentId { get; set; }
    public string Name { get; set; }
    public List<MenuItem> Children { get; } = new List<MenuItem>();
}

public static List<MenuItem> BuildTree(List<MenuItem> rows)
{
    var byId = rows.ToDictionary(r => r.Id);
    var roots = new List<MenuItem>();

    foreach (var row in rows)
    {
        if (row.ParentId == null) roots.Add(row);
        else if (byId.TryGetValue(row.ParentId.Value, out var parent)) parent.Children.Add(row);
        // else: the parent is missing; log it or treat it as a root
    }
    return roots;
}
```

Time O(n), space O(n). `ToDictionary` throws if two rows share an id.

## Dry run

Rows: 1 (no parent), 2 (parent 1), 3 (parent 2). The dictionary holds three items. Item 1 is a root. Item 2 goes under 1. Item 3 goes under 2.

## Edge cases

- A child comes before its parent in the list: still fine.
- A missing parent: decide what to do and say it.
- A loop such as 1 under 2 and 2 under 1: neither is reachable from a root.

## Follow-up versions

- Print the tree with indents using recursion.
- Load it from SQL Server with a recursive CTE (common table expression).
- Show it in Angular with a component that renders itself for each child.

## Remember this

- Dictionary first, then link.

## Interview questions

### Q1. DFS or BFS: how do you choose?

**Say this first:** BFS finds the shortest path when edges cost the same. DFS is short to write and good for visiting everything.

<details>
<summary>Deeper answer</summary>

BFS memory grows with the width of the graph. DFS memory grows with its depth.

</details>

**Follow-ups:**
- Which one detects a cycle?

**Avoid saying:** "BFS is always better."

### Q2. How do you store a graph in code?

**Say this first:** Usually as an adjacency list: for each node, a list of its neighbours. It uses space for nodes plus edges.

<details>
<summary>Deeper answer</summary>

An adjacency matrix is a grid of size nodes × nodes. Checking one edge is O(1), but the memory is large for big sparse graphs.

</details>

**Follow-ups:**
- What would you use for one lakh nodes with few edges?

**Avoid saying:** "A matrix is always fine."

### Q3. Why can tree code fail on real data?

**Say this first:** Real data may have a loop or a very deep chain. Recursion can then overflow the stack.

<details>
<summary>Deeper answer</summary>

Keep a visited set when the data comes from users. Also limit the depth, or use your own stack.

</details>

**Follow-ups:**
- How would you stop a manager loop in an organisation chart?

**Avoid saying:** "The database will never contain a loop."

## Common mistakes

- Marking nodes as visited too late, so they enter the queue many times.
- Checking only the direct children in a binary search tree.
- Forgetting the `null` case.
- Searching the whole list for each parent, which is O(n²).

## The four tree walks

| Walk | Order | Use |
|---|---|---|
| Pre-order | Node, left, right | Copy a tree, print an outline |
| In-order | Left, node, right | Sorted values of a binary search tree |
| Post-order | Left, right, node | Delete or add up from the bottom |
| Level order | Row by row | Shortest depth, row views |

```csharp
public static void InOrder(TreeNode node, List<int> output)
{
    if (node == null) return;
    InOrder(node.Left, output);
    output.Add(node.Value);   // move this line up or down for the other walks
    InOrder(node.Right, output);
}
```

## More questions they may ask

| Question | Hint |
|---|---|
| Are two trees the same? | Compare node by node with recursion |
| Mirror a tree | Swap the children at every node |
| Lowest common parent | In a search tree, follow the values |
| Order courses with prerequisites | Count incoming edges, then take zeros first |
| Find a loop in a directed graph | Track nodes on the current path |
