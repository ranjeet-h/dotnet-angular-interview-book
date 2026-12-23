# Choosing technology

> Type: F · Level: Senior · Asked in: lead, full stack · Checked on: 2026-12-22

## What they want to hear

Common forms of this question:

- "How do you choose a library or framework?"
- "SQL or NoSQL for this case?"
- "Should we move from .NET Framework to modern .NET?"
- "Your team wants a new tool. How do you decide?"

The interviewer wants reasons, not favourites. Show that you look at the need, the team, the cost and the way back.

## Answer shape (STAR)

Use these five steps:

1. State the problem and the limits, such as time, money and skills.
2. List two or three options, including "keep what we have".
3. Compare them on the points that matter.
4. Try the risky part in a small time box.
5. Decide, write it down and set a date to review.

| Check | Question to ask |
|---|---|
| Fit | Does it solve the actual problem? |
| Support | Is it maintained, and for how long? |
| Team | Can we hire for it and learn it? |
| Cost | What do licence, hosting and training cost? |
| Exit | How hard is it to remove? |

## Sample answer

> "We needed to search claims by many fields. One developer suggested a search engine. I first listed the slow queries. We tried better indexes in SQL Server on a copy of real data. Most searches became fast enough. A search engine meant another system to run and keep in sync. We kept SQL Server and wrote down when to look again."

**For an upgrade question:**

> "I would not rewrite everything. I would check the support dates and the libraries we use. Then I would move one service first. I would measure the effort before planning the rest."

See [monolith vs microservices](../11-design-architecture/monolith-vs-microservices.md) for a common choice.

## Worked example: where to run a nightly job

The team must build a claim report every night. It takes about 20 minutes. First write the limits. The data is in SQL Server. The app runs in Azure. Two developers know ASP.NET well.

| Point | Weight | Hosted service in the API | Hangfire | Azure Functions timer |
|---|---|---|---|---|
| Runs once, even with 3 API servers | 3 | 1 | 3 | 3 |
| Retry and history | 3 | 1 | 3 | 2 |
| Team knows it | 2 | 3 | 2 | 2 |
| Extra cost and parts | 2 | 3 | 2 | 2 |
| Long run of 20 minutes | 2 | 2 | 3 | 1 |
| **Total (weight times score)** | | **22** | **32** | **25** |

Scores are 1 (weak) to 3 (strong). Hangfire wins here, mainly for retry and history. Its storage can be the same SQL Server.

Then say what would change the answer:

- A short job with no history needed: a hosted service is enough.
- Many small jobs started by events: Azure Functions fits better.
- A plan with a time limit on each function run: check that limit first.

The numbers only make your reasons visible. Do not pretend the total is exact science.

## Buy, build or use open source

| Choice | Good when | Watch for |
|---|---|---|
| Buy a product | It is not your core business, such as sending mail | Price growth, lock-in, data location |
| Open source | A common problem with a healthy project | Licence changes, few maintainers |
| Build | It gives your product its value | Cost of support for years |

Licences can change. Some popular .NET libraries moved to paid licences, for example FluentAssertions from version 8. Check the licence before you upgrade a major version.

## Interview questions

### Q1. SQL or NoSQL for a new module?

**Say this first:** I look at the shape of the data and how we read it. Claims have relations and need transactions, so SQL Server fits. I would pick a document store when the shape varies and we read one whole document by key.

<details>
<summary>Deeper answer</summary>

Ask five things:

- Do several records change together?
- Do we report across many entities?
- How large will it grow?
- Is the read pattern fixed or open?
- Who will run and back up the store?

SQL Server can also hold JSON in a column. That often covers a small flexible part without a second database.

</details>

**Follow-ups:**
- When did a document store help you?
- How do you keep two stores in step?

**Avoid saying:** "NoSQL is faster." It depends on the query and the design.

### Q2. Should we rewrite this .NET Framework app in modern .NET?

**Say this first:** I avoid a full rewrite. I check support dates, business plans and blockers. Then I move it in slices, and the old app keeps working.

<details>
<summary>Deeper answer</summary>

Blockers are often WebForms pages, WCF server code and libraries tied to `System.Web`. Move shared class libraries first, to .NET Standard 2.0 where possible. Then put a proxy such as YARP in front. New routes go to the new app, one by one. This is the strangler fig pattern.

See [monolith vs microservices](../11-design-architecture/monolith-vs-microservices.md) before splitting anything.

</details>

**Follow-ups:**
- What would you move first?
- How do you share login between old and new?

**Avoid saying:** "Rewrite it all, then switch over in one weekend."

### Q3. How do you run a proof of concept?

**Say this first:** I write the question it must answer, and a time box. I test only the risky part with realistic data. Then I report the result and throw the code away if needed.

<details>
<summary>Deeper answer</summary>

A good goal is measurable. For example: "Search 2 million claims in under one second." Without a number, every trial looks like a success. Do not let trial code go to production without review and tests.

</details>

**Follow-ups:**
- What if the trial fails on the last day?

**Avoid saying:** "We build the whole feature and see."

### Q4. A developer wants to add a new library. What do you check?

**Say this first:** I ask what problem it solves and if the framework already does it. Then I check the licence, the maintainers, known security issues and how easy it is to remove.

<details>
<summary>Deeper answer</summary>

Look at the last release, open issues and download numbers. Run `dotnet list package --vulnerable` or `npm audit`. Also count the extra packages it pulls in. For a small helper, 30 lines of our own code may be safer.

</details>

**Follow-ups:**
- Who upgrades it later?

**Avoid saying:** "It has many stars, so it is fine."

### Q5. How do you say no to a popular tool?

**Say this first:** I do not say no to the person. I go back to the problem and compare. If the tool does not win, I explain why and when we would look again.

<details>
<summary>Deeper answer</summary>

Offer a safe place to learn it, such as an internal tool. Write the reason in an [ADR](technical-decisions-and-adrs.md). People accept a no more easily when the reason is written and can be revisited.

</details>

**Follow-ups:**
- What if your manager likes the tool?

**Avoid saying:** "We never change our stack."

### Q6. How do you decide between a modular monolith and microservices?

**Say this first:** I start from team size and release needs. One team with one release cycle usually suits a modular monolith. I split a service only when it must scale or release alone.

<details>
<summary>Deeper answer</summary>

Microservices add network failures, separate data and more deployment work. Clear module borders in one app keep the option open. A module with its own tables is much easier to move out later.

</details>

**Follow-ups:**
- What signs tell you to split?

**Avoid saying:** "Big companies use microservices, so we should."

### Q7. NgRx or a service with signals for state?

**Say this first:** I start with a service that holds signals. I add a store library when many screens change the same data and we need a clear history of changes.

<details>
<summary>Deeper answer</summary>

A store adds actions, reducers and effects. That pays off with shared, complex state and several developers. For one form or one screen, it is extra code. Check the Angular version first, because signals need Angular 16 or later.

</details>

**Follow-ups:**
- How would you move from one to the other?

**Avoid saying:** "Every Angular app needs NgRx."

### Q8. App Service, containers or Azure Functions?

**Say this first:** For a normal web API, I start with App Service because the team manages little. I use Functions for event-driven or timed work. I move to containers or Kubernetes only when we need that control.

<details>
<summary>Deeper answer</summary>

| Option | Good fit | Cost of choosing it |
|---|---|---|
| App Service | Web apps and APIs | Less control of the machine |
| Azure Functions | Queue and timer work | Limits depend on the plan |
| Azure Container Apps | Several containers, simple scaling | Container build and registry |
| AKS | Many services, a platform team | Much to learn and run |

Ask who will be on call for it. A tool nobody can fix at night is a risk.

</details>

**Follow-ups:**
- Why not Kubernetes for one API?

**Avoid saying:** "Kubernetes is the modern way for everything."

## A second sample answer

**"Tell me about a choice you got wrong."**

> "We picked a caching library before we measured anything. It added settings and odd bugs with stale data. The real problem was one missing index. We removed the cache and added the index. Now I measure first, and I write the number we want to reach."

## Your story (fill in)

- We needed ______.
- The options were ______, ______ and keeping ______.
- The most important points were ______.
- I tested ______ for ______ days.
- We chose ______, because ______.
- Later I saw that ______.

## Follow-ups

- **"What if the team wants the new tool to learn it?"** Learning is a fair reason for a small internal tool, not a critical system.
- **"What if the client already chose?"** State the risks once, then help it work.
- **"How do you check an open-source library?"** Look at releases, open issues, licence and known security problems.
- **"When do you replace a tool?"** When its cost or risk is higher than the cost of moving.

## Answers to avoid

- **"We use the latest version of everything."** New things carry risk.
- **"It is popular."** Popularity does not prove fit.
- **"I always use microservices."** No single choice fits every case.
- **Ignoring the licence and support dates.** Both can stop a release later.
