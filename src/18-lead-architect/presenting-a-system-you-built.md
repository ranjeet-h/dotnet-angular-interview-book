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

## Numbers to prepare before the interview

Write these on one sheet. Use real values, and say "about" when unsure.

| Item | Example shape |
|---|---|
| Users | Daily active, and peak at one time |
| Load | Requests per second at peak |
| Data | Rows in the largest table, growth per month |
| Speed | Slowest important screen, and its target |
| Releases | How often, and how you roll back |
| Team | How many people, and your role |

## Follow one request

Interviewers like one full path. For the export example:

1. Angular sends `POST /api/exports` with the filter and a token.
2. The API checks the role, saves an export row and puts a message on the queue.
3. It returns `202 Accepted` with the export id.
4. The worker reads the message and builds the file.
5. It saves the file to Blob Storage and marks the row ready.
6. The screen asks for the status, then shows a download link.

Then name what can go wrong at each step, and how you handle it.

## Interview questions

### Q1. Why this architecture and not something simpler?

**Say this first:** I start with the simple version and say what forced each extra part. The queue exists because exports timed out, not because queues are fashionable.

<details>
<summary>Deeper answer</summary>

For each box, be ready to answer: what breaks if we remove it? If nothing breaks, say you would remove it. That sounds honest and strong.

</details>

**Follow-ups:**
- Which part would you remove?

**Avoid saying:** "The architect chose it, I do not know why."

### Q2. What happens if the worker processes a message twice?

**Say this first:** Queues can deliver a message more than once. So the worker checks the export status first. Running it again gives the same result.

<details>
<summary>Deeper answer</summary>

This is called **idempotent** work: doing it twice has the same effect as once. Use the export id as the key. After repeated failures, the message goes to a dead-letter queue for a person to check.

</details>

**Follow-ups:**
- What about a half-written file?

**Avoid saying:** "The queue delivers only once."

### Q3. Where is the bottleneck?

**Say this first:** I name the part we measured, often the database. I say how we found it and what we did.

<details>
<summary>Deeper answer</summary>

Mention the tool, such as Application Insights or an execution plan. Then say the next step, such as an index, a cache or a read replica, with its cost.

</details>

**Follow-ups:**
- How would you test a fix?

**Avoid saying:** "We have no bottleneck."

### Q4. What would you do differently?

**Say this first:** I name one or two real points, why they happened and what I would do now.

<details>
<summary>Deeper answer</summary>

Good examples are late logging, a shared database, or no contract tests. Blame nobody. Show what the team learned.

</details>

**Follow-ups:**
- Did you fix any of it?

**Avoid saying:** "I would rewrite everything."

### Q5. How did you secure the download link?

**Say this first:** The API checks the user owns the export. Then it gives a short-lived link, or streams the file itself. The storage container is private.

<details>
<summary>Deeper answer</summary>

A Blob Storage shared access signature grants access for a limited time and permission. Keep it short, and never log it. Delete old files with a lifecycle rule.

</details>

**Follow-ups:**
- Who can see another user's export?

**Avoid saying:** "The URL is hard to guess, so it is safe."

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

## A second worked example: an older system

Many teams run older stacks. You can present one with pride if you explain it well.

> "Our system is an ASP.NET MVC 5 app on .NET Framework with SQL Server. It runs on IIS. Reports use stored procedures. Angular screens were added for new modules, and they call Web API 2."
>
> "The strong part is stable business rules. The weak parts are slow releases and few tests. We added tests around the billing rules first. New features go behind a clean API, so a later move is easier."

Do not apologise for old technology. Show that you know its limits and the next safe step.

## If you do not remember a detail

Say what you know and how you would check. For example: "I did not set up the gateway. I believe it ran on Azure. I can explain the service behind it in detail." This is better than a guess that falls apart.

## Answers to avoid

- **Starting with class names and folders.** Start with the problem.
- **Saying "we" for everything.** Say what you did.
- **"There is nothing to improve."** Every system has weak points.
- **Sharing client names or secret data.** Change names and hide private details.
