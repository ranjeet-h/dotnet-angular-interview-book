# Event-driven design and sagas

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

An order needs three services: Orders, Payment and Stock. Each has its own database. The payment works. Then Stock says the last item is gone. The customer has paid for something you cannot send.

In a monolith, one SQL transaction would undo everything. Here there is no such transaction. You cannot roll back a card payment in another company's system.

You need a way to move a long process forward step by step, and to undo it step by step when something fails. That way is a **saga**.

## The idea in plain words

Think of a family trip. You book a train, then a hotel, then a taxi. The taxi is not available. You cannot turn back time. So you cancel the hotel, then cancel the train ticket. Each cancel is a new action, and you may lose a small fee.

- Each booking is one step, done in its own system.
- Each cancel is a **compensating action**. It is a new step that undoes an earlier step.
- The whole trip plan is the saga.

There are two ways to run the trip:

- **Orchestration:** a travel agent calls the train, the hotel and the taxi in order. One person knows the full plan.
- **Choreography:** each vendor hears the news and acts. The hotel books when it hears that the train is booked. Nobody has the full plan.

In one line each:

- **Event-driven design:** services tell others what happened, and others decide what to do.
- **Saga:** a long business process made of small local transactions, with an undo step for each one.

## How it works

An **event** is a fact in the past: `OrderPlaced`, `PaymentReceived`. The sender does not know who listens. This is the main difference from a **command**, which asks one receiver to do something: `ChargeCard`.

The order saga, step by step:

1. Orders saves the order as `Pending`.
2. Payment charges the card.
3. Stock reserves the item.
4. Orders marks the order as `Confirmed`.

If step 3 fails:

1. Payment refunds the money. This is the compensation for step 2.
2. Orders marks the order as `Cancelled`. This is the compensation for step 1.

```mermaid
flowchart TD
    O[Order saved: Pending] --> P{Charge card}
    P -->|ok| S{Reserve stock}
    P -->|failed| X[Order: Cancelled]
    S -->|ok| C[Order: Confirmed]
    S -->|failed| R[Refund payment]
    R --> X
```

The same saga with orchestration. One service gives the orders and keeps the state:

```mermaid
sequenceDiagram
    participant Saga as Order saga
    participant Pay as Payment
    participant Stock
    Saga->>Pay: ChargeCard
    Pay-->>Saga: PaymentReceived
    Saga->>Stock: ReserveStock
    Stock-->>Saga: StockNotAvailable
    Saga->>Pay: RefundPayment
    Pay-->>Saga: PaymentRefunded
```

While the saga runs, others can see the half-done state. The order is visible as `Pending`. So the "I" in ACID (isolation) is missing. You must plan for this with clear statuses.

## Code you would write at work

An orchestrated saga as a small state machine. The state is a row in SQL Server, so a restart loses nothing (.NET 6 and later):

```csharp
public enum SagaState { WaitingForPayment, WaitingForStock, Refunding, Completed, Cancelled }

public class OrderSaga
{
    public Guid OrderId { get; set; }                 // also the key to find the saga
    public SagaState State { get; set; } = SagaState.WaitingForPayment;
    public byte[] RowVersion { get; set; } = [];      // two messages cannot update it at once
}

public class OrderSagaHandler
{
    private readonly AppDbContext _db;
    public OrderSagaHandler(AppDbContext db) => _db = db;

    public async Task OnPaymentReceivedAsync(Guid orderId, CancellationToken ct)
    {
        var saga = await _db.OrderSagas.SingleAsync(s => s.OrderId == orderId, ct);
        if (saga.State != SagaState.WaitingForPayment) return;   // a repeated message: ignore it

        saga.State = SagaState.WaitingForStock;
        _db.AddToOutbox("ReserveStock", new { orderId });        // the next command
        await _db.SaveChangesAsync(ct);                          // state and message together
    }

    public async Task OnStockNotAvailableAsync(Guid orderId, CancellationToken ct)
    {
        var saga = await _db.OrderSagas.SingleAsync(s => s.OrderId == orderId, ct);
        if (saga.State != SagaState.WaitingForStock) return;

        saga.State = SagaState.Refunding;
        _db.AddToOutbox("RefundPayment", new { orderId });       // the compensating action
        await _db.SaveChangesAsync(ct);
    }
}
```

`AddToOutbox` is your own small helper. It adds one row to the [outbox table](messaging-and-the-outbox-pattern.md). To stay short, the code leaves out one case: a payment that arrives after the saga was cancelled. Q7 covers it. The `[]` for an empty array needs C# 12. Use `Array.Empty<byte>()` before that.

The same process with Azure Durable Functions (isolated worker model). The platform saves the progress for you:

```csharp
public static class OrderSagaFunction
{
    [Function(nameof(RunOrderSaga))]
    public static async Task<string> RunOrderSaga(
        [OrchestrationTrigger] TaskOrchestrationContext context)
    {
        var orderId = context.GetInput<string>()!;
        var paid = false;
        try
        {
            await context.CallActivityAsync("ChargeCard", orderId);
            paid = true;                                             // from here, a failure needs a refund
            await context.CallActivityAsync("ReserveStock", orderId);
        }
        catch (TaskFailedException)
        {
            if (paid) await context.CallActivityAsync("RefundPayment", orderId); // undo the earlier step
            await context.CallActivityAsync("CancelOrder", orderId);
            return "Cancelled";
        }
        await context.CallActivityAsync("ConfirmOrder", orderId);
        return "Confirmed";
    }
}
```

Choreography has no central class. Each service listens and acts:

```csharp
// In the Payment service. It knows nothing about Stock.
public async Task OnOrderPlacedAsync(OrderPlaced message, CancellationToken ct)
{
    var paid = await _gateway.ChargeAsync(message.OrderId, message.Total, ct); // OrderId = idempotency key
    if (paid) _db.AddToOutbox("PaymentReceived", new { message.OrderId });
    else      _db.AddToOutbox("PaymentFailed", new { message.OrderId });
    await _db.SaveChangesAsync(ct);
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | `TransactionScope` with **MSDTC** could cover many databases. This is a two-phase commit. Long processes used Windows Workflow Foundation or BizTalk. | "We used MSDTC inside the company network. It does not fit cloud services." |
| .NET Core 1.0 to 6 | No distributed transactions through MSDTC. Sagas are the normal choice. | "Without MSDTC we planned for eventual consistency." |
| .NET 7 and later | Distributed transactions work again, but only on Windows. You must set `TransactionManager.ImplicitDistributedTransactions = true`. Most cloud designs still avoid them. | "It is supported on Windows, but I would still use a saga between services." |
| Azure Durable Functions | Runs orchestrations in C# and saves the progress. The isolated worker model is the way forward. | "For a clear, step-by-step flow I like Durable Functions." |
| Libraries | MassTransit and NServiceBus have saga support. Check the licence for new versions. | "I do not write a saga engine if a library already gives us one." |

## Interview questions

### Q1. What is event-driven architecture?

**Say this first:** Services publish events when something happens, and other services react. The sender does not know who listens. This keeps services independent. The price is that data matches a little later, and the flow is harder to see.

<details>
<summary>Deeper answer</summary>

Example: Orders publishes `OrderPlaced`. Invoice, Email and Loyalty Points each have a subscription. Next year a Fraud Check service comes. It adds one more subscription. Nobody changes the Orders code.

What you need for it: a broker, the outbox, idempotent receivers, tracing with a correlation id, and a plan for event versions.

Use it for reactions. If the user needs an answer before the next click, a direct call is easier.

</details>

**Follow-ups:**
- What is the difference between an event and a command?
- What are the drawbacks?

**Avoid saying:** "All calls between services should be events." Reading a price for a screen is a query, and a direct call is fine.

### Q2. What is the saga pattern?

**Say this first:** A saga is a business process across many services, made of small local transactions. Each step has a compensating action. If a step fails, the saga runs the compensations for the steps already done.

<details>
<summary>Deeper answer</summary>

A saga gives you **A**, **C** and **D** of ACID in a loose way, but not **I**. Others can see the middle state.

There are three kinds of steps:

- **Compensatable:** can be undone, like reserving stock.
- **Pivot:** the point of no return, like capturing the payment.
- **Retriable:** comes after the pivot and must finish in the end, like sending the parcel request. You retry until it works.

Put steps that often fail first, and steps that are hard to undo last. Reserve the stock before you charge the card. Then you need fewer refunds. If the interviewer gives you a flow, suggest this change.

</details>

**Follow-ups:**
- What if the compensation also fails? (Retry it. After many tries, alert a person.)
- Can every step be undone? (No. You cannot unsend an email. You send a second one.)

**Avoid saying:** "A saga rolls back the databases." The data was already committed. A saga adds new actions that reverse the effect.

### Q3. What is the difference between orchestration and choreography?

**Say this first:** In orchestration, one central service tells the others what to do and keeps the state. In choreography, there is no centre. Each service reacts to events. I use choreography for two or three steps and orchestration for longer flows.

<details>
<summary>Deeper answer</summary>

| | Orchestration | Choreography |
| --- | --- | --- |
| Who knows the full flow | The orchestrator | Nobody. It is spread over services |
| Messages | Commands and replies | Events |
| "Where is my order?" | One place to look | You must collect it from many logs |
| Adding a step | Change the orchestrator | Add a listener, but check for loops |
| Risk | Too much logic in the centre | Hidden links and circles of events |

You can mix them. Use orchestration for the main order flow. Use plain events for side effects, like email and loyalty points.

</details>

**Follow-ups:**
- Is the orchestrator a single point of failure? (Its state is in a database, and you run several copies.)
- Which one did you use?

**Avoid saying:** "Choreography is better because it is loosely coupled." With eight steps, nobody can explain the flow any more.

### Q4. Why not use a distributed transaction (two-phase commit)?

**Say this first:** Two-phase commit locks rows in all databases until everyone agrees. It is slow, and one slow member blocks all. Most brokers, web APIs and payment gateways do not support it. So sagas fit the cloud better.

<details>
<summary>Deeper answer</summary>

**Two-phase commit (2PC)** has a coordinator. In phase one it asks everyone if they can commit. In phase two it tells them to commit. If the coordinator stops between the two, the members wait with locks held.

In .NET this was `TransactionScope` with MSDTC. It works well inside one network with SQL Servers. It does not work with HTTP APIs, Azure Service Bus or a payment provider.

One useful fact: `TransactionScope` with one connection to one SQL Server stays a normal local transaction. It moves up to MSDTC only when a second connection or resource joins.

</details>

**Follow-ups:**
- What is eventual consistency?
- Where would you still accept 2PC?

**Avoid saying:** "2PC is not possible in .NET." It is possible. It does not fit most cloud systems.

### Q5. What is eventual consistency? How do you explain it to a business user?

**Say this first:** The data in all services will match, but after a short time. To a business user I say: "The order is accepted at once. The invoice shows within a minute." Then I ask if that delay is fine.

<details>
<summary>Deeper answer</summary>

People already live with this. A UPI payment can say "processing". A cheque takes days to clear. A refund takes up to a week.

The design work is in the statuses and messages:

- Show `Pending`, `Confirmed` and `Cancelled`.
- Tell the user what comes next and when.
- Push the new status with SignalR, or let the page ask again every few seconds.

Some rules need strong consistency. "Do not sell more seats than we have" must be checked in one place, in one transaction. Keep such rules inside one service.

</details>

**Follow-ups:**
- What is the CAP theorem? (When the network splits, you choose between being consistent and being available.)
- How long can "eventual" be? (Agree on a number and set an alert on it.)

**Avoid saying:** "The data is sometimes wrong." It is late, not wrong.

### Q6. What should an event contain? How do you change it later?

**Say this first:** An event has an id, a time, a type, a version and the data that others need. I only add new optional fields. For a breaking change I publish a second version and keep both until all readers move.

<details>
<summary>Deeper answer</summary>

There are two styles of data:

- **Thin event** (also called event notification): only ids. The reader calls back for details. The message is small, but there are more calls, and the data may have changed by then.
- **Fat event** (event-carried state transfer): all the data the reader needs. No call back, but more coupling to the shape.

```json
{
  "id": "0d6f3f0e-6c1c-4d6e-9a55-1f0f8f1b2c3d",
  "type": "OrderPlaced",
  "version": 1,
  "occurredAt": "2026-12-22T10:15:00Z",
  "data": { "orderId": 5012, "customerId": 77, "total": 1499.00 }
}
```

Readers must ignore fields they do not know. Do not put card numbers or other private data in an event. Every subscriber can read it, and it can sit in logs.

</details>

**Follow-ups:**
- What is CloudEvents? (An open standard for the outer fields of an event.)
- Who owns the event contract? (The service that publishes it.)

**Avoid saying:** "I publish the EF entity as JSON." Then a column rename breaks every other service.

### Q7. How do you handle a step that never answers?

**Say this first:** Every saga step needs a timeout. If no reply comes in time, the saga asks for the status, retries or starts the compensation. A saga must never wait forever.

<details>
<summary>Deeper answer</summary>

The hard case is a payment. You sent the charge and got no answer. Did it work? You do not know.

1. Ask the payment provider for the status with your own reference id.
2. If it was charged, go on. If it was not, retry with the same idempotency key.
3. If you still do not know, mark the order "Needs check" and alert a person.

There are three common ways to build the timeout:

- A job that finds sagas older than 15 minutes.
- A **scheduled message** in Azure Service Bus.
- `context.CreateTimer` in Durable Functions.

If the late reply comes after you cancelled, the state check catches it. The saga is already in `Cancelled`, so a late "paid" must start a refund. Do not ignore it.

</details>

**Follow-ups:**
- How do you find stuck sagas in production?
- How do you test a saga? (Test each state change as a plain unit test. Then test failure at every step.)

**Avoid saying:** "I assume it failed and refund." You may refund money that you never took.

## Mistakes in real projects

1. **No compensation plan.** The team builds only the happy path. The support team fixes data by hand. Fix: write the undo step for each step before you code.
2. **Commands named as events.** `SendEmailEvent` is a command. Fix: name events in the past tense, for things that happened.
3. **Circles of events.** A updates B, B updates A, and it never stops. Fix: draw the flow, and publish only when the data really changed.
4. **No correlation id.** Nobody can follow one order through six services. Fix: put the order id or trace id in every message.
5. **Late events ignored.** Payment succeeds after the order was cancelled, and the money is stuck. Fix: handle the late message with a refund.

## Compare with

| | Local SQL transaction | Two-phase commit | Saga |
| --- | --- | --- | --- |
| Covers | One database | Many databases | Many services, any technology |
| Undo | Automatic rollback | Automatic rollback | Compensating actions you write |
| Locks | Short | Long, on all members | Short, one step at a time |
| Others see half-done work | No | No | Yes, plan the statuses |
| Fits cloud and HTTP | Yes, inside one service | No | Yes |

## Where I used this

- Which process in your product touches more than one system? Order, claim, booking or payroll?
- What happens today when the second system fails? Who fixes it?
- Did you use MSDTC, a status column with a job, or a workflow tool? A status column with a job is close to a saga.
- Have you handled a payment with an unknown result? What did you do?

## Remember this

- Event = a fact in the past. Command = a request to one receiver.
- Saga = local transactions plus an undo action for each step.
- Orchestration: one centre. Choreography: each service reacts.
- Put hard-to-undo steps late. Reserve stock before you charge the card.
- Every step needs a timeout, an idempotency check and a correlation id.
