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

## More sample answers

These are samples built on the same claims example. Change every detail to your own project.

### "Draw it and walk me through one request."

> "A user clicks Approve in Angular. An HTTP call goes to our Web API with a token. The API checks the role and validates the claim. It updates the row with a row version check. Then it writes a payment request to a queue table. A background job picks it up and sends it to the finance system. The screen gets a success message."

Follow one request from end to end. It shows more than a list of layers.

### "Why this architecture?"

> "It is a layered monolith: controllers, services and data access. The team is small and releases together. Splitting it into services would add network calls and deployment work. I would split only the file processing, because it is slow and spiky."

### "What is the biggest weak point?"

> "Business rules live in three places: the Angular form, the API and some stored procedures. A rule change can miss one. I would move the rules into the API and keep the client checks for user comfort only."

### "How do you know it works in production?"

> "We log each request with a correlation id. Errors go to Application Insights, and we have alerts for failure rate. For payments we also run a daily check that totals match."

Say only the tools your team really uses.

### "What did you learn from this project?"

> "I learned to think about two users doing the same thing at once. Before the double approval bug, I did not. Now I ask that question in every design."

### When your project is old or small

> "It is a maintenance project on .NET Framework 4.6.1. My work is defects and small features. I wrote tests around the approval rules before changing them. That made later changes safer."

A small system explained well beats a big system explained badly.

## Numbers to find before the interview

| Ask yourself | Where to look |
|---|---|
| How many users use it? | Login logs, the product owner |
| How many requests per day? | Server or APM logs |
| How big is the main table? | A row count query |
| How long does the slowest screen take? | Browser tools, APM |
| How often do you release? | Pipeline history |

Say "about" with a number you checked. Say "I do not know, but I can find out" when you did not.

## A practice conversation

A sample of how an interviewer drills into your answer.

**Interviewer:** "Explain your project."

**You:** "It handles insurance claims. Users raise them, staff approve them, and finance pays. I own intake and approval."

**Interviewer:** "What happens if two people approve one claim?"

**You:** "The row has a version column. The second update finds no matching version and returns a conflict. The screen asks the user to reload."

**Interviewer:** "Why not lock the row while the screen is open?"

**You:** "A user may leave the screen open for hours. The lock would block others. Checking on save costs less."

**Interviewer:** "What would you do if traffic grew ten times?"

**You:** "I would first check the slow queries and the report load. Then move reports to a read replica and add a cache for reference data."

Notice how each answer gives a reason, not only a tool name.

## Questions to ask yourself about your own design

1. Where is input checked?
2. What happens on an error, and who sees it?
3. What is retried, and could it run twice?
4. Which data is sensitive, and who can read it?
5. How do you roll back a bad release?

Write one sentence for each. These are the usual follow-ups.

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

### Longer answers to the hard follow-ups

**"How does login work, step by step?"**

Say where the password is checked, what comes back and where it is kept. Then say how the API checks each later call. Name the expiry and the refresh method.

**"Where would you add a cache?"**

> "Reference lists such as claim types change rarely. I would cache them for some minutes and clear the cache when an admin edits them. I would not cache claim status."

**"What happens when the email service is down?"**

> "The job keeps the message and retries with a delay. After several failures it marks it for review. The claim itself is already saved."

**"How would you move it to .NET 10?"**

> "In small steps. First move shared libraries to .NET Standard where possible. Then move one module behind the same URL using a proxy. Old and new run side by side."

## Good answer and weak answer

| Weak | Better |
|---|---|
| "It is an insurance project with Angular and .NET." | What it does, who uses it, then how one request flows |
| "We used microservices." | "We split the file scanner because it needed to scale alone." |
| "There are no problems." | One real weak point and one fix |
| "I did everything." | "I built intake and approval. Another developer built payments." |
| Reading a folder structure | Drawing boxes and arrows |

## Answers to avoid

- **Explaining only the business.** It is a technical round.
- **Listing tools with no flow.** Show how one request moves through the system.
- **Claiming the whole design** when you joined later. Follow-up questions will show it.
- **"I don't know that part."** Say what you do know about it, then say who owns it.
- **Speaking badly about the old code.** Say what you would improve and why it was built that way.
- **Sharing secrets** such as real server names or client data.
