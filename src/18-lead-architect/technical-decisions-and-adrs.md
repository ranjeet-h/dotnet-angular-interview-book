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

### Q7. How do you compare two options fairly?

**Say this first:** I agree the points and their weights before we score. Then we score each option with evidence. The table shows our reasons, not a magic answer.

<details>
<summary>Deeper answer</summary>

Fix the weights first. Otherwise people change them to make a favourite win. Include "do nothing" as one option. Test any score that everyone is guessing. See [choosing technology](choosing-technology.md) for a worked table.

</details>

**Follow-ups:**
- What if two options score almost the same?

**Avoid saying:** "I choose the one I know best."

### Q8. What makes an ADR useful after two years?

**Say this first:** It states the facts and limits of that time. It shows the rejected options and the accepted costs. It also says what would make us look again.

<details>
<summary>Deeper answer</summary>

Add a line such as "Review if exports pass 100,000 rows." A reader can then tell if the old reason still holds. Link the ticket, the trial results and the pull request.

</details>

**Follow-ups:**
- How do you find old ADRs?

**Avoid saying:** "The code explains the decision." Code shows what, not why.

### Q9. How do you handle a decision made above you that you think is wrong?

**Say this first:** I state the risk once, clearly, with facts and another option. If the decision stands, I support it and watch the risk. I record both sides.

<details>
<summary>Deeper answer</summary>

Speak privately first. Give a number where you can, such as extra weeks or monthly cost. Never work against the decision quietly. If it breaks a law or a security rule, escalate through the proper channel.

</details>

**Follow-ups:**
- What did you do when you were wrong?

**Avoid saying:** "I implement it badly to prove my point."

## A full ADR example

```markdown
# 7. Use an outbox table to publish claim events

Status: Accepted (2026-05-04)

## Context
The API saves a claim, then sends a message to Azure Service Bus.
Twice the save worked and the send failed, so billing missed claims.

## Options
1. Keep as is and fix by hand. Cheap, but data gets lost.
2. One distributed transaction. Service Bus cannot join a SQL transaction.
3. Outbox: save claim and event in one SQL transaction. A worker sends later.

## Decision
Option 3.

## Consequences
- No lost events, but delivery may repeat.
- Consumers must ignore a message they already handled.
- One more table and one worker to monitor.

## Review when
The worker cannot keep up with the event volume.
```

## An options table for the ADR

A small table makes a review faster. Example for the outbox decision:

| Option | Lost events | Extra parts | Effort |
|---|---|---|---|
| Fix by hand | Yes | None | Low now, high later |
| Distributed transaction | Not possible here | Coordinator | High |
| Outbox | No, but repeats | One table, one worker | Medium |

## Starting ADRs in a team that has none

1. Write one ADR for a decision made this month.
2. Add a short template to the repo.
3. Ask for an ADR in pull requests that add a new tool or data store.
4. Read the list with each new joiner.

Do not write fifty records about the past. Write old ones only when someone asks the question again.

### Q10. Who approves an ADR?

**Say this first:** The people who must live with the result comment on it. One named owner accepts it, usually a lead or architect. The status shows that it is agreed.

<details>
<summary>Deeper answer</summary>

Keep the review time short, for example three working days. Silence should not block it. For choices that touch security or many teams, add those owners as reviewers.

</details>

**Follow-ups:**
- What if nobody comments?

**Avoid saying:** "Only the architect decides, and nobody else reads it."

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
