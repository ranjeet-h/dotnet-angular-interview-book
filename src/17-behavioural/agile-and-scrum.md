# Agile and Scrum

> Type: A · Level: Mid · Asked in: backend, frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A client asks for a big system. The team builds for eight months and then shows it. The client says it is not what they need.

Short cycles fix this. The team shows working software often and changes direction early.

## The idea in plain words

Think of a tailor who stitches a suit. They do not finish it and then ask if it fits. They call you for a trial, adjust, and call again.

**Agile** is a way of working in small steps with regular feedback. **Scrum** is one popular framework that follows Agile ideas.

## How it works

1. The **Product Owner** keeps the **Product Backlog**, an ordered list of work.
2. A **Sprint** is a fixed period of one month or less. Two weeks is common.
3. In **Sprint Planning**, the team sets a Sprint Goal and picks items.
4. In the **Daily Scrum**, developers spend 15 minutes on progress and the plan.
5. The team builds the items. The result is an **Increment**, meaning usable software.
6. In the **Sprint Review**, the team shows the work and gets feedback.
7. In the **Sprint Retrospective**, the team decides how to work better.

The **Scrum Master** helps the team follow Scrum and removes blockers. The people who build the product are the **Developers**.

```mermaid
flowchart LR
    B[Product Backlog] --> P[Planning]
    P --> S[Sprint work and Daily Scrum]
    S --> R[Review]
    R --> T[Retrospective]
    T --> P
    R --> B
```

## Code you would write at work

Scrum has no code. You do write user stories with clear acceptance checks. This is a common format:

```text
Story: As a claims officer, I want to filter claims by status,
so that I can work on pending claims first.

Acceptance criteria:
1. A status dropdown shows New, Pending, Approved and Rejected.
2. Choosing a status reloads the list from page 1.
3. An empty result shows the message "No claims found".

Tasks: API filter, index check, Angular dropdown, tests.
```

## Version notes

| Version | How it works there | What to say in the interview |
|---|---|---|
| Waterfall (before Agile in many teams) | Plan, build and test happen one after another | Fine when rules are fixed, slow to take change |
| Scrum Guide 2017 | Speaks of three "roles" and a "Development Team" | You may still hear these words |
| Scrum Guide 2020 | Speaks of three "accountabilities" and "Developers"; adds Product Goal | Use the newer words, and understand the older ones |

The 2020 guide also dropped the three fixed daily questions. Many teams still use them.

## Interview questions

### Q1. What happens in your sprint?

**Say this first:** We run two-week sprints. We plan on day one, meet daily for 15 minutes, show the work at the end and hold a retrospective.

<details>
<summary>Deeper answer</summary>

Describe your real team. Include refinement, where you clarify and estimate future items. Say how testing and release fit in the sprint. If your team does not follow all of Scrum, say so.

</details>

**Follow-ups:**
- What is your sprint length, and why?
- When do you release?

**Avoid saying:** only textbook event names with no example, because it sounds like you never did it.

### Q2. What are story points?

**Say this first:** Story points are a relative size for work. They cover effort, complexity and risk, not exact hours.

<details>
<summary>Deeper answer</summary>

Teams often use planning poker with numbers such as 1, 2, 3, 5 and 8. Each person picks a number at the same time. A big gap shows that someone sees a hidden problem, so the team talks. Points are not part of the Scrum Guide. They are a common practice.

</details>

**Follow-ups:**
- What is velocity?
- What do you do with a very large story?

**Avoid saying:** "one point is one day", because points compare items with each other.

### Q3. What is velocity, and can you compare teams with it?

**Say this first:** Velocity is how many points a team finishes in a sprint. It helps that team plan. It is not fair for comparing teams.

<details>
<summary>Deeper answer</summary>

Each team sizes work in its own way. If managers use velocity as a score, teams raise their estimates. Then the number loses its value.

</details>

**Follow-ups:**
- What if velocity drops?
- Do unfinished stories count?

**Avoid saying:** "higher velocity means a better team".

### Q4. What is the difference between Definition of Done and acceptance criteria?

**Say this first:** Acceptance criteria are for one story. The Definition of Done applies to every item.

<details>
<summary>Deeper answer</summary>

A Definition of Done may say: code reviewed, tests pass, merged, deployed to test and notes updated. Acceptance criteria describe the behaviour of one feature.

</details>

**Follow-ups:**
- What is a Definition of Ready?
- Who writes acceptance criteria?

**Avoid saying:** "done means it works on my machine".

### Q5. An urgent bug arrives mid sprint. What do you do?

**Say this first:** I check how serious it is. If it cannot wait, we fix it now and move something else out.

<details>
<summary>Deeper answer</summary>

Tell the Product Owner what may slip. Some teams keep spare capacity for bugs. Protect the Sprint Goal where you can. After the fix, discuss the cause in the retrospective.

</details>

**Follow-ups:**
- Can a sprint be cancelled?
- How much buffer do you keep?

**Avoid saying:** "no changes are allowed in a sprint". The scope can be discussed with the Product Owner. The guide lets only the Product Owner cancel a sprint.

### Q6. Scrum or Kanban, what is the difference?

**Say this first:** Scrum works in fixed sprints with set events. Kanban is a continuous flow with a limit on work in progress.

<details>
<summary>Deeper answer</summary>

Kanban suits support teams, where requests arrive at any time. Each column on the board has a limit. The team finishes work before it starts more.

</details>

**Follow-ups:**
- What is a WIP limit?
- Which does your team use?

**Avoid saying:** "Kanban has no process". It has clear rules about flow and limits.

### Q7. What is done in a retrospective?

**Say this first:** The team discusses what went well, what did not, and picks one or two actions.

<details>
<summary>Deeper answer</summary>

Example: reviews were slow, so we agreed to review open pull requests after the daily meeting. Give each action an owner. Check it in the next retrospective.

</details>

**Follow-ups:**
- Give one change that came from your retrospective.
- What if people stay silent?

**Avoid saying:** "it is where we find who caused delays". A retrospective is not for blame.

### Q8. A story is not finished when the sprint ends. What happens?

**Say this first:** It goes back to the Product Backlog. The Product Owner decides when it comes again. We do not count its points as done.

<details>
<summary>Deeper answer</summary>

Do not stretch the sprint to finish it. Say what is left and why it slipped. In the retrospective, look at the cause, such as a late dependency or a story that was too big.

</details>

**Follow-ups:**
- How do you stop the same thing next sprint?
- Can you release part of a story?

**Avoid saying:** "We move it to the next sprint without talking." The Product Owner orders the work again.

## Mistakes in real projects

- **The daily meeting becomes a status report to a manager.** Fix: talk to each other about the goal and blockers.
- **Stories are too big.** Fix: split them so each can finish in a few days.
- **Testing is left to the last day.** Fix: test each story as it finishes.
- **Retrospective actions are forgotten.** Fix: put them on the board with an owner.

## Compare with

| Topic | Change of plan | Time boxes | Best for |
|---|---|---|---|
| Waterfall | Costly, late | Long phases | Fixed, well-known rules |
| Scrum | Each sprint | Fixed sprints | Product work |
| Kanban | Any time | Not required | Support and steady flow |

## Where I used this

- Which sprint length does your team use, and what is your part in planning?
- Name one estimate that was wrong. What did the team change?
- Name one retrospective action that helped.
- How do you handle production bugs during a sprint?

## Remember this

- Three accountabilities: Product Owner, Scrum Master, Developers.
- Events: Sprint, Planning, Daily Scrum, Review, Retrospective.
- Story points are relative size, not hours.
- Definition of Done is for every item.
- Answer with your real team, not only the book.
