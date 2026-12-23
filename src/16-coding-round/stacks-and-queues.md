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

## Problem 5: Evaluate reverse Polish notation

In this format, the operator comes after its two numbers. `["2", "1", "+", "3", "*"]` means `(2 + 1) * 3`, which is 9.

## What the interviewer is checking

Whether you use a stack and keep the order of the two numbers right.

## Think before you code

Push numbers. When you see an operator, pop two numbers, work out the result and push it back.

## Solution

```csharp
public static int Evaluate(string[] tokens)
{
    var stack = new Stack<int>();
    foreach (var token in tokens)
    {
        if (int.TryParse(token, out var number)) { stack.Push(number); continue; }

        int right = stack.Pop(); // the last number pushed is the right side
        int left = stack.Pop();

        switch (token)
        {
            case "+": stack.Push(left + right); break;
            case "-": stack.Push(left - right); break;
            case "*": stack.Push(left * right); break;
            case "/": stack.Push(left / right); break;
            default: throw new ArgumentException("Unknown operator: " + token);
        }
    }
    return stack.Pop();
}
```

Time O(n), space O(n).

## Dry run

Push 2 and 1. `+` pops them and pushes 3. Push 3. `*` pops 3 and 3 and pushes 9. Return 9.

## Edge cases

- Subtraction and division depend on the order. Test `["5", "2", "-"]`, which is 3.
- Division by zero throws `DivideByZeroException`.
- Negative numbers such as `"-4"` parse as numbers, not as operators.
- Bad input, such as a lone `+`, throws on `Pop`.

## Follow-up versions

- Convert normal notation to this form.
- Evaluate `"3 + 4 * 2"` with two stacks, one for numbers and one for operators.

## Remember this

- Pop the right side first.

## Problem 6: Decode a repeated string

Given `"3[a2[c]]"`, return `"accaccacc"`. A number means "repeat the text in the brackets".

## What the interviewer is checking

Whether you can handle nested parts with a stack.

## Think before you code

When you meet `[`, save the current text and the repeat count. Start a new empty text. When you meet `]`, repeat the new text and add it to the saved one.

## Solution

```csharp
public static string Decode(string s)
{
    var counts = new Stack<int>();
    var texts = new Stack<StringBuilder>();
    var current = new StringBuilder();
    int number = 0;

    foreach (var c in s)
    {
        if (char.IsDigit(c)) number = number * 10 + (c - '0'); // "12[a]" has two digits
        else if (c == '[')
        {
            counts.Push(number);
            texts.Push(current);
            current = new StringBuilder();
            number = 0;
        }
        else if (c == ']')
        {
            var inner = current.ToString();
            current = texts.Pop();
            int repeat = counts.Pop();
            for (int i = 0; i < repeat; i++) current.Append(inner);
        }
        else current.Append(c);
    }
    return current.ToString();
}
```

Time and space grow with the length of the output.

## Dry run

Read 3 and `[`: save count 3 and empty text. Read `a`. Read 2 and `[`: save count 2 and `a`. Read `c`. The first `]` gives `a` plus `cc`, which is `acc`. The second `]` repeats `acc` three times.

## Edge cases

- No brackets: the input is returned.
- A count of 0 removes the inner text.
- A huge count can use a lot of memory. Ask about limits.

## Follow-up versions

- Check that the input is well formed before you decode.

## Remember this

- Each `[` opens a new level. Save the old level on a stack.

## Interview questions

### Q1. Stack memory and `Stack<T>`: are they the same?

**Say this first:** No. The call stack is memory for method calls. `Stack<T>` is an ordinary object on the heap.

<details>
<summary>Deeper answer</summary>

Deep recursion fills the call stack and crashes the process. A `Stack<T>` can grow much larger, because it uses heap memory.

</details>

**Follow-ups:**
- How do you turn recursion into a loop?

**Avoid saying:** "`Stack<T>` lives on the call stack."

### Q2. Where do queues appear in real projects?

**Say this first:** Background jobs and message handling. We put work in a queue and a worker takes it later.

<details>
<summary>Deeper answer</summary>

Inside one process, `ConcurrentQueue<T>` or a `Channel<T>` works. Across services, use a broker such as Azure Service Bus. An in-memory queue is lost when the app restarts.

</details>

**Follow-ups:**
- What happens to a message that keeps failing?

**Avoid saying:** "An in-memory queue is enough for payments."

### Q3. What is `PriorityQueue` and when did .NET add it?

**Say this first:** It returns the item with the smallest priority first. It is built into .NET 6 and later.

<details>
<summary>Deeper answer</summary>

On .NET Framework you write a heap, use a sorted structure or add a package. Items with equal priority have no guaranteed order.

</details>

**Follow-ups:**
- How do you get the largest priority first?

**Avoid saying:** "A priority queue keeps insertion order for ties."

### Q4. How do you design a simple job queue in a web API?

**Say this first:** The request adds a job to a queue, and a background service takes jobs one at a time. The caller gets a quick reply.

<details>
<summary>Deeper answer</summary>

In ASP.NET Core, a `Channel<T>` with a `BackgroundService` does this inside one process. Jobs are lost on restart. For important work, use a durable queue such as Azure Service Bus.

</details>

**Follow-ups:**
- How do you avoid running a job twice?

**Avoid saying:** "I start a thread in the controller and forget it."

## Common mistakes

- Calling `Pop` or `Peek` on an empty stack.
- Using a `List<T>` and `RemoveAt(0)` as a queue. Each removal costs O(n).
- Mixing up the left and right numbers after two pops.

## More questions they may ask

| Question | Hint |
|---|---|
| Remove the outer brackets of each group | Count the depth, no stack needed |
| Simplify a Unix path | Push folder names, pop on `..` |
| Largest rectangle in a histogram | A stack of rising bar heights |
| Maximum of each window of size k | A double-ended queue of indexes |
| Undo and redo | Two stacks |

For undo and redo, a new action must clear the redo stack. Interviewers like to ask that.

## Stack or queue: how to tell

- "Most recent first", "undo" or "matching pairs": use a stack.
- "In arrival order", "level by level" or "waiting line": use a queue.
- "Most urgent first": use a priority queue.
