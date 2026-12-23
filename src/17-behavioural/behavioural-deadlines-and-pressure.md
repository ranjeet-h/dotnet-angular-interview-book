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

## More sample answers

These are samples. Keep your own dates and facts.

### "The client adds a change two days before release."

> "I first size it. A label change is safe, so I would include it. A new approval rule touches data and tests. I would explain that it needs more than two days. I offer it in the next release, or a simpler version now."

### "You realise you will miss the date."

> "I tell my lead the same day, not on the due day. I say what is done, what is left and two options. Once an integration took longer because the other team's API changed. We released without it behind a feature switch and added it a week later."

### "Your manager says the date cannot move."

> "Then scope has to move. I show the list with time for each item. I ask which items can wait. I also name the risk if we cut testing."

### "Two people want your time today."

> "I ask what breaks if each waits. A failing payment job beat a new filter. I told the second person I would start their task at two o'clock, and I did."

### "Tell me about your most stressful week."

> "We had a release and a production defect in the same week. I wrote both lists on one page. The defect came first each morning, with a fixed time limit. I asked a teammate to take the small tasks. Both were done."

## A simple way to sort the work

| Group | Example | Action |
|---|---|---|
| Must ship, legal or money | New required field | Do first |
| Should ship | Filter the users asked for | Do if time allows |
| Can wait | New colours | Move to next release |
| Risky to rush | Database restructure | Plan separately |

### A status note that helps

```text
Release on Friday: claim form changes
Done: database script, API
In progress: Angular form (about 1 day)
Risk: final rules for one field not received
Need: decision from client by Wednesday noon
```

Short, dated and with a clear ask. Mention that you send notes like this.

## A practice conversation

**Interviewer:** "A release is due Friday and you are behind. What do you do?"

**You:** "I list what is left and size each part. Then I tell my lead on the same day."

**Interviewer:** "The lead says the date is fixed."

**You:** "Then we cut scope. I suggest which parts can follow next week."

**Interviewer:** "Nothing can be cut."

**You:** "Then I state the risk in writing: what will not be tested well. I ask for help on the parts that can be split."

**Interviewer:** "Would you work the weekend?"

**You:** "For a real release, yes. I would also ask why the plan needed it."

## Habits that reduce deadline stress

- Break tasks into pieces of a day or less.
- Raise unclear requirements on the first day.
- Merge small changes often, not one big one at the end.
- Keep a rollback plan ready before release day.
- Write down what you skipped, so it is not lost.

## When the pressure is from many places

### "You have a release, a bug and a new request. What first?"

> "I check what hurts users now. The bug comes first if it blocks work. The release has a date, so I protect its main path. The new request waits, and I tell its owner when I will look."

### "Your lead is unavailable and a decision is urgent."

> "I choose the option that is easy to undo. I write what I decided and why, and send it to the lead. When they return, we confirm or change it."

The key idea is **reversibility**, meaning how easy it is to take back.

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

### Longer answers to the hard follow-ups

**"What if your estimate was wrong?"**

> "I say so early with the new number and the reason. Then I ask what we should drop."

**"How do you keep quality when rushed?"**

> "I keep the review and the tests for money rules. I skip polish. I write down every shortcut as a ticket with an owner."

**"Have you said no to a deadline?"**

A polite "not with this scope" counts. Say what you offered instead.

**"What do you do after the release?"**

> "I watch the logs and the error rate for the first day. Then we note what made the date tight."

## Good answer and weak answer

| Weak | Better |
|---|---|
| "I work till midnight." | "I cut scope with the lead's agreement." |
| "I hope it works out." | "I raised the risk on Monday with options." |
| "Testing can happen later." | "Main paths are tested; extras are tickets." |
| "The estimate was not mine." | "I re-estimated and told everyone the new date." |

## Answers to avoid

- **"I just work all night."** It shows no planning, and tired people make bugs.
- **"Pressure does not affect me."** It sounds hollow.
- **Saying yes to everything** and then missing the date quietly.
- **Telling the news on the last day.** Raise risk as soon as you see it.
- **Blaming the estimate** that others gave. Say what you did about it.
