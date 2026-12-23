# Design a chat app

> Type: D · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

Design one-to-one and group chat with delivery status and history.

## Ask first

- One-to-one only, or groups too? How large?
- Do we need read receipts, typing and online status?
- Are files and images allowed?
- How long is history kept?
- Is end-to-end encryption needed?
- How many users are online at once?

## The key decision

Save each message first, then push it. A user who is offline gets it from history later.

Give each message a **sequence number** inside its conversation. Clients sort by it and spot gaps.

## Big picture diagram

```mermaid
flowchart LR
    A[Angular client A] -->|send| H[SignalR hub in ASP.NET Core]
    H --> DB[(SQL Server: messages)]
    H --> S[Azure SignalR Service]
    S --> B[Angular client B]
    H --> Q[[Queue]]
    Q --> P[Push notification for offline users]
```

## Choices and trade-offs

- **How to push:** WebSockets are two-way and efficient. SignalR picks WebSockets and falls back to other methods.
- **Many servers:** a user can be on another server. Use Azure SignalR Service or a Redis backplane.
- **Ordering:** time from clients is not reliable. The server assigns the number.
- **Database:** SQL Server works well at moderate size. Very large chat may partition by conversation.

## Deep dive

```sql
CREATE TABLE Messages (
    ConversationId bigint NOT NULL,
    Seq            bigint NOT NULL,
    SenderId       int NOT NULL,
    ClientId       uniqueidentifier NOT NULL,  -- made by the sender
    Body           nvarchar(4000) NOT NULL,
    SentAt         datetime2 NOT NULL DEFAULT SYSUTCDATETIME(),
    CONSTRAINT PK_Messages PRIMARY KEY (ConversationId, Seq),
    CONSTRAINT UQ_Client UNIQUE (ConversationId, ClientId)
);
```

`ClientId` lets the client resend safely after a lost reply.

```csharp
[Authorize]
public class ChatHub : Hub
{
    private readonly IChatService _chat;
    public ChatHub(IChatService chat) => _chat = chat;

    public async Task<long> Send(long conversationId, Guid clientId, string body)
    {
        var userId = Context.UserIdentifier!;
        // Checks membership, then saves and returns the message with Seq.
        var message = await _chat.SaveAsync(conversationId, clientId, userId, body);
        await Clients.Group($"c{conversationId}").SendAsync("message", message);
        return message.Seq; // the sender now shows one tick
    }
}
```

Never trust the sender id from the client. Take it from the signed-in user.

On reconnect, the client asks for messages after its last number.

```typescript
// @microsoft/signalr
this.connection.onreconnected(() => this.loadAfter(this.lastSeq));
```

The server also adds each new connection to its groups, because groups are lost on reconnect.

For read receipts, store the last read number per user per conversation. Do not store a flag per message.

### Scope and rough numbers

State your assumptions first. These are example numbers.

- 100,000 daily users, 20,000 online at once.
- Each user sends 40 messages a day. That is 4 million messages a day.
- 4,000,000 / 86,400 is about 46 messages a second on average. Plan for 5 times that at peak.
- At 500 bytes each, storage is about 2 GB a day, before indexes.

The writes are modest. The hard part is keeping 20,000 open connections and delivering in order.

### API and events

| Call | Purpose |
|---|---|
| `GET /api/conversations` | List with last message and unread count |
| `GET /api/conversations/{id}/messages?after=120` | Missed messages |
| `GET /api/conversations/{id}/messages?before=50` | Older history |
| Hub `Send` | Send one message |
| Hub event `message` | A new message arrives |
| Hub `MarkRead(id, seq)` | Update the read position |

### Giving out sequence numbers safely

```sql
-- Conversations keeps the last number used. One statement, so no two senders get the same.
DECLARE @out TABLE (Seq bigint);

SET XACT_ABORT ON;   -- a failed insert also undoes the number, so no gap appears

BEGIN TRAN;
UPDATE Conversations
SET LastSeq = LastSeq + 1
OUTPUT inserted.LastSeq INTO @out
WHERE Id = @conversationId;

INSERT INTO Messages (ConversationId, Seq, SenderId, ClientId, Body)
SELECT @conversationId, Seq, @senderId, @clientId, @body FROM @out;
COMMIT;
```

The row lock makes senders in one conversation queue up briefly. Different conversations do not wait for each other.

### Unread counts

Keep `LastReadSeq` per member. The unread count is `LastSeq - LastReadSeq`, with no counting of rows. Deleted messages make it slightly high, so say that.

### Scaling out connections

```csharp
// Azure SignalR Service holds the client connections for you.
builder.Services.AddSignalR().AddAzureSignalR();

// Or, self-hosted servers share messages through Redis.
builder.Services.AddSignalR().AddStackExchangeRedis(redisConnection);
```

With your own servers, you usually need sticky sessions. That means one client keeps reaching the same server.

### Signing in over WebSockets

Browsers cannot add headers to a WebSocket. The SignalR client sends the token in the `access_token` query value.

```csharp
builder.Services.Configure<JwtBearerOptions>(JwtBearerDefaults.AuthenticationScheme, o =>
{
    o.Events = new JwtBearerEvents
    {
        OnMessageReceived = context =>
        {
            var token = context.Request.Query["access_token"];
            if (!string.IsNullOrEmpty(token) &&
                context.HttpContext.Request.Path.StartsWithSegments("/hubs/chat"))
                context.Token = token;
            return Task.CompletedTask;
        }
    };
});
```

Check that your logs do not store query strings with tokens.

### The Angular side

```typescript
this.connection = new signalR.HubConnectionBuilder()
  .withUrl('/hubs/chat', { accessTokenFactory: () => this.auth.token() })
  .withAutomaticReconnect()
  .build();

this.connection.on('message', (m: Message) => this.addOnce(m));  // skip repeats by seq
await this.connection.start();
```

Show a message at once as "sending". Mark it sent when the server returns its number.

### Sending files and images

Do not send file bytes through the hub. The client uploads to Blob Storage with a short-lived link. Then it sends a message that holds only the file ID. The server checks that the sender owns that file.

### If the interviewer asks for .NET Framework 4.6.1

Use ASP.NET SignalR 2 with its own client library. It is not compatible with the ASP.NET Core SignalR client. Redis or Service Bus backplanes exist for scale-out.

## What can fail

- **Connection drops:** reconnect, then fetch missed messages.
- **Duplicate send:** the unique key on `ClientId` blocks it.
- **Group with many members:** push through a queue in batches.
- **Online status:** use heartbeats with an expiry. One user can have many devices.
- **Abuse:** limit message rate and size.
- **Unsafe text:** let Angular escape it. Do not insert it as raw HTML.

## Good vs average answer

| Average | Good |
|---|---|
| Pushes without saving | Saves first, then pushes |
| Sorts by client time | Server sequence numbers |
| One server in mind | Explains scale-out |
| No offline case | Fetches history and sends push |

## Interview questions

### Q1. How does a message reach the other person?

**Say this first:** The sender calls the server. The server saves it, gives it a number and pushes it to members who are online.

<details>
<summary>Deeper answer</summary>

Offline members load it later with "messages after my last number". For mobile, a push notification tells them to open the app.

</details>

**Follow-ups:**
- What if the push fails?

### Q2. Why WebSockets and not polling?

**Say this first:** Polling asks again and again, mostly for nothing. A WebSocket stays open and the server pushes.

<details>
<summary>Deeper answer</summary>

Long polling and server-sent events are fallbacks. Server-sent events go only from server to client. SignalR chooses the transport for you.

</details>

**Follow-ups:**
- What happens behind a strict proxy?

### Q3. How do you keep messages in order?

**Say this first:** The server assigns a sequence number per conversation. Clients sort by it.

<details>
<summary>Deeper answer</summary>

Device clocks differ, so client time is only for display. A gap in numbers tells the client to fetch the missing ones.

</details>

**Follow-ups:**
- Is global order needed?

**Avoid saying:** "I sort by the time on the phone."

### Q4. How do you avoid duplicate messages?

**Say this first:** The client makes a unique ID per message. A unique constraint rejects the second insert.

<details>
<summary>Deeper answer</summary>

On a duplicate, return the number already saved. Then a retry looks the same as success.

</details>

**Follow-ups:**
- Is this called idempotency?

### Q5. How would you handle a group of 5,000 members?

**Say this first:** Save one message, then fan out in batches through a queue. Do not write one row per member.

<details>
<summary>Deeper answer</summary>

Store read position per member, not per message. Turn off typing and read receipts for very large groups.

</details>

**Follow-ups:**
- What does fan-out mean?

### Q6. How do you show who is online?

**Say this first:** Count connections per user with an expiry, refreshed by heartbeats.

<details>
<summary>Deeper answer</summary>

Keep it in Redis, not in SQL. A user with two devices stays online until both are gone. Small delays are fine here.

</details>

**Follow-ups:**
- What if a server crashes without a disconnect event?

### Q7. When would you leave SQL Server?

**Say this first:** Only when measured write or storage load demands it. I would first partition and archive old messages.

<details>
<summary>Deeper answer</summary>

The access pattern is simple: by conversation and number. A key-value or wide-column store, such as Azure Cosmos DB, can suit very large scale. `ConversationId` is the natural partition key.

</details>

**Follow-ups:**
- What would you lose?

### Q8. A user has a phone and a laptop. How do both stay in step?

**Say this first:** Both get the push, and both fetch missed messages by sequence number.

<details>
<summary>Deeper answer</summary>

SignalR's `Clients.User` reaches every connection of one user. The read position is stored on the server, so reading on one device clears the badge on the other.

</details>

**Follow-ups:**
- How do you push the read update to the other device?

## Common mistakes

- Pushing before saving, so a crash loses the message.
- Keeping online users in a static dictionary with several servers.
- Trusting the sender ID or conversation ID without a membership check.
- Loading the whole history when a chat opens.

## Remember this

- Save, then push.
- The server numbers messages.
- Clients resend with the same id.
- Reconnect and fill the gap.
- Scale SignalR with a backplane or Azure SignalR.
