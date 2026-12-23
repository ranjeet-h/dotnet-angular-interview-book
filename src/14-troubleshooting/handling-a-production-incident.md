# Handling a production incident

> Type: D · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

An **incident** is a problem in production that hurts users now. Interviewers want to see that you stay calm and keep people informed.

## Ask first

- Who is affected, and how many?
- What can users not do?
- Is money or data at risk?
- When did it start? What changed just before?

## The key decision

**Reduce harm first, find the root cause later.** Roll back, turn off a feature or add servers. Then study why it happened.

When a pipe bursts at home, you close the main valve first. You find the crack after that.

## Big picture diagram

```mermaid
flowchart TD
    A[Alert or user report] --> B[Confirm and judge severity]
    B --> C[Tell the team and name one lead]
    C --> D[Reduce harm: rollback, feature flag, scale]
    D --> E{Users fine now?}
    E -->|No| D
    E -->|Yes| F[Find the root cause]
    F --> G[Fix, test, release]
    G --> H[Write a postmortem]
```

## Choices and trade-offs

| Action | Good when | Risk |
|---|---|---|
| Roll back the release | It started after a deploy | A database change may not roll back |
| Turn off a feature flag | The new feature is at fault | Only works if the flag exists |
| Restart | The app is hung | Loses evidence; problem returns |
| Scale out | Traffic is high | Can overload the database |
| Hotfix | Rollback is not possible | Rushed code can add new bugs |

A **feature flag** is a switch that turns a feature on or off without a new release.

## Deep dive

### Roles

- **Lead:** decides what to do next.
- **Fixers:** investigate and apply changes.
- **Communicator:** updates users and managers.

In a small team one person may hold two roles. Say who holds each one.

### A status update you can reuse

```text
What: Checkout fails for some users with an error.
Impact: About 1 in 5 payments since 10:00.
Now: Rolling back the 10:00 release.
Next update: 10:45.
```

Give the next update time, even if nothing is new. It stops people from interrupting the fixers.

### Sample answer

"First I confirm the problem and who it hurts. I tell the team and agree who leads. If it started after our release, I roll back through Azure DevOps. I send an update every 30 minutes. After users are fine, I find the root cause from logs. Then we write a postmortem with actions."

See [Writing a postmortem](writing-a-postmortem.md) and [Application Insights](../12-cloud-devops/application-insights-and-azure-monitor.md).

### Judge the severity

| Level | Example | Response |
|---|---|---|
| 1 | Nobody can log in or pay | All hands now, update every 30 minutes |
| 2 | One main feature fails for some users | Owner team now, hourly updates |
| 3 | A minor fault with a workaround | Fix in normal work |

Use your team's own levels if they exist. When unsure, start higher and lower it later.

### A worked timeline

| Time | What happened |
|---|---|
| 10:00 | Release goes out |
| 10:15 | Error alert fires for checkout |
| 10:18 | Lead named, incident channel opened |
| 10:25 | Errors found only on the new version |
| 10:32 | Slot swapped back |
| 10:40 | Error rate normal, two failed orders listed |
| 11:30 | Root cause found: a missing database column default |

### Rolling back on Azure

With App Service deployment slots, swap the old version back. This is fast because the old build is still warm. In Azure DevOps, you can also redeploy the last good build.

Database changes need care. Use changes that the old code can live with.

1. Add the new column as optional.
2. Release code that writes both.
3. Move old data.
4. Remove the old column in a later release.

This is often called **expand and contract**.

### A safe data fix

```sql
BEGIN TRAN;

-- Keep a copy of what you are about to change.
SELECT * INTO dbo.Orders_fix_backup
FROM dbo.Orders WHERE Status = 'Stuck' AND CreatedOn >= '2026-03-10T10:00:00';

UPDATE dbo.Orders SET Status = 'Pending'
WHERE Status = 'Stuck' AND CreatedOn >= '2026-03-10T10:00:00';

SELECT @@ROWCOUNT;   -- does the number match what you expected?
-- COMMIT if yes, ROLLBACK if no. Do not leave the transaction open.
```

The date and status are examples. Ask a second person to read the script before you run it.

## What can fail

- Many people change things at once and nobody knows what helped.
- No one tells the users or the client.
- A quick database update without a `WHERE` check damages more data.
- The team fixes the symptom and skips the postmortem.

## Good vs average answer

| Average answer | Good answer |
|---|---|
| "I start debugging." | "I check impact and reduce harm first." |
| Works alone and silent | Names a lead and sends updates |
| "Issue fixed." | "Fixed, with a cause and a step to prevent it." |

## Interview questions

### Q1. Production is down. What do you do in the first ten minutes?

**Say this first:** Confirm it, judge the impact, name a lead, tell people and reduce harm.

<details>
<summary>Deeper answer</summary>

I check what changed: release, config, certificate, traffic or an outside service. If a release matches the time, I roll back first.

</details>

**Follow-ups:**
- Who do you tell first?
- What if nothing changed?

### Q2. Roll back or fix forward?

**Say this first:** Roll back if it is safe and fast. Fix forward when data changes make rollback risky.

<details>
<summary>Deeper answer</summary>

A forward fix still needs a review and a small test. Rushed code is a common cause of a second incident.

</details>

**Follow-ups:**
- How do you make releases easy to roll back?

### Q3. Nothing was released, but it broke. Where do you look?

**Say this first:** Outside changes: expired certificates or secrets, full disks, data growth, traffic and third-party services.

<details>
<summary>Deeper answer</summary>

Check Azure service health and dependency failures in monitoring. Compare the failing hour with the same hour last week.

</details>

**Follow-ups:**
- How would you catch an expiring certificate?

### Q4. How do you communicate during an incident?

**Say this first:** Short updates at set times: what is wrong, who is affected, what we are doing, next update time.

<details>
<summary>Deeper answer</summary>

Use plain words for clients. State facts only. Do not promise a fix time you cannot keep.

</details>

**Follow-ups:**
- What do you say when you do not know the cause?

**Avoid saying:** "We will tell them after it is fixed."

### Q5. Tell me about an incident you handled.

**Say this first:** Use a real one: impact, your action, the result and what changed after.

<details>
<summary>Deeper answer</summary>

Keep it to two minutes. Say "I" for your own steps and "we" for team steps. Include one thing you would do differently.

</details>

**Follow-ups:**
- What did you learn?

### Q6. Would you fix data directly in production?

**Say this first:** Only with approval, a script, a backup copy and a second reviewer.

<details>
<summary>Deeper answer</summary>

Run it inside a transaction and check the row count. Record who ran it and why.

</details>

**Follow-ups:**
- What if the client is shouting for it now?

### Q7. The data is wrong for some customers, but nothing is down. Is it an incident?

**Say this first:** Yes. Wrong data can be worse than an outage, because it spreads.

<details>
<summary>Deeper answer</summary>

I stop the source first, for example by pausing the job or turning off the feature. Then I find the affected rows and keep a copy. Only then do I repair, with a reviewed script. Finance or the client may need to know.

</details>

**Follow-ups:**
- Would you restore a backup over production?

## Common mistakes

- Debugging for an hour before rolling back.
- Restarting before saving logs or a dump.
- Changing several things at once.
- Closing the incident before checking that failed work was recovered.

## Remember this

- Stop the harm before you find the cause.
- One lead, clear roles.
- Update at set times.
- Write down what you changed and when.
- Always follow up with a postmortem.
