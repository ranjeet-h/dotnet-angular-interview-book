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
