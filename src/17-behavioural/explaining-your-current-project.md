# Explaining your current project

> Type: F · Level: Mid · Asked in: backend, frontend, full stack, lead · Checked on: 2026-12-22

## What they want to hear

Almost every technical round asks this. Many later questions come from your answer.

The interviewer checks these points:

- You understand what the product does for its users.
- You can explain the design in a clear order.
- You know which part you built yourself.
- You can say why a choice was made.
- You know the weak points and how you would fix them.

A good answer takes about two minutes. Offer to draw a diagram if there is a board.

## Answer shape (STAR)

Use this order. It is [STAR](the-star-method.md) stretched over a whole project.

1. **Business:** what the system does and who uses it.
2. **Architecture:** front end, API, database, outside services.
3. **Your part:** the modules and tasks that are yours.
4. **A hard problem:** the situation, your action and the result.
5. **Improvement:** one thing you would change.

```mermaid
flowchart LR
    U[User] --> A[Angular app]
    A --> API[Web API]
    API --> DB[(SQL Server)]
    API --> Q[Queue]
    Q --> W[Background job]
    W --> M[Email service]
```

Practise drawing your own version of this picture in one minute.

## Sample answer

> "The project is a claims management system for an insurance client. Customers and agents raise claims. Our staff check them and approve or reject them.
>
> The front end is an Angular app. It calls a Web API 2 service on .NET Framework 4.6.1. Data is in SQL Server, and we use Entity Framework 6, with stored procedures for reports. A scheduled job sends emails. We deploy through Azure DevOps.
>
> My part is claim intake and approval. I build the API endpoints, the Angular screens and the database changes for them.
>
> One hard problem was double approval. Two users could approve the same claim at almost the same time. I added a row version column and checked it on update. The second user now gets a clear message to reload. We stopped getting duplicate payment tickets for this.
>
> If I could change one thing, I would move long work out of the request. File scanning still happens while the user waits."

Keep client names out if your contract asks for that. "An insurance client" is enough.

## Your story (fill in)

- The system helps ______ to ______.
- It has about ______ users and ______ requests per day.
- Front end: ______. Backend: ______. Database: ______.
- It talks to these outside services: ______.
- Deployment: ______.
- My modules: ______.
- Hardest problem: ______. My action: ______. Result: ______.
- I would improve: ______, because ______.

If you do not know the user count or traffic, ask your team lead or check the logs. Do not guess in the interview.

## Follow-ups

- **"Why this database?"** Give a real reason. "It was already in use" is fine if you add why it still fits.
- **"How do you handle login?"** Know your own token or cookie flow from start to end.
- **"How do you handle errors and logs?"** Name the filter, the logging library and where logs go.
- **"What happens if the user count grows ten times?"** Name the first part that would break and one fix.
- **"Did you design this?"** Say the truth. "The design was there. I designed this module" is a good answer.
- **"Show me one API you wrote."** Be ready with the route, the checks and the status codes.

## Answers to avoid

- **Explaining only the business.** It is a technical round.
- **Listing tools with no flow.** Show how one request moves through the system.
- **Claiming the whole design** when you joined later. Follow-up questions will show it.
- **"I don't know that part."** Say what you do know about it, then say who owns it.
- **Speaking badly about the old code.** Say what you would improve and why it was built that way.
- **Sharing secrets** such as real server names or client data.
