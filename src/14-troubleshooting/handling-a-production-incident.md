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
Impact: About 1 in 5 payments since 10:15.
Now: Rolling back the 10:00 release.
Next update: 10:45.
```

Give the next update time, even if nothing is new. It stops people from interrupting the fixers.

### Sample answer

"First I confirm the problem and who it hurts. I tell the team and agree who leads. If it started after our release, I roll back through Azure DevOps. I send an update every 30 minutes. After users are fine, I find the root cause from logs. Then we write a postmortem with actions."

See [Writing a postmortem](writing-a-postmortem.md) and [Application Insights](../12-cloud-devops/application-insights-and-azure-monitor.md).

### Likely follow-up questions

- **"You caused the bug. What do you do?"** Say so early, help fix it, and add a guard so it cannot repeat.
- **"You cannot reproduce it."** Collect logs, compare with a healthy time, and add more logging.
- **"Would you change data directly in production?"** Only with approval, a backup and a second person checking.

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

## Remember this

- Stop the harm before you find the cause.
- One lead, clear roles.
- Update at set times.
- Write down what you changed and when.
- Always follow up with a postmortem.
