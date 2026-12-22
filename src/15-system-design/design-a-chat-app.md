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

## Remember this

- Save, then push.
- The server numbers messages.
- Clients resend with the same id.
- Reconnect and fill the gap.
- Scale SignalR with a backplane or Azure SignalR.
