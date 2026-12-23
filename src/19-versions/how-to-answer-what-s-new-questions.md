# How to answer "what's new" questions

> Type: Guide · Checked on: 2026-12-22

## In one line

Name two or three features you have used, say what problem each one solves, and be honest about the rest.

## Release facts

| Product | How often a new version comes | Support |
| --- | --- | --- |
| .NET | Every November | LTS 3 years, STS 2 years |
| C# | With each .NET release | Follows the .NET you target |
| .NET Framework 4.8.x | No new features planned | Follows the Windows version it runs on |
| Angular | About once a year from version 22; twice a year before that | From 22: 12 months active, then 12 long term. Older: 6 active, then 12 |

**LTS** means long term support. **STS** means standard term support. Even .NET numbers (6, 8, 10) are LTS. Odd numbers (7, 9, 11) are STS.

## What changed that matters

The interviewer is not testing your memory of a list. They check three things:

1. Do you keep learning?
2. Can you say why a feature is useful?
3. Do you know what your own project can use today?

Use this shape for any version question:

1. **Set the scene.** "We are on .NET Framework 4.6.1. I follow newer versions on my own."
2. **Pick two or three features.** Choose ones you can explain with code.
3. **Give the old way and the new way.** This shows you understand the problem.
4. **Say how you would move.** Mention testing and risk.

A sample answer about C# records:

"Before records, a data class needed a constructor, `Equals` and `GetHashCode`. A record writes those for you. I tried it in a small sample app. We cannot use it at work yet, because we are on C# 7.3."

### Ready answers by stack

Pick a few you can show in code. These have been stable for some time.

| Area | Old way | Newer way | Problem it solves |
| --- | --- | --- | --- |
| C# | Class with `Equals` by hand | Record | Less repeated code |
| C# | `if` with casts | Pattern matching | Fewer cast errors |
| ASP.NET Core | `Startup.cs` | Minimal hosting | Less set-up code |
| EF Core | Load then save many rows | `ExecuteUpdate` | One SQL statement |
| Angular | `*ngIf`, `*ngFor` | `@if`, `@for` | Built in, `track` required |
| Angular | `BehaviorSubject` for UI state | Signals | Simpler reads and updates |

For Angular, know that versions 22 and later come about once a year. Check the release page for current support.

### A second sample answer, for Angular

"In older Angular, I used `*ngFor` and often forgot `trackBy`. The new `@for` block will not compile without `track`. So the list bug cannot happen by accident. I would move old templates with the migration command, one feature at a time."

### A third sample answer, for .NET

"On EF6, I loaded rows in a loop to change a status. EF Core 7 added `ExecuteUpdate`, which sends one statement. I would be careful, because it skips change tracking and save hooks."

## What interviewers ask

### Q1. What is new in the latest .NET?

**Say this first:** The latest release is .NET 11, from November 2026. It is an STS release. .NET 10 is the current LTS release, so most teams should plan for .NET 10.

<details>
<summary>Deeper answer</summary>

Then name features you know. For .NET 11 you can name union types in C# 15 and runtime async. For .NET 10 you can name extension members and the `field` keyword in C# 14.

</details>

**Follow-ups:**
- Which one would you use in production, and why?

**Avoid saying:** "It is faster." Say what got faster, or leave it out.

### Q2. You work on an old version. How do you stay current?

**Say this first:** I read the official "What's new" pages after each November release. Then I try one or two features in a small project.

<details>
<summary>Deeper answer</summary>

Give one real example. Name the feature, what you built, and what you learned. One honest example is better than ten names.

</details>

**Follow-ups:**
- What did you try last?

### Q3. What if you do not know the feature they ask about?

**Say this first:** I have not used that one yet. I know it belongs to this area, and I would read the release notes before using it.

<details>
<summary>Deeper answer</summary>

Then connect it to something you know. For example: "I have not used union types. I have solved the same need with a base class and a `switch`."

</details>

**Avoid saying:** A guess that sounds sure. A wrong fact costs more than "I don't know".

### Q4. What is new in the latest Angular?

**Say this first:** Angular 22 made Signal Forms and resources stable. It also made `OnPush` the default for components.

<details>
<summary>Deeper answer</summary>

Then link one item to your work. For example, explain how `OnPush` affects a component that changes a plain field. See [Angular 22](angular-22.md).

</details>

**Follow-ups:**
- What would you check before upgrading?

### Q5. Which new feature would you not use yet?

**Say this first:** Anything marked experimental or preview. The API can change, and support is weaker.

<details>
<summary>Deeper answer</summary>

Name the status words you know: experimental, developer preview, stable and deprecated. Try early features in a side project.

</details>

**Follow-ups:**
- What does deprecated mean?

### Q6. How would you convince your team to upgrade?

**Say this first:** I would talk about support dates and risk first. Then I would show one or two gains we can measure.

<details>
<summary>Deeper answer</summary>

Offer a small plan: a test upgrade on one service, the effort seen, and a rollback path. Managers accept a small proof more easily than a big promise.

</details>

**Follow-ups:**
- What if the business says there is no time?

### Q7. Where do you read about new features?

**Say this first:** The official "What's new" pages on Microsoft Learn, the .NET blog and the Angular blog. I check breaking changes too.

<details>
<summary>Deeper answer</summary>

Name a source only if you really use it. Be ready to say the last thing you read there.

</details>

**Follow-ups:**
- Tell me one thing you read last month.

## Common mistakes

- Listing ten feature names and explaining none.
- Saying your team uses a feature that needs a newer version than you have.
- Calling preview features stable.
- Criticising your current project instead of showing how you would improve it.
- Forgetting to prepare: check your own versions the day before.

## Remember this

- Two or three features, each with the problem it solves.
- Say the old way and the new way.
- LTS is even numbered. STS is odd numbered.
- Your project is on C# 7.3 by default if it targets .NET Framework.
- Never guess a version fact.
