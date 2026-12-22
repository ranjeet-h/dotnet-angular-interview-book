# Estimation and planning

> Type: A · Level: Senior · Asked in: lead, full stack · Checked on: 2026-12-22

## Why this exists

A manager asks, "When will it be ready?" You say two days, and it takes two weeks. Other teams had planned around your answer.

Estimation gives people a usable date, with the doubt made visible.

## The idea in plain words

Think of telling a friend when you will reach them by road. You say "about an hour, more if there is traffic". You do not promise a minute.

An **estimate** is a reasoned guess of effort or time. A **plan** orders the work and shows what depends on what.

## How it works

1. Understand the goal and ask what is out of scope.
2. Break the work into small tasks, each a day or two.
3. List unknowns. Give each a short test, called a **spike**.
4. Estimate with the people who will do the work.
5. Add review, testing, fixes, deployment and leave.
6. Share a range, and update it when you learn more.

**Story points** compare size, not hours. **Velocity** is how many points a team usually finishes in a sprint.

## Code you would write at work

A three-point estimate uses a best, likely and worst case:

```csharp
// Weighted average: the likely value counts four times
static double Expected(double best, double likely, double worst)
    => (best + 4 * likely + worst) / 6;

var days = Expected(best: 3, likely: 5, worst: 13); // 6 days
```

Say it as a range: "Likely about 6 days. It could reach 13 if the old API has no documents." 

## Version notes

| Version | How it works there | What to say in the interview |
|---|---|---|
| Any version | Estimation does not depend on the framework version. Moving from .NET Framework adds unknowns, such as libraries with no new version. | "I spike the risky library first, then estimate." |

## Interview questions

### Q1. How do you estimate a task?

**Say this first:** I break it into small parts and look for unknowns. I compare with work we did before. Then I give a range and my assumptions.

<details>
<summary>Deeper answer</summary>

Include design, code, tests, review, deployment and fixes. Write assumptions down, because a change in them changes the estimate.

</details>

**Follow-ups:**
- What if you have never done this kind of work?

**Avoid saying:** "I just go by gut feeling."

### Q2. What are story points, and why not hours?

**Say this first:** Points compare the size and risk of work. People agree on size more easily than on hours. The team's past speed turns points into a forecast.

<details>
<summary>Deeper answer</summary>

Planning poker is common: each person picks a number at the same time. Big gaps show a hidden assumption. Points are not for comparing teams.

</details>

**Follow-ups:**
- What is velocity?
- What if one person picks 2 and another 13?

**Avoid saying:** "One point equals one day." That is hours with a new name.

### Q3. A manager wants the work in half the time. What do you say?

**Say this first:** I do not just cut the estimate. I show what fits in that time and what moves later. Or I ask what else can stop.

<details>
<summary>Deeper answer</summary>

Levers are scope, people and date. Adding people late often slows a team, because others must teach them. Do not remove testing silently.

</details>

**Follow-ups:**
- What if the date is fixed by law?

**Avoid saying:** "Fine, we will work weekends."

### Q4. Your estimate was wrong. What do you do?

**Say this first:** I tell the lead or manager as soon as I see it. I give the reason, a new range and options.

<details>
<summary>Deeper answer</summary>

Early news lets them change the plan. Later, compare the estimate with the real effort and note what was missed.

</details>

**Follow-ups:**
- What did you miss last time?

**Avoid saying:** "I wait until the sprint ends."

### Q5. How do you plan a sprint?

**Say this first:** We pick the top items that fit our usual capacity. We check they are clear and have no blockers. We leave room for bugs and support.

<details>
<summary>Deeper answer</summary>

Capacity drops with leave, holidays and meetings. See [Agile and Scrum](../17-behavioural/agile-and-scrum.md) for the events.

</details>

**Follow-ups:**
- What if a new urgent item arrives mid-sprint?

**Avoid saying:** "We fill the sprint to 100 percent."

### Q6. How do you estimate a migration from .NET Framework to modern .NET?

**Say this first:** I first list the projects and libraries. I check which ones have no replacement. Then I move one small part and measure it.

<details>
<summary>Deeper answer</summary>

Watch for `System.Web`, WCF server code and WebForms. These often need rework, not a port. Plan in phases with a release after each.

</details>

**Follow-ups:**
- Which part would you move first?

**Avoid saying:** "It is a simple retarget, about a week."

## Mistakes in real projects

- **Estimating only coding time.** Fix: add tests, review and release work.
- **Treating an estimate as a promise.** Fix: give a range and assumptions.
- **One person estimates for all.** Fix: the doers estimate.
- **Hidden dependencies.** Fix: list other teams and ask for dates.
- **No buffer for support.** Fix: keep part of the sprint free.

## Compare with

| Topic | Estimate | Commitment |
|---|---|---|
| Meaning | A guess with a range | A promise to deliver |
| Changes | Often | Only by agreement |
| Made when | Early and often | After the risks are understood |

## Where I used this

- Which task did you estimate, and how close were you?
- What unknown did a spike remove?
- When did you push back on a date?
- What do you now add to every estimate?

## Remember this

- Break down, find unknowns, then estimate.
- Give a range and state assumptions.
- Include testing, review and release.
- Report a slip early.
