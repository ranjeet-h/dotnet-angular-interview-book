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

## Worked example: from question to answer

The question is: "Find the first number that appears twice in a list." Here is how the talk can go.

**Ask.** "Do you mean the first value whose second copy appears? Can the list be empty? What should I return when there is no repeat?"

The interviewer says: yes, it can be empty, and return `null`.

**Example.** "For `[5, 3, 4, 3, 5]` the answer is 3. The second 3 comes before the second 5."

**Simple solution.** "For each item, I can check all earlier items. That is O(n²) time and O(1) space."

**Better solution.** "I repeat the same search many times. A `HashSet<int>` remembers what I have seen. That gives O(n) time and O(n) space."

**Code.**

```csharp
public static int? FirstRepeat(int[] numbers)
{
    var seen = new HashSet<int>();
    foreach (var n in numbers)
        if (!seen.Add(n)) return n; // Add returns false when n is already there
    return null;
}
```

**Dry run.** "Add 5, add 3, add 4. The next item is 3, and `Add` returns false. So I return 3."

**Edge cases.** "An empty list returns `null`. A list with no repeat also returns `null`."

The whole talk takes about eight minutes. The interviewer heard every decision.

### Phrases that help you

| Moment | What to say |
|---|---|
| You need time to think | "Let me take a minute to think about the input." |
| You see the slow way only | "I will start simple, then improve it." |
| You want a check | "Does this plan sound right before I code?" |
| You find your own bug | "This fails for an empty list. I will fix it." |
| You do not know a method | "I do not remember the exact name. It takes a key and returns a value." |
| Time is short | "I will explain the rest and code the main part." |

### Pick the tool from the words

| The question says | Think of |
|---|---|
| "Find a pair" | Dictionary, or two pointers if sorted |
| "Longest part" or "shortest part" | Sliding window |
| "Sorted" | Binary search or two pointers |
| "Most recent" or "matching" | Stack |
| "Level by level" or "fewest steps" | Queue and BFS |
| "All combinations" | Backtracking |
| "Number of ways" or "best total" | Dynamic programming |
| "Top k" | Heap or bucket counting |

These are hints, not rules. Check the idea on your example before you commit.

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

### Q6. What do you do if the interviewer gives a hint?

**Say this first:** I thank them and use it. I say how the hint changes my plan.

<details>
<summary>Deeper answer</summary>

A hint is help, not a penalty. Say the link out loud: "Sorted input means I can use two pointers." Ignoring a hint looks worse than needing one.

</details>

**Follow-ups:**
- What does your new plan cost?

**Avoid saying:** "I was going to do that."

### Q7. How do you handle a coding round on an online editor with tests?

**Say this first:** I read the limits and the sample tests first. Then I write a clear solution and run it early.

<details>
<summary>Deeper answer</summary>

The input size in the limits tells you the cost that will pass. Check empty and single-item cases yourself. Hidden tests often use them. Leave time to fix one failure.

</details>

**Follow-ups:**
- What do you do if a test times out?

**Avoid saying:** "I hard-code the sample outputs."

### Q8. What if you have seen the problem before?

**Say this first:** I say so. The interviewer can then give a new one or ask me to explain it.

<details>
<summary>Deeper answer</summary>

Acting surprised is risky. A follow-up question often shows that the answer was memorised. Honest talk builds trust.

</details>

**Follow-ups:**
- Can you explain why it works?

**Avoid saying:** nothing, then typing the answer from memory.

### Q9. How do you practise for coding rounds?

**Say this first:** I practise a few patterns, not hundreds of problems. I solve each one aloud and write the cost.

<details>
<summary>Deeper answer</summary>

Start with arrays, strings and dictionaries. Then two pointers, stacks, linked lists, trees and simple dynamic programming. Solve an old problem again after a week.

</details>

**Follow-ups:**
- Which pattern is hardest for you?

**Avoid saying:** "I do not need practice, I code every day."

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
