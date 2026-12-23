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

## More sample answers

Pick incidents where you changed a process. All of these are samples.

### "Tell me about a bug you shipped."

> "I changed a date filter. It used the server's time zone, so some claims from late evening showed on the next day. A user reported it. I fixed it to store times in UTC and convert on screen. I added a test with a time near midnight."

### "Tell me about a data mistake."

> "A script of mine updated more rows than planned, on a test system. I found it because the counts did not match. I restored the data and changed how I write scripts. Now I run a select first, use a transaction and check the row count before commit."

```sql
BEGIN TRANSACTION;
SELECT COUNT(*) FROM Claim WHERE Status = 'Draft' AND CreatedOn < '2026-01-01';
UPDATE Claim SET Status = 'Closed'
WHERE Status = 'Draft' AND CreatedOn < '2026-01-01';
-- check the affected row count, then COMMIT or ROLLBACK
```

### "Tell me about an incident you handled but did not cause."

> "The API slowed down on a Monday. I checked recent deployments and then the database. One report query was blocking others. I stopped that job, told the team and worked with the report owner on an index."

### "Tell me about a project that did not go well."

> "We built a screen for weeks without showing users. They wanted a different flow. Now we show a simple version in the first week."

### A short incident timeline

| Time | What happened | Your action |
|---|---|---|
| 10:05 | Errors rise after release | Told the lead |
| 10:12 | Release is the likely cause | Rolled back |
| 10:20 | Page works again | Confirmed with a user |
| Later | Root cause found | Added pipeline step |

The times here are made up. Use yours if you know them.

## A practice conversation

**Interviewer:** "Have you broken production?"

**You:** "Yes, once. A new column script did not run, and the claim list failed."

**Interviewer:** "How did you find out?"

**You:** "Errors appeared in the logs a few minutes after release."

**Interviewer:** "Why did you roll back instead of adding the column by hand?"

**You:** "Rolling back was safe and quick. A hand change on production could cause a second mistake."

**Interviewer:** "What stops it now?"

**You:** "The database script runs in the pipeline with the release. A review also checks it."

## A simple write-up after an incident

```text
What happened: claim list failed after release
Impact: agents could not view claims for a short time
Timeline: release, first error, rollback, fix
Cause: database script was not part of the deployment
Fix: add the script to the pipeline
Prevent: release checklist item and a smoke test
Owner and date: who will do each action
```

A smoke test is a quick check that the main pages work after a release. Mention that the write-up blames the process, not a person.

## More questions about mistakes

### "What is the worst mistake you made as a developer?"

Choose a real one with a clear lesson. Do not say you lost all customer data unless it happened and you handled it.

> "I once deleted a shared config value that another service used. That service failed. I restored it from history and told the owner. Now I search for every user of a setting before I remove it."

### "Did you ever disagree with a rollback?"

> "Once I wanted to fix forward, because the fix was one line. My lead chose rollback. I agreed, and fixed it properly the next day."

This shows you accept a safe choice.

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

### Longer answers to the hard follow-ups

**"Whom do you tell first?"**

> "My lead or the on-call person, with what users see, since when and what I am doing."

**"What if you are not sure it was your change?"**

> "I say it is possible. I check the deployment time against the first error. I do not wait for proof before I warn people."

**"What did you change in yourself, not only the code?"**

> "I slow down on release day. I read my own diff again before I merge."

**"How do you stop the same bug in another module?"**

Search for the same pattern, add a shared helper or rule, and add it to the review checklist.

## Good answer and weak answer

| Weak | Better |
|---|---|
| "The tester missed it." | "My change had no test for that case." |
| "I fixed it and nobody noticed." | "I told the lead and fixed it openly." |
| "It was a small thing." | What users saw and for how long |
| "I will be careful." | A test, an alert or a pipeline step |

## Answers to avoid

- **"I have never made a mistake."** No one believes it.
- **A fake weakness,** such as "I worked too hard and fell ill".
- **Blaming testers or DevOps.** Own your part first.
- **Hiding or quietly patching** in the story. It worries the interviewer.
- **Ending at the fix.** Always say what you changed to prevent it.
