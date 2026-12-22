# Stacks and queues

> Type: B · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

A **stack** gives back the last item first, like a pile of plates. A **queue** gives back the first item first, like a ticket line. C# has `Stack<T>` and `Queue<T>`.

## Problem 1: Valid brackets

Check that brackets close in the right order. `"{[()]}"` is valid and `"([)]"` is not.

## What the interviewer is checking

Whether you see that the last opened bracket must close first.

## Think before you code

Push each opening bracket. On a closing bracket, pop and check that it matches.

## Solution

```csharp
public static bool IsValid(string s)
{
    var stack = new Stack<char>();
    foreach (var c in s)
    {
        if (c == '(') stack.Push(')');       // push what we expect to see later
        else if (c == '[') stack.Push(']');
        else if (c == '{') stack.Push('}');
        else if (c == ')' || c == ']' || c == '}')
        {
            if (stack.Count == 0 || stack.Pop() != c) return false;
        }
    }
    return stack.Count == 0; // nothing may stay open
}
```

Time O(n), space O(n).

## Dry run

`"([)]"`: push `)`, push `]`. Next is `)`. Pop gives `]`, which does not match. Return false.

## Edge cases

- Empty string: valid.
- Starts with a closing bracket: the count check returns false.
- Only opening brackets: the last line returns false.

## Follow-up versions

- Return the position of the first wrong bracket.

## Remember this

- Check `Count` before `Pop`, or you get an exception.

## Problem 2: Next greater element

For each number, find the first larger number to its right. For `[4, 5, 2, 10]` the answer is `[5, 10, 10, -1]`.

## What the interviewer is checking

Whether you know the **monotonic stack** (a stack kept in order).

## Think before you code

Keep indexes that still wait for a bigger number. A new bigger number answers them.

## Solution

```csharp
public static int[] NextGreater(int[] nums)
{
    var result = new int[nums.Length];
    var waiting = new Stack<int>(); // indexes without an answer yet

    for (int i = 0; i < nums.Length; i++)
    {
        while (waiting.Count > 0 && nums[waiting.Peek()] < nums[i])
            result[waiting.Pop()] = nums[i];
        waiting.Push(i);
    }

    while (waiting.Count > 0) result[waiting.Pop()] = -1;
    return result;
}
```

Time O(n), since each index is pushed and popped once. Space O(n).

## Dry run

4 waits. 5 answers 4. 5 and 2 wait. 10 answers 2, then 5. Only 10 is left and gets -1.

## Edge cases

- Empty array: empty result.
- Decreasing values: all answers are -1.
- If -1 can be a real value, ask for another marker.

## Follow-up versions

- Days until a warmer temperature: store the index difference.
- Circular array: loop twice and use `i % n`.

## Remember this

- "Next greater or smaller" points to a monotonic stack.

## Problem 3: Queue using two stacks

Build a queue with only stacks.

## What the interviewer is checking

Whether you understand both orders and amortised cost.

## Think before you code

One stack takes new items. A second stack gives them out. Moving items from the first to the second reverses their order.

## Solution

```csharp
public class MyQueue<T>
{
    private readonly Stack<T> _in = new Stack<T>();
    private readonly Stack<T> _out = new Stack<T>();

    public void Enqueue(T item) => _in.Push(item);

    public T Dequeue()
    {
        if (_out.Count == 0)            // move only when the output side is empty
            while (_in.Count > 0) _out.Push(_in.Pop());

        if (_out.Count == 0) throw new InvalidOperationException("Queue is empty.");
        return _out.Pop();
    }
}
```

Each item moves once, so `Dequeue` is O(1) amortised (on average over many calls).

## Dry run

Add 1 and 2. First dequeue moves them and returns 1. Add 3. Next dequeue returns 2, then 3.

## Edge cases

- Dequeue on empty: throw a clear error.
- Never move items while `_out` still has some. The order would break.

## Follow-up versions

- Build a stack using two queues.

## Remember this

- Two reverses restore first-in, first-out.

## Problem 4: Stack that returns the minimum

Design a stack with `Push`, `Pop` and `Min`, all in O(1).

## What the interviewer is checking

Whether you can trade a little memory for speed.

## Think before you code

Beside each value, store the smallest value at or below it.

## Solution

```csharp
public class MinStack
{
    private readonly Stack<KeyValuePair<int, int>> _items =
        new Stack<KeyValuePair<int, int>>(); // key = value, value = minimum so far

    public void Push(int x)
    {
        int min = _items.Count == 0 ? x : Math.Min(x, _items.Peek().Value);
        _items.Push(new KeyValuePair<int, int>(x, min));
    }

    public int Pop() => _items.Pop().Key;

    public int Min => _items.Peek().Value;
}
```

All operations are O(1). Space is O(n).

## Dry run

Push 5, 3, 7. Stored minimums are 5, 3, 3. Pop 7, the minimum stays 3. Pop 3, the minimum is 5.

## Edge cases

- `Pop` or `Min` on an empty stack throws.
- Equal minimum values work without extra code.

## Follow-up versions

- Save memory with a second stack that holds only new minimums.

## Remember this

- Store the answer at each level, then popping is free.
