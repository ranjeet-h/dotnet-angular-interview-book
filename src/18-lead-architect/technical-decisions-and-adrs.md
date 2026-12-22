# Technical decisions and ADRs

> Type: A · Level: Senior · Asked in: lead, full stack · Checked on: 2026-12-22

## Why this exists

A new developer asks why the app uses a queue. Nobody remembers. The team argues about the same choice again, a year later.

A short written record keeps the reason, not only the result.

## The idea in plain words

Think of the minutes of a society meeting. Later, anyone can read what was decided and why.

An **ADR** (architecture decision record) is a short document about one important choice. It holds the context, the decision and its effects.

## How it works

1. Notice a choice that is costly to change.
2. Write the problem and the limits.
3. List the options with good and bad points.
4. Ask the team to comment in a pull request.
5. Record the decision and its status.
6. When things change, write a new ADR that replaces the old one.

```mermaid
flowchart LR
  P[Proposed] --> A[Accepted]
  P --> R[Rejected]
  A --> S[Superseded by a new ADR]
```

## Code you would write at work

Keep ADRs in the repository, for example `docs/adr/0003-background-export.md`:

```markdown
# 3. Build claim exports in a background job

Status: Accepted (2026-03-10)

## Context
Large exports take longer than the gateway timeout.

## Decision
The API saves a request. A worker builds the file.

## Consequences
- Users see a status instead of an instant download.
- We now run and monitor a worker.
```

## Version notes

| Version | How it works there | What to say in the interview |
|---|---|---|
| Any version | ADRs are plain text and do not depend on a framework version. | "We keep them next to the code, so they are reviewed like code." |

## Interview questions

### Q1. What is an ADR?

**Say this first:** It is a short note about one significant design choice. It records the context, the choice and what follows from it. It lives with the code.

<details>
<summary>Deeper answer</summary>

Michael Nygard's common shape is title, status, context, decision and consequences. One page is enough.

</details>

**Follow-ups:**
- Where do you keep them?
- Who writes them?

**Avoid saying:** "It is the full design document of the system."

### Q2. Which decisions need an ADR?

**Say this first:** Ones that are hard or costly to reverse. For example the database, authentication method or message broker. Small local choices do not.

<details>
<summary>Deeper answer</summary>

A simple test: will someone ask "why" in a year? Does it affect more than one team?

</details>

**Follow-ups:**
- Does a library choice need one?

**Avoid saying:** "Every change needs one."

### Q3. How do you decide when the team disagrees?

**Say this first:** We agree on the goals first. Then we compare options against them, with a short trial if needed. The owner decides, and we record it.

<details>
<summary>Deeper answer</summary>

Set a time limit so the talk does not go on for weeks. People who disagree should still see their points written down.

</details>

**Follow-ups:**
- Who is the owner?

**Avoid saying:** "We vote and move on." A vote alone hides the reasons.

### Q4. A past decision turned out wrong. What now?

**Say this first:** I write a new ADR that replaces it, with what we learned. I do not edit history. Then we plan the change in steps.

<details>
<summary>Deeper answer</summary>

Blaming the author is unfair, because they used the facts of that time. Mark the old one as superseded and link both.

</details>

**Follow-ups:**
- How do you move away safely?

**Avoid saying:** "We delete the old record."

### Q5. How do you make a decision with little information?

**Say this first:** I ask whether it is easy to undo. If it is, I choose quickly and watch the result. If it is hard, I test the risky part first.

<details>
<summary>Deeper answer</summary>

Keep code behind an interface when the choice is uncertain. This lowers the cost of changing it.

</details>

**Follow-ups:**
- Give an example of a reversible choice.

**Avoid saying:** "We wait until we know everything."

### Q6. How do you get others to follow a decision?

**Say this first:** I involve them before deciding, not after. I explain the reasons and the cost. Then I support it with examples in the code.

<details>
<summary>Deeper answer</summary>

A sample pull request teaches more than a long mail. A linter or a template can enforce the choice.

</details>

**Follow-ups:**
- What if one person keeps ignoring it?

**Avoid saying:** "I tell them it is an order."

## Mistakes in real projects

- **Writing it months later.** Fix: write it while deciding.
- **No rejected options.** Fix: list them with reasons.
- **Very long records.** Fix: one page.
- **Stored in a place nobody opens.** Fix: keep in the repo.

## Compare with

| Topic | ADR | Design document |
|---|---|---|
| Size | About a page | Several pages |
| Covers | One decision | A whole feature or system |
| Edited later | Replaced, not rewritten | Often updated |

## Where I used this

- Which decision did you record or wish you had?
- What options did you compare?
- Who disagreed, and how did you settle it?
- Did you later replace it?

## Remember this

- One decision, one short record.
- Context, decision, consequences.
- Never rewrite history; supersede.
- Hard-to-undo choices deserve a test first.
