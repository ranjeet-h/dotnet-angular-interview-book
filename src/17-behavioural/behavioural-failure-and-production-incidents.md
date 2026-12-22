# Behavioural: failure and production incidents

> Type: F · Level: Mid · Asked in: backend, frontend, full stack, lead · Checked on: 2026-12-22

## What they want to hear

Common forms of this question:

- "Tell me about a mistake you made."
- "Have you broken production? What did you do?"
- "Tell me about a project that did not go well."

Everyone who ships code makes mistakes. The interviewer checks how you react:

- You own your part without excuses.
- You tell people early.
- You reduce the damage first, then find the cause.
- You change something so it does not happen again.

## Answer shape (STAR)

For an incident, think **Notice, Inform, Stabilise, Fix, Prevent**. It sits inside the Action part of [STAR](the-star-method.md).

1. **Notice:** how you found out.
2. **Inform:** whom you told, and how fast.
3. **Stabilise:** roll back, turn off a feature or stop a job.
4. **Fix:** find the root cause and repair bad data.
5. **Prevent:** add a test, a check or an alert.

```mermaid
flowchart LR
    N[Notice] --> I[Inform] --> S[Stabilise] --> F[Fix] --> P[Prevent]
```

## Sample answer

> **Situation:** "I released a change that added a new column and used it in the claim list. In production, the list started to fail."
>
> **Task:** "Agents could not see claims, so we had to restore the page quickly."
>
> **Action:** "I saw the error in the logs within a few minutes. I told my lead that my release was the likely cause. We rolled back the application. Then I found that the script for the column had not run on production. It worked on my machine because I had run it by hand. I added the script to the release pipeline, so it runs with the deployment."
>
> **Result:** "The page was back quickly and no data was lost. Database changes in our team now go only through the pipeline. I also check the release steps in the pull request."

Pick a real mistake that had a real lesson. It should not be careless or dishonest behaviour.

## Your story (fill in)

- What broke: ______.
- Who was affected, and for how long: ______.
- How I found out: ______.
- Whom I told: ______.
- First step to stop the damage: ______.
- Root cause: ______.
- What I changed so it cannot happen again: ______.

If you never caused a production issue, say so. Then tell a mistake you caught in testing, or an incident you helped to fix.

## Follow-ups

- **"Why did testing miss it?"** Name the gap, such as test data or a different setting.
- **"Why not fix forward instead of rollback?"** Roll back when it is fast and safe. Fix forward when a rollback would lose data.
- **"How did your manager react?"** Stay factual.
- **"What is a blameless review?"** The team studies the process that allowed the mistake. It does not punish a person. See writing a postmortem in Part 14.
- **"Tell me about a missed estimate."** Say when you knew, whom you told and what you cut.

## Answers to avoid

- **"I have never made a mistake."** No one believes it.
- **A fake weakness,** such as "I worked too hard and fell ill".
- **Blaming testers or DevOps.** Own your part first.
- **Hiding or quietly patching** in the story. It worries the interviewer.
- **Ending at the fix.** Always say what you changed to prevent it.
