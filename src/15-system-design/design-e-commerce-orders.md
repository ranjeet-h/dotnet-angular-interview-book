# Design e-commerce orders

> Type: D · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

Design the order part of an online shop: place an order, hold stock, take payment and confirm.

## Ask first

- Is search and catalogue in scope, or only ordering?
- How many orders per day, and what is the sale-day peak?
- Which payment methods? Is cash on delivery needed?
- Can one order have items from many sellers?
- How long is stock held while the user pays?
- Can users cancel or return?

## The key decision

Stock must never be sold twice, and a payment must never be charged twice.

Use a conditional update to reserve stock. Use an **idempotency key** for order and payment calls. It is a unique id the client sends, so a repeat is recognised.

## Big picture diagram

```mermaid
flowchart LR
    A[Angular shop] --> API[Order API]
    API --> DB[(SQL Server: orders, stock, outbox)]
    API --> PG[Payment gateway]
    PG -->|webhook| API
    DB --> P[Outbox publisher]
    P --> Q[[Service Bus]]
    Q --> N[Email]
    Q --> W[Warehouse]
```

Order states:

```mermaid
stateDiagram-v2
    [*] --> PendingPayment
    PendingPayment --> Paid
    PendingPayment --> Cancelled: timeout or failure
    Paid --> Shipped
    Shipped --> Delivered
    Paid --> Refunded
```

## Choices and trade-offs

- **One service or many:** start with one well-split service. Many services need sagas and more operations work.
- **Reserve at cart or at checkout:** reserving at cart blocks stock for people who only look. Reserve at checkout with a short hold.
- **Trust the redirect or the webhook:** the browser can close. Trust the gateway's signed **webhook**, a call it makes to your server.
- **Price:** copy the price into the order line. Later price changes must not change old orders.

## Deep dive

Reserve stock inside one transaction.

```sql
UPDATE Stock
SET Reserved = Reserved + @qty
WHERE ProductId = @productId
  AND OnHand - Reserved >= @qty;
-- 0 rows changed means not enough stock: roll back the order.
```

Stop duplicate orders with a unique index.

```sql
CREATE UNIQUE INDEX UX_Orders_Idempotency
ON Orders (CustomerId, IdempotencyKey);
```

Create the order and the event together. This is the **outbox** pattern.

```csharp
await using var tx = await db.Database.BeginTransactionAsync(ct);

foreach (var item in request.Items.OrderBy(i => i.ProductId)) // same lock order
{
    var rows = await db.Database.ExecuteSqlInterpolatedAsync($@"
        UPDATE Stock SET Reserved = Reserved + {item.Quantity}
        WHERE ProductId = {item.ProductId}
          AND OnHand - Reserved >= {item.Quantity}", ct);
    if (rows == 0) return Results.Conflict("Out of stock"); // tx rolls back
}

db.Orders.Add(order);
db.Outbox.Add(new OutboxMessage("OrderPlaced", JsonSerializer.Serialize(order.Id)));
await db.SaveChangesAsync(ct);
await tx.CommitAsync(ct);
```

`ExecuteSqlInterpolatedAsync` turns the values into SQL parameters. The order id here must be set before saving, for example a GUID.

If you enable EF Core's retry strategy, wrap the transaction in `CreateExecutionStrategy().ExecuteAsync`.

A background job cancels unpaid orders after the hold time and frees the stock.

### Rough numbers

Example numbers: 50,000 orders a day is under 1 per second on average. A sale may reach 200 a second for a few minutes. Design for the peak. The pressure is on a few popular stock rows.

### API

| Call | Purpose |
|---|---|
| `POST /api/orders` with `Idempotency-Key` | Create order and reserve stock |
| `POST /api/orders/{id}/payment` | Start payment, return the gateway link |
| `POST /api/payments/webhook` | Gateway reports the result |
| `GET /api/orders/{id}` | Status for the Angular page |

### Tables

```sql
CREATE TABLE Orders (
    Id             uniqueidentifier NOT NULL PRIMARY KEY,
    CustomerId     int NOT NULL,
    IdempotencyKey varchar(64) NOT NULL,
    Status         varchar(20) NOT NULL,   -- PendingPayment, Paid, Cancelled, Shipped
    Total          decimal(12,2) NOT NULL,
    CreatedAt      datetime2 NOT NULL DEFAULT SYSUTCDATETIME()
);
CREATE TABLE OrderLines (
    OrderId   uniqueidentifier NOT NULL REFERENCES Orders(Id),
    ProductId int NOT NULL,
    Quantity  int NOT NULL CHECK (Quantity > 0),
    UnitPrice decimal(12,2) NOT NULL,      -- price at the time of the order
    CONSTRAINT PK_OrderLines PRIMARY KEY (OrderId, ProductId)
);
```

The server reads the price from the catalogue. Never trust a price sent by the browser.

### The webhook

```csharp
app.MapPost("/api/payments/webhook", async (HttpRequest request, IPaymentService payments) =>
{
    using var reader = new StreamReader(request.Body);
    var body = await reader.ReadToEndAsync();          // verify the raw bytes
    if (!payments.HasValidSignature(body, request.Headers["X-Signature"]))
        return Results.Unauthorized();

    await payments.ApplyAsync(body);                   // safe to run twice
    return Results.Ok();
});
```

The header name and signing method depend on your gateway. Follow its documents.

```sql
-- Move forward only from the expected state.
UPDATE Orders SET Status = 'Paid'
WHERE Id = @orderId AND Status = 'PendingPayment';
```

Zero rows means it was already handled, or cancelled. Check which.

### When several services are involved

Stock, payment and shipping may be separate services. One database transaction cannot cover them. A **saga** is a chain of steps. Each step has an undo step.

| Step | Undo if a later step fails |
|---|---|
| Reserve stock | Release stock |
| Take payment | Refund |
| Create shipment | Cancel shipment |

### Reads

Cache the catalogue and serve images from a CDN. Show stock as "In stock", not an exact live number. The reserve update is the real check.

## What can fail

- **Payment succeeds but the app crashes:** the webhook repeats, and a job checks status with the gateway.
- **Webhook arrives twice:** change state only from `PendingPayment`.
- **Payment arrives after cancel:** refund it, or take stock again if possible.
- **Flash sale:** queue checkout requests or limit them.
- **Email service down:** the order is safe. The message waits in the queue.
- **Fake webhook:** verify the gateway's signature.

## Good vs average answer

| Average | Good |
|---|---|
| Checks stock, then updates | One conditional update |
| Ignores retries | Uses idempotency keys |
| Trusts the browser's success page | Trusts the verified webhook |
| Takes price from the client | Calculates price on the server |

## Interview questions

### Q1. How do you stop overselling?

**Say this first:** One conditional update reserves stock only if enough is free. The database makes it atomic.

<details>
<summary>Deeper answer</summary>

Reading then writing in two steps has a race. A check in cache is only a hint. A `CHECK` constraint on stock is a last guard.

</details>

**Follow-ups:**
- What happens to one very popular product?

**Avoid saying:** "I check stock and then update it."

### Q2. What is an idempotency key?

**Say this first:** A unique ID for one intended action. A repeat returns the first result.

<details>
<summary>Deeper answer</summary>

The Angular app makes it when checkout starts and reuses it on retry. The unique index enforces it.

</details>

**Follow-ups:**
- How long do you keep keys?

### Q3. Payment succeeded but your server crashed. What now?

**Say this first:** The gateway retries the webhook. A reconciliation job also asks the gateway about pending orders.

<details>
<summary>Deeper answer</summary>

Never rely only on the browser redirect. Reconciliation means comparing your records with theirs.

</details>

**Follow-ups:**
- How often would the job run?

### Q4. What is the outbox pattern?

**Say this first:** Save the event in the same transaction as the order, then publish it later.

<details>
<summary>Deeper answer</summary>

It avoids "order saved but event lost". Events can be published twice, so consumers must ignore repeats.

</details>

**Follow-ups:**
- Why not publish first?

### Q5. Would you start with microservices?

**Say this first:** No. I would start with one deployable app with clear modules.

<details>
<summary>Deeper answer</summary>

A split makes sense when teams or load differ greatly. Then you pay with network failures, sagas and more monitoring.

</details>

**Follow-ups:**
- Which part would you split first?

### Q6. How do you handle a flash sale?

**Say this first:** Rate limit, queue checkout, cache the pages and protect the stock row.

<details>
<summary>Deeper answer</summary>

A waiting page lets users in at a rate the database can take. Stock for one hot item can be split into several rows.

</details>

**Follow-ups:**
- What do you tell users in the queue?

### Q7. How does cancellation work?

**Say this first:** Change status only if allowed, release stock and refund through the same safe steps.

<details>
<summary>Deeper answer</summary>

A shipped order becomes a return. Keep a history row for each status change.

</details>

**Follow-ups:**
- What if the refund call fails?

### Q8. Your existing system is a .NET Framework 4.6.1 monolith. How would you add these safeguards?

**Say this first:** Add them in place: a unique key, a conditional stock update and an outbox table.

<details>
<summary>Deeper answer</summary>

None of these needs a new framework. In Entity Framework 6, run the update with `Database.ExecuteSqlCommandAsync` inside a transaction. A Windows service or a scheduled job can read the outbox. Split services later only if needed.

```csharp
// EF 6: parameters are passed separately, so there is no SQL injection.
using (var tx = db.Database.BeginTransaction())
{
    var rows = await db.Database.ExecuteSqlCommandAsync(
        "UPDATE Stock SET Reserved = Reserved + @p0 " +
        "WHERE ProductId = @p1 AND OnHand - Reserved >= @p0", qty, productId);
    if (rows == 0) return false;      // dispose rolls back
    db.Orders.Add(order);
    await db.SaveChangesAsync();
    tx.Commit();
    return true;
}
```

</details>

**Follow-ups:**
- What would you move out first?

## Common mistakes

- Storing money as `float`.
- Keeping card numbers yourself instead of using the gateway.
- Sending email inside the order transaction.
- Trusting totals calculated in the browser.

## Remember this

- Conditional update stops overselling.
- Idempotency key stops double orders.
- Verify webhooks and handle repeats.
- Outbox keeps data and events together.
- Copy the price into the order.
