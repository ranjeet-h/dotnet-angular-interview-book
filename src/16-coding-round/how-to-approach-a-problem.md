# How to approach a problem

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

The interviewer gives you a problem and you start typing at once. Ten minutes later your code solves a different problem.

You go silent, get stuck, and the interviewer cannot help you. A fixed set of steps stops this.

## The idea in plain words

Think of a doctor. The doctor asks questions first, then decides the treatment, and only then writes the prescription.

A coding approach is a **fixed order of steps** you follow for every problem: ask, plan, code, test.

## How it works

1. **Repeat the problem** in your own words. This catches wrong assumptions early.
2. **Ask about inputs.** Can the list be empty? Can numbers be negative? Are there duplicates? How large is the input?
3. **Write one example** with the expected output. Add one tricky example too.
4. **Say the simple solution first.** It is often slow, and that is fine. Name its cost.
5. **Improve it.** Look for repeated work. A dictionary, sorting or two pointers often removes it.
6. **Agree before coding.** Say your plan and wait for a nod.
7. **Code in small pieces** and talk while you type.
8. **Dry run** your code on the example, line by line.
9. **Check edge cases** and state the time and space cost.

```mermaid
flowchart LR
  A[Ask] --> B[Example]
  B --> C[Simple solution]
  C --> D[Better solution]
  D --> E[Code]
  E --> F[Dry run and edge cases]
```

## Code you would write at work

The same habit works for any method. Handle the bad inputs first, then write the main logic.

```csharp
// Find the second largest distinct number. Works on .NET Framework 4.x and later.
public static int? SecondLargest(int[] numbers)
{
    if (numbers == null) throw new ArgumentNullException(nameof(numbers));

    int? first = null, second = null;
    foreach (var n in numbers)
    {
        if (first == null || n > first) { second = first; first = n; }
        else if (n != first && (second == null || n > second)) second = n;
    }
    return second; // null means there is no second value
}
```

Cost: O(n) time and O(1) extra space. You read the array once.

## Version notes

| Version | How it works there | What to say in the interview |
|---|---|---|
| .NET Framework 4.6.1 | C# 7 features such as tuples need a newer compiler and the `System.ValueTuple` package | "I will avoid newer syntax unless the editor supports it." |
| .NET Core and .NET 5 and later | Tuples work out of the box; `Span<T>` is available in modern versions | "I will use modern C#, but the logic is the same." |
| .NET 6 and later | `PriorityQueue<TElement, TPriority>` is built in | "For heap problems I can use the built-in priority queue." |

## Interview questions

### Q1. What do you do first when you get a coding problem?

**Say this first:** I repeat the problem and ask about inputs and limits. Then I write one example with the expected output.

<details>
<summary>Deeper answer</summary>

Ask about empty input, nulls, negatives, duplicates and size. The size tells you how fast the solution must be.

</details>

**Follow-ups:**
- Why does the input size matter?
- What if the interviewer says "you decide"?

**Avoid saying:** "I start coding and see what happens." It shows no planning.

### Q2. What if you only know a slow solution?

**Say this first:** I say the slow solution and its cost. Then I look for the repeated work and remove it.

<details>
<summary>Deeper answer</summary>

A working O(n²) answer is better than no answer. For example, two nested loops often become one loop with a `HashSet<int>`.

</details>

**Follow-ups:**
- Which data structure would help here?
- Would sorting help?

**Avoid saying:** "This is not the best, so I will not write it."

### Q3. What do you do when you are stuck?

**Say this first:** I say where I am stuck and try a small example by hand. The pattern often shows up there.

<details>
<summary>Deeper answer</summary>

Try input of size 1, 2 and 3. Think about sorting, a dictionary, two pointers, a stack or recursion. Ask for a hint politely.

</details>

**Follow-ups:**
- What did the small example show you?

**Avoid saying:** nothing for five minutes. Silence gives the interviewer no way to help.

### Q4. How do you test your code without running it?

**Say this first:** I dry run it with a small input and write the variable values. Then I check empty, single and duplicate inputs.

<details>
<summary>Deeper answer</summary>

Pay attention to loop limits, such as `<` against `<=`. Check the first and last element.

</details>

**Follow-ups:**
- What breaks if the array has one item?

**Avoid saying:** "It will work, I have written this before."

### Q5. Can you use built-in methods and LINQ?

**Say this first:** I ask first. If they allow it, I use it and say its cost.

<details>
<summary>Deeper answer</summary>

`OrderBy` costs O(n log n). `Contains` on a list costs O(n), but on a `HashSet<T>` it is O(1) on average.

</details>

**Follow-ups:**
- Can you write it without LINQ?

**Avoid saying:** "LINQ is always fine." Hidden loops can make the code slow.

## Mistakes in real projects

- Coding before the requirement is clear. Fix: confirm one example with the owner.
- Ignoring null and empty inputs. Fix: check them at the start of public methods.
- Adding a clever trick nobody can read. Fix: choose clear names and simple loops.
- Testing only the happy path. Fix: add tests for the edges.

## Compare with

| Step | In an interview | At work |
|---|---|---|
| Clarify | 2 or 3 minutes of questions | Ticket review with the product owner |
| Test | Dry run by hand | Unit tests |
| Improve | Say the better idea | Measure first, then change |

## Where I used this

- A bug where an edge case was missed. What did you learn?
- A feature where your first questions saved rework.
- A slow method you improved. What was the repeated work?

## Remember this

- Ask, example, simple answer, better answer, code, dry run.
- Talk while you work.
- A slow working answer beats silence.
- Always state time and space cost.
