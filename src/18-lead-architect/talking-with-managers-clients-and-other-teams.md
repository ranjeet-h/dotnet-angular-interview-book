# Talking with managers, clients and other teams

> Type: F · Level: Senior · Asked in: lead, full stack · Checked on: 2026-12-22

## What they want to hear

Common forms of this question:

- "How do you explain a technical problem to a non-technical person?"
- "The client wants a feature by Friday, and it is not possible. What do you say?"
- "Another team is blocking you. What do you do?"
- "How do you report bad news?"

The interviewer wants to see that you:

- Speak about impact, such as users, money, dates and risk.
- Raise problems early.
- Offer options, not only "no".
- Write down what was agreed.

## Answer shape (STAR)

For any hard message, use four parts:

1. **Fact:** what has happened.
2. **Impact:** what it changes for them.
3. **Options:** two or three choices, with cost.
4. **Ask:** the decision you need, and by when.

## Sample answer

**Impossible date**

> "I would not just refuse. I would say what we can deliver by Friday. For example, search and view are ready by Friday. Export needs one more week, because it must handle large files. Which matters more? Then I send a short mail with the agreed plan."

**Explaining technical debt**

> "Our old reporting code breaks each time we add a field. Every change takes three days instead of one. Two weeks of cleanup would bring that back to one day."

**A blocking team**

> **Situation:** "We needed a new field from another team's API."
>
> **Task:** "Our release depended on it."
>
> **Action:** "I shared a sample request and response. I asked for a date. We built against a mock, so our work continued. I raised the risk with my manager a week early."
>
> **Result:** "Their change came late by two days. Our release still went out, because we had planned for it."

## Worked example: a weekly status mail

```text
Subject: Claims export: at risk for 12 June

Status: Amber
Done: search and view, tested.
Next: export of large files.
Risk: the old report service is slow. Export may need one more week.
Decision needed: ship without export on 12 June, or move the date.
Please reply by Wednesday.
```

Keep it short. The reader should know the status from the subject line.

| Colour | Meaning |
|---|---|
| Green | On plan |
| Amber | At risk, we have a plan |
| Red | Will miss without a decision |

## Change the words for the listener

| Listener | Talk about | Skip |
|---|---|---|
| Client | What users can do, dates, risk | Class names |
| Manager | Scope, people, date, cost | Code detail |
| Another developer | Contract, errors, examples | Business history |
| Tester | What changed and how to check | Design debates |

## Interview questions

### Q1. The client wants a change late in the sprint. What do you do?

**Say this first:** I ask what problem it solves and how urgent it is. Then I show what it replaces. The product owner decides the swap.

<details>
<summary>Deeper answer</summary>

Small and safe changes can go in. Larger ones go to the backlog. Make the trade visible: "If we add this, export moves to next sprint."

</details>

**Follow-ups:**
- What if they want both?

**Avoid saying:** "No changes after planning, ever."

### Q2. How do you explain technical debt to a manager?

**Say this first:** I link it to cost or risk they care about. For example, each change takes three days instead of one.

<details>
<summary>Deeper answer</summary>

Bring a number: time lost, bugs or outages. Offer to pay it in small parts inside normal work. Report the gain afterwards.

</details>

**Follow-ups:**
- What if they still say no?

**Avoid saying:** "The code is ugly and we must rewrite it."

### Q3. You made a mistake that the client noticed. What do you say?

**Say this first:** I say what happened, the effect and what we did. I say what will change. I do not hide it or blame others.

<details>
<summary>Deeper answer</summary>

Speak with your manager first if your company expects that. Give facts and a date for the fix. Follow up when it is done.

</details>

**Follow-ups:**
- Who informs the client?

**Avoid saying:** "It was not really our fault."

### Q4. Two stakeholders want opposite things. What do you do?

**Say this first:** I do not choose for them. I put both needs and their costs on one page. I ask the person who owns priority to decide.

<details>
<summary>Deeper answer</summary>

Often both want the same goal by different routes. Ask each what happens if they do not get it. Record the decision.

</details>

**Follow-ups:**
- Who owns priority in your team?

**Avoid saying:** "I build whatever the louder one asks."

### Q5. How do you work with a team in another time zone?

**Say this first:** I write clear messages that need no live talk. I agree one overlap hour. Decisions go in writing.

<details>
<summary>Deeper answer</summary>

A good message has context, the question, what you tried and by when you need it. Record meetings or write a short note for those who were asleep.

</details>

**Follow-ups:**
- How do you avoid waiting a full day?

**Avoid saying:** "I wait for their reply."

## Your story (fill in)

- The person was a ______ (manager, client, team).
- The problem was ______.
- The impact on them was ______.
- The options I offered were ______ and ______.
- They chose ______.
- The result was ______.

## Follow-ups

- **"The client says, 'Just do it.'"** Repeat the risk once in writing. Follow your company's process. Never skip security or legal rules.
- **"Your manager promised a date without asking you."** Check the scope, show what fits, and discuss it privately.
- **"The other team does not reply."** Follow up once, then ask your manager to help.
- **"How do you handle a meeting with no result?"** End by naming the owner, the action and the date.

## Meeting notes that prevent arguments

Send them the same day.

```text
Decided: export ships on 19 June, not 12 June.
Why: large files need a background job.
Actions: Priya - confirm the new date with the client by Thursday.
         Team - demo of search and view on 12 June.
Open: who pays for extra storage.
```

## More sample answers

**"How do you report bad news?"**

> "Early and in person or on a call, then in writing. I start with the fact. I say what it affects and what I have done already. I end with the choice I need from them."

**"A manager asks for daily detailed reports. What do you do?"**

> "I ask what worry is behind it. Often one risk needs watching. I offer a short daily line on that risk and a full weekly note."

## Answers to avoid

- **"I explain how the code works."** They need the effect, not the code.
- **"I say yes and work nights."** This hides risk and hurts the team.
- **"It is the other team's fault."** Focus on the plan.
- **"I tell them on the release day."** Bad news gets worse with time.
