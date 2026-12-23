# Mock interview: full stack

> Type: Guide · Checked on: 2026-12-22

A practice interview of about 60 minutes. It follows one feature from the screen to the database and on to production.

## How to use this page

Draw while you answer. Use paper or a whiteboard. Answer out loud before you read the notes. Give each answer a mark from 0 to 2.

## Round 1: the request (10 minutes)

### 1. What happens when a user opens a page in your app?

Cover DNS, HTTPS, the server, the Angular files, the API call, the database query and the screen update. Read: [The life of a request](../09-full-stack/the-life-of-a-request.md).

### 2. Explain login from end to end.

The user signs in, the server checks the password hash and returns a token or cookie. Later requests carry it. Say where the browser keeps it and the risk of that choice. Read: [Login end to end](../09-full-stack/login-end-to-end.md).

## Round 2: build a feature (20 minutes)

### 3. Design a screen and API to manage employees.

Give the routes, status codes, validation on both sides and the table design. Read: [A CRUD feature](../09-full-stack/a-crud-feature-end-to-end.md).

### 4. The list has 2 lakh rows. What changes?

Page, sort and filter in the database, not in the browser. Add indexes that match. Read: [Pagination end to end](../09-full-stack/pagination-sorting-and-filtering-end-to-end.md).

### 5. How do you handle errors across the stack?

Catch them in one place on the API, return a standard shape and show a safe message. Log a correlation id. Read: [Error handling end to end](../09-full-stack/error-handling-end-to-end.md).

### 6. Users want to upload documents. How?

Check size and type on the server, store files outside the database or in Blob Storage, and control who can download. Read: [File upload and download](../09-full-stack/file-upload-and-download-end-to-end.md).

## Round 3: data and safety (10 minutes)

### 7. Two users edit the same record. What happens?

Use a `rowversion` column and report a conflict instead of losing data. Read: [Concurrency](../06-data/concurrency-rowversion-and-optimistic-locking.md).

### 8. How do you stop SQL injection, XSS and CSRF?

Use parameters, keep output encoding on, and use anti-forgery tokens with cookies. Read: [OWASP top 10](../13-security/owasp-top-10-with-dotnet-and-angular-fixes.md).

## Round 4: ship and support (10 minutes)

### 9. How does your code reach production?

Cover branch, pull request, build, tests, artifact, environments, approvals and rollback. Read: [Azure DevOps pipelines](../12-cloud-devops/azure-devops-yaml-and-classic-pipelines.md).

### 10. The API is slow after a release. What do you do?

Reduce harm first, then find the cause with logs and metrics. Read: ["The API is slow"](../14-troubleshooting/the-api-is-slow.md).

## Round 5: behaviour (10 minutes)

### 11. Tell me about a disagreement in your team.

Use the STAR method: situation, task, action, result. Speak kindly about the other person. Read: [Conflict and disagreement](../17-behavioural/behavioural-conflict-and-disagreement.md).

### 12. Tell me about a mistake you made.

Choose a real one. Say what you fixed and what you changed so it does not repeat. Read: [Failure and incidents](../17-behavioural/behavioural-failure-and-production-incidents.md).

## Likely follow-ups for rounds 1 to 5

| Q | Follow-up | A short good reply |
| --- | --- | --- |
| 1 | What happens on the second visit? | Cached files are reused, and only data is fetched. |
| 2 | Cookie or local storage for the token? | An HttpOnly cookie hides it from scripts, but needs CSRF protection. |
| 3 | Where do you validate? | Both sides, and the server is the judge. |
| 4 | What if users search on a column with no index? | Add one for common searches, and limit free search. |
| 7 | What does the user see? | A message, the new data and a choice to redo. |
| 9 | How do you roll back a database change? | Use expand and contract, so old code still works. |

## Extra set: second sitting (about 40 minutes)

### 13. What is CORS, and who enforces it?

The browser blocks a page from reading another origin's response, unless the server allows it. It is not a server-to-server rule.

**Follow-up:** What is a preflight request?

### 14. How do you pass a correlation id through the stack?

The API or gateway creates it, returns it in a header and logs it everywhere. The screen shows it on errors.

**Follow-up:** How do you follow it across a queue?

### 15. The report takes two minutes to build. What do you do?

Do not hold the request open. Queue a job, return a status URL and let the screen check or get a push.

**Follow-up:** Polling or SignalR?

### 16. How do you cache reference data such as a country list?

Cache it in the API with an expiry, and maybe in the browser. Clear it when it changes.

**Follow-up:** How do two servers stay in step?

### 17. How do you handle dates across time zones?

Store a UTC time with its offset where needed. Convert at the screen. A date of birth is a date, not a time.

**Follow-up:** What breaks on a daylight saving change?

### 18. How do you keep the API and Angular in step?

Publish an OpenAPI description and generate types from it. Add fields without removing old ones.

**Follow-up:** How do you release a breaking change?

### 19. Where do secrets live?

Not in code and not in Angular files. Use Key Vault and a managed identity in Azure.

**Follow-up:** What if a secret was committed?

### 20. What do you test at each level?

Unit tests for rules, integration tests for the API and database, and a few end-to-end tests for main paths.

**Follow-up:** Why not test everything end to end?

### 21. A user says "it is slow". How do you narrow it down?

Open the browser network tab. Compare server time with render time. Then look at the query or the bundle.

**Follow-up:** What number would you report?

### 22. What did you learn from your hardest bug?

Give the symptom, how you proved the cause and what now stops it.

**Follow-up:** Who else did you tell?

## Coding check (15 minutes)

**Task:** design the API for "approve a claim" and the button that calls it.

| Item | Good answer |
| --- | --- |
| Route | `POST /api/claims/{id}/approval` |
| Success | `200` with the new state, or `204` |
| Not found | `404` |
| Not allowed | `403` |
| Already approved | `409` with a clear message |
| Changed by someone else | `409`, using the row version |

**On the screen:** disable the button while waiting, show the result, and refresh the row. A second click must not approve twice.

**Ask next:** where is the check that the approver is not the person who made the claim? It belongs on the server.

## What a strong candidate does

- Starts with the user, then walks down the layers.
- Raises security and failure before being asked.
- Keeps each answer to about two minutes.

## Score yourself

There are 44 marks in total over both sittings. Give 0, 1 or 2 per question.

- 35 to 44: ready.
- 25 to 34: revise the weak rounds and retry in 3 days.
- Below 25: read the Part 9 pages again, then retry.
