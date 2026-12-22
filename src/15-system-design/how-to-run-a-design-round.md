# How to run a design round

> Type: D · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

A design round is a talk, not an exam with one right answer. The interviewer gives a vague problem, such as "design a URL shortener". They watch how you turn it into a clear plan. This page gives you a fixed order to follow, so you never freeze.

## Ask first

Spend the first five minutes on questions. A design built on a wrong guess wastes the whole round.

- **Users:** who uses it, and how many per day?
- **Main actions:** which two or three things must work on day one?
- **Out of scope:** what can you skip, such as payments or admin screens?
- **Traffic:** is it mostly reads or mostly writes?
- **Data:** how big is one record, and how long do you keep it?
- **Speed:** how fast must a response be?
- **Failure:** what happens if it is down for five minutes?
- **Limits:** is there a required cloud or database? Say you know Azure, .NET and SQL Server.

Write the answers down where the interviewer can see them. Then read them back in one line.

## The key decision

The key decision in the round itself is where to spend time. Do not spend twenty minutes on the login screen.

A good split for a 45 minute round:

| Step | Minutes |
|---|---|
| Questions and scope | 5 |
| Rough numbers | 5 |
| API and data model | 10 |
| Big picture diagram | 10 |
| One or two deep dives | 10 |
| Failures and summary | 5 |

**Rough numbers** are quick estimates of load and storage. They only need to be near enough to guide a choice.

- One day has about 86,400 seconds. Round it to 100,000.
- 1 million requests a day is about 12 requests per second.
- Peak traffic is often 2 to 5 times the average. Say which factor you assume.
- Storage is records per day, times record size, times days kept.

Example: 1 million records a day, 1 KB each, is about 1 GB a day. That is about 365 GB a year.

## Big picture diagram

Draw this simple shape first. Then add parts only when a number or a rule asks for them.

```mermaid
flowchart LR
    U[User in browser] --> CDN[CDN for Angular files]
    U --> LB[Load balancer]
    LB --> API1[ASP.NET Core API 1]
    LB --> API2[ASP.NET Core API 2]
    API1 --> C[(Redis cache)]
    API2 --> C
    API1 --> DB[(SQL Server)]
    API2 --> DB
    API1 --> Q[[Service Bus queue]]
    Q --> W[Background worker]
    W --> DB
```

Say why each box is there as you draw it. A **load balancer** spreads requests across servers. A **cache** keeps a fast copy of data that you read often. A **queue** holds work to do later.

## Choices and trade-offs

For each choice, say what you gain and what you pay. A choice without a cost sounds memorised.

| Choice | You gain | You pay |
|---|---|---|
| Add a cache | Faster reads, less database load | Data can be old |
| Add a queue | Fast response, survives spikes | Work finishes later |
| Split into services | Teams release alone | Network failures and more to run |
| Add read replicas | More read capacity | Replicas lag behind |

A useful sentence: "I will start simple, and I will add this part when the load needs it."

## Deep dive

The interviewer usually picks one area. If they do not, pick the hardest one yourself and say why.

1. **API:** list 3 to 6 endpoints with method, path, input and output.
2. **Data model:** list the tables, keys and main indexes.
3. **The hard part:** for bookings it is double selling. For chat it is delivery order. For uploads it is large files.
4. **Flow:** walk one request from the browser to the database and back.

```text
POST /api/orders
Header: Idempotency-Key: 7f3c...
Body:   { "items": [ { "productId": 12, "quantity": 2 } ] }
Reply:  201 Created, { "orderId": 981, "status": "Pending" }
```

## What can fail

Ask yourself these for every box in your diagram.

- What if this server stops? Run at least two.
- What if the database is slow? Set timeouts and show a clear error.
- What if the same request comes twice? Make the write safe to repeat.
- What if the queue fills up? Watch its length and add workers.
- What if a whole region is down? Say how much data you can lose.

Also say how you will know. Name logs, metrics and alerts, for example Application Insights in Azure.

## Good vs average answer

| Average | Good |
|---|---|
| Starts drawing at once | Asks about users and scope first |
| Lists many technologies | Picks a few and gives reasons |
| Says "it will scale" | Shows rough numbers |
| Covers only the success path | Explains two or three failures |
| Waits to be asked | Checks in: "Shall I go deeper here?" |

If you do not know something, say so. Then say how you would find out. Guessing with confidence is worse.

## Remember this

- Questions first, diagram later.
- Rough numbers guide the design.
- Start simple, then add parts with a reason.
- Every choice has a cost. Say it.
- Keep five minutes for failures and a summary.
