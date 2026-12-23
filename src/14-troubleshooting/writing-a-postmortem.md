# Writing a postmortem

> Type: D · Level: Mid · Asked in: full stack, lead · Checked on: 2026-12-22

A **postmortem** is a short written review after an incident. It records what happened, why, and what you will change.

## Ask first

- How bad was the incident? Who was affected, and for how long?
- Who needs to read this: the team, managers or a client?
- Do you have logs and a timeline while memory is fresh?

## The key decision

**Blame the process, not the person.** This is called a **blameless** postmortem. People share facts when they are not afraid.

Do not write "Ravi ran the wrong script". Write "The script could run on production with no check".

## Big picture diagram

```mermaid
flowchart LR
    A[Timeline] --> B[Impact]
    B --> C[Root cause]
    C --> D[Actions with owner and date]
    D --> E[Follow up until done]
```

## Choices and trade-offs

| Choice | Option | Trade-off |
|---|---|---|
| Length | One page | Gets read; may skip detail |
| Audience | Internal or client | A client copy needs plainer words |
| Method | Five whys | Simple; may miss a second cause |
| Actions | Few and clear | Better than a long list nobody does |

## Deep dive

### A template

```text
Title and date
Summary: two or three lines
Impact: who, how many, how long
Timeline: time and what happened
Root cause
What went well
What went badly
Actions: task, owner, due date
```

### Five whys

Ask "why?" until you reach a cause you can fix.

1. Why did checkout fail? The API returned errors.
2. Why? It ran out of database connections.
3. Why? Some connections were never closed.
4. Why? The new code did not use `using`.
5. Why did review miss it? No rule or analyzer checks it.

The action is to add an analyzer rule and a load test. "Be more careful" is not an action.

### Good actions

| Weak | Strong |
|---|---|
| Test better | Add a load test for checkout to the pipeline, by 15 Jan |
| Watch the server | Alert when connection use passes 80% |

### Sample answer

"After we fix the issue, I write a one-page postmortem within two days. It has the timeline, impact, root cause and actions with owners. We keep it blameless. Then I check that the actions get done."

See [Handling a production incident](handling-a-production-incident.md).

### A filled example

This example is invented.

**Title:** Checkout errors on 10 March.

**Summary:** A release added a required column with no default. New orders failed for 25 minutes.

**Impact:** About 300 orders failed. No money was taken.

| Time | Event |
|---|---|
| 10:00 | Release deployed |
| 10:15 | Alert fired |
| 10:32 | Old version restored |
| 10:40 | Errors stopped |

**Root cause:** The old code does not send the new column. The database script did not give a default value. No test ran old code against the new schema.

**What went well:** The alert fired fast. Rollback took minutes.

**What went badly:** Nobody read the script with rollback in mind. The first customer update went out late.

| Action | Owner | Due |
|---|---|---|
| Add a schema check to the pull request list | Asha | 17 March |
| Run old-version tests after database scripts in the pipeline | Imran | 31 March |
| Add a status message template for clients | Meena | 24 March |

### Measures you may be asked about

| Term | Meaning |
|---|---|
| Time to detect | From start of harm until the team knows |
| Time to recover | From start of harm until users are fine |
| Change failure rate | Share of releases that cause a problem |

In this example, detect took 15 minutes and recovery took 40 minutes.

### A client version

Keep the facts, drop internal names and code. Say what happened, who was affected and what you changed. Ask your manager before sending it.

### Questions that dig out more causes

| Area | Question |
|---|---|
| Detection | Could we have known sooner? Who noticed first? |
| Prevention | Which check should have stopped this? |
| Response | What slowed the fix? Missing access, logs or notes? |
| Recovery | Is any data or failed work still not repaired? |
| Spread | Can the same fault exist in other services? |

"What slowed the fix" often gives the cheapest actions, such as a written rollback guide.

## What can fail

- Writing it weeks later, when facts are forgotten.
- Blaming one person, so people hide mistakes next time.
- Actions with no owner or date.
- Pasting passwords or user data into the document.

## Good vs average answer

| Average answer | Good answer |
|---|---|
| "We write an RCA." | Gives the sections and how actions are tracked |
| "A developer made a mistake." | "Our process let the mistake reach users." |
| Ends at the fix | Adds prevention and faster detection |

## Interview questions

### Q1. What is a blameless postmortem?

**Say this first:** It asks how the system allowed the mistake, not who to punish.

<details>
<summary>Deeper answer</summary>

People still own their actions. But the report looks at missing checks, unclear tools and time pressure, so the fix protects the next person.

</details>

**Follow-ups:**
- What if the same person makes the same mistake again?

### Q2. What goes into a postmortem?

**Say this first:** Summary, impact, timeline, root cause, what went well and badly, and actions with owners.

<details>
<summary>Deeper answer</summary>

Keep it short enough to be read. Link logs and graphs in place of pasting them.

</details>

**Follow-ups:**
- Who reviews it?

### Q3. What is the difference between root cause and trigger?

**Say this first:** The trigger starts the incident. The root cause is the weakness that let it happen.

<details>
<summary>Deeper answer</summary>

A release is often the trigger. A missing test or an unsafe default is closer to the root cause. There may be more than one.

</details>

**Follow-ups:**
- Where do you stop asking "why"?

**Avoid saying:** "The root cause was human error." Ask why the error was possible.

### Q4. How do you make sure actions get done?

**Say this first:** Each action is a work item with an owner and a date, reviewed until closed.

<details>
<summary>Deeper answer</summary>

Put them in Azure Boards with normal work. If an action is dropped, say so openly and record the risk.

</details>

**Follow-ups:**
- What if the business wants features instead?

### Q5. What actions would you prefer?

**Say this first:** Ones that stop or catch the problem automatically, such as a test, a check or an alert.

<details>
<summary>Deeper answer</summary>

Training and reminders are weak because people forget. Also reduce time to detect and recover, not only the chance of failure.

</details>

**Follow-ups:**
- Give an example from your project.

### Q6. A manager wants a name in the report. What do you say?

**Say this first:** I explain that naming a person makes others hide problems, and the gap in our process stays.

<details>
<summary>Deeper answer</summary>

I offer roles in place of names, such as "the on-call developer". I show the actions that will prevent a repeat. That is usually what the manager needs. If there is real misconduct, that is handled separately.

</details>

**Follow-ups:**
- How would you push back politely?

## Common mistakes

- Writing only when a manager asks.
- A timeline built from memory with no logs.
- Ten actions, so none is finished.
- Hiding the report from people who could learn from it.

## Remember this

- Write it soon, while facts are fresh.
- Keep it blameless.
- Separate trigger from root cause.
- Every action has an owner and a date.
- Follow up until done.
