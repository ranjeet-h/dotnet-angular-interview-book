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

## Score yourself

- 20 to 24: ready.
- 14 to 19: revise the weak rounds and retry in 3 days.
- Below 14: read the Part 9 pages again, then retry.
