# Design ticket booking

> Type: D · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

Design booking for movie or event seats. Many people try for the same seats at once.

## Ask first

- Fixed seats, or only a count of tickets?
- How many users at the busiest moment?
- How long is a seat held during payment?
- How many seats can one person book?
- Can users cancel and get refunds?

## The key decision

One seat must never be sold to two people. The database decides this, not the app's memory or a cache.

Hold a seat with an expiry, using one conditional update. Confirm it only after payment.

## Big picture diagram

```mermaid
flowchart LR
    U[User] --> CDN[CDN]
    U --> W[Waiting room or rate limit]
    W --> API[Booking API]
    API --> DB[(SQL Server: seats)]
    API --> R[(Redis: seat map cache)]
    API --> PG[Payment gateway]
```

```mermaid
stateDiagram-v2
    [*] --> Available
    Available --> Held: user selects
    Held --> Booked: payment confirmed
    Held --> Available: timeout or failure
```

## Choices and trade-offs

- **Database hold or Redis hold:** the database is simple and exact. Redis is faster but needs care if it loses data.
- **Optimistic or locking:** a conditional update is optimistic and short. Long locks during payment block others.
- **Live seat map:** push changes with SignalR, or poll every few seconds. Polling is simpler.
- **Huge sale:** a waiting room lets users in slowly. It protects the database.

## Deep dive

```sql
CREATE TABLE ShowSeats (
    ShowId    int NOT NULL,
    SeatNo    varchar(5) NOT NULL,
    Status    varchar(10) NOT NULL DEFAULT 'Available',
    HeldBy    int NULL,
    HeldUntil datetime2 NULL,
    CONSTRAINT PK_ShowSeats PRIMARY KEY (ShowId, SeatNo)
);
```

Hold a seat in one statement.

```sql
UPDATE ShowSeats
SET Status = 'Held', HeldBy = @userId,
    HeldUntil = DATEADD(minute, 5, SYSUTCDATETIME())
WHERE ShowId = @showId AND SeatNo = @seatNo
  AND (Status = 'Available'
       OR (Status = 'Held' AND HeldUntil < SYSUTCDATETIME()));
-- @@ROWCOUNT = 1 means you got the seat.
```

Expired holds become free by this condition, so no job is needed for correctness. A job can still tidy the seat map.

When booking several seats, do all updates in one transaction. If one fails, roll back all. Update seats in seat number order to avoid deadlocks.

Confirm after the payment webhook.

```sql
UPDATE ShowSeats SET Status = 'Booked', HeldUntil = NULL
WHERE ShowId = @showId AND HeldBy = @userId AND Status = 'Held';
```

If this changes fewer rows than expected, the hold was lost. Refund the payment.

## What can fail

- **Payment arrives after the hold ends:** book only if the seats are still held by this user. Else refund.
- **Double click on pay:** use an idempotency key.
- **Redis seat map is old:** the database still decides. Show "seat just taken".
- **Bots:** limit holds per user and add a check.
- **Traffic spike:** cache show and movie pages at the CDN.

## Good vs average answer

| Average | Good |
|---|---|
| Reads status, then writes | One conditional update |
| Locks the seat during payment | Holds with an expiry |
| Trusts the cache | Lets the database decide |
| No late payment case | Refunds or rechecks |

## Remember this

- The database is the final judge.
- Hold, pay, confirm.
- Expiry frees abandoned seats.
- Lock order stops deadlocks.
- Plan for late and repeated payments.
