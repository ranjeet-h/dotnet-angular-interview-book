# Service Bus and Event Grid

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A customer places an order. Your API saves it, then calls billing, stock and email, one after another. One day the email service is slow. Now every order takes 30 seconds, and some fail. The customer sees an error because of an email.

The order should not wait for the email. The API can leave a message and reply at once. The other services read the message when they are ready.

## The idea in plain words

**Service Bus is like registered post.** You hand over a parcel. The post office keeps it safe until the right person collects and signs for it. If nobody can deliver it after many tries, it goes to a special shelf.

**Event Grid is like a school bell.** It tells everyone that something happened. It does not carry the books. Each class decides what to do when it hears the bell.

- **Azure Service Bus** is a message broker. A **broker** is a service in the middle that keeps messages until a receiver takes them.
- **Azure Event Grid** is an event router. It pushes small notices to everyone who subscribed.

A **message** says "please do this work", and the sender expects it to be done. An **event** says "this happened", and the sender does not care who listens.

## How it works

Service Bus has two shapes:

- **Queue:** one message goes to one receiver.
- **Topic with subscriptions:** each subscription gets its own copy. A subscription can filter, for example only orders above ₹10,000.

The normal receive mode is **peek-lock**:

1. The sender puts a message in the queue.
2. A receiver takes it. The message is locked, so other receivers cannot see it.
3. The receiver does the work.
4. On success it **completes** the message, and Service Bus deletes it.
5. On failure the lock ends, and the message becomes visible again.
6. After too many tries (10 by default), it moves to the **dead-letter queue**. This is a side queue for messages that could not be handled.

```mermaid
flowchart LR
    API[Order API] -->|OrderPlaced| T{{Topic: orders}}
    T --> S1[Subscription: billing] --> B[Billing service]
    T --> S2[Subscription: stock] --> St[Stock service]
    T --> S3[Subscription: email] --> E[Email service]
    S1 -.->|after 10 failures| D[Dead-letter queue]
```

Event Grid works by push:

1. A source raises an event, such as "blob created".
2. Event Grid checks which subscriptions match.
3. It sends the event to each handler. A handler can be a function, a webhook, or a Service Bus queue.
4. If the handler fails, it tries again, for up to 24 hours by default. After that it can save the event to a storage account.

## Code you would write at work

Send a message with the current SDK, `Azure.Messaging.ServiceBus`:

```csharp
// Program.cs: one client for the whole app. Opening a connection is slow.
builder.Services.AddSingleton(new ServiceBusClient(
    "shop-prod.servicebus.windows.net", new DefaultAzureCredential()));
builder.Services.AddSingleton(sp =>
    sp.GetRequiredService<ServiceBusClient>().CreateSender("orders"));

public class OrderEvents(ServiceBusSender sender)
{
    public Task PublishAsync(OrderPlaced order, CancellationToken ct)
    {
        var message = new ServiceBusMessage(BinaryData.FromObjectAsJson(order))
        {
            MessageId = $"order-{order.OrderId}",  // same order, same id: helps find duplicates
            ContentType = "application/json"
        };
        return sender.SendMessageAsync(message, ct);
    }
}
```

Receive messages in a background service:

```csharp
public class BillingWorker(ServiceBusClient client, IServiceScopeFactory scopes,
    ILogger<BillingWorker> logger) : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        await using var processor = client.CreateProcessor("orders", "billing",
            new ServiceBusProcessorOptions { MaxConcurrentCalls = 5, AutoCompleteMessages = false });

        processor.ProcessMessageAsync += async args =>
        {
            var order = args.Message.Body.ToObjectFromJson<OrderPlaced>();
            using var scope = scopes.CreateScope();     // DbContext is scoped
            var billing = scope.ServiceProvider.GetRequiredService<IBillingService>();
            await billing.CreateInvoiceOnceAsync(order, args.CancellationToken);
            await args.CompleteMessageAsync(args.Message); // only after the work is saved
        };
        processor.ProcessErrorAsync += args =>
        {
            logger.LogError(args.Exception, "Service Bus error in {Source}", args.ErrorSource);
            return Task.CompletedTask;
        };

        await processor.StartProcessingAsync(stoppingToken);
        try { await Task.Delay(Timeout.Infinite, stoppingToken); }
        catch (OperationCanceledException) { }          // the app is stopping
        await processor.StopProcessingAsync();
    }
}
```

React to a new file with Event Grid and a function (isolated worker):

```csharp
[Function("OnClaimUploaded")]
public void Run([EventGridTrigger] CloudEvent e)      // CloudEvent is in Azure.Messaging
{
    // The event holds the address of the file, not the file.
    _logger.LogInformation("New event {Type} for {Subject}", e.Type, e.Subject);
}
```

Create this Event Grid subscription with the "CloudEvents" schema, or the type will not match.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x, on-premises | MSMQ, often with WCF or NServiceBus. RabbitMQ is also common. | "MSMQ gave us queues on our own server. Service Bus gives the same idea as a cloud service." |
| .NET Framework 4.x, old SDK | `WindowsAzure.ServiceBus` package with `QueueClient` and `BrokeredMessage`. Support ended in September 2026. | "BrokeredMessage is the old SDK. We must move to the new package." |
| .NET Core, middle SDK | `Microsoft.Azure.ServiceBus` with `QueueClient` and `Message`. Support ended in September 2026. | "The names look close, but it is a different package." |
| Current SDK | `Azure.Messaging.ServiceBus` with `ServiceBusClient`, `ServiceBusSender` and `ServiceBusProcessor`. It targets .NET Standard 2.0, so .NET Framework can use it too. | "We could update the SDK first, before we moved to modern .NET." |
| Event Grid | `Azure.Messaging.EventGrid`. Supports its own schema and the open CloudEvents 1.0 schema. | "For new work we choose CloudEvents, because it is an open standard." |

## Interview questions

### Q1. What is the difference between Service Bus, Event Grid and Event Hubs?

**Say this first:** Service Bus is for important work messages, like orders. Event Grid is for small notices, like "file created". Event Hubs is for a huge stream of data, like device readings or click logs.

<details>
<summary>Deeper answer</summary>

- **Service Bus:** the receiver pulls. It has order, transactions, a dead-letter queue and duplicate detection.
- **Event Grid:** the service pushes. It has many sources, filters and very low cost.
- **Event Hubs:** readers move through a log at their own pace. The data stays for a set time, so they can read it again. It works with Kafka clients.

They also work together. Event Grid can send an event into a Service Bus queue. Then a slow receiver can take its time.

</details>

**Follow-ups:**
- Which one would you use for payment requests, and why?
- How is Event Hubs like Kafka?

**Avoid saying:** "They are all queues." Only Service Bus here is a true queue.

### Q2. What is the difference between a queue and a topic?

**Say this first:** In a queue, each message is handled by one receiver. In a topic, every subscription gets its own copy. I use a topic when billing, stock and email all need the same order.

<details>
<summary>Deeper answer</summary>

With a queue you can run five copies of the same service. They share the load, and each message goes to only one of them. This is called **competing consumers**.

A topic subscription acts like its own queue, with its own dead-letter queue. A new team can add a subscription without a change in the sender. Topics need the Standard or Premium tier.

</details>

**Follow-ups:**
- How do you filter messages in a subscription? (SQL filters or correlation filters on message properties)
- Can a filter read the message body? (No.)

**Avoid saying:** "A topic sends the message to the first free subscriber." That is a queue.

### Q3. What is the difference between peek-lock and receive-and-delete?

**Say this first:** With peek-lock, the message stays locked until I say it is done. If my app crashes, the message comes back. With receive-and-delete, it is removed at once, so a crash loses it.

<details>
<summary>Deeper answer</summary>

With peek-lock the receiver can do four things:

- **Complete:** work done, delete it.
- **Abandon:** give it back now.
- **Dead-letter:** move it aside, for example when the data is wrong.
- **Defer:** leave it for later. You must then fetch it by its number.

The lock can last up to 5 minutes. For longer work, the processor renews it for you, up to `MaxAutoLockRenewalDuration`. If the lock is lost, another receiver gets the same message.

</details>

**Follow-ups:**
- What causes `MessageLockLost`?
- When is receive-and-delete fine? (when losing a message does not matter)

**Avoid saying:** "Peek-lock means the message is processed only once." It can come more than once.

### Q4. How do you handle duplicate messages?

**Say this first:** I expect duplicates, because delivery is "at least once". I make the receiver idempotent. That means handling the same message twice gives the same result as once.

<details>
<summary>Deeper answer</summary>

A crash after the database save, but before "complete", brings the message back. Ways to stay safe:

1. Keep a table of handled message ids with a unique index. Save the id in the same transaction as the work.
2. Use a natural unique key, such as one invoice per order.
3. Write "set status to Paid", not "add 100 to balance".

Service Bus also has **duplicate detection**. It drops a second message with the same `MessageId` inside a time window. It helps when the sender sends twice. It does not help when the receiver fails after the work.

</details>

**Follow-ups:**
- Which tier supports duplicate detection? (Standard and Premium)
- How do you make an external payment call idempotent?

**Avoid saying:** "Service Bus guarantees exactly once, so I need no check."

### Q5. How do you keep messages in order?

**Say this first:** I use sessions. I set the same `SessionId`, such as the order id, on related messages. Service Bus gives one session to one receiver at a time, in order.

<details>
<summary>Deeper answer</summary>

Without sessions, order breaks when you have many receivers or a retry. With sessions, different orders still run in parallel. Only messages of the same order wait for each other. So choose a session id with many different values. One session id for the whole app makes everything run one by one.

Use `CreateSessionProcessor` in the SDK. Sessions must be turned on when you create the queue, and they need Standard or Premium.

</details>

**Follow-ups:**
- What happens to the session if one message keeps failing?
- Does Event Grid keep order? (No.)

**Avoid saying:** "A queue is always first in, first out." Not with parallel receivers and retries.

### Q6. What is a dead-letter queue, and what do you do with it?

**Say this first:** It is a side queue for messages that failed too many times or expired. I set an alert on its count. Then I find the reason, fix the bug, and send the messages again.

<details>
<summary>Deeper answer</summary>

A message that always fails is called a **poison message**. Without a dead-letter queue, it would come back forever and waste time. Each dead-letter message has `DeadLetterReason` and `DeadLetterErrorDescription`. You can read it with the portal's Service Bus Explorer or with code. Messages there do not expire by themselves, so someone must own this queue.

If the data is clearly wrong, dead-letter it at once. Do not waste ten tries.

</details>

**Follow-ups:**
- How do you resend 5,000 messages safely?
- Can a dead-letter queue get full? (It counts towards the size limit of the queue.)

**Avoid saying:** "We delete them every week." Those could be real customer orders.

### Q7. The database save works, but sending the message fails. How do you fix this?

**Say this first:** This is the dual-write problem. I use the **outbox pattern**. I save the order and the message in the same database transaction. A background job then sends the saved messages.

<details>
<summary>Deeper answer</summary>

```csharp
db.Orders.Add(order);
db.OutboxMessages.Add(new OutboxMessage
{
    Id = Guid.NewGuid(),
    Type = "OrderPlaced",
    Body = JsonSerializer.Serialize(new OrderPlaced(order.Id, order.Total))
});
await db.SaveChangesAsync(ct); // both rows are saved, or none
```

This works when the ids are known before the save, for example with a Guid key. With an identity column, save the order first, inside one transaction.

The background job reads unsent rows, sends them, and marks them as sent. If it crashes in between, it sends again. So the receiver must still be idempotent. Libraries such as MassTransit and NServiceBus have an outbox ready.

</details>

**Follow-ups:**
- Why not put SQL Server and Service Bus in one transaction? (They do not share a distributed transaction.)
- What is a saga?

**Avoid saying:** "I send the message first, then save." Then others act on an order that may not exist.

### Q8. When would you use Storage queues instead of Service Bus?

**Say this first:** For simple background jobs with small messages, where I do not need order or topics. Storage queues are cheaper. For business messages between services, I choose Service Bus.

<details>
<summary>Deeper answer</summary>

A Storage queue message can be up to 64 KB. A Service Bus message can be 256 KB on Standard and much larger on Premium. Storage queues have no topics, sessions or built-in dead-letter queue. They can hold a very large total size, limited by the storage account.

For a large body, save it in Blob Storage and send only the link. This is the **claim check pattern**. It is like a bag token at a temple cloakroom.

</details>

**Follow-ups:**
- What are the Service Bus tiers? (Basic has queues only; Standard adds topics; Premium has its own capacity)
- What if a message is bigger than the limit?

**Avoid saying:** "I always use Service Bus, it is better." Name the need first.

## Mistakes in real projects

1. **New `ServiceBusClient` for each message.** It is slow and uses up connections. Fix: register it as a singleton.
2. **No alert on the dead-letter queue.** Orders fail for weeks and nobody knows. Fix: alert when the count is above zero.
3. **Large data in an event.** Event Grid events have a size limit, and copies get old. Fix: send the id or link.
4. **Completing the message before the database save.** A crash then loses the work. Fix: complete it last.
5. **Using a queue where the user needs the answer now.** The code becomes complex for no gain. Fix: use a normal HTTP call.

## Compare with

| | Service Bus | Event Grid | Event Hubs | Storage queue |
| --- | --- | --- | --- | --- |
| Carries | Work messages | Small notices | Streams of data | Simple jobs |
| Delivery | Receiver pulls | Service pushes | Reader pulls from a log | Receiver pulls |
| Order | Yes, with sessions | No | Inside one partition | Not guaranteed |
| Failed items | Dead-letter queue | Storage account, if set | Reader handles it | You handle it |
| Read again later | No | No | Yes | No |
| Example | Order placed | Blob created | Device readings | Resize a photo |

## Where I used this

- Which slow call in your project could move to a queue?
- Did you use MSMQ, RabbitMQ or Service Bus? Why that one?
- Tell a story about a duplicate or a lost message. How did you fix it?
- Who watched the dead-letter queue, and what did they do with it?

## Remember this

- Service Bus = do this work. Event Grid = this happened. Event Hubs = a big stream.
- Queue: one receiver per message. Topic: one copy per subscription.
- Delivery is at least once, so receivers must be idempotent.
- Sessions give order. Dead-letter queues need an alert and an owner.
- Outbox: save the data and the message in one transaction, send later.
