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

## Worked example: an incident timeline

| Time | Event | Who |
|---|---|---|
| 10:05 | Release 4.2 goes live | Pipeline |
| 10:10 | Error rate alert fires | Azure Monitor |
| 10:14 | Lead confirms: claim submit fails. Severity 1 | Lead |
| 10:16 | Call opened. Roles named | Lead |
| 10:20 | First message to stakeholders | Updates person |
| 10:28 | Logs show SQL timeouts on one new query | Developer A |
| 10:32 | Decision: roll back | Lead |
| 10:41 | Rollback done. Error rate drops | Developer B |
| 10:55 | Failed claims checked and listed for retry | Developer A |
| 11:00 | Closing message sent. Review booked | Lead |

Notice two things. The roll back was decided before the cause was fully known. Someone also checked the damaged data after service returned.

## Roles on the call

| Role | Job | Does not |
|---|---|---|
| Incident lead | Decides, assigns, keeps time | Debug alone |
| Fixer | Finds and applies the change | Answer managers |
| Communicator | Sends updates | Change production |
| Note taker | Writes times and actions | Debate |

In a small team, one person may hold two roles. The lead and the fixer should still be different people.

## Severity levels

Use your company's scale. A common shape looks like this:

| Level | Meaning | Response |
|---|---|---|
| Sev 1 | Main feature down, or data at risk | All hands now, frequent updates |
| Sev 2 | Important feature broken for some users | Work now, regular updates |
| Sev 3 | Minor problem with a workaround | Next working day |

## Interview questions

### Q1. What is the first thing you do?

**Say this first:** I confirm the impact and name who leads. Then I check what changed recently, such as a release or a config change.

<details>
<summary>Deeper answer</summary>

Ask: who is affected, since when, and is data wrong or only slow? The answer sets the severity. Recent changes are the most common cause, so check releases, flags and certificates first.

</details>

**Follow-ups:**
- What if nothing changed?

**Avoid saying:** "I open the code and start debugging."

### Q2. Roll back or fix forward?

**Say this first:** I roll back when it is safe and fast. I fix forward when rollback would break data, for example after a schema change. The goal is to reduce harm quickly.

<details>
<summary>Deeper answer</summary>

Design releases so rollback stays possible. Add new columns first, deploy code, and remove old ones much later. This is called expand and contract. Azure App Service slot swap can bring back the previous build quickly.

</details>

**Follow-ups:**
- What about messages already in the queue?

**Avoid saying:** "We never roll back."

### Q3. How do you write a status update?

**Say this first:** I say what users see, what we are doing and when the next update comes. I avoid guesses about the cause.

<details>
<summary>Deeper answer</summary>

Keep the same shape each time, so readers find the change quickly:

> "10:45. Claim submit works again after rollback. Claims sent between 10:05 and 10:41 may need retry. We are checking the list. Next update at 11:15."

</details>

**Follow-ups:**
- Who receives it?

**Avoid saying:** "We will update you when we know something."

### Q4. A senior developer keeps changing things without telling anyone. What do you do?

**Say this first:** I ask them to stop and say each change before doing it. Two changes at once make it impossible to know what helped.

<details>
<summary>Deeper answer</summary>

Give one rule for the call: announce, then act, then report. Write each action with its time. Discuss the behaviour privately after the incident.

</details>

**Follow-ups:**
- What if they were right?

**Avoid saying:** "I let experts do what they want."

### Q5. How do you stop it happening again?

**Say this first:** We hold a review with no blame. We ask why the system let the mistake through. Each action gets an owner and a date.

<details>
<summary>Deeper answer</summary>

Look for gaps in three places: prevention, detection and recovery. For example a load test, a better alert and a tested rollback step. Track actions like normal backlog items, or they are forgotten.

</details>

**Follow-ups:**
- What was one action you closed?

**Avoid saying:** "We told the developer to be more careful."

### Q6. How do you handle a client who is angry on the call?

**Say this first:** I move them off the fixing call. One person gives them facts at set times. I do not promise a time I cannot keep.

<details>
<summary>Deeper answer</summary>

Listen first, then state the impact you understand. Say what you are doing now. After recovery, share a short written summary with the actions.

</details>

**Follow-ups:**
- Do you share the root cause with them?

**Avoid saying:** "I promise it will never happen again."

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

## Scenario drills

Say your first three steps aloud for each one.

| Scenario | First steps | Trap |
|---|---|---|
| Certificate expired at midnight | Confirm the error, renew or replace, check other expiry dates | Turning certificate checks off |
| SQL Server disk is full | Find what grew, free space safely, then fix the growth | Deleting log files by hand |
| Wrong amounts saved for two hours | Stop the writes, keep a copy, list bad rows, then repair | Updating rows with no backup |
| A leaked secret in the repo | Rotate it first, check its use, then clean the history | Only deleting the line |
| Third-party payment API is down | Turn on a clear message, queue work, watch their status | Retrying in a tight loop |

## Questions to ask your own team before an incident

- Who can roll back at night, and have they done it once?
- Which alerts wake someone, and which only send mail?
- Where is the run book, and is it up to date?
- Who tells the client, and by which channel?
- Do we have a tested database restore?

A lead who asks these early has a much calmer night.

## Answers to avoid

- **"I debug it myself."** Then nobody coordinates.
- **"We find the root cause before doing anything."** Users keep suffering.
- **"We wait until we are sure before telling the client."** Silence loses trust.
- **"I find who broke it."** People will hide facts next time.
