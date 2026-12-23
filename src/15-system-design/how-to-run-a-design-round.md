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

### A worked opening

The interviewer says, "Design a system for booking meeting rooms." You might answer like this.

1. "Who books, and how many people? Let me assume 2,000 staff and 100 rooms."
2. "Must have: search free rooms, book, cancel. I leave catering out."
3. "Traffic is small, perhaps a few requests a second. Correctness matters most: no double booking."
4. "I will use Angular, one ASP.NET Core API and SQL Server."

That takes two minutes. It shows scope, numbers and the key risk.

### Turning the risk into a deep dive

```sql
-- Reject a booking that overlaps an existing one for the same room.
BEGIN TRAN;
IF NOT EXISTS (
    SELECT 1 FROM Bookings WITH (UPDLOCK, HOLDLOCK)
    WHERE RoomId = @roomId AND StartAt < @endAt AND EndAt > @startAt)
BEGIN
    INSERT INTO Bookings (RoomId, UserId, StartAt, EndAt)
    VALUES (@roomId, @userId, @startAt, @endAt);
END
COMMIT;
```

Then say that an index on `(RoomId, StartAt)` keeps the locked range small.

### More numbers to know by heart

| Quantity | Rough value |
|---|---|
| 1 request a second | about 86,000 a day |
| 1,000 rows of 1 KB | about 1 MB |
| 1 million rows of 1 KB | about 1 GB |
| 99.9% uptime | about 43 minutes down a month |
| 99.99% uptime | about 4 minutes down a month |

### Words that keep the conversation going

- "Let me state an assumption; correct me if it is wrong."
- "The simple version is this. It breaks when..."
- "I have two options. I prefer this one because..."
- "I have not run this in production. I would test it this way."

### When you get stuck

Go back to one user action and trace it step by step. Name what is stored, who reads it and what can fail. Saying your thinking aloud is better than a long silence.

### On a whiteboard or a shared screen

Draw left to right: user, API, data. Label every arrow with what travels on it. Keep a corner for assumptions and numbers. Do not erase the first simple design; extend it.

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

## Interview questions

### Q1. How do you start a design question?

**Say this first:** I ask about users, main actions, scale and what is out of scope. Then I confirm in one line.

<details>
<summary>Deeper answer</summary>

Two or three minutes of questions is enough. Too many questions look like delay, so make assumptions and say them.

</details>

**Follow-ups:**
- What if the interviewer says "you decide"?

### Q2. How do you estimate traffic?

**Say this first:** Users times actions per day, divided by 100,000, then times a peak factor.

<details>
<summary>Deeper answer</summary>

Example: 100,000 users times 20 actions is 2 million a day. That is about 20 a second, and perhaps 100 at peak.

</details>

**Follow-ups:**
- What do you do with that number?

### Q3. Why did you choose SQL Server?

**Say this first:** The data is related and needs transactions, and I know how to run it well.

<details>
<summary>Deeper answer</summary>

Also say when you would choose something else: huge key-value traffic, free-form documents or full-text search.

</details>

**Follow-ups:**
- When would you add a search engine?

### Q4. Your design has a single point of failure. Where?

**Say this first:** Walk the diagram and name each box that stops everything if it dies.

<details>
<summary>Deeper answer</summary>

Run at least two app instances. Use a database with failover. Say what the cache or queue outage does to users.

</details>

**Follow-ups:**
- What is failover?

### Q5. How would you scale this 10 times?

**Say this first:** Find the first limit by numbers, usually the database, then fix that part.

<details>
<summary>Deeper answer</summary>

Order of steps: indexes and queries, cache, read replicas, queues, then partitioning. Each adds complexity.

</details>

**Follow-ups:**
- What would you measure first?

### Q6. You do not know a technology they mention. What do you say?

**Say this first:** "I have not used it. I understand it solves this problem. I have solved it with that."

<details>
<summary>Deeper answer</summary>

Honesty plus a related example is safer than guessing. Ask what it does in their system.

</details>

**Follow-ups:**
- How do you learn a new tool?

**Avoid saying:** "Yes, I know it", followed by vague words.

### Q7. The interviewer says, "Design it for your current .NET Framework app." What changes?

**Say this first:** I keep the same ideas and name the tools that fit: SQL Server, IIS, Redis and a background job.

<details>
<summary>Deeper answer</summary>

I would not propose a rewrite first. I add the new part beside the old app and talk through a queue or an API. Then I describe a step by step move to modern .NET.

</details>

**Follow-ups:**
- What is the strangler pattern?

<details>
<summary>Answer</summary>

New features go into a new app. A proxy routes traffic to it, piece by piece, until the old app can go.

</details>

## Common mistakes

- Drawing microservices and Kubernetes for 2,000 users.
- Saying product names with no reason for them.
- Never talking about data or failure.
- Not listening to the interviewer's hints.
- Running out of time without a summary.

## Remember this

- Questions first, diagram later.
- Rough numbers guide the design.
- Start simple, then add parts with a reason.
- Every choice has a cost. Say it.
- Keep five minutes for failures and a summary.
