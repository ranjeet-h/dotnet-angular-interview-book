# Code reviews and coding standards

> Type: A · Level: Senior · Asked in: lead, full stack · Checked on: 2026-12-22

## Why this exists

A small change breaks payments on Friday. Nobody else had read it. Another team member spends a day on code only one person understands.

A review puts a second pair of eyes on a change. A standard stops the same arguments from repeating.

## The idea in plain words

Think of a second person checking a bank form before it is submitted. They catch a wrong digit that the writer no longer sees.

A **code review** is when a teammate reads your change before it is merged. A **coding standard** is the team's agreed way to write code.

## How it works

1. You open a **pull request**, which is a request to merge your branch.
2. The build runs tests and automatic checks.
3. A reviewer reads the change and comments.
4. You reply, fix or explain.
5. The reviewer approves, and the change is merged.

```mermaid
flowchart LR
  A[Open pull request] --> B[Build and checks]
  B --> C[Human review]
  C -->|changes needed| A
  C -->|approved| D[Merge]
```

Let tools check style. Let people check design, correctness and safety.

## Code you would write at work

An `.editorconfig` file makes the style rules part of the repository (.NET 5 and later SDK projects):

```ini
# Fail the build on problems that cause real bugs
[*.cs]
# ConfigureAwait is not needed in ASP.NET Core app code
dotnet_diagnostic.CA2007.severity = none
# Catch objects that are never disposed
dotnet_diagnostic.CA2000.severity = warning
# The team reads explicit types more easily
csharp_style_var_elsewhere = false:suggestion
```

A good review comment gives the problem, the reason and an option:

```text
This query runs inside the loop, so 500 claims means 500 database calls.
Could we load all the codes once before the loop? Blocking for me.
```

## Version notes

| Version | How it works there | What to say in the interview |
|---|---|---|
| .NET Framework 4.x | Teams use StyleCop or FxCop style analysis, often set up per project. | "We added analyzers to the build server." |
| .NET 5 and later | Roslyn code analyzers ship with the SDK. `.editorconfig` sets severity. | "Rules live in the repo and run on every build." |
| AngularJS and early Angular | Linting with JSHint or TSLint. | "TSLint is deprecated." |
| Current Angular | ESLint with `angular-eslint`, plus Prettier for layout. | "Format is automatic, so reviews focus on logic." |

## Interview questions

### Q1. What do you look for in a code review?

**Say this first:** First, does it do what the task asks? Then I check errors, security, data access and tests. Style is left to tools.

<details>
<summary>Deeper answer</summary>

A useful order is: purpose, correctness, edge cases, security, performance, readability, tests. Check that input is validated and queries are not inside loops. Check that secrets are not in code.

</details>

**Follow-ups:**
- How do you review Angular code?
- What about database changes?

**Avoid saying:** "Mostly naming and spacing." Tools should handle that.

### Q2. How big should a pull request be?

**Say this first:** Small enough to review well in one sitting. I aim for one purpose per pull request. Large work I split into steps.

<details>
<summary>Deeper answer</summary>

Very large changes get shallow approvals. Split by layer or by step, for example database first, then API, then screen. A feature flag lets half-done work merge safely.

</details>

**Follow-ups:**
- What if the feature cannot be split?

**Avoid saying:** "Size does not matter if the reviewer is careful."

### Q3. How do you give feedback without upsetting people?

**Say this first:** I comment on the code, not the person. I explain why, and I suggest an option. I mark what blocks the merge and what is only an idea.

<details>
<summary>Deeper answer</summary>

Ask questions when you are unsure. Praise a good solution. If a thread gets long, call the person, then write the result in the pull request.

</details>

**Follow-ups:**
- How do you handle harsh comments on your code?

**Avoid saying:** "I write exactly what is wrong and who did it."

### Q4. The author disagrees with your comment. What do you do?

**Say this first:** I check whether it is a matter of taste or a real risk. For taste, I let the author choose. For a real risk, we talk and agree, or ask the lead.

<details>
<summary>Deeper answer</summary>

Bring evidence, such as a test that fails or a measurement. If the team argues about the same point often, add it to the standard.

</details>

**Follow-ups:**
- Would you ever approve code you dislike?

**Avoid saying:** "My comment must be fixed, because I am senior."

### Q5. How do you set coding standards for a team?

**Say this first:** I start from the official language guidelines. The team agrees on a few extra rules. Tools enforce most of them in the build.

<details>
<summary>Deeper answer</summary>

Keep the written document short. Put rules in `.editorconfig` and the linter. Review the rules now and then. For old code, apply new rules only to changed files.

</details>

**Follow-ups:**
- What do you do with 5,000 old warnings?

**Avoid saying:** "I write a 40-page document and ask everyone to read it."

### Q6. Reviews are slow. How do you fix it?

**Say this first:** I measure how long pull requests wait. Then we make them smaller and agree on a review time, such as the same working day.

<details>
<summary>Deeper answer</summary>

Rotate reviewers so one person is not the bottleneck. Reduce noise from automatic checks. Set reviewer policies in Azure DevOps so approval is clear.

</details>

**Follow-ups:**
- Who can approve a change?

**Avoid saying:** "We skip review when we are busy."

### Q7. Can AI tools replace code review?

**Say this first:** No. They can catch some mistakes early, but a person still owns the decision. The reviewer knows the business rules.

<details>
<summary>Deeper answer</summary>

Use tool comments as hints. Check each one. See [using AI coding assistants at work](using-ai-coding-assistants-at-work.md).

</details>

**Follow-ups:**
- What can tools not see?

**Avoid saying:** "If the tool approves, we merge."

## Mistakes in real projects

- **Rubber-stamp approval.** Fix: smaller pull requests and a short checklist.
- **One reviewer for everything.** Fix: rotate and pair new reviewers with seniors.
- **Style fights.** Fix: automate formatting.
- **Reviewing only after a week.** Fix: agree on a review time.
- **Huge refactor mixed with a bug fix.** Fix: separate pull requests.

## Compare with

| Topic | Code review | [Code quality tools](../10-testing/code-quality-analyzers-sonarqube-code-review.md) |
|---|---|---|
| Who checks | A person | Software |
| Good at | Design and business rules | Known patterns and style |
| When | Before merge | On every build |

## Where I used this

- Which project had reviews, and in which tool?
- What bug did a review catch?
- What rule did you add to the team standard?
- What did you change to make reviews faster?

## Remember this

- Small pull requests get better reviews.
- Automate style. Humans judge design and risk.
- Comment on the code, explain why, offer an option.
- Say which comments block the merge.
