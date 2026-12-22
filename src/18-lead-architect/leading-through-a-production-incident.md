# Leading through a production incident

> Type: F · Level: Senior · Asked in: lead · Checked on: 2026-12-22

## What they want to hear

Common forms of this question:

- "Production is down and you are the lead. What do you do?"
- "Tell me about the worst incident you handled."
- "The client is calling and the team has no answer yet. What now?"

The technical steps are in [handling a production incident](../14-troubleshooting/handling-a-production-incident.md). A lead answer is about people and order. The interviewer wants to see that you:

- Stay calm and give each person one job.
- Restore service first, and find the root cause later.
- Send short updates at fixed times.
- Protect the team from interruptions and blame.
- Follow up with a [postmortem](../14-troubleshooting/writing-a-postmortem.md).

## Answer shape (STAR)

Inside Action, use this order:

1. Confirm the impact: who is affected, and since when.
2. Name the roles: one incident lead, one or two fixers, one person for updates.
3. Stop the harm: roll back, turn off a feature flag or scale out.
4. Update stakeholders every 30 minutes, even with no news.
5. Verify the fix with real signals.
6. Hold a review with no blame.

## Sample answer

> **Situation:** "After a release, users could not submit claims. Errors rose quickly."
>
> **Task:** "I was leading the release, so I had to restore service."
>
> **Action:** "I opened one call and one chat thread. I asked one developer to check logs in Application Insights. Another prepared the rollback. I told the manager what we knew, what we did not know, and when I would update. The logs showed timeouts after a new query. We rolled back instead of patching live."
>
> **Result:** "Claims worked again within the hour. The review showed that test data was too small. We added a load test with realistic data."

**Update message you can say in the interview:**

> "Since 10:10, some users cannot submit claims. We are rolling back the last release. No data loss is seen so far. Next update at 10:45."

## Your story (fill in)

- The impact was ______, for ______ users.
- My role was ______.
- We reduced the harm by ______.
- I kept ______ informed every ______.
- The root cause was ______.
- The change that stops a repeat is ______.

## Follow-ups

- **"Rollback is not possible. Now what?"** Turn off the feature, or make a small tested fix. A database change may need a forward fix.
- **"Two developers disagree about the cause."** Give each a short time box. Meanwhile, work on reducing harm.
- **"Your own change caused it."** Say so early. It saves time.
- **"How do you stop the team from burning out?"** Rotate people on long incidents. Give rest after night work.

## Answers to avoid

- **"I debug it myself."** Then nobody coordinates.
- **"We find the root cause before doing anything."** Users keep suffering.
- **"We wait until we are sure before telling the client."** Silence loses trust.
- **"I find who broke it."** People will hide facts next time.
