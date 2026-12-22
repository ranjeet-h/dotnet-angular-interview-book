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

## Remember this

- Conditional update stops overselling.
- Idempotency key stops double orders.
- Verify webhooks and handle repeats.
- Outbox keeps data and events together.
- Copy the price into the order.
