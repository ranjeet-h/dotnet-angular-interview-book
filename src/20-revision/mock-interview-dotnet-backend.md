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

## Score yourself

- 30 to 36: ready. Book interviews.
- 20 to 29: close. Revise the pages for every answer marked 0 or 1.
- Below 20: take one round a day for a week, then try again.
