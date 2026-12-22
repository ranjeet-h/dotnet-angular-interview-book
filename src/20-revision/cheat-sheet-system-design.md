# Cheat sheet: system design

> Type: Guide · Checked on: 2026-12-22

## Steps in the round

1. Ask what the system must do. Agree on what is left out.
2. Ask about users, traffic, data size and speed.
3. Draw the main parts and the data flow.
4. Design the APIs and the tables.
5. Go deep on one or two hard parts.
6. Talk about failures, security and monitoring.

See [how to run a design round](../15-system-design/how-to-run-a-design-round.md).

## Quick numbers

- One day has 86,400 seconds. Round it to 100,000.
- 1 million requests a day is about 12 each second.
- Plan for peaks of several times the average.

## Building blocks

| Part | Why you add it |
| --- | --- |
| Load balancer | Spread traffic and skip dead servers |
| CDN | Serve static files near the user |
| Cache | Fewer database reads |
| Queue | Do slow work later and absorb spikes |
| Read replica | More read capacity |
| Sharding | More write capacity and storage |

## Trade-offs

- CAP: when the network splits, pick consistency or availability.
- Replicas can lag, so a user may read old data.
- Caches go stale. Set an expiry and remove entries on writes.
- Sharding makes joins and transactions across shards hard.

## Reliability

- Make retried requests safe with an idempotency key.
- Retry with a delay that grows. Set a timeout on every call.
- A circuit breaker stops calls to a failing service.
- Use the outbox pattern to save data and publish a message together.
- Send failed messages to a dead-letter queue.

## Rate limiting

| Method | Idea |
| --- | --- |
| Fixed window | Count per time block. Bursts can happen at the edges. |
| Sliding window | Count over the last period. Smoother. |
| Token bucket | Tokens refill at a steady rate. Allows short bursts. |

## Say this to close

Name the weak point of your design and how you would fix it next.
