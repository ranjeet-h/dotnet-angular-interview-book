# Collections: Stack, Queue, LinkedList, sorted and legacy collections

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A support app must handle tickets in the order they arrive. Another screen needs an "Undo" button that removes the last change first. A report must show customers sorted by name, and the list keeps changing.

You can do all of this with a `List<T>`, but the code gets messy and slow. .NET gives a special collection for each job. Old projects also use `ArrayList` and `Hashtable`. Interviewers ask why those are now called "legacy", which means old and not used for new code.

## The idea in plain words

Picture places you see every day.

- A **stack of plates** at a wedding buffet is a `Stack<T>`. You take the top plate, which was the last one put down. This is **LIFO**: last in, first out.
- A **railway ticket queue** is a `Queue<T>`. The first person in line is served first. This is **FIFO**: first in, first out.
- A **hospital emergency desk** is a `PriorityQueue<TElement, TPriority>`. The most serious case goes first, not the earliest.
- A **train of coaches** is a `LinkedList<T>`. Each coach holds hands with the coach in front and behind. You can add a coach in the middle without moving the others.
- A **dictionary book** is a `SortedDictionary<TKey, TValue>`. Words always stay in alphabetical order.

These collections live in `System.Collections.Generic`. The legacy ones, `ArrayList` and `Hashtable`, live in `System.Collections`. They store everything as `object`.

## How it works

1. **Stack&lt;T&gt;** keeps items in an array. `Push` adds on top. `Pop` removes the top item. `Peek` reads the top item without removing it.
2. **Queue&lt;T&gt;** keeps items in a ring-shaped array. `Enqueue` adds at the back. `Dequeue` removes from the front. `Peek` reads the front.
3. **PriorityQueue&lt;TElement, TPriority&gt;** (.NET 6 and later) keeps items in a **min-heap**. A min-heap is a tree where the smallest priority value is always at the top. So `Dequeue` gives the lowest number first.
4. **LinkedList&lt;T&gt;** is a doubly linked list. Each item sits in a `LinkedListNode<T>` that points to the next and previous node. Adding or removing a node you already hold is O(1). Finding an item is O(n), and there is no index.
5. **SortedDictionary&lt;TKey, TValue&gt;** keeps keys in a **red-black tree**. That is a tree that keeps itself balanced. Add, remove and find are O(log n).
6. **SortedList&lt;TKey, TValue&gt;** keeps keys in a sorted array, with values in a second array. It uses less memory and allows index access. But inserting in the middle shifts items, so it is O(n).
7. **SortedSet&lt;T&gt;** is a red-black tree of unique items. It gives `Min`, `Max` and ranges.
8. **ArrayList** and **Hashtable** are the pre-generics versions of `List<T>` and `Dictionary`. They store `object`. So value types get **boxed**, which means wrapped in an object on the heap. You also need a cast to read items.

| Collection | Order | Add | Remove | Find | Index access |
| --- | --- | --- | --- | --- | --- |
| `Stack<T>` | Last in, first out | O(1) | O(1), top only | O(n) | No |
| `Queue<T>` | First in, first out | O(1) | O(1), front only | O(n) | No |
| `PriorityQueue<E, P>` | Lowest priority first | O(log n) | O(log n) | No | No |
| `LinkedList<T>` | Insertion order | O(1) | O(1) with the node | O(n) | No |
| `SortedDictionary<K, V>` | Sorted by key | O(log n) | O(log n) | O(log n) | No |
| `SortedList<K, V>` | Sorted by key | O(n) | O(n) | O(log n) | Yes |
| `SortedSet<T>` | Sorted | O(log n) | O(log n) | O(log n) | No |

## Code you would write at work

**Stack&lt;T&gt;** to check brackets in a formula field. Works on every .NET version:

```csharp
static bool IsBalanced(string text)
{
    var open = new Stack<char>();
    foreach (char c in text)
    {
        if (c == '(' || c == '[' || c == '{') open.Push(c);          // remember the opener
        else if (c == ')' || c == ']' || c == '}')
        {
            if (open.Count == 0) return false;                       // closer with no opener
            char last = open.Pop();                                  // the latest opener must match
            if ((c == ')' && last != '(') || (c == ']' && last != '[') || (c == '}' && last != '{'))
                return false;
        }
    }
    return open.Count == 0;                                          // nothing left open
}
```

**Queue&lt;T&gt;** for work in arrival order:

```csharp
var pending = new Queue<EmailJob>();
pending.Enqueue(new EmailJob("welcome", "a@x.com"));
pending.Enqueue(new EmailJob("invoice", "b@x.com"));

while (pending.Count > 0)
{
    EmailJob job = pending.Dequeue();   // the oldest job goes first
    Send(job);
}
// Dequeue on an empty queue throws InvalidOperationException.
// In .NET Core 2.0 and later, TryDequeue returns false instead.
```

**PriorityQueue** for "most urgent first" (.NET 6 and later):

```csharp
var tickets = new PriorityQueue<string, int>();
tickets.Enqueue("Password reset", 3);
tickets.Enqueue("Site down", 1);
tickets.Enqueue("New feature", 5);

while (tickets.TryDequeue(out string ticket, out int priority))
{
    Console.WriteLine($"{priority}: {ticket}"); // 1: Site down, then 3, then 5
}
```

**LinkedList plus Dictionary** for an LRU cache. LRU means "least recently used": when full, drop the item nobody used for the longest time.

```csharp
// C# 7.3. On .NET Framework 4.6.1, tuples need the System.ValueTuple NuGet package.
public class LruCache<TKey, TValue>
{
    private readonly int _capacity;
    private readonly Dictionary<TKey, LinkedListNode<(TKey Key, TValue Value)>> _map;
    private readonly LinkedList<(TKey Key, TValue Value)> _order = new LinkedList<(TKey, TValue)>();

    public LruCache(int capacity)
    {
        _capacity = capacity;
        _map = new Dictionary<TKey, LinkedListNode<(TKey, TValue)>>(capacity);
    }

    public bool TryGet(TKey key, out TValue value)
    {
        if (_map.TryGetValue(key, out var node))
        {
            _order.Remove(node);      // O(1), because we hold the node
            _order.AddFirst(node);    // front = most recently used
            value = node.Value.Value;
            return true;
        }
        value = default;
        return false;
    }

    public void Put(TKey key, TValue value)
    {
        if (_map.TryGetValue(key, out var old)) _order.Remove(old);
        else if (_map.Count == _capacity)
        {
            _map.Remove(_order.Last.Value.Key);   // back = least recently used
            _order.RemoveLast();
        }
        _map[key] = _order.AddFirst((key, value));
    }
}
```

**SortedDictionary** to keep a live, sorted price list:

```csharp
var prices = new SortedDictionary<string, decimal>(StringComparer.OrdinalIgnoreCase);
prices["Tea"] = 15m;
prices["Coffee"] = 25m;
prices["Biscuit"] = 10m;

foreach (var p in prices) Console.WriteLine($"{p.Key}: {p.Value}"); // Biscuit, Coffee, Tea
```

**Legacy code you will meet** in .NET Framework projects:

```csharp
var list = new ArrayList();
list.Add(10);          // int is boxed into an object
list.Add("ten");       // compiles: ArrayList takes any type
int n = (int)list[0];  // you must cast; a wrong cast fails only at run time

var table = new Hashtable();
table["MH"] = "Maharashtra";
object missing = table["XX"];   // returns null; Dictionary would throw
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 1.0 and 1.1 | Only non-generic collections: `ArrayList`, `Hashtable`, `Stack`, `Queue`, `SortedList`. Everything is `object`. | "Before generics, everything was `object`, so we had boxing and casts." |
| .NET Framework 2.0 to 4.8 | Generic `Stack<T>`, `Queue<T>`, `LinkedList<T>`, `SortedList<K, V>`, `SortedDictionary<K, V>` since 2.0. `SortedSet<T>` since 4.0. No `TryPop` or `TryDequeue`. | "On 4.6.1 I check `Count` before `Pop` or `Dequeue`." |
| .NET Core 2.0 and later | `Stack<T>.TryPop`, `TryPeek` and `Queue<T>.TryDequeue`, `TryPeek` are added. | "In Core I use `TryDequeue`, so an empty queue does not throw." |
| .NET 6 and later | `PriorityQueue<TElement, TPriority>` is added. | "Since .NET 6 there is a built-in priority queue, a min-heap." |
| .NET 9 and later | A generic `OrderedDictionary<TKey, TValue>` keeps insertion order with key lookup. | "For a dictionary that keeps insertion order, .NET 9 has a generic version." |
| All versions | `ArrayList` and `Hashtable` still exist but are legacy. Microsoft advises generic collections for new code. | "I use them only when old code or an old API needs them." |

## Interview questions

### Q1. What is the difference between a Stack and a Queue?

**Say this first:** A stack is last in, first out, like a pile of plates. A queue is first in, first out, like a ticket line. Stack uses `Push` and `Pop`. Queue uses `Enqueue` and `Dequeue`.

<details>
<summary>Deeper answer</summary>

Use a stack for undo history, bracket matching, going back in a navigation history, and depth-first search. Use a queue for jobs in arrival order, message processing and breadth-first search.

Both are backed by arrays, so adding and removing at the ends is O(1). `Pop` and `Dequeue` on an empty collection throw `InvalidOperationException`. In .NET Core 2.0 and later, `TryPop` and `TryDequeue` return `false` instead.

`foreach` on a stack goes from top to bottom. `foreach` on a queue goes from front to back. Neither loop removes items.

</details>

**Follow-ups:**
- How would you build a queue using two stacks?
- Which one does recursion use inside the runtime? (the call stack)

**Avoid saying:** "A queue can remove from both ends." That is a deque. .NET has no built-in deque class; `LinkedList<T>` can act as one.

### Q2. What is the difference between ArrayList and List&lt;T&gt;?

**Say this first:** `ArrayList` stores everything as `object`, so it is not type-safe. Value types get boxed, and you need a cast to read items. `List<T>` is generic, type-safe and has no boxing. Use `List<T>` for all new code.

<details>
<summary>Deeper answer</summary>

With `ArrayList`, you can add an `int` and a `string` to the same list. A wrong cast fails only at run time with `InvalidCastException`. With `List<int>`, the compiler stops you. Boxing creates a small object on the heap for each value. That costs memory and adds work for the garbage collector.

`ArrayList` came in .NET Framework 1.0. Generics came in 2.0.

</details>

**Follow-ups:**
- What is boxing and unboxing?
- Is there any reason to use `ArrayList` today? (only old code or an old API)

**Avoid saying:** "ArrayList is faster because it has no type checks." It is slower for value types because of boxing.

### Q3. What is the difference between Hashtable and Dictionary?

**Say this first:** `Dictionary<TKey, TValue>` is generic and type-safe. `Hashtable` stores keys and values as `object`. For a missing key, `Hashtable` returns `null`, but `Dictionary` throws `KeyNotFoundException`.

<details>
<summary>Deeper answer</summary>

| | Hashtable | Dictionary&lt;TKey, TValue&gt; |
| --- | --- | --- |
| Types | `object` | Generic |
| Boxing for value types | Yes | No |
| Missing key with indexer | Returns `null` | Throws `KeyNotFoundException` |
| Thread safety | Safe for many readers and one writer | Not safe for any writer |
| Namespace | `System.Collections` | `System.Collections.Generic` |

For many writers, neither is right. Use `ConcurrentDictionary`.

</details>

**Follow-ups:**
- What is `Hashtable.Synchronized`?
- Where will you still see `Hashtable` or similar types? (old code, `NameValueCollection` in `Request.QueryString` in MVC 5 and WebForms)

**Avoid saying:** "Hashtable is thread-safe, so use it for caches." It is safe for one writer only.

### Q4. When would you use a LinkedList&lt;T&gt;?

**Say this first:** I use a linked list when I must add or remove items in the middle often, and I already hold the node. Then each change is O(1). The classic example is an LRU cache, with a dictionary pointing to linked list nodes.

<details>
<summary>Deeper answer</summary>

A `LinkedList<T>` has no index. Finding an item is O(n). Each node is a separate object, so it uses more memory than a `List<T>`. It is also slower to loop over, because the nodes are spread out in memory.

So in normal code, `List<T>` wins. Pick `LinkedList<T>` only when you need O(1) insert and remove at a known node. `AddFirst`, `AddLast`, `AddBefore` and `AddAfter` all return the new node, so you can keep it.

</details>

**Follow-ups:**
- How would you design an LRU cache?
- Is `LinkedList<T>` singly or doubly linked? (doubly)

**Avoid saying:** "LinkedList is faster than List for everything." It is slower for search, index and loops.

### Q5. What is the difference between SortedList and SortedDictionary?

**Say this first:** Both keep keys sorted. `SortedList` uses two sorted arrays, so it uses less memory and allows index access. `SortedDictionary` uses a balanced tree, so adding and removing is faster for large data that changes often.

<details>
<summary>Deeper answer</summary>

- `SortedList<K, V>`: find O(log n) with binary search. Insert and remove are O(n), because items shift. Fast if you add data already in sorted order.
- `SortedDictionary<K, V>`: find, insert and remove are all O(log n). Each item is a tree node, so it uses more memory.

Rule: data loaded once and read many times, use `SortedList`. Data that keeps changing, use `SortedDictionary`.

</details>

**Follow-ups:**
- What is `SortedSet<T>`? (sorted unique items, with `Min`, `Max` and `GetViewBetween`)
- Can a sorted dictionary use a custom order? (yes, pass an `IComparer<TKey>`)

**Avoid saying:** "SortedList is a List that sorts itself." It is a key and value collection.

### Q6. What is a PriorityQueue in .NET?

**Say this first:** `PriorityQueue<TElement, TPriority>` came in .NET 6. Each item has a priority, and `Dequeue` returns the item with the lowest priority value. Inside it is a min-heap, so add and remove are O(log n).

<details>
<summary>Deeper answer</summary>

Items with the same priority do not keep their arrival order. So it is not a "stable" queue. If order matters for ties, add a sequence number to the priority, for example a tuple `(priority, sequence)`.

For the highest value first, pass a reversed comparer: `Comparer<int>.Create((a, b) => b.CompareTo(a))`.

On .NET Framework there is no built-in priority queue. Teams used `SortedSet<T>` or wrote a small heap.

</details>

**Follow-ups:**
- How do you get the highest priority first?
- How would you find the top 3 orders by value from a stream of orders?

**Avoid saying:** "PriorityQueue is sorted, so foreach gives items in order." `UnorderedItems` gives no order.

### Q7. How would you build a queue using two stacks?

**Say this first:** Push new items onto an "in" stack. To dequeue, pop from an "out" stack. When the "out" stack is empty, move all items from "in" to "out". That reverses them, so the oldest item ends up on top.

<details>
<summary>Deeper answer</summary>

```csharp
public class TwoStackQueue<T>
{
    private readonly Stack<T> _in = new Stack<T>();
    private readonly Stack<T> _out = new Stack<T>();

    public void Enqueue(T item) => _in.Push(item);

    public T Dequeue()
    {
        if (_out.Count == 0)
            while (_in.Count > 0) _out.Push(_in.Pop()); // reverse once
        return _out.Pop(); // throws if both are empty
    }
}
```

Each item moves at most once from "in" to "out". So `Dequeue` is O(1) on average, which is called **amortised** O(1).

</details>

**Follow-ups:**
- What is the cost of one `Dequeue` in the worst case? (O(n))
- How would you build a stack using two queues?

**Avoid saying:** "Move items back and forth on every call." That makes each call O(n).

## Mistakes in real projects

1. **Using `ArrayList` or `Hashtable` in new code.** You lose type safety and get boxing. Fix: use `List<T>` and `Dictionary<TKey, TValue>`.
2. **Calling `Pop` or `Dequeue` without checking.** An empty collection throws. Fix: check `Count`, or use `TryPop` and `TryDequeue` on .NET Core 2.0 and later.
3. **Using `LinkedList<T>` for normal lists.** It is slower to search and loop. Fix: use `List<T>` unless you need O(1) insert at a node.
4. **Sorting a `List` again after every insert.** Fix: use `SortedDictionary` or `SortedSet` when data must stay sorted.
5. **Expecting `PriorityQueue` to keep arrival order for ties.** Fix: add a sequence number to the priority.

## Compare with

| | Stack&lt;T&gt; | Queue&lt;T&gt; | PriorityQueue&lt;E, P&gt; | LinkedList&lt;T&gt; |
| --- | --- | --- | --- | --- |
| Who comes out first | The newest | The oldest | The lowest priority value | Any node you choose |
| Main methods | `Push`, `Pop`, `Peek` | `Enqueue`, `Dequeue`, `Peek` | `Enqueue`, `Dequeue` | `AddFirst`, `AddLast`, `Remove` |
| Typical use | Undo, brackets | Jobs, messages | Urgent tickets, scheduling | LRU cache |
| Available since | .NET Framework 2.0 | .NET Framework 2.0 | .NET 6 | .NET Framework 2.0 |

## Where I used this

- Did you build an undo, back or history feature? Which collection held the steps?
- Did you process jobs or messages in order? Was it an in-memory queue or a real queue like Azure Service Bus?
- Did you meet `ArrayList`, `Hashtable` or `NameValueCollection` in old code? Did you replace them?
- Did you ever need data that stays sorted while it changes? What did you choose?

## Remember this

- Stack = LIFO (`Push`, `Pop`). Queue = FIFO (`Enqueue`, `Dequeue`).
- `PriorityQueue` (.NET 6) = min-heap; lowest priority value comes out first; ties are not in order.
- `LinkedList<T>` = O(1) insert at a known node, no index. LRU cache = dictionary plus linked list.
- `SortedList` = arrays, less memory. `SortedDictionary` = tree, faster changes.
- `ArrayList` and `Hashtable` = legacy, `object`, boxing. `Hashtable` returns `null` for a missing key.
