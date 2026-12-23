# Design a notification service

> Type: D · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

A notification service sends messages to users by email, SMS, mobile push or inside the app. Other systems ask it to send. It handles the rest.

## Ask first

- Which channels are needed on day one?
- How many messages per day? Are there big spikes, like a sale?
- Which are urgent, like an OTP, and which can wait?
- Can users turn some types off?
- Do we need templates and more than one language?
- How long do we keep the history?

## The key decision

Never send inside the caller's request. Accept the request, save it, and put it on a queue. Workers then send it.

This keeps the caller fast. A slow email provider cannot slow the order page.

## Big picture diagram

```mermaid
flowchart LR
    S[Order service] --> API[Notification API]
    API --> DB[(SQL Server: requests)]
    API --> T[[Service Bus]]
    T --> E[Email worker]
    T --> M[SMS worker]
    T --> P[Push worker]
    T --> I[In-app worker]
    E --> EP[Email provider]
    M --> SP[SMS provider]
    P --> NH[Azure Notification Hubs]
    I --> SR[SignalR to the Angular app]
```

## Choices and trade-offs

- **One queue or one per channel:** separate queues stop a slow SMS provider from blocking email.
- **Priority:** give OTP its own queue and workers. A big sale mail must not delay a login code.
- **Providers:** Azure Communication Services can send email and SMS. Third-party providers also work. Hide each behind an interface.
- **In-app:** SignalR pushes to open browsers. Also save the message, so users see it later.

In India, business SMS needs registered senders and templates. Check the current rules with your SMS provider.

## Deep dive

Request and storage:

```text
POST /api/notifications
{ "requestId": "order-981-shipped", "userId": 42,
  "template": "order-shipped", "data": { "orderId": 981 } }
Reply: 202 Accepted
```

```sql
CREATE TABLE Notifications (
    Id        bigint IDENTITY PRIMARY KEY,
    RequestId varchar(100) NOT NULL,
    Channel   varchar(10) NOT NULL,
    UserId    int NOT NULL,
    Status    varchar(20) NOT NULL,   -- Pending, Sent, Failed
    Attempts  int NOT NULL DEFAULT 0,
    CONSTRAINT UQ_Request UNIQUE (RequestId, Channel)
);
```

The unique key stops the same request from creating two messages.

The sender interface and worker logic:

```csharp
public interface IChannelSender
{
    Task SendAsync(Notification n, CancellationToken ct);
}

public async Task HandleAsync(Notification n, CancellationToken ct)
{
    if (n.Status == "Sent") return;                    // repeat delivery
    if (!await _preferences.AllowsAsync(n.UserId, n.Channel, ct)) return;

    await _senders[n.Channel].SendAsync(n, ct);        // throws on failure
    n.Status = "Sent";
    await _db.SaveChangesAsync(ct);
}
```

A crash between send and save can still cause a second message. Pass the request id to the provider, if it supports that.

Retries: wait longer after each failure, for example 1, 5 and 30 minutes. After the last try, move the message to the dead-letter queue. Raise an alert.

### Rough numbers

Example numbers: 2 million notifications a day is about 23 a second. A sale can send 500,000 in ten minutes, about 830 a second. The queue absorbs that. The provider's rate limit then sets the send speed.

### Publishing to Azure Service Bus

```csharp
// Azure.Messaging.ServiceBus
var message = new ServiceBusMessage(JsonSerializer.Serialize(payload))
{
    MessageId = $"{requestId}:{channel}"   // used by duplicate detection, if enabled
};
await _sender.SendMessageAsync(message, ct);
```

Duplicate detection only covers a time window. Keep the database unique key too.

### Consuming safely

```csharp
_processor.ProcessMessageAsync += async args =>
{
    var n = args.Message.Body.ToObjectFromJson<NotificationMessage>();
    await _handler.HandleAsync(n, args.CancellationToken);
    await args.CompleteMessageAsync(args.Message);   // only after success
};
_processor.ProcessErrorAsync += args =>
{
    _logger.LogError(args.Exception, "Service Bus error");
    return Task.CompletedTask;
};
await _processor.StartProcessingAsync(ct);
```

If the handler throws, the message is delivered again. After the maximum delivery count, it goes to the **dead-letter queue**. To wait between tries, schedule a new copy for later.

### The outbox, so nothing is lost

The order service saves the order and an outbox row in one transaction. A worker reads unsent rows, publishes them and marks them sent. It may publish twice after a crash, so consumers must accept repeats.

### Preferences and quiet hours

```sql
CREATE TABLE Preferences (
    UserId   int NOT NULL,
    Category varchar(30) NOT NULL,   -- Security, Orders, Marketing
    Channel  varchar(10) NOT NULL,
    Enabled  bit NOT NULL,
    CONSTRAINT PK_Preferences PRIMARY KEY (UserId, Category, Channel)
);
```

Security messages ignore the opt-out. Marketing must respect it. For quiet hours, delay non-urgent messages to the morning.

### Templates

Store templates with a name, language, channel and version. Fill them in the worker. Encode user values in HTML email, so nobody can inject markup.

### Knowing what happened

Providers can report delivery later through a webhook. Update the status to Delivered or Bounced. Verify that the call really comes from the provider. Watch queue length, age of the oldest message and failure rate.

### From a .NET Framework 4.6.1 app

The old app need not send anything itself. It writes an outbox row in its own database transaction. A separate modern worker publishes and sends. This avoids new libraries inside the old app.

## What can fail

- **Provider is down:** retry with delays, or switch to a second provider.
- **Provider limit reached:** slow the workers to stay under it.
- **Bad address:** mark it failed and do not retry forever.
- **Duplicate events:** the unique key blocks them.
- **Message saved but not queued:** use an outbox and a job that sends pending rows.
- **Personal data in logs:** mask phone numbers and never log an OTP.

## Good vs average answer

| Average | Good |
|---|---|
| Calls the email API from the controller | Uses a queue and workers |
| One flow for all | Separates urgent and bulk |
| No preferences | Respects opt-out |
| "Retry until it works" | Limited retries and dead letters |

## Interview questions

### Q1. Why use a queue?

**Say this first:** The caller returns fast, spikes are absorbed and failed sends can retry.

<details>
<summary>Deeper answer</summary>

Without it, a slow provider holds web requests open. The queue also lets me add workers separately.

</details>

**Follow-ups:**
- Which Azure queue would you use and why?

### Q2. Can you guarantee a message is sent exactly once?

**Say this first:** Not fully. I aim for at-least-once delivery and make repeats harmless.

<details>
<summary>Deeper answer</summary>

A worker can crash after the provider accepts but before I record it. A provider-side request ID, when offered, closes most of that gap.

</details>

**Follow-ups:**
- Which message types must never repeat?

**Avoid saying:** "The queue guarantees exactly once."

### Q3. How do you stop a marketing blast from delaying OTPs?

**Say this first:** Separate queues and separate workers for urgent messages.

<details>
<summary>Deeper answer</summary>

Also keep separate provider limits if possible. An OTP should expire, so drop it if it waits too long.

</details>

**Follow-ups:**
- How would you set the message time to live?

### Q4. The email provider is down for an hour. What happens?

**Say this first:** Messages wait and retry with growing delays. A circuit breaker stops useless calls.

<details>
<summary>Deeper answer</summary>

A second provider behind the same interface can take over. Old failures sit in the dead-letter queue until someone replays them.

</details>

**Follow-ups:**
- Who replays them, and how?

### Q5. How do you add a new channel, such as WhatsApp?

**Say this first:** Add a sender that implements the interface, its queue and its templates.

<details>
<summary>Deeper answer</summary>

Register senders by channel name. Callers do not change. Check the provider's approval rules for templates first.

</details>

**Follow-ups:**
- Which design pattern is this?

### Q6. How do you handle a million recipients for one message?

**Say this first:** Store one campaign, then create work in batches in the background.

<details>
<summary>Deeper answer</summary>

Read users in pages by ID, publish a batch, and save the progress. A restart continues from the last page.

</details>

**Follow-ups:**
- How do you pause a campaign?

### Q7. A bug sends the same email to 50,000 users again. How do you limit the damage and prevent it?

**Say this first:** Pause the consumers at once, then clear or skip the queued repeats.

<details>
<summary>Deeper answer</summary>

Afterwards, add the unique request key if it was missing. Add a per-user cap, such as a few messages of one type per hour. A campaign should need a dry run and a size confirmation.

</details>

**Follow-ups:**
- Where would the pause switch live?

## Common mistakes

- Sending email inside the order request.
- Logging message bodies that hold codes.
- Retrying a permanently bad address for days.
- No alert on the dead-letter queue.

## Remember this

- Accept, save, queue, send.
- Separate queues per channel and priority.
- Stop duplicates with a unique request id.
- Retry with delays, then dead-letter.
- Respect user preferences and privacy.
