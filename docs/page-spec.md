# Page spec

Every page in `src/` follows one of six shapes. `tools/check/check_pages.py` checks the meta line and the headings, so use the heading text exactly as written here.

## The meta line

The second block of every page, right under the `# Title`, is one quote line:

```markdown
> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22
```

- **Type:** A, B, C, D, F or Guide.
- **Level:** Basic, Mid or Senior. Pick the level of the person most likely to be asked this.
- **Asked in:** backend, frontend, full stack, lead (any that fit).
- **Checked on:** the date the version facts were last checked. Guide pages need only Type and Checked on.

## Type A. Concept

For C#, .NET, ASP.NET, SQL, EF, Angular, RxJS, cloud, security and testing topics.

```markdown
## Why this exists
## The idea in plain words
## How it works
## Code you would write at work
## Version notes
## Interview questions
## Mistakes in real projects
## Compare with
## Where I used this
## Remember this
```

- **Why this exists:** a real problem in 3 to 5 short sentences. Never open with a definition.
- **The idea in plain words:** one everyday analogy that matches how the thing works, then the one-line definition.
- **How it works:** numbered steps. Add a Mermaid diagram when there is a flow. Explain each new word in the same sentence.
- **Code you would write at work:** short, correct examples with comments that say why. Say which version the code is for.
- **Version notes:** a table with columns `Version | How it works there | What to say in the interview`. Oldest version first, from .NET Framework 4.x (or AngularJS) to the newest. If the topic did not change, say so in one row.
- **Interview questions:** 5 to 10 questions. Each one uses this shape:

```markdown
### Q1. The question in clear English?

**Say this first:** 2 or 3 sentences the reader can say out loud in 30 seconds.

<details>
<summary>Deeper answer</summary>

The full answer, with a small example if it helps.

</details>

**Follow-ups:**
- A likely next question
- Another one

**Avoid saying:** a common wrong answer, and why it is wrong.
```

- **Mistakes in real projects:** 3 to 5 bugs or bad habits, each with the fix.
- **Compare with:** a small table against the topic people confuse it with.
- **Where I used this:** 3 or 4 prompts that help the reader write their own story (which project, what problem, what they chose, what happened).
- **Remember this:** 3 to 5 bullet lines to read the night before.

## Type B. Coding problem

```markdown
## What the interviewer is checking
## Think before you code
## Solution
## Dry run
## Edge cases
## Follow-up versions
## Remember this
```

Give each problem: the question, the plan in plain words, the C# (or SQL, or TypeScript) solution, its time and space cost, a dry run on a small input, and edge cases.

A page may hold 3 to 6 problems. Start each one with `## Problem N: short name` and the question, then repeat the seven headings above for that problem. The checker accepts repeated sets.

## Type C. Output question

```markdown
## The code
## The answer
## Step by step
## What it tests
## Why people get it wrong
## Remember this
```

A page holds 4 to 8 puzzles. Start each with `## Puzzle N: short name`, then repeat the six headings for that puzzle. Put the answer inside `<details>` so the reader can try first.

## Type D. System design and production scenarios

```markdown
## Ask first
## The key decision
## Big picture diagram
## Choices and trade-offs
## Deep dive
## What can fail
## Good vs average answer
## Remember this
```

"Big picture diagram" holds a Mermaid diagram. Use .NET, SQL Server, Redis and Azure in the choices.

The existing scenario and design pages also have `## Interview questions` and `## Common mistakes` before "Remember this". Do the same on new ones.

## Type F. Behavioural

```markdown
## What they want to hear
## Answer shape (STAR)
## Sample answer
## Your story (fill in)
## Follow-ups
## Answers to avoid
```

Sample answers are written for a developer with about 6 years of experience in .NET and Angular. "Your story" is a fill-in template.

Longer pages may add sections such as `## More sample answers`, `## A practice conversation` or `## Interview questions`. Keep the required headings in their order.

## Type Guide

For Part 0, the version pages and the revision kit (cheat sheets, mock sets, index). Free headings. Same language rules.

The version pages in Part 19 use these headings: `## In one line`, `## Release facts`, `## What changed that matters`, `## What interviewers ask`, `## Common mistakes`, `## Remember this`.
