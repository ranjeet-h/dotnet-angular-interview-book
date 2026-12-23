# What changes in a lead-level interview

> Type: F · Level: Senior · Asked in: lead, full stack · Checked on: 2026-12-22

## What they want to hear

A lead interview still tests code and design. It adds one big question: can other people do good work because of you?

Common forms of this question:

- "Why do you want to be a lead?"
- "How is a lead different from a senior developer?"
- "How would you run your team in the first month?"
- "How much of your time should go into coding?"

The interviewer wants to see that you:

- Think about the team's result, not only your tasks.
- Share work and help others grow.
- Make decisions with trade-offs, and can explain them.
- Tell managers about risks early.
- Still understand the code.

| Senior developer round | Lead round |
|---|---|
| How did you build it? | Why did you choose it, and who did what? |
| How do you fix a bug? | How do you stop that kind of bug? |
| Can you finish your task? | Can the team finish the sprint? |
| Design this API | Design the system and plan the delivery |

## Answer shape (STAR)

Use [STAR](../17-behavioural/the-star-method.md) for stories. For opinion questions, use three steps:

1. Say your view in one sentence.
2. Give one real example where you already did it.
3. Say what you would still learn.

## Sample answer

**"Why do you want to be a lead?"**

> "I already do part of the job. I review pull requests, help two newer developers and join design talks. I enjoy it when the team ships without me fixing everything. I want to own that result properly. I also want to stay close to the code."

**"What would you do in your first month?"**

> "First I would listen. I would talk to each person one to one. I would read the code and the recent production issues. I would ask the manager what success looks like. Then I would pick one or two problems, such as slow reviews or flaky tests. I would not rewrite anything in the first month."

**"Do you still want to code?"**

> "Yes. I would code about half the time, but not the most urgent items. If I take the critical path, I become the blocker. I would take tooling, hard reviews and small features."

## Rounds you may meet

| Round | What it checks | How to prepare |
|---|---|---|
| Coding or review | You still write and read code | Review a bad pull request aloud |
| System design | Trade-offs and delivery | Practise design plus phases |
| Behavioural | Conflict, failure, mentoring | Six stories in STAR form |
| Manager or client | Communication and risk | Explain one topic without jargon |

The order and names differ between companies. Ask the recruiter what each round is.

## Six stories to prepare

1. You helped someone grow.
2. You made a hard technical decision.
3. You handled a production problem.
4. You disagreed and then agreed a path.
5. A deadline was at risk.
6. You made a mistake and fixed the process.

One story can answer several questions. Keep each to two minutes.

## Interview questions

### Q1. How is your day different as a lead?

**Say this first:** More of my time goes to other people's work: reviews, design, unblocking and planning. I still code, but I avoid the urgent path.

<details>
<summary>Deeper answer</summary>

Give an example of a morning: clear blockers, review two pull requests, join a design talk. Then focused coding time, blocked in the calendar.

</details>

**Follow-ups:**
- How do you protect focus time?

**Avoid saying:** "I mostly attend meetings."

### Q2. How do you delegate?

**Say this first:** I give the goal and the limits, not every step. I choose work that stretches the person a little. I agree when we check in.

<details>
<summary>Deeper answer</summary>

Match the support to the person. A new developer needs more check points. Stay responsible for the result, and give them the credit.

</details>

**Follow-ups:**
- What if they do it differently from you?

**Avoid saying:** "It is faster if I do it myself."

### Q3. How do you keep quality when the team is under pressure?

**Say this first:** I cut scope before I cut tests and reviews. I keep releases small. I tell the manager what we are postponing.

<details>
<summary>Deeper answer</summary>

A short checklist helps: tests for money and security paths, a rollback step and monitoring. Any shortcut gets a ticket with a date.

</details>

**Follow-ups:**
- What would you never skip?

**Avoid saying:** "We fix quality after the release."

### Q4. How do you resolve a fight over code style?

**Say this first:** We agree a standard once and let tools check it. Then reviews talk about design and bugs, not spaces.

<details>
<summary>Deeper answer</summary>

Use `.editorconfig` for C# and a linter and formatter for Angular. Run them in the pipeline. Change a rule through a small pull request.

</details>

**Follow-ups:**
- Who has the last word?

**Avoid saying:** "Whoever reviews decides each time."

### Q5. Why should we hire you as a lead if you have not had the title?

**Say this first:** I already did parts of the job, and I can show results. I also know what I still need to learn.

<details>
<summary>Deeper answer</summary>

Name two facts, such as a release you led and a person you helped. Then one gap, such as budgeting, and how you will close it. Stay calm and short.

</details>

**Follow-ups:**
- What would you learn first?

**Avoid saying:** "I deserve it because of my years."

## Your story (fill in)

- A time I guided someone: ______.
- A decision I made that others followed: ______.
- A risk I raised early: ______.
- A process I improved: ______. Before it took ______. After it took ______.
- What I still need to learn as a lead: ______.

## Follow-ups

- **"What if your team is older or more experienced?"** Ask for their views. Use their skill. Decide with facts, not title.
- **"What if you disagree with your manager?"** Share your view privately with data. Then support the decision.
- **"How do you handle a low performer?"** Talk early. Find the cause. Agree on small, clear goals.
- **"How do you know the team is healthy?"** Look at review time, bug rate, release stress and whether people ask questions.

## Scenario questions and short answers

**"Two days before release, testing finds a serious bug."**

> "I check the user impact. If it touches money or data, we move the date or remove that feature. I tell the manager the same day with both options."

**"A developer refuses code review comments."**

> "I talk privately and ask what bothers them. Often it is tone or unclear rules. We agree a written standard, so the rule is not my opinion."

**"Management wants a new feature and the team wants to fix debt."**

> "I put both on one list with cost and risk. I suggest a fixed share for debt in each sprint. I report what it gave us, such as fewer failed builds."

**"Your best developer says they will leave."**

> "I listen first and learn why. I take what I can fix to my manager. I also make sure their knowledge is shared, whatever they decide."

## Answers to avoid

- **"A lead tells people what to do."** This sounds like control, not support.
- **"I will write the difficult parts myself."** The team will not grow, and you will be overloaded.
- **"I want the title and salary."** Both matter, but do not lead with them.
- **"I will change the whole process."** Change before understanding causes distrust.
