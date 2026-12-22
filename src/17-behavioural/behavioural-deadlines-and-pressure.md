# Behavioural: deadlines and pressure

> Type: F · Level: Mid · Asked in: backend, frontend, full stack, lead · Checked on: 2026-12-22

## What they want to hear

Common forms of this question:

- "How do you handle a tight deadline?"
- "You have two urgent tasks. What do you do first?"
- "The client adds a change two days before release. What now?"
- "Are you ready to work late?"

The interviewer wants to see that you plan, not panic. Good signs are:

- You break the work into small parts.
- You find what must ship and what can wait.
- You warn people early about risk.
- You keep basic quality, even when rushed.

## Answer shape (STAR)

Inside the Action part of [STAR](the-star-method.md), show these steps:

1. **List** all the work that is left.
2. **Sort** it into must have and nice to have.
3. **Tell** the lead or client what fits and what does not.
4. **Protect** the basics: review, main tests and a rollback plan.
5. **Update** people every day until release.

## Sample answer

> **Situation:** "A regulation change needed new fields in our claim form. We got the final rules late, with about one week left."
>
> **Task:** "I owned the form, the API and the database change."
>
> **Action:** "I listed every change and estimated each one. The full list did not fit in a week. I split it. The new fields and checks were required by the date. A new report could come later. I showed this to my lead and the client. They agreed. I built the database and API first, so testing could start early. I sent a short status note each evening."
>
> **Result:** "The required part went live on time. The report went in the next release. Now I ask for the rules earlier and flag late input as a risk."

**For "two urgent tasks":**

> "I ask which one hurts users or money more. A production bug usually comes before a new feature. If I am not sure, I ask my lead. Then I tell the other person when I will start theirs."

## Your story (fill in)

- The deadline was ______, because ______.
- The work left was ______.
- What I moved to later: ______.
- Whom I told, and when: ______.
- What I did not skip: ______.
- Result: ______.
- Next time I would ______.

## Follow-ups

- **"What if the client will not reduce scope?"** Show the options: move the date, add people with care, or ship in two parts. State the risk of each.
- **"Would you skip unit tests?"** Skip low-value work, not the tests for the risky logic. If you accept a shortcut, record it as a task.
- **"Can you work weekends?"** Be honest. "Yes, for a real release or an incident. I prefer to plan so it stays rare."
- **"How do you handle stress?"** Give one habit, such as a written list and short updates.

## Answers to avoid

- **"I just work all night."** It shows no planning, and tired people make bugs.
- **"Pressure does not affect me."** It sounds hollow.
- **Saying yes to everything** and then missing the date quietly.
- **Telling the news on the last day.** Raise risk as soon as you see it.
- **Blaming the estimate** that others gave. Say what you did about it.
