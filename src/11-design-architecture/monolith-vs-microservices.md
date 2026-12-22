# Monolith vs microservices

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A shopping app is one big .NET solution. During the Diwali sale, only the search page is slow. But you cannot scale only search. You must run more copies of the whole app.

A small change in the invoice page also needs a full release. Six teams wait for the same release night. One bug in reports can stop the checkout.

Microservices answer these problems. They also bring new ones, like network failures and data spread over many databases. An interviewer wants to hear both sides.

## The idea in plain words

A **monolith** is like one big thali restaurant. One kitchen makes everything. It is easy to run with one manager and one bill. But if the kitchen has a gas problem, nothing comes out.

**Microservices** are like a food court. The dosa counter, the chaat counter and the juice counter are separate. If juice is closed, you can still eat dosa. If dosa is busy, that counter adds one more cook. But someone must now manage twelve counters, shared tables and twelve bills.

- **Monolith:** the whole application is built and deployed as one unit.
- **Microservices:** the application is many small services. Each one does one business job, has its own data and is deployed alone.

There is a middle choice. A **modular monolith** is one deployment with strong walls between its modules inside.

## How it works

What makes a service a real microservice:

1. **One business job.** Orders, payments or stock. Not "the database service".
2. **Its own data.** No other service reads its tables.
3. **Its own deployment.** You can release it without the others.
4. **Talks over the network.** By HTTP or gRPC, or by messages through a broker.
5. **Owned by one team.**

```mermaid
flowchart TD
    UI[Angular app] --> G[API gateway]
    G --> O[Orders service] --> OD[(Orders DB)]
    G --> C[Catalogue service] --> CD[(Catalogue DB)]
    O -->|OrderPlaced event| B[Azure Service Bus]
    B --> S[Stock service] --> SD[(Stock DB)]
    B --> N[Email service]
```

Services talk in two ways:

- **Synchronous:** the caller waits for the answer. HTTP or gRPC. Easy to follow, but if the other service is down, you fail too.
- **Asynchronous:** the caller sends a message and moves on. A queue or topic. It handles failure better, but the data matches a little later.

What gets harder with microservices:

- One SQL transaction cannot cover two services.
- A join across two services is not possible in SQL.
- One click may pass through six services. You need tracing to find the slow one.
- Every network call can be slow, fail or run twice.

## Code you would write at work

A modular monolith. One module calls another only through a public contract:

```csharp
// Stock.Contracts project: the only thing other modules may reference
public interface IStockModule
{
    Task<bool> TryReserveAsync(int productId, int quantity, CancellationToken ct);
}

// Stock project: the class is internal, so Orders cannot use it directly
internal class StockModule : IStockModule
{
    private readonly StockDbContext _db;           // its own DbContext and its own schema
    public StockModule(StockDbContext db) => _db = db;

    public async Task<bool> TryReserveAsync(int productId, int quantity, CancellationToken ct)
    {
        // One UPDATE with a check, so two buyers cannot take the last item (EF Core 7 and later)
        var rows = await _db.Items
            .Where(i => i.ProductId == productId && i.Available >= quantity)
            .ExecuteUpdateAsync(s => s.SetProperty(i => i.Available, i => i.Available - quantity), ct);
        return rows == 1;
    }
}
```

Later you want Stock as its own service. The interface stays. Only the class behind it changes:

```csharp
public class StockHttpClient : IStockModule
{
    private readonly HttpClient _http;
    public StockHttpClient(HttpClient http) => _http = http;

    public async Task<bool> TryReserveAsync(int productId, int quantity, CancellationToken ct)
    {
        var response = await _http.PostAsJsonAsync("api/reservations", new { productId, quantity }, ct);
        if (response.StatusCode == HttpStatusCode.Conflict) return false;   // not enough stock
        response.EnsureSuccessStatusCode();                                 // a real failure: throw
        return true;
    }
}

// Program.cs in the Orders service (.NET 8 and later,
// package Microsoft.Extensions.Http.Resilience)
builder.Services.AddHttpClient<IStockModule, StockHttpClient>(c =>
        c.BaseAddress = new Uri("https://stock-api"))
    .AddStandardResilienceHandler(options =>
        options.Retry.DisableFor(HttpMethod.Post)); // a repeated POST could reserve twice
```

The handler adds timeouts, a circuit breaker and retries. A **circuit breaker** stops calling a service that keeps failing, and tries again after a short wait. Retry is off for `POST` here, because the first call may have worked.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | Monoliths on IIS. Splitting was done with **SOA (service-oriented architecture)**, WCF services and MSMQ. Containers need Windows images, which are large. | "Our app is a monolith on IIS. We have some WCF services, which is closer to SOA." |
| .NET Core 1.0 to 3.1 | Small, runs on Linux containers. `IHttpClientFactory` came in 2.1. gRPC and the generic Worker template came in 3.0. | "Linux containers made small services cheap to run." |
| .NET 5 to 7 | Built-in container support in the SDK from .NET 7. Resilience came from Polly. | "We used Polly for retry and circuit breaker." |
| .NET 8 to 10 and later | `Microsoft.Extensions.Http.Resilience`, and **Aspire** to run many services on a developer machine. | "Aspire starts the services, SQL and Redis together, with traces." |

## Interview questions

### Q1. What is the difference between a monolith and microservices?

**Say this first:** A monolith is one application, deployed as one unit, often with one database. Microservices are many small applications, each with its own data and its own release. A monolith is easier to build and run. Microservices are easier to scale and release by team.

<details>
<summary>Deeper answer</summary>

| Point | Monolith | Microservices |
| --- | --- | --- |
| Deploy | Everything together | Each service alone |
| Scale | The whole app | Only the busy service |
| Data | One database, real joins | One per service, no joins |
| Transactions | Normal SQL transaction | Saga and messages |
| Failure | One crash can stop all | Part of the app keeps working, if designed well |
| Finding a bug | One log, one debugger | Tracing across services |
| Cost | Low | More servers, more tools, more skill |

</details>

**Follow-ups:**
- Which one is your current project?
- Is a monolith always bad?

**Avoid saying:** "Microservices are faster." A network call is much slower than a method call. They scale better, but one request can be slower.

### Q2. When would you choose a monolith?

**Say this first:** For a new product, a small team, or when the business borders are not clear yet. I start with a modular monolith. If one module later needs its own scale or its own team, I take it out.

<details>
<summary>Deeper answer</summary>

Wrong borders are cheap to fix in a monolith. You move a class. In microservices you must move data, APIs and deployments.

Good reasons to split later:

- One part needs much more scale than the rest.
- Many teams block each other at release time.
- One part needs a different technology or a different security level.
- One part fails often and must not stop the rest.

"Because it is modern" is not a reason. You also need the base first: CI/CD, monitoring, containers and automated tests.

</details>

**Follow-ups:**
- How many developers do you need for microservices?
- What must be ready before you split the first service?

**Avoid saying:** "I would use microservices for every new project."

### Q3. What is a modular monolith?

**Say this first:** It is one deployment, but the code inside has strong modules. Each module has its own tables and a small public interface. You get clear borders without network calls.

<details>
<summary>Deeper answer</summary>

The rules that keep it clean:

- Each module is a set of projects. Only the contracts project is public. Other classes are `internal`.
- Each module has its own SQL schema, such as `orders.` and `stock.`. No module queries another module's schema.
- Modules talk through interfaces or in-process events.
- An architecture test checks the references in the build.

It is also a good halfway step. A module with clear walls is easy to turn into a service.

</details>

**Follow-ups:**
- How do you stop a developer from joining across schemas? (Code review, separate `DbContext` classes, and separate SQL users if you want to be strict.)
- How is it different from layered architecture? (Layers split by technical job. Modules split by business area.)

**Avoid saying:** "A monolith with folders." Folders do not stop anyone from crossing the wall.

### Q4. How do microservices talk to each other?

**Say this first:** In two ways. With HTTP or gRPC when the caller needs an answer now. With messages through Azure Service Bus when the work can happen later. I prefer messages between services, because one slow service does not stop the others.

<details>
<summary>Deeper answer</summary>

Think of a chain: A calls B, B calls C and C calls D. If each is up 99.9% of the time, the chain is up about 99.6%. Each link adds delay and risk.

So for direct calls, always add:

- A **timeout**, so you do not wait forever.
- A **retry** with a growing delay, only for calls that are safe to repeat.
- A **circuit breaker**, so you stop hitting a service that is down.
- A **fallback**, such as cached data.

To cut calls, a service can keep a small copy of data it needs. Orders may keep the product name and price at the time of sale. That copy is also correct for the business.

</details>

**Follow-ups:**
- When would you choose gRPC over REST? (Fast internal calls between services. Browsers need gRPC-Web.)
- What is service discovery?

**Avoid saying:** "All services call each other by REST." That builds a distributed monolith.

### Q5. How do you handle a transaction across services?

**Say this first:** You cannot use one SQL transaction. Each service saves its own part and sends an event. If a later step fails, earlier steps are undone with another action. This is called the [saga pattern](event-driven-design-and-sagas.md).

<details>
<summary>Deeper answer</summary>

Example: Orders saves the order as Pending. Payment charges the card. Stock has no items left. So Payment refunds the money, and Orders marks the order as Cancelled. The refund is a **compensating action**.

In .NET Framework, some teams used a distributed transaction through MSDTC. It locks rows in many databases, it is slow, and most cloud services and brokers do not support it.

You also need the [outbox pattern](messaging-and-the-outbox-pattern.md), so that saving data and sending the event cannot get out of step.

</details>

**Follow-ups:**
- What is the difference between orchestration and choreography?
- What does the user see while the saga is running? (A clear status, such as "Payment in progress".)

**Avoid saying:** "I would use `TransactionScope` across the services." It does not work over HTTP calls.

### Q6. Why should each service have its own database? How do you show data from two services?

**Say this first:** With a shared database, one team's column change breaks another service. Then you cannot release alone. To show joined data, I call both APIs and combine them, or I keep a read copy built from events.

<details>
<summary>Deeper answer</summary>

"Its own database" can mean a separate schema or a separate Azure SQL database. An **elastic pool** lets many small Azure SQL databases share resources and cost. The rule is about who may read and write the tables.

Ways to show combined data:

- **API composition:** the gateway or a backend calls two services and joins the results. Good for one screen with little data.
- **Read model:** a service listens to events and keeps a joined table. Good for lists, search and filters.
- **Reporting database:** all services send data to one place for reports.

</details>

**Follow-ups:**
- What if one of the two services is down? (Show the part you have, with a message.)
- Who owns the master data, like countries?

**Avoid saying:** "All services use the same database, but different tables, and we join them." The join is the problem.

### Q7. How would you split an old monolith into microservices?

**Say this first:** Step by step, never as one big rewrite. I put a proxy in front, take out one small module, and send its traffic to the new service. This is the [strangler fig pattern](../04-moving-to-modern-dotnet/migration-strategies-rewrite-side-by-side-strangler-fig.md). Then I repeat it for the next module.

<details>
<summary>Deeper answer</summary>

1. Add tests and monitoring to the old app.
2. Make modules inside the monolith. Remove cross-module joins.
3. Put a reverse proxy such as YARP or Azure API Management in front.
4. Choose the first module. Pick one with few links, like notifications or reports.
5. Move its code, then its data. Keep the data in sync for a while.
6. Send a small part of the traffic to it. Watch the errors. Then send all of it.
7. Delete the old code.

The data is the hard part, not the code. Say this in the interview. It shows experience.

</details>

**Follow-ups:**
- Which module of your project would you take out first, and why?
- How do you keep the login working in both apps?

**Avoid saying:** "I would stop new features for a year and rewrite it."

### Q8. What is a distributed monolith?

**Say this first:** It is many services that must be deployed together. They share a database or call each other in long chains. You get the cost of microservices and none of the benefit.

<details>
<summary>Deeper answer</summary>

Signs of it:

- A release needs five services to go live in a fixed order.
- One service is down, and the whole site is down.
- Two services write to the same table.
- A shared library with business classes forces all services to update together.

Fixes: join services that always change together, move calls to events, give each table one owner, and version your APIs.

</details>

**Follow-ups:**
- Should services share a NuGet package? (Yes for logging or contracts. No for business entities.)
- Is it fine to merge two services again? (Yes. Wrong borders should be fixed.)

**Avoid saying:** "More services means a better design."

## Mistakes in real projects

1. **Splitting by technical layer.** A "data service" and a "validation service" change with every feature. Fix: split by business job.
2. **A shared database.** Teams cannot change a column alone. Fix: one owner for each table, and events or APIs for the rest.
3. **No correlation id.** An order fails and nobody can find where. Fix: use OpenTelemetry with Application Insights, so one trace covers all services.
4. **Retry on everything.** A repeated `POST` charges the card twice. Fix: use an idempotency key. The server uses this key to spot a repeat.
5. **Too many tiny services.** Three developers own 25 services. Fix: start with a few, and split only when there is a clear need.

## Compare with

| | Monolith | Modular monolith | Microservices | SOA |
| --- | --- | --- | --- | --- |
| Deployments | 1 | 1 | Many | Several |
| Data | Shared | Split by schema | Split by service | Often shared |
| Calls between parts | Method calls | Interfaces or in-process events | HTTP, gRPC, messages | Often SOAP through a central bus |
| Team size | Small | Small to medium | Many teams | Large company |
| Main risk | Code gets mixed | Walls get broken | Network and operations | The central bus becomes a block |

## Where I used this

- Is your current app a monolith? What is good about it, and what hurts?
- Which part of your app needs more scale than the rest?
- Did your team split out a job, a report or an API? What did you learn?
- How long is your release, and who has to wait for whom?

## Remember this

- Start with a modular monolith. Split when there is a real reason.
- A microservice has one business job, its own data and its own release.
- Shared database or fixed release order means a distributed monolith.
- No SQL transaction across services: use sagas and the outbox.
- Use the strangler fig pattern to split an old app. Data is the hard part.
