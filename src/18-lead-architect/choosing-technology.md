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
