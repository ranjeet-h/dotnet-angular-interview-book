# Messaging and the outbox pattern

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A user places an order. The API saves it, then calls the email service, the invoice service and the courier API. The courier API is slow today. The user waits 20 seconds and sees an error. But the order was saved.

So the team uses a queue. The API saves the order and sends one message. The user gets an answer in 200 ms. Then a new bug appears. Sometimes the app stops after the save and before the send. The order is in the database, but no other service ever hears about it.

Messaging fixes the first problem. The outbox pattern fixes the second.

## The idea in plain words

**Messaging** is like a post office. You drop a letter and go home. You do not wait for the reader. If the reader is on leave, the letter waits in the post office.

The **outbox** is like the "out" tray on an office desk. The clerk signs the register and puts the letter in the tray in the same visit. A peon comes every few minutes and takes the letters to the post office. If the peon is late, the letter is still in the tray. It is never lost.

- **Messaging:** one program sends a message to a **broker**, and another program reads it later. A broker is a server that stores and delivers messages.
- **Outbox pattern:** save the message in your own database, in the same transaction as your data. A separate job sends it to the broker.

The problem that the outbox solves is called the **dual write**. You write to two systems, the database and the broker. No single transaction covers both. So one write can work while the other fails.

## How it works

Azure Service Bus gives you two shapes:

- **Queue:** one message goes to one receiver. Use it for work, like "make this invoice".
- **Topic with subscriptions:** each subscription gets its own copy. Use it for news, like "order placed".

How a message is received, in **peek-lock** mode:

1. The receiver takes a message. The broker locks it and hides it from others.
2. The receiver does its work.
3. If the work is done, the receiver **completes** the message, and the broker deletes it.
4. If the work fails or the lock runs out, the message comes back for another try.
5. After too many tries (10 by default), it moves to the **dead-letter queue**. This is a side queue for messages that could not be processed.

Look at step 4 again. The work may be done, but the app stops before "complete". The message comes again. This is **at-least-once delivery**. So your receiver must handle the same message twice with no harm. Such a receiver is **idempotent**.

The outbox flow:

```mermaid
flowchart LR
    A[Order API] -->|one SQL transaction| T[(Orders + OutboxMessages)]
    J[Outbox publisher job] -->|reads unsent rows| T
    J -->|sends| SB[Azure Service Bus topic]
    SB --> I[Invoice service]
    SB --> E[Email service]
    I --> P[(ProcessedMessages)]
```

1. The API saves the order row and the outbox row in one transaction. Both are saved or none.
2. A background job reads outbox rows that are not sent.
3. It sends each one to Service Bus and marks the row as sent.
4. If the job stops after the send and before the mark, it sends the message again. So the receiver must check for repeats.

## Code you would write at work

Save the data and the message together (EF Core, .NET 6 and later):

```csharp
public class OutboxMessage
{
    public Guid Id { get; set; } = Guid.NewGuid();
    public string Type { get; set; } = "";
    public string Payload { get; set; } = "";        // JSON
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
    public DateTime? SentAt { get; set; }            // null means "still to send"
}

public async Task<Guid> PlaceOrderAsync(Order order, CancellationToken ct)
{
    _db.Orders.Add(order);                           // order.Id is a Guid made in code
    _db.OutboxMessages.Add(new OutboxMessage
    {
        Type = "OrderPlaced",
        Payload = JsonSerializer.Serialize(new { OrderId = order.Id, order.Total })
    });
    await _db.SaveChangesAsync(ct);                  // one transaction for both rows
    return order.Id;
}
```

The publisher job:

```csharp
public class OutboxPublisher : BackgroundService
{
    private readonly IServiceScopeFactory _scopes;
    private readonly ServiceBusSender _sender;       // from Azure.Messaging.ServiceBus
    private readonly ILogger<OutboxPublisher> _logger;

    public OutboxPublisher(IServiceScopeFactory scopes, ServiceBusSender sender,
        ILogger<OutboxPublisher> logger) => (_scopes, _sender, _logger) = (scopes, sender, logger);

    protected override async Task ExecuteAsync(CancellationToken ct)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromSeconds(2));
        while (await timer.WaitForNextTickAsync(ct))
        {
            try { await SendBatchAsync(ct); }
            catch (Exception ex) when (ex is not OperationCanceledException)
            { _logger.LogError(ex, "Outbox send failed. It will try again."); }
        }
    }

    private async Task SendBatchAsync(CancellationToken ct)
    {
        using var scope = _scopes.CreateScope();     // DbContext is scoped, this job is a singleton
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var rows = await db.OutboxMessages.Where(m => m.SentAt == null)
            .OrderBy(m => m.CreatedAt).Take(50).ToListAsync(ct);

        foreach (var row in rows)
        {
            await _sender.SendMessageAsync(new ServiceBusMessage(row.Payload)
            {
                MessageId = row.Id.ToString(),       // the same id on every retry
                Subject = row.Type
            }, ct);
            row.SentAt = DateTime.UtcNow;
            await db.SaveChangesAsync(ct);           // mark each row, so a crash repeats only one
        }
    }
}
```

The receiver checks for repeats. The check and the work share one transaction:

```csharp
// ProcessedMessages has MessageId as its primary key.
private async Task OnMessageAsync(ProcessMessageEventArgs args)
{
    using var scope = _scopes.CreateScope();
    var db = scope.ServiceProvider.GetRequiredService<InvoiceDbContext>();
    var id = args.Message.MessageId;

    if (!await db.ProcessedMessages.AnyAsync(m => m.MessageId == id, args.CancellationToken))
    {
        var data = args.Message.Body.ToObjectFromJson<OrderPlacedMessage>();
        db.Invoices.Add(new Invoice(data!.OrderId, data.Total));
        db.ProcessedMessages.Add(new ProcessedMessage { MessageId = id });
        await db.SaveChangesAsync(args.CancellationToken); // the primary key stops a race
    }
    await args.CompleteMessageAsync(args.Message);         // delete it only after the work is saved
}
```

If two copies of the publisher run, both can read the same rows. Lock the rows so that each copy takes different ones. Run this inside a transaction, and commit it after you mark the rows as sent:

```sql
-- READPAST skips rows that another publisher has locked.
SELECT TOP (50) Id, Type, Payload
FROM dbo.OutboxMessages WITH (UPDLOCK, READPAST, ROWLOCK, READCOMMITTEDLOCK)
WHERE SentAt IS NULL
ORDER BY CreatedAt;

-- A small index, only for the rows that wait.
CREATE INDEX IX_Outbox_Unsent ON dbo.OutboxMessages (CreatedAt) WHERE SentAt IS NULL;
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | **MSMQ** (`System.Messaging`) and WCF over MSMQ. A distributed transaction through **MSDTC** could cover SQL Server and MSMQ together. | "With MSMQ we used TransactionScope and MSDTC, so we did not need an outbox." |
| .NET Framework 4.x with Azure | The old `WindowsAzure.ServiceBus` package. Microsoft has retired it. | "We should move to Azure.Messaging.ServiceBus." |
| .NET Core and later | No `System.Messaging`. Use `Azure.Messaging.ServiceBus`, or RabbitMQ. No shared transaction with the database. | "The broker cannot join my SQL transaction, so I use the outbox." |
| .NET 6 to 10 and later | `BackgroundService` with `PeriodicTimer`. Libraries such as MassTransit, NServiceBus and Wolverine have a ready outbox. Check the licence, because some are paid. | "I use the library's outbox if we already have the library." |

## Interview questions

### Q1. Why would you use a message queue?

**Say this first:** To let the user go without waiting for slow work. To keep working when another service is down. And to take a sudden rush of work, because the messages wait in the queue.

<details>
<summary>Deeper answer</summary>

- **Faster response:** the API saves and returns. Emails and PDFs happen later.
- **Less dependency:** the order API works even if the invoice service is down for an hour.
- **Load levelling:** 10,000 orders come in five minutes. The worker takes them at its own speed.
- **Easy scaling:** add more workers on the same queue.

The cost: more parts to run, results that come later, repeated messages and harder debugging. If the user needs the answer now, use a direct call.

</details>

**Follow-ups:**
- When would you not use a queue?
- How does the user know when the work is done? (A status API, SignalR, or an email.)

**Avoid saying:** "A queue makes the work faster." The work takes the same time. Only the user stops waiting.

### Q2. What is the difference between a queue and a topic?

**Say this first:** In a queue, each message goes to one receiver. In a topic, every subscription gets its own copy. I use a queue for a task and a topic for an event that many services need.

<details>
<summary>Deeper answer</summary>

If three workers read one queue, they share the messages. This is called **competing consumers**. It is how you scale.

With a topic, Invoice and Email each have a subscription. Both get the `OrderPlaced` message. Each subscription works like a queue, so each can have many workers. A subscription can also have a **filter**, such as only orders above ₹10,000.

Topics need the Standard or Premium tier of Azure Service Bus. The Basic tier has only queues.

</details>

**Follow-ups:**
- What happens to a topic message when there is no subscription? (It is lost.)
- What is the difference between a command message and an event message?

**Avoid saying:** "A topic sends the message to all the workers." It sends one copy to each subscription, not to each worker.

### Q3. What is the dual write problem?

**Say this first:** I must write to the database and also send a message. No single transaction covers both. If the app stops between them, one is done and the other is not. So the data and the messages do not match.

<details>
<summary>Deeper answer</summary>

Both orders of steps are wrong:

- **Save, then send:** the app stops after the save. The order exists, but no event goes out.
- **Send, then save:** the save fails. Other services make an invoice for an order that does not exist.

Sending inside an open transaction does not help. The send works, and then the commit fails.

A `try/catch` with a retry does not help when the process is killed. A deployment or a server restart can do that at any time.

</details>

**Follow-ups:**
- Can you use `TransactionScope` with Service Bus and SQL Server together? (No. Service Bus does not join a distributed transaction with SQL.)
- How common is this? (Rare per message, but certain at high volume.)

**Avoid saying:** "I put both lines in one try block, so it is safe."

### Q4. Explain the outbox pattern.

**Say this first:** I save the message in an outbox table in the same transaction as the business data. A background job reads the table and sends to the broker. So a saved order always has its message, and nothing is lost.

<details>
<summary>Deeper answer</summary>

There are two ways to move rows from the table to the broker:

- **Polling:** a job reads the table every few seconds. This is easy and good for most systems.
- **Change data capture (CDC):** a tool such as Debezium reads the database log. There is less delay, but more to run.

Things to add in real life:

- A filtered index on unsent rows.
- A clean-up job that deletes old sent rows.
- An alert when the oldest unsent row is more than a few minutes old.
- Row locks, or one active publisher, when the app has many instances.

</details>

**Follow-ups:**
- Does the outbox give exactly-once delivery? (No. At least once.)
- What if the outbox table grows to 50 million rows?

**Avoid saying:** "The outbox makes sure the message is sent only once." It can be sent twice. The receiver must handle it.

### Q5. What is an idempotent consumer? How do you build one?

**Say this first:** It can get the same message twice and the result is the same as once. I store the message id in a table with a primary key, in the same transaction as the work. If the id is already there, I skip it.

<details>
<summary>Deeper answer</summary>

This table is often called the **inbox**. Other ways:

- **Natural idempotency:** "Set status to Shipped" is safe to repeat. "Add 1 to stock" is not.
- **Unique key on business data:** a unique index on `Invoices.OrderId` stops a second invoice.
- **Broker duplicate detection:** Azure Service Bus can drop messages with a `MessageId` it has seen in a time window. This stops repeated sends. It does not stop a repeat after the receiver fails, so you still need your own check.

For outside calls like a payment, pass an idempotency key to the provider.

</details>

**Follow-ups:**
- Why must the check and the work be in one transaction?
- What do you do if the work is sending an email? (You cannot undo an email. Save the state first, and accept a rare double email.)

**Avoid saying:** "Service Bus gives exactly once, so I do not need this."

### Q6. What is a dead-letter queue, and what do you do with it?

**Say this first:** It is a side queue for messages that failed too many times or could not be read. It stops one bad message from blocking the rest. I set an alert on it, find the cause, fix it and send the messages again.

<details>
<summary>Deeper answer</summary>

A message that always fails is called a **poison message**. Examples: broken JSON, or an order id that does not exist.

Sort failures into two types:

- **Temporary:** a timeout or a deadlock. Let the message retry.
- **Permanent:** bad data. Move it at once with `DeadLetterMessageAsync` and give a reason. Retrying is a waste.

Azure Service Bus makes a dead-letter queue for each queue and each subscription. Messages stay there until you remove them. Nobody looks at it unless you add an alert in Azure Monitor.

</details>

**Follow-ups:**
- How do you send dead-letter messages again? (Service Bus Explorer in the Azure portal, or a small tool.)
- What is `MaxDeliveryCount`?

**Avoid saying:** "Failed messages are deleted." They wait in the dead-letter queue, and someone must act.

### Q7. How do you keep messages in order?

**Say this first:** With many workers, order is not certain. If I need order for one customer or one order, I use Service Bus sessions with that id as the session id. Messages in one session go to one worker, in order.

<details>
<summary>Deeper answer</summary>

Often you can avoid the need for order:

- Put a version number in the message. Ignore a message that is older than what you have.
- Send the full state, such as "status is Shipped", not a change.
- If "Shipped" comes before "Placed", let it fail and retry later.

Full order for the whole queue means one worker. That is slow. So always ask, "Order for what?" The answer is nearly always "for one order" or "for one account".

</details>

**Follow-ups:**
- Which tiers support sessions? (Standard and Premium.)
- How does the outbox affect order? (Two publishers can send out of order. Use sessions and versions if this matters.)

**Avoid saying:** "A queue is first in, first out, so order is always safe." With retries and many workers, it is not.

### Q8. Azure Service Bus, Storage Queues, Event Hubs or Event Grid: which one would you choose?

**Say this first:** Service Bus for business messages that need topics, dead-letter queues or order. Storage Queues for simple and cheap work queues. Event Hubs for huge streams, like device data. Event Grid to react to events such as "a blob was created".

<details>
<summary>Deeper answer</summary>

| Service | Best for | Note |
| --- | --- | --- |
| Service Bus | Orders, payments, workflows | Topics, sessions, dead-letter, duplicate detection |
| Storage Queues | Simple background jobs | Cheap, messages up to 64 KB, no topics |
| Event Hubs | Logs, clicks, device data | Readers keep their own position and can read again |
| Event Grid | Reacting to Azure events | Pushes events to a function or a webhook |

RabbitMQ is close to Service Bus, but you often run it yourself. Kafka is close to Event Hubs, and Event Hubs can accept Kafka clients.

</details>

**Follow-ups:**
- When would you use Hangfire and not a queue? (Background jobs inside one app, with a database you already have.)
- How do you test Service Bus code on your machine?

**Avoid saying:** "Kafka for everything." For business commands with retries, a broker with dead-letter queues is easier.

## Mistakes in real projects

1. **Send first, save later.** Other services act on an order that was never saved. Fix: use the outbox.
2. **Complete the message before the work.** The app stops, and the work is lost. Fix: complete it only after the save.
3. **No alert on the dead-letter queue.** Four thousand invoices wait there for a month. Fix: alert when the count is above zero.
4. **Large messages.** A PDF sits inside the message and the send fails on size. Fix: put the file in Blob Storage and send its address. This is the **claim check** pattern.
5. **Work longer than the lock.** The lock ends, and a second worker starts the same job. Fix: renew the lock with `MaxAutoLockRenewalDuration`, or split the work.

## Compare with

| | Direct HTTP call | Message without outbox | Message with outbox |
| --- | --- | --- | --- |
| User waits for the other service | Yes | No | No |
| Works when the other service is down | No | Yes | Yes |
| Message can be lost | Not a message | Yes, on a crash | No |
| Message can repeat | On retry | Yes | Yes |
| Extra work | Low | Medium | Medium, plus a table and a job |

## Where I used this

- Which slow step in your app runs while the user waits? Email, PDF, SMS or another API?
- Do you use MSMQ, a SQL table as a queue, Hangfire or Service Bus? How do you handle a failure?
- Did a customer ever get two emails or two invoices? What was the cause?
- What happens today if your app stops between the save and the send?

## Remember this

- Queue: one receiver. Topic: one copy for each subscription.
- Delivery is at least once. Make every receiver idempotent.
- Dual write: a database and a broker cannot share one transaction.
- Outbox: save the message with the data, and send it later from a job.
- Watch two numbers: the dead-letter count and the age of the oldest unsent row.
