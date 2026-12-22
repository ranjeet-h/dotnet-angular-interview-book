# Presenting a system you built

> Type: F · Level: Senior · Asked in: lead, full stack · Checked on: 2026-12-22

## What they want to hear

Common forms of this question:

- "Draw the architecture of your current project."
- "Walk me through a system you designed."
- "What would you change if you built it again?"

The interviewer checks that you really know the system. They want a clear picture, your own part, the reasons for choices and honest weak points.

See also [explaining your current project](../17-behavioural/explaining-your-current-project.md) for the short version.

## Answer shape (STAR)

Use a 10-minute plan:

1. **Problem and users:** 1 minute.
2. **Scale:** users, requests and data size. 1 minute.
3. **Picture:** draw 5 to 7 boxes. 2 minutes.
4. **One main flow:** follow a single request. 2 minutes.
5. **Two decisions:** what you chose, what you rejected and why. 2 minutes.
6. **Weak points and next steps:** 2 minutes.

Ask, "Should I go deeper anywhere?"

## Sample answer

> "It is a claims portal for hospital staff. About 2,000 users log in each day. Angular calls an ASP.NET Web API. The API stores data in SQL Server. Large exports go to a background worker through a queue. Files go to Blob Storage."

```mermaid
flowchart LR
  U[User] --> A[Angular app]
  A --> API[ASP.NET API]
  API --> DB[(SQL Server)]
  API --> Q[[Queue]]
  Q --> W[Worker]
  W --> B[(Blob Storage)]
```

> "When a user asks for an export, the API saves a request and returns at once. The worker builds the file. The screen shows the status."
>
> "We chose a background job because large exports timed out. We did not choose a separate microservice, because one team owns everything. The weak point is one shared database. I would add a read replica if reports grow."

The numbers above are only an example. Use your own, and say "about" when you are not sure.

## Your story (fill in)

- The system is for ______, and it solves ______.
- Daily users: ______. Peak load: ______.
- The main parts are ______.
- My part was ______. The team built ______.
- Decision 1: ______ instead of ______, because ______.
- Decision 2: ______ instead of ______, because ______.
- Today I would change ______.

## Follow-ups

- **"What happens if the database is down?"** Say what users see, what retries, and what is lost.
- **"How does it scale to ten times the load?"** Name the first part that breaks, then the fix.
- **"How do you secure it?"** Cover login, roles, secrets and data.
- **"How do you know it is healthy?"** Name the logs, metrics and alerts.
- **"Which part did you write?"** Answer honestly, with one detail.

## Answers to avoid

- **Starting with class names and folders.** Start with the problem.
- **Saying "we" for everything.** Say what you did.
- **"There is nothing to improve."** Every system has weak points.
- **Sharing client names or secret data.** Change names and hide private details.
