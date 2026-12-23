# Linked lists

> Type: B · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

A **linked list** is a chain of nodes. Each node holds a value and a link to the next node. .NET has `LinkedList<T>`, but interviews use your own node class.

```csharp
public class ListNode
{
    public int Value;
    public ListNode Next;
    public ListNode(int value, ListNode next = null) { Value = value; Next = next; }
}
```

## Problem 1: Reverse a list

Turn `1 -> 2 -> 3` into `3 -> 2 -> 1`.

## What the interviewer is checking

Whether you can change links without losing the rest of the list.

## Think before you code

Keep three references: previous, current and next. Save next before you change the link.

## Solution

```csharp
public static ListNode Reverse(ListNode head)
{
    ListNode previous = null;
    while (head != null)
    {
        var next = head.Next;   // save it before we overwrite the link
        head.Next = previous;
        previous = head;
        head = next;
    }
    return previous;            // the new first node
}
```

Time O(n), space O(1).

## Dry run

Start at 1: it points to null. Then 2 points to 1. Then 3 points to 2. Return 3.

## Edge cases

- Empty list: return `null`.
- One node: return it.

## Follow-up versions

- Reverse with recursion. It uses O(n) stack space.
- Reverse in groups of k.

## Remember this

- Save `Next` first.

## Problem 2: Detect a cycle

Does the list loop back to an earlier node?

## What the interviewer is checking

Whether you know Floyd's slow and fast pointers.

## Think before you code

Move one pointer by one step and another by two. In a loop they must meet.

## Solution

```csharp
public static bool HasCycle(ListNode head)
{
    var slow = head;
    var fast = head;
    while (fast != null && fast.Next != null)
    {
        slow = slow.Next;
        fast = fast.Next.Next;
        if (slow == fast) return true; // compares references, not values
    }
    return false;
}
```

Time O(n), space O(1).

## Dry run

List 1, 2, 3, then back to 2. Step one: slow 2, fast 3. Step two: slow 3, fast 3. They meet.

## Edge cases

- Empty list or one node without a loop: false.
- One node that points to itself: true.

## Follow-up versions

- Find where the loop starts. After they meet, move one pointer to the head. Step both by one until they meet.
- Use a `HashSet<ListNode>`: easier, but O(n) space.

## Remember this

- Check `fast` and `fast.Next` before two steps.

## Problem 3: Middle of a list

Return the middle node. For 1, 2, 3, 4 return 3, the second middle.

## What the interviewer is checking

Whether you can find it in one pass.

## Think before you code

When the fast pointer reaches the end, the slow one is halfway.

## Solution

```csharp
public static ListNode Middle(ListNode head)
{
    var slow = head;
    var fast = head;
    while (fast != null && fast.Next != null)
    {
        slow = slow.Next;
        fast = fast.Next.Next;
    }
    return slow;
}
```

Time O(n), space O(1).

## Dry run

For 1, 2, 3, 4: slow 2 and fast 3. Then slow 3 and fast null. Return 3.

## Edge cases

- Empty list: return `null`.
- Ask which middle they want when the length is even.

## Follow-up versions

- Check if a list is a palindrome: find the middle, reverse the second half, compare.

## Remember this

- Slow and fast pointers find middles and loops.

## Problem 4: Merge two sorted lists

Merge `1 -> 4` and `2 -> 3` into `1 -> 2 -> 3 -> 4`.

## What the interviewer is checking

Whether you use a **dummy node** (a fake first node that removes special cases).

## Think before you code

Keep a tail. Attach the smaller head each time. Attach the leftover list at the end.

## Solution

```csharp
public static ListNode Merge(ListNode a, ListNode b)
{
    var dummy = new ListNode(0);
    var tail = dummy;

    while (a != null && b != null)
    {
        if (a.Value <= b.Value) { tail.Next = a; a = a.Next; }
        else { tail.Next = b; b = b.Next; }
        tail = tail.Next;
    }

    tail.Next = a ?? b;  // one list may still have nodes
    return dummy.Next;
}
```

Time O(n + m), space O(1).

## Dry run

Take 1 from a. Take 2 from b. Take 3 from b. `b` is empty, so attach 4.

## Edge cases

- One list empty: return the other.
- Equal values: the code takes from `a` first.

## Follow-up versions

- Merge k sorted lists with a priority queue (.NET 6 and later).

## Remember this

- A dummy head avoids "is this the first node?" checks.

## Problem 5: Remove duplicates from a sorted list

Turn `1 -> 1 -> 2 -> 3 -> 3` into `1 -> 2 -> 3`.

## What the interviewer is checking

Whether you can remove a node by changing one link.

## Think before you code

The list is sorted, so equal values sit side by side. Look at the current node and the next one. If they match, jump over the next one.

## Solution

```csharp
public static ListNode RemoveDuplicates(ListNode head)
{
    var current = head;
    while (current != null && current.Next != null)
    {
        if (current.Value == current.Next.Value)
            current.Next = current.Next.Next; // stay here: more copies may follow
        else
            current = current.Next;
    }
    return head;
}
```

Time O(n), space O(1).

## Dry run

At the first 1, the next value is 1, so skip it. At 1 the next is 2, so move. At 2 the next is 3, so move. At 3 the next is 3, so skip. The result is 1, 2, 3.

## Edge cases

- Empty list: return `null`.
- All the same value: one node is left.
- The list is not sorted: this method misses copies.

## Follow-up versions

- Remove every value that appears more than once. Use a dummy node, because the head may go.
- Unsorted list: keep a `HashSet<int>` and the previous node.

## Remember this

- Move forward only when you did not remove anything.

## Problem 6: Reverse part of a list

Reverse positions 2 to 4 in `1 -> 2 -> 3 -> 4 -> 5`. The result is `1 -> 4 -> 3 -> 2 -> 5`.

## What the interviewer is checking

Whether you can keep the two ends connected while you reverse the middle.

## Think before you code

Stop at the node just before the part. Then take the next node again and again, and move it to the front of the part. A dummy node handles the case where the part starts at the head.

## Solution

```csharp
public static ListNode ReverseBetween(ListNode head, int m, int n)
{
    var dummy = new ListNode(0, head);
    var before = dummy;
    for (int i = 1; i < m; i++) before = before.Next; // node just before position m

    var first = before.Next; // it will become the last node of the part
    for (int i = 0; i < n - m; i++)
    {
        var moving = first.Next;
        first.Next = moving.Next;
        moving.Next = before.Next;
        before.Next = moving;    // put it at the front of the part
    }
    return dummy.Next;
}
```

Time O(n), space O(1). Positions start at 1, and `m` is not bigger than `n`.

## Dry run

`before` is node 1 and `first` is node 2. Move 3 to the front, giving `1 3 2 4 5`. Move 4 to the front, giving `1 4 3 2 5`.

## Edge cases

- `m` equals `n`: nothing changes.
- `m` is 1: the dummy node gives the new head.
- `n` past the end: this code throws. Ask if the input is always valid.

## Follow-up versions

- Reverse the list in groups of k.
- Swap every two nodes.

## Remember this

- A dummy node removes the special case at the head.

## Interview questions

### Q1. When is a linked list better than a `List<T>`?

**Say this first:** When I often insert or remove in the middle and already hold the node. That costs O(1), but finding a node costs O(n).

<details>
<summary>Deeper answer</summary>

`List<T>` is faster in most real code. Its items sit together in memory. A linked list jumps around the heap and uses more memory for each item.

</details>

**Follow-ups:**
- Which .NET type gives you a doubly linked list?

**Avoid saying:** "Linked lists are always faster for inserts."

### Q2. Why is `LinkedList<T>` used in an LRU cache?

**Say this first:** I can move a known node to the front in O(1). A dictionary finds the node for a key in O(1).

<details>
<summary>Deeper answer</summary>

LRU means least recently used. The item at the back of the list is removed when the cache is full. The full problem is in the must-do set.

</details>

**Follow-ups:**
- How would you make it safe for many threads?

**Avoid saying:** "A queue is enough." A queue cannot move an item from the middle.

### Q3. What are the common pointer mistakes?

**Say this first:** Losing the rest of the list and reading `Next` of `null`. I save the next node first and check for `null`.

<details>
<summary>Deeper answer</summary>

Draw three boxes and arrows while you explain. Test with zero, one and two nodes. Most bugs show there.

</details>

**Follow-ups:**
- What happens with a cycle and a `while (node != null)` loop?

**Avoid saying:** "I never make pointer mistakes."

### Q4. Why do interviewers like linked list problems?

**Say this first:** They test careful thinking about references. Real code rarely needs them written by hand.

<details>
<summary>Deeper answer</summary>

The same care helps with tree links and object graphs. Say what `head.Next = previous` changes, and what still points to the old node.

</details>

**Follow-ups:**
- Who frees a removed node in .NET?

**Avoid saying:** "I must delete the node by hand." The garbage collector frees it.

## Common mistakes

- Returning the old head after reversing.
- Changing `Next` before saving it.
- Comparing values when you must compare node references.
- Forgetting that the fast pointer needs two checks.

## More questions they may ask

| Question | Hint |
|---|---|
| Length of a list | Walk once and count |
| Where do two lists join? | Two pointers that swap lists at the end |
| Is the list a palindrome? | Reverse the second half |
| Delete a node when you only have that node | Copy the next value, then skip the next node |
| Sort a linked list | Merge sort: find the middle, split, merge |

The delete trick does not work for the last node. Say that limit.

## How to test a list method

Build lists with a small helper, so tests are short.

```csharp
public static ListNode Build(params int[] values)
{
    ListNode head = null;
    for (int i = values.Length - 1; i >= 0; i--)
        head = new ListNode(values[i], head); // add at the front, from the back
    return head;
}
```

Test with an empty list, one node, two nodes and an odd and even length.
