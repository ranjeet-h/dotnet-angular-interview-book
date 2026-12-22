# Mediator and CQRS

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

An `OrderService` has 45 methods and 14 constructor parameters. Some methods save data. Others build reports for screens. A developer who needs one read method must create all 14 dependencies in the test.

The two kinds of work also pull in different directions. Saving an order needs rules and transactions. The order list screen needs a fast query over six tables. One model for both becomes slow and confusing.

CQRS splits reads from writes. Mediator lets the controller send a request without knowing which class handles it.

## The idea in plain words

**CQRS** is like a bank branch. One counter takes deposits and withdrawals. The clerk checks your form, your signature and your balance. Another machine only prints your passbook. It is quick and changes nothing. Each one is built for its own job.

**Mediator** is like the token desk at the entrance. You say what you want. The desk sends you to the right counter. You do not need to know which clerk does the work.

- **CQRS (Command Query Responsibility Segregation):** use separate models for changing data and for reading data.
- **Mediator pattern:** objects do not call each other. They send a message to a mediator, and it finds the right receiver.

A **command** changes something: `PlaceOrder`. A **query** only reads: `GetOrderById`. A **handler** is the class that does the work for one command or one query.

CQRS and Mediator are two separate ideas. Teams often use them together, but you can use one without the other.

## How it works

One request with both patterns:

1. The controller builds a command object, like `PlaceOrderCommand`.
2. It gives the command to the mediator.
3. The mediator runs shared steps first, such as logging and validation. These are called **pipeline behaviours**.
4. The mediator finds the one handler for this command type and calls it.
5. The handler loads data, applies the rules and saves.
6. For a query, the handler reads straight into a DTO. A **DTO** is a simple object that only carries data.

```mermaid
flowchart LR
    C[Controller] --> M[Mediator]
    M --> B[Behaviours: logging, validation]
    B -->|command| W[Command handler] --> D[Domain model + EF Core] --> DB[(SQL Server)]
    B -->|query| R[Query handler] --> Q[Dapper or AsNoTracking] --> DB
```

CQRS has levels. Start at the first one and stop as soon as it is enough.

| Level | What is separate | Cost |
| --- | --- | --- |
| 1. Code only | Command classes and query classes. Same database. | Low |
| 2. Separate read model | Same database, but reads use views, Dapper or special tables. | Medium |
| 3. Separate databases | Writes go to SQL Server. Reads come from another store, like a replica, Redis or Cosmos DB. | High. Reads can be a little old. |

At level 3, the read store gets the change a moment later. This delay is called **eventual consistency**. The data will match, but not at once.

## Code you would write at work

Level 1 CQRS with no library at all (C# 9 and later for records). This is enough for many apps:

```csharp
public record PlaceOrderCommand(int CustomerId, List<OrderLineDto> Lines);
public record OrderLineDto(int ProductId, int Quantity);

public class PlaceOrderHandler
{
    private readonly AppDbContext _db;
    public PlaceOrderHandler(AppDbContext db) => _db = db;

    public async Task<int> HandleAsync(PlaceOrderCommand command, CancellationToken ct)
    {
        var order = new Order(command.CustomerId);          // the rules live in the entity
        foreach (var line in command.Lines)
            order.AddLine(line.ProductId, line.Quantity);

        _db.Orders.Add(order);
        await _db.SaveChangesAsync(ct);
        return order.Id;
    }
}
```

The query side skips the domain model and reads only what the screen needs:

```csharp
public record GetOrderListQuery(int CustomerId, int Page, int PageSize);
public record OrderListItem(int Id, DateTime PlacedOn, decimal Total);

public class GetOrderListHandler
{
    private readonly AppDbContext _db;
    public GetOrderListHandler(AppDbContext db) => _db = db;

    public Task<List<OrderListItem>> HandleAsync(GetOrderListQuery q, CancellationToken ct) =>
        _db.Orders.AsNoTracking()                            // read only, so no change tracking
            .Where(o => o.CustomerId == q.CustomerId)
            .OrderByDescending(o => o.PlacedOn)
            .Skip((q.Page - 1) * q.PageSize).Take(q.PageSize)
            .Select(o => new OrderListItem(o.Id, o.PlacedOn, o.Total)) // only 3 columns from SQL
            .ToListAsync(ct);
}
```

The same command with the MediatR library (version 12 style set-up):

```csharp
// Program.cs
builder.Services.AddMediatR(cfg =>
{
    cfg.RegisterServicesFromAssembly(typeof(Program).Assembly);  // finds all handlers
    cfg.AddOpenBehavior(typeof(LoggingBehavior<,>));             // runs around every handler
});

public record CancelOrderCommand(int OrderId) : IRequest<bool>;

public class CancelOrderHandler : IRequestHandler<CancelOrderCommand, bool>
{
    private readonly AppDbContext _db;
    public CancelOrderHandler(AppDbContext db) => _db = db;

    public async Task<bool> Handle(CancelOrderCommand request, CancellationToken ct)
    {
        var order = await _db.Orders.FindAsync(new object[] { request.OrderId }, ct);
        if (order is null) return false;
        order.Cancel();
        await _db.SaveChangesAsync(ct);
        return true;
    }
}

// In the controller: one dependency (ISender), however many handlers exist.
[HttpPost("{id:int}/cancel")]
public async Task<IActionResult> Cancel(int id, CancellationToken ct) =>
    await _sender.Send(new CancelOrderCommand(id), ct) ? NoContent() : NotFound();
```

A pipeline behaviour, for work that every request needs:

```csharp
public class LoggingBehavior<TRequest, TResponse> : IPipelineBehavior<TRequest, TResponse>
    where TRequest : notnull
{
    private readonly ILogger<LoggingBehavior<TRequest, TResponse>> _logger;
    public LoggingBehavior(ILogger<LoggingBehavior<TRequest, TResponse>> logger) => _logger = logger;

    public async Task<TResponse> Handle(
        TRequest request, RequestHandlerDelegate<TResponse> next, CancellationToken ct)
    {
        var watch = Stopwatch.StartNew();
        var response = await next();       // the next behaviour, or the handler
        _logger.LogInformation("{Request} took {Ms} ms", typeof(TRequest).Name, watch.ElapsedMilliseconds);
        return response;
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | CQRS works with plain classes. Older MediatR versions support .NET Framework, with Autofac or Unity for the wiring. Reads often use Dapper or stored procedures. | "We split reads and writes in code. Reads used stored procedures and writes used EF6." |
| ASP.NET Core with MediatR up to 12 | MediatR is free and open source. Version 12 moved registration to `AddMediatR(cfg => ...)`. | "We used MediatR 12 with pipeline behaviours for validation." |
| MediatR 13 (2025) and later | New versions have a commercial licence. Some users can still use it free. Check the licence page for your company. | "Newer MediatR needs a licence check, so we asked if we need the library at all." |
| .NET 10 and later | Nothing new in the framework. Plain handler classes with DI do the job. Other libraries exist, such as Wolverine. | "CQRS is a pattern. It does not depend on a .NET version or a library." |

## Interview questions

### Q1. What is CQRS, and why would you use it?

**Say this first:** CQRS means one model for writes and another model for reads. Writes need rules and transactions. Reads need speed and simple shapes. Splitting them keeps both clean, and I can tune each one alone.

<details>
<summary>Deeper answer</summary>

On the write side, a command handler loads an entity, applies rules and saves. On the read side, a query handler goes straight to a DTO with Dapper, a view or `AsNoTracking`.

It helps when reads are many more than writes, when screens need data from many tables, or when the rules for writes are complex.

It comes from an older rule called **CQS (Command Query Separation)**. CQS says a method should change data or return data, not both. CQRS takes that idea up to the level of models and classes.

</details>

**Follow-ups:**
- Does CQRS need two databases?
- Can a command return a value?

**Avoid saying:** "CQRS means two databases." Two databases is one option. Most teams use CQRS with one.

### Q2. What is the Mediator pattern? What does MediatR do?

**Say this first:** Mediator means objects talk through a middle object and not directly. MediatR is a .NET library for this. The controller sends a request object, and MediatR finds the one handler for that type.

<details>
<summary>Deeper answer</summary>

MediatR has two kinds of messages:

- **Request** (`IRequest<T>`): goes to exactly one handler and returns a result. You call `Send`.
- **Notification** (`INotification`): goes to zero or more handlers. You call `Publish`. This works like Observer.

It all runs inside one process. MediatR is not a queue. If the app stops, the message is gone.

Strictly, MediatR is close to a command dispatcher. The classic Mediator pattern is about many objects that talk to each other, like users in a chat room. The room is the mediator. SignalR hubs are a good example.

</details>

**Follow-ups:**
- What is the difference between `Send` and `Publish`?
- What happens if no handler exists for a request? (It throws an exception at run time.)

**Avoid saying:** "MediatR sends messages between services." It works only inside one process.

### Q3. Are CQRS and MediatR the same?

**Say this first:** No. CQRS is a design pattern for splitting reads and writes. MediatR is a library that calls handlers. I can do CQRS with plain classes, and I can use MediatR without CQRS.

<details>
<summary>Deeper answer</summary>

This is a favourite question because many people learned both from one tutorial.

CQRS without MediatR: inject `PlaceOrderHandler` into the controller and call it. The code is easy to follow, and "Go to definition" works.

MediatR adds one entry point and the behaviour pipeline. In return, you cannot jump straight from the controller to the handler. You also add a package and its licence.

</details>

**Follow-ups:**
- What would you use in place of MediatR's pipeline? (Decorators, middleware, filters or endpoint filters.)
- Would you use MediatR in a new project?

**Avoid saying:** "We use CQRS because we installed MediatR."

### Q4. What are pipeline behaviours?

**Say this first:** They are code that runs around every handler, like middleware for MediatR. I use them for logging, validation and transactions. So I write that code once and not in each handler.

<details>
<summary>Deeper answer</summary>

Each behaviour gets a `next` delegate. Code before `next()` runs before the handler. Code after it runs after. They run in the order you register them.

A validation behaviour takes `IEnumerable<IValidator<TRequest>>` from FluentValidation. It runs all of them. If any fail, it throws a validation exception, and the global error handler returns 400.

The difference from middleware: middleware sees the HTTP request. A behaviour sees your typed command. So it also works in a background job, where there is no HTTP.

</details>

**Follow-ups:**
- Would you put a transaction in a behaviour? (Yes, for commands only. Queries do not need it.)
- How is this different from an action filter?

**Avoid saying:** "Behaviours replace middleware." They solve different parts. Authentication still belongs in middleware.

### Q5. What is eventual consistency in CQRS, and how do you handle it on the screen?

**Say this first:** With separate read and write stores, the read store updates a little later. A user may save and still see the old value. I handle it by returning the new data from the command, or by updating the screen at once.

<details>
<summary>Deeper answer</summary>

Ways to handle the gap:

- Use the command's response on the screen. Do not reload the list at once.
- Show the change in Angular straight away, and fix it if the server says no. This is called an **optimistic update**.
- Read from the write store for that one user's own data.
- Send a SignalR message when the read store is ready.

If the business cannot accept old data, as with a bank balance before a transfer, read from the write store.

</details>

**Follow-ups:**
- How do you keep the read store in sync? (Events with the [outbox pattern](messaging-and-the-outbox-pattern.md), change data capture, or a job.)
- What if an event is lost or comes twice?

**Avoid saying:** "It takes only a few milliseconds, so it does not matter." Under load, or in a failure, it can take minutes.

### Q6. What is event sourcing? Is it part of CQRS?

**Say this first:** Event sourcing stores every change as an event, not only the latest state. You get the current state by replaying the events. It is separate from CQRS, but the two are often used together.

<details>
<summary>Deeper answer</summary>

A bank passbook is event sourcing. It lists each deposit and withdrawal. The balance is the sum of the lines.

Good points: full history, a clear audit, and the state at any past date. Hard points: old event formats must still work years later, replay is slow without **snapshots**, and queries are hard. A snapshot is a saved state that you replay from.

Because queries are hard, event sourcing nearly always needs a separate read model. That is why it comes with CQRS. CQRS does not need event sourcing.

If you only need an audit trail, SQL Server temporal tables are much easier.

</details>

**Follow-ups:**
- When would you use event sourcing?
- How do you fix a wrong event? (You add a correcting event. You never edit the old one.)

**Avoid saying:** "CQRS needs event sourcing." It does not.

### Q7. When would you not use CQRS?

**Say this first:** For simple CRUD screens with few rules. There, a command, a handler and a DTO for each action is only more files. I use it where reads and writes are truly different.

<details>
<summary>Deeper answer</summary>

You can mix styles in one app. A "Countries" master screen can be plain CRUD. The "Orders" module can use CQRS.

Signs that you need it: reports slow down order entry, or one service class keeps growing. Another sign is an entity with fields that only one screen uses.

Signs that you do not: every handler has two lines, and each new field needs changes in six files.

</details>

**Follow-ups:**
- How do you explain this choice to a junior developer?
- How would you add CQRS to an old project? (One module at a time. Start with the slowest read.)

**Avoid saying:** "CQRS is best practice, so we use it everywhere."

## Mistakes in real projects

1. **Handlers that call other handlers through the mediator.** The flow becomes impossible to follow. Fix: move the shared code to a service or the domain model.
2. **Queries that change data.** A `GetOrder` handler also updates `LastViewedOn`. Fix: use a separate command.
3. **Loading full entities for a list.** The query side uses `Include` on five tables. Fix: use `Select` into a DTO.
4. **Thinking `Publish` is safe background work.** By default the handlers run before `Publish` returns, and nothing is stored. Fix: use a queue or the outbox for work that must not be lost.
5. **Level 3 on day one.** The team keeps two databases in sync for 200 users. Fix: start at level 1.

## Compare with

| | CQS | CQRS | Event sourcing |
| --- | --- | --- | --- |
| What is split | Methods | Models for read and write | Nothing. It changes how you store data |
| Size of the change | Small | Medium to large | Very large |
| Needs two databases | No | No, optional | No, but a read store is common |
| Typical use | Any class | Complex modules, heavy reads | Audit, money, history |

| | MediatR | Azure Service Bus |
| --- | --- | --- |
| Where it runs | Inside one process | Between processes |
| Message is stored | No | Yes |
| Retry after a crash | No | Yes |

## Where I used this

- Which service class in your project has too many methods? How would you split it into commands and queries?
- Do your reports use stored procedures while saves use EF? That is already a simple form of CQRS.
- Did you use MediatR? What did you put in the pipeline?
- Name one place where you decided that CQRS was too much, and why.

## Remember this

- Command changes data. Query reads data. Each has its own handler.
- CQRS does not mean two databases, MediatR or event sourcing.
- MediatR: `Send` goes to one handler. `Publish` goes to many. All in one process.
- Pipeline behaviours are like middleware for handlers.
- Start with code-level CQRS. Move further only when you can show the need.
