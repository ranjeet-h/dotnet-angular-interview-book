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
    HoldId    uniqueidentifier NULL,   -- one value for all seats of one attempt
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
WHERE ShowId = @showId AND HeldBy = @userId AND Status = 'Held'
  AND HeldUntil >= SYSUTCDATETIME();
```

If this changes fewer rows than expected, the hold was lost. Refund the payment.

### Rough numbers

Example numbers: a show has 300 seats. A popular release may bring 50,000 users in one minute. Only 300 can win. So cheap reads and a controlled entry matter more than storage.

### API

| Call | Purpose |
|---|---|
| `GET /api/shows/{id}/seats` | Seat map |
| `POST /api/shows/{id}/holds` | Hold chosen seats, return hold ID and expiry |
| `POST /api/holds/{id}/payment` | Start payment |
| `POST /api/payments/webhook` | Confirm booking |

### Holding several seats as all or nothing

```csharp
await using var tx = await db.Database.BeginTransactionAsync(ct);
foreach (var seat in seats.OrderBy(s => s))           // same order for everyone
{
    var rows = await db.Database.ExecuteSqlInterpolatedAsync($@"
        UPDATE ShowSeats
        SET Status = 'Held', HeldBy = {userId}, HoldId = {holdId},
            HeldUntil = DATEADD(minute, 5, SYSUTCDATETIME())
        WHERE ShowId = {showId} AND SeatNo = {seat}
          AND (Status = 'Available'
               OR (Status = 'Held' AND HeldUntil < SYSUTCDATETIME()))", ct);
    if (rows == 0) return Results.Conflict("Seat just taken");   // rollback on dispose
}
await tx.CommitAsync(ct);
return Results.Ok(new { holdId });
```

`HoldId` ties seats to one attempt, so a later hold by the same user is not mixed up.

### Confirming

```sql
UPDATE ShowSeats SET Status = 'Booked', HeldUntil = NULL
WHERE HoldId = @holdId AND Status = 'Held' AND HeldUntil >= SYSUTCDATETIME();
-- Compare @@ROWCOUNT with the number of seats in the hold.
```

If the count is short, roll back and refund. A grace time for slow payments is a business choice.

### Count-based tickets

For general admission there are no seat numbers.

```sql
UPDATE Events SET Sold = Sold + @qty
WHERE Id = @eventId AND Sold + @qty <= Capacity;
```

### Live seat map

```typescript
// Poll every 5 seconds, and stop when the component is destroyed.
timer(0, 5000).pipe(
  switchMap(() => this.api.seats(this.showId)),
  takeUntilDestroyed(this.destroyRef),
).subscribe(seats => this.seats.set(seats));
```

SignalR gives faster updates. Either way the map can be old, so handle "seat just taken".

### Waiting room

Give each user a place in a queue. Let a fixed number in per second with a signed, short-lived token. The booking API accepts only calls with that token.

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

## Interview questions

### Q1. How do you stop double booking?

**Say this first:** A conditional update on the seat row. Only one request can change it from Available.

<details>
<summary>Deeper answer</summary>

The primary key gives one row per seat per show. Checking first and updating later has a race.

</details>

**Follow-ups:**
- Would a C# `lock` be enough?

**Avoid saying:** "I use `lock`, so it is safe." It does not work across servers.

### Q2. How does a seat hold expire?

**Say this first:** Store `HeldUntil` and treat an old hold as free in the query.

<details>
<summary>Deeper answer</summary>

This needs no job to be correct. Use the database clock, so servers cannot disagree.

</details>

**Follow-ups:**
- What does the user see?

### Q3. Optimistic or pessimistic locking?

**Say this first:** Optimistic here. The condition in the update is the check, and no lock is held during payment.

<details>
<summary>Deeper answer</summary>

Pessimistic locking locks rows for others while you work. Holding it for minutes would block the system and risk timeouts.

</details>

**Follow-ups:**
- What is `rowversion`?

### Q4. Payment arrives after the hold expired. What do you do?

**Say this first:** Book only if the seats are still free for this hold. Otherwise refund.

<details>
<summary>Deeper answer</summary>

Set the gateway's payment time limit shorter than the hold. Then this case is rare.

</details>

**Follow-ups:**
- What if the refund fails?

### Q5. Would you use Redis for holds?

**Say this first:** Only if the database cannot take the load. The database stays the final truth.

<details>
<summary>Deeper answer</summary>

Redis can set a key only if absent, with an expiry. Data can be lost on failover, so the booking step must still check SQL.

</details>

**Follow-ups:**
- How do you hold several seats at once in Redis?

### Q6. How do you handle 50,000 users at once?

**Say this first:** Cache the pages, add a waiting room and rate limit, and keep transactions short.

<details>
<summary>Deeper answer</summary>

Autoscale reacts too slowly for a sharp spike. Scale up before the sale starts.

</details>

**Follow-ups:**
- How do you test this before the day?

### Q7. Two users each select seats A1 and A2 in opposite order. What can go wrong?

**Say this first:** A deadlock, if each transaction updates in click order.

<details>
<summary>Deeper answer</summary>

Sort the seat numbers before updating, so both lock A1 first. The loser then gets "seat just taken". If SQL Server still reports error 1205, retry the whole hold once.

</details>

**Follow-ups:**
- Why must the retry be the whole transaction?

## Common mistakes

- Holding a database transaction open while the user pays.
- Marking a seat booked from the browser's success page.
- Updating seats in the order the user clicked, which can deadlock.
- No limit on holds, so bots can lock the whole hall.

## Remember this

- The database is the final judge.
- Hold, pay, confirm.
- Expiry frees abandoned seats.
- Lock order stops deadlocks.
- Plan for late and repeated payments.
