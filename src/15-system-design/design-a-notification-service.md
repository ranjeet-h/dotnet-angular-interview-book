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

## Remember this

- Accept, save, queue, send.
- Separate queues per channel and priority.
- Stop duplicates with a unique request id.
- Retry with delays, then dead-letter.
- Respect user preferences and privacy.
