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

### Likely follow-up questions

- **"Root cause or trigger?"** The trigger started it, such as a release. The root cause is why the system could break.
- **"What if there is no single cause?"** List all the causes that lined up.
- **"Who owns the actions?"** One named person for each, not "the team".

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

## Remember this

- Write it soon, while facts are fresh.
- Keep it blameless.
- Separate trigger from root cause.
- Every action has an owner and a date.
- Follow up until done.
