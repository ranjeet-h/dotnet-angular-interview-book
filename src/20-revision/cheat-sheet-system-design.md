# Cheat sheet: system design

> Type: Guide · Checked on: 2026-12-22

## Steps in the round

1. Ask what the system must do. Agree on what is left out.
2. Ask about users, traffic, data size and speed.
3. Draw the main parts and the data flow.
4. Design the APIs and the tables.
5. Go deep on one or two hard parts.
6. Talk about failures, security and monitoring.

## Size the data first

| Thing | Rough guess |
| --- | --- |
| 1 KB record, 1 million a day | About 1 GB a day |
| One year of that | About 365 GB |
| 1,000 requests a second | About 86 million a day |

Say your assumption aloud, then round.

## Azure choices

| Need | Service |
| --- | --- |
| Web API | App Service or Container Apps |
| Queue | Service Bus or Storage Queues |
| Events to many readers | Event Grid or Service Bus topics |
| Files | Blob Storage |
| Cache | Azure Cache for Redis or Azure Managed Redis |
| Secrets | Key Vault |
| Monitoring | Application Insights |
| API gateway | API Management |

## Cache patterns

| Pattern | How |
| --- | --- |
| Cache aside | Read cache, on a miss read the database and fill it |
| Write through | Write to cache and database together |

Plan for a stampede: many requests miss at once after expiry. A lock or a staggered expiry helps.

## API design

- Page large lists.
- Return `202 Accepted` for long work, with a status URL.
- Version the API before you break it.
- Use idempotency keys for payments and orders.

## Data design

- Index for the real queries.
- Archive old rows.
- Keep audit fields: who and when.
- Use `rowversion` to detect lost updates.

## Watch and protect

- Logs, metrics, traces and alerts.
- Authentication, authorization and input checks.
- Encryption in transit and at rest.
- Backups, and a tested restore.

## Ten-second answers

| Question | Answer |
| --- | --- |
| Vertical or horizontal scaling? | Bigger server, or more servers. |
| Stateless service? | It keeps no user data in memory between calls. |
| Queue or direct call? | Queue when the caller need not wait. |
| Exactly once delivery? | Hard. Plan for repeats and make work idempotent. |
| Strong or eventual consistency? | Read the newest now, or soon. |
| Where to put a cache? | Near the slow, often read data. |
| Single point of failure? | One part whose loss stops the system. Add a copy. |
| Sharding key? | Spread load evenly and match common queries. |
| Health check? | A probe that removes a bad server from traffic. |
| Blue-green release? | Two copies, switch traffic, switch back if needed. |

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
