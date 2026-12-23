# Mock interview: .NET backend

> Type: Guide · Checked on: 2026-12-22

A practice interview of about 60 minutes for a .NET developer with around 6 years of work.

## How to use this page

Ask a friend to read the questions, or record yourself. Answer out loud, not in your head. Read the notes only after you answer. Give each answer a mark from 0 to 2: 0 for stuck, 1 for partly right, 2 for clear and complete.

## Round 1: warm-up (5 minutes)

### 1. Tell me about yourself.

A good answer covers your years, your stack, your current project and one thing you are proud of. Keep it under 2 minutes. Read: [Tell me about yourself](../17-behavioural/tell-me-about-yourself.md).

### 2. Explain your current project.

Cover what it does, who uses it, the main parts and your own work. Say "I" for your work and "we" for the team's work. Read: [Explaining your current project](../17-behavioural/explaining-your-current-project.md).

## Round 2: C# (15 minutes)

### 3. What is the difference between value types and reference types?

A value type is copied when you assign it. A reference type copies only the reference, so both names see one object. Where a value is stored depends on where it is declared, so do not say "always the stack". Mention boxing. Read: [Value and reference types](../01-csharp/value-types-vs-reference-types-boxing-and-unboxing.md).

### 4. Why can calling `.Result` on a task cause a deadlock?

In classic ASP.NET the code after `await` wants the request context back. The blocked thread holds that context, so both wait. ASP.NET Core has no such context, but blocking still wastes pool threads. Read: [Async pitfalls](../01-csharp/async-pitfalls-deadlocks-async-void-configureawait-cancellation.md).

### 5. What is the difference between IEnumerable and IQueryable?

`IEnumerable` runs your filter in memory. `IQueryable` builds a query that the provider turns into SQL. Give an example where the wrong one loads the whole table. Read: [IEnumerable and IQueryable](../01-csharp/ienumerable-vs-ienumerator-vs-iqueryable-and-yield-return.md).

### 6. How do you protect shared data between threads?

Name `lock`, `SemaphoreSlim`, `Interlocked` and concurrent collections. You cannot use `await` inside a `lock` block. Read: [Threads and locks](../01-csharp/threads-threadpool-lock-race-conditions-and-deadlocks.md).

### 7. How does garbage collection work, and when do you use IDisposable?

Cover generations 0, 1 and 2, and the large object heap. `IDisposable` frees things the collector does not manage in time, such as files and connections. Read: [Garbage collection](../02-dotnet-runtime/garbage-collection.md).

## Round 3: web and API (15 minutes)

### 8. What are the three DI lifetimes?

Transient, scoped and singleton. Explain why a singleton must not hold a scoped service. Read: [Dependency injection](../05-aspnet-core/dependency-injection.md).

### 9. Walk me through an MVC 5 request.

Cover IIS, routing, the MVC handler, the controller factory, filters, model binding, the action and the view. Read: [MVC 5 request lifecycle](../03-classic-dotnet-framework/mvc5-request-lifecycle.md).

### 10. How is the ASP.NET Core pipeline different?

It is a chain of middleware that you order in code. Say why error handling goes first and why authentication comes before authorization. Read: [Middleware pipeline](../05-aspnet-core/middleware-pipeline.md).

### 11. How do you secure an API with JWT?

The token has a header, a payload and a signature. The API checks the signature, issuer, audience and expiry. The payload is readable, so it holds no secrets. Read: [JWT in depth](../13-security/jwt-in-depth.md).

### 12. How do you move a 4.6.1 application to modern .NET?

Start with a safe upgrade to 4.8. Move shared libraries to .NET Standard or multi-targeting. Then move one slice at a time. Read: [Migration strategies](../04-moving-to-modern-dotnet/migration-strategies-rewrite-side-by-side-strangler-fig.md).

## Round 4: data (15 minutes)

### 13. Clustered and non-clustered index: what is the difference?

The clustered index holds the table rows in key order, so there is only one. A non-clustered index is a separate structure that points back to the row. Read: [Indexes](../06-data/indexes.md).

### 14. What is the N+1 problem in Entity Framework?

One query loads a list, then one more query runs for each item. Fix it with `Include` or by selecting only the needed fields. Read: [Loading data](../06-data/loading-data-and-the-n-1-problem.md).

### 15. Write a query for the second highest salary.

Use `DENSE_RANK` and pick rank 2. Say what happens with ties and with only one salary. Read: [SQL coding 1](../06-data/sql-coding-1-nth-highest-salary-and-duplicates.md).

### 16. A query became slow in production. What do you do?

Find the query, read the execution plan, check indexes and row counts, then change one thing and measure. Read: [A slow SQL query](../14-troubleshooting/a-slow-sql-query-in-production.md).

## Round 5: design and close (10 minutes)

### 17. Design a rate limiter for an API.

Ask about limits and scale first. Compare fixed window and token bucket. Say where the counters live when there are many servers. Read: [Design a rate limiter](../15-system-design/design-a-rate-limiter.md).

### 18. Do you have any questions for us?

Ask about the team, the code base and how releases work. Read: [Questions to ask](../17-behavioural/questions-to-ask-the-interviewer.md).

## Likely follow-ups for rounds 1 to 5

| Q | Follow-up | A short good reply |
| --- | --- | --- |
| 3 | Where does a struct field of a class live? | Inside the object, on the heap. |
| 4 | How do you fix a deadlock in old code? | Await all the way up, or avoid capturing the context. |
| 5 | What does `AsEnumerable` change? | Later steps run in memory. |
| 6 | Why not `lock(this)`? | Outside code could lock the same object. |
| 7 | What is a memory leak in managed code? | Objects kept alive by a reference you forgot. |
| 8 | What if a singleton needs a `DbContext`? | Create a scope with `IServiceScopeFactory`. |
| 11 | How do you log a user out with JWT? | Short expiry, plus revoking refresh tokens. |
| 13 | What makes a covering index? | All needed columns are in the index. |
| 14 | How would you find an N+1? | Watch the SQL log for repeated queries. |
| 17 | What if Redis is down? | Decide ahead: fail open or closed. |

## Extra set: second sitting (about 40 minutes)

### 19. What is the difference between `abstract class` and `interface`?

A class can inherit one base class and many interfaces. An abstract class can hold state and shared code. An interface defines a contract.

**Follow-up:** Can an interface have a method body?

### 20. Explain `async` and `await`.

`await` pauses the method and frees the thread while input or output is pending. It does not create a new thread by itself.

**Follow-up:** When do you use `Task.Run`?

### 21. What does `yield return` do?

It produces items one by one, only as the caller asks. The method runs in pieces.

**Follow-up:** When does an exception inside it surface?

### 22. How do you handle errors in an API?

One global handler logs the error and returns a `ProblemDetails` body without secrets. Known business errors get a clear status code.

**Follow-up:** What goes in the log, and what does the caller see?

### 23. `PUT` or `PATCH`, `POST` or `PUT`?

`POST` creates, `PUT` replaces at a known address, `PATCH` changes part. `PUT` should be safe to repeat.

**Follow-up:** How do you make a payment `POST` safe to retry?

### 24. How do you call another service reliably?

Use `IHttpClientFactory`, a timeout, limited retries with a growing delay and a circuit breaker. Retry only safe calls.

**Follow-up:** Why can retries make an outage worse?

### 25. What are the isolation levels in SQL Server?

Read uncommitted, read committed, repeatable read, serializable and snapshot. The default is read committed.

**Follow-up:** What does read committed snapshot change?

### 26. How do you prevent two users overwriting each other?

Use a `rowversion` column and report a conflict. Do not hold a lock while a user thinks.

**Follow-up:** What does the API return on conflict?

### 27. What is a transaction across two databases, and how do you avoid it?

A distributed transaction is heavy and often not available in the cloud. Use an outbox and make the consumer safe to repeat.

**Follow-up:** What if the message is delivered twice?

### 28. How do you write a testable service?

Depend on interfaces, keep logic out of controllers and pass time and IDs in. Use xUnit and a fake or a real test database.

**Follow-up:** When is a mock the wrong choice?

### 29. Your API memory keeps growing. What do you check?

Caches without limits, static collections, events not removed and objects not disposed. Take two dumps and compare.

**Follow-up:** Which tool would you use?

### 30. What did you improve in your last year?

Name one change, the number before and after, and your part. Choose something you can explain in detail.

**Follow-up:** What did it cost?

## Coding check (15 minutes)

**Task A:** return the total claim amount for each status.

```csharp
var totals = claims
    .GroupBy(c => c.Status)
    .Select(g => new { Status = g.Key, Total = g.Sum(c => c.Amount) })
    .OrderByDescending(x => x.Total)
    .ToList();
```

**Check:** can the candidate say what SQL it would become in EF? What if the list is empty?

**Task B:** what is wrong here?

```csharp
foreach (var id in ids)
{
    var claim = await db.Claims.FirstAsync(c => c.Id == id);   // one query per id
}
```

Load them in one query with `Where(c => ids.Contains(c.Id))`. Also decide what happens when an id is missing.

**Task C:** in SQL, list departments where the average salary is above 50,000. Use `GROUP BY` and `HAVING`.

## What a strong candidate does

- Names the trade-off, not only the rule.
- Draws or writes while explaining.
- Uses real numbers from their own system.
- Says "I don't know" plainly, then reasons.

## Score yourself

There are 60 marks in total over both sittings. Give 0, 1 or 2 per question.

- 48 to 60: ready. Book interviews.
- 34 to 47: close. Revise the pages for every answer marked 0 or 1.
- Below 34: take one round a day for a week, then try again.
