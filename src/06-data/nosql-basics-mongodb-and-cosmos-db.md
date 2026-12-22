# NoSQL basics: MongoDB and Cosmos DB

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A product catalog has phones, shirts and books. Phones have RAM and screen size. Shirts have size and fabric. Books have author and pages. In SQL Server, you end up with a table with 80 mostly empty columns, or many small tables and heavy joins.

Another app must serve users in India, Europe and the US with very low delay. One SQL Server in Pune is too far for some of them. NoSQL databases like MongoDB and Azure Cosmos DB were built for cases like these. Since you work on Azure, interviewers expect you to know Cosmos DB at least at a basic level.

## The idea in plain words

Think of a dabbawala's tiffin box. Each box holds a person's whole lunch: roti, sabzi, dal and rice, together in one box. Nobody stores all rotis in one room and all dals in another, then joins them at lunch time. You pick up one box, and you have everything.

- A **document** is one tiffin box. It holds a whole order, with its lines and address, as one JSON object.
- A **collection** (MongoDB) or **container** (Cosmos DB) is the rack of boxes.
- The **partition key** is the delivery area written on the box. It decides which route, or which server, carries it.

**NoSQL** means "not only SQL". It is a group of databases that do not store data in fixed tables with joins. A **document database** stores each record as a JSON-like document. Each document can have different fields.

## How it works

There are four main types of NoSQL database:

| Type | Stores data as | Examples | Good for |
| --- | --- | --- | --- |
| Document | JSON documents | MongoDB, Cosmos DB for NoSQL | Catalogs, profiles, orders read as one unit |
| Key-value | A key and a value | Redis, Azure Table storage | Cache, sessions, fast lookups |
| Wide-column | Rows with flexible columns, spread by key | Cassandra, Cosmos DB for Apache Cassandra | Huge write volumes, time series |
| Graph | Nodes and edges | Neo4j, Cosmos DB for Apache Gremlin | Friends, recommendations, fraud links |

**MongoDB** in steps:

1. You store documents in **collections**. MongoDB stores them as **BSON**, a binary form of JSON with more types, like dates.
2. Each document has an `_id` field. By default it is an **ObjectId**, a 12-byte value that MongoDB creates.
3. You add **indexes** on fields you filter or sort by. Without an index, a query scans the whole collection.
4. For high availability you run a **replica set**: one primary takes writes, and secondaries copy it. If the primary fails, a secondary becomes primary.
5. For very large data you use **sharding**. The **shard key** splits documents across many servers.

**Azure Cosmos DB** in steps:

1. Cosmos DB is Azure's fully managed NoSQL service. It offers several APIs. The main one is **API for NoSQL**, which stores JSON and lets you query it with a SQL-like language. Others are for MongoDB, Apache Cassandra, Apache Gremlin and Table.
2. You create an **account**, a **database** and **containers**. Each item needs an `id` and a **partition key** value.
3. Cosmos DB groups items with the same partition key value into a **logical partition**. It places logical partitions on **physical partitions**, which are the real servers. A logical partition can hold up to 20 GB.
4. You pay in **Request Units (RU)**. One RU is about the cost of reading one 1 KB item by its `id` and partition key. Writes and queries cost more.
5. Throughput is either **provisioned** (RU per second, fixed or autoscale) or **serverless** (pay per request).
6. By default, Cosmos DB indexes every property. You can change the indexing policy to save RUs on writes.
7. You can add Azure regions with one click. Cosmos DB copies the data. You pick a **consistency level** that decides how fresh reads are.

```mermaid
flowchart LR
    App[.NET API] -->|id + partition key| C[Container: orders<br/>partition key: /customerId]
    C --> L1[Logical partition: customerId = C1]
    C --> L2[Logical partition: customerId = C2]
    C --> L3[Logical partition: customerId = C3]
    L1 --> P1[(Physical partition 1)]
    L2 --> P1
    L3 --> P2[(Physical partition 2)]
```

A query that gives the partition key goes to one partition. A query without it must ask every partition. That is a **cross-partition query**, and it costs more RUs.

## Code you would write at work

**One order as a document.** Lines and address live inside the order, so one read gets everything:

```json
{
  "id": "ord-1001",
  "customerId": "cust-42",
  "status": "Open",
  "createdAt": "2026-12-01T10:15:00Z",
  "shippingAddress": { "city": "Pune", "pin": "411001" },
  "lines": [
    { "sku": "PHN-01", "qty": 1, "price": 18999 },
    { "sku": "CASE-07", "qty": 2, "price": 499 }
  ]
}
```

**MongoDB with the official C# driver** (package `MongoDB.Driver`):

```csharp
var client = new MongoClient(connectionString);        // thread-safe: create once, register as singleton
var orders = client.GetDatabase("shop").GetCollection<OrderDoc>("orders");

await orders.InsertOneAsync(order);

var filter = Builders<OrderDoc>.Filter.Eq(o => o.CustomerId, customerId);
var recent = await orders.Find(filter)
    .SortByDescending(o => o.CreatedAt)
    .Limit(10)
    .ToListAsync();

// Create the index once, for example at startup, so the query above does not scan everything
await orders.Indexes.CreateOneAsync(new CreateIndexModel<OrderDoc>(
    Builders<OrderDoc>.IndexKeys.Ascending(o => o.CustomerId).Descending(o => o.CreatedAt)));
```

**Cosmos DB with SDK v3** (package `Microsoft.Azure.Cosmos`):

```csharp
// Singleton for the whole app. Entra ID sign-in is safer than an account key.
var client = new CosmosClient(endpoint, new DefaultAzureCredential());
Container container = client.GetContainer("shop", "orders"); // partition key path: /customerId

await container.CreateItemAsync(order, new PartitionKey(order.CustomerId));

// Point read: id + partition key. The cheapest way to read one item.
ItemResponse<Order> res = await container.ReadItemAsync<Order>("ord-1001", new PartitionKey("cust-42"));
_logger.LogInformation("Read cost {RU} RU", res.RequestCharge);

// Query inside one partition, with parameters (never string concatenation)
var query = new QueryDefinition("SELECT * FROM c WHERE c.customerId = @cid AND c.status = @status")
    .WithParameter("@cid", "cust-42")
    .WithParameter("@status", "Open");
using FeedIterator<Order> it = container.GetItemQueryIterator<Order>(query,
    requestOptions: new QueryRequestOptions { PartitionKey = new PartitionKey("cust-42") });
while (it.HasMoreResults)
    foreach (var o in await it.ReadNextAsync()) results.Add(o);
```

The JSON must have a lowercase `id` property. With the default serializer, map it with `[JsonProperty("id")]`, or set camelCase in the client options.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | Use the MongoDB C# driver, or the Cosmos DB SDK. Cosmos SDK v3 targets .NET Standard 2.0. Microsoft recommends .NET Framework 4.7.2 or later for .NET Standard 2.0 libraries. | "On our 4.6.1 app we would first move to 4.8 before adding a .NET Standard SDK." |
| Cosmos DB SDK v2 to v3 | The old package `Microsoft.Azure.DocumentDB` (v2) is retired. Use `Microsoft.Azure.Cosmos` (v3). | "We use SDK v3 with one CosmosClient per app." |
| Cosmos DB naming | It started as Azure DocumentDB and became Cosmos DB in 2017. The "SQL API" is now called "API for NoSQL". | "Core SQL API and API for NoSQL are the same thing." |
| EF Core 3.0 to 10 and later | `Microsoft.EntityFrameworkCore.Cosmos` lets you use `DbContext` with Cosmos DB. EF Core 9 changed this provider a lot. Check the docs for your version. MongoDB also publishes an EF Core provider. | "EF Core works with Cosmos, but for heavy use we prefer the SDK, because we control RUs and partition keys." |
| MongoDB 4.0 and 4.2 | 4.0 added multi-document ACID transactions on replica sets. 4.2 extended them to sharded clusters. | "MongoDB has had transactions since 4.0, but good document design makes them rare." |
| MongoDB on Azure | MongoDB Atlas runs on Azure. Cosmos DB for MongoDB lets MongoDB drivers talk to Cosmos DB. | "If the team knows MongoDB, we can stay with MongoDB drivers and still use Azure." |

## Interview questions

### Q1. What is NoSQL, and what types of NoSQL databases are there?

**Say this first:** NoSQL databases store data without fixed tables and joins. The four main types are document, key-value, wide-column and graph. They trade some SQL features, like joins and a strict schema, for easy scaling and flexible data.

<details>
<summary>Deeper answer</summary>

- **Document:** MongoDB, Cosmos DB for NoSQL. JSON documents.
- **Key-value:** Redis, Azure Table storage. Fast lookup by key.
- **Wide-column:** Cassandra. Very high write volume.
- **Graph:** Neo4j, Cosmos DB for Gremlin. Relationships are first-class.

Most NoSQL systems scale out. They spread data across many servers by a key. A classic SQL Server setup scales up, with a bigger server.

</details>

**Follow-ups:**
- What does "schema-less" really mean? (The database does not force a schema. Your code still expects one.)
- Is Redis a NoSQL database? (Yes, a key-value store.)

**Avoid saying:** "NoSQL means you cannot use SQL." Cosmos DB has a SQL-like query language, and the name means "not only SQL".

### Q2. When would you embed data in a document, and when would you reference another document?

**Say this first:** I embed data that belongs to the parent and is read with it, like order lines inside an order. I reference data that is shared, changes on its own, or grows without limit, like the customer profile or product details.

<details>
<summary>Deeper answer</summary>

Embed when:

- The child has no life of its own (order lines, address on an order).
- You always read them together.
- The list is small and bounded.

Reference when:

- Many parents share it (a product used in thousands of orders).
- It changes often, and copying it into many documents would be painful.
- It can grow without limit (all comments on a popular post).

Documents have size limits: 16 MB in MongoDB, 2 MB per item in Cosmos DB. An array that grows forever will hit them.

Sometimes you copy a little data on purpose, like the product name and price into the order line. That is **denormalization**. Here it is correct, because the order must keep the price at the time of sale.

</details>

**Follow-ups:**
- How do you join in MongoDB? (`$lookup` in the aggregation pipeline, but design to avoid it.)
- How do you keep copied data in sync? (Change feed, or a background job.)

**Avoid saying:** "Embed everything in one document." Unbounded arrays break size limits and make writes slow.

### Q3. What is a partition key in Cosmos DB, and how do you choose one?

**Say this first:** The partition key is a property that Cosmos DB uses to spread items across servers. Items with the same value live together in one logical partition. A good key has many distinct values, spreads reads and writes evenly, and appears in most of your queries.

<details>
<summary>Deeper answer</summary>

Good and bad examples for an orders container:

- `/customerId`: good. Many customers. "My orders" queries give the key.
- `/status`: bad. Few values, like Open and Closed. All open orders land on one hot partition.
- `/createdDate`: bad for writes. Every new order goes to today's partition.

Rules to remember:

- You cannot change the partition key of a container after you create it. You must copy the data to a new container.
- A logical partition can hold up to 20 GB.
- Transactions work only inside one logical partition.
- If one key gets most of the traffic, that is a **hot partition**. It hits its RU limit while others sit idle.

</details>

**Follow-ups:**
- What is a synthetic partition key? (Two fields joined, like `customerId-yyyyMM`.)
- What is hierarchical partitioning? (Up to three key levels. Check the docs for current limits.)

**Avoid saying:** "Use the id as the partition key always." It spreads data well, but then every query except a point read crosses partitions.

### Q4. What are Request Units in Cosmos DB?

**Say this first:** A Request Unit, or RU, is how Cosmos DB measures and charges for work. It combines CPU, memory and IO into one number. Reading a 1 KB item by id and partition key costs about 1 RU. Writes, bigger items and queries cost more.

<details>
<summary>Deeper answer</summary>

You buy throughput in RU per second:

- **Provisioned manual:** a fixed RU/s. Cheapest for steady load.
- **Provisioned autoscale:** Cosmos DB scales between 10 percent and 100 percent of a max you set.
- **Serverless:** pay per RU used. Good for dev, test and spiky low traffic.

If you use more RU/s than you have, Cosmos DB returns **HTTP 429 Too Many Requests**. The SDK retries for you a few times. Every response tells you its cost in `RequestCharge`. Log it, so you can find expensive queries.

Ways to lower RUs:

- Use point reads instead of queries.
- Give the partition key in every query you can.
- Keep documents small.
- Skip fields you never filter on in the indexing policy.

</details>

**Follow-ups:**
- What does a 429 mean, and how do you handle it?
- How would you estimate RUs for a new app? (Use the Azure capacity planner, then measure.)

**Avoid saying:** "RU is the number of requests." One request can cost many RUs.

### Q5. What are the consistency levels in Cosmos DB?

**Say this first:** There are five: Strong, Bounded staleness, Session, Consistent prefix and Eventual. Strong always gives the latest write. Eventual is fastest but may give old data for a short time. Session is the default and the usual choice: a user always sees their own writes.

<details>
<summary>Deeper answer</summary>

From strongest to weakest:

1. **Strong:** every read sees the latest committed write. Highest delay and cost.
2. **Bounded staleness:** reads can lag behind writes by at most a set time or number of versions.
3. **Session:** inside one session, you read your own writes in order. Others may see them a little later.
4. **Consistent prefix:** you never see writes out of order, but you may see old data.
5. **Eventual:** no order promise. All replicas agree in the end.

This links to the **CAP theorem**. When the network between regions breaks, a system must choose between consistency and availability. Cosmos DB lets you choose your trade-off with these levels.

</details>

**Follow-ups:**
- Which level would you pick for a shopping cart? (Session.)
- What is the CAP theorem?

**Avoid saying:** "NoSQL is always eventually consistent." Cosmos DB offers strong consistency, and MongoDB reads from the primary are consistent.

### Q6. Do MongoDB and Cosmos DB support transactions?

**Say this first:** Yes, with limits. MongoDB has multi-document ACID transactions since version 4.0. Cosmos DB supports transactions inside one logical partition, using a transactional batch or a stored procedure. A single document write is always atomic in both.

<details>
<summary>Deeper answer</summary>

Good document design reduces the need for transactions. If an order and its lines are one document, saving the order is one atomic write.

Cosmos DB transactional batch:

```csharp
TransactionalBatchResponse r = await container
    .CreateTransactionalBatch(new PartitionKey("cust-42"))
    .CreateItem(order)
    .ReplaceItem(cart.Id, cart)            // same partition key, so both or neither
    .ExecuteAsync();
if (!r.IsSuccessStatusCode) { /* nothing was saved */ }
```

For optimistic concurrency, Cosmos DB gives each item an `_etag`. Pass it with `IfMatchEtag` in `ItemRequestOptions`. A changed item returns **412 Precondition Failed**.

</details>

**Follow-ups:**
- How do you update data in two partitions safely? (Change feed or a saga, with retries.)
- What is the `_etag` field?

**Avoid saying:** "NoSQL has no transactions at all." That was true for some old systems, not for these two.

### Q7. How is MongoDB different from Cosmos DB?

**Say this first:** MongoDB is a database product that you can run yourself or use as MongoDB Atlas. Cosmos DB is a fully managed Azure service with several APIs, including one that speaks the MongoDB protocol. Cosmos DB adds RU billing, easy global copies and five consistency levels.

<details>
<summary>Deeper answer</summary>

| | MongoDB | Azure Cosmos DB for NoSQL |
| --- | --- | --- |
| Who runs it | You, or MongoDB Atlas (also on Azure) | Microsoft, fully managed |
| Query | MongoDB query language, aggregation pipeline | SQL-like queries over JSON |
| Scale-out key | Shard key | Partition key |
| Billing | Servers or Atlas tier | RU/s or serverless |
| Global copies | Replica sets across regions | Add regions in the portal |

If a team already has MongoDB code, **Cosmos DB for MongoDB** lets them keep their drivers. Check feature support for the server version you need, because not every MongoDB feature is the same.

</details>

**Follow-ups:**
- Why would a team on Azure still choose MongoDB Atlas?
- What is the change feed in Cosmos DB? (An ordered list of changes you can read, like a trigger outside the database.)

**Avoid saying:** "Cosmos DB is Microsoft's MongoDB." It is a different engine with a MongoDB-compatible API.

### Q8. How do you model and query data differently in Cosmos DB compared with SQL Server?

**Say this first:** In SQL Server I design tables first and write any query later with joins. In Cosmos DB I start from the queries. I shape documents and choose the partition key so each common query reads one partition, and ideally one document.

<details>
<summary>Deeper answer</summary>

Steps I follow for Cosmos DB:

1. List the main reads and writes, with how often each happens.
2. Group data that is read together into one document.
3. Choose the partition key from the most common filter.
4. Copy small pieces of data where a read would need a join.
5. Use the change feed to update copies and build read models.

There are no joins across documents in Cosmos DB for NoSQL. `JOIN` in its SQL works only inside one document, over its arrays.

</details>

**Follow-ups:**
- How would you show "all orders of all customers today" for an admin? (A separate container or view, filled by the change feed.)
- How do you do paging? (Continuation tokens from the SDK.)

**Avoid saying:** "We copy the SQL tables one-to-one into containers." That gives you joins you cannot run and a big RU bill.

## Mistakes in real projects

1. **A bad partition key.** A container keyed on `/status` or `/country` gets a hot partition and 429 errors. Fix: pick a key with many values that matches common queries. Plan it before you load data.
2. **Creating a new `CosmosClient` or `MongoClient` per request.** Connections pile up and calls slow down. Fix: one client per app, registered as a singleton.
3. **Cross-partition queries on the hot path.** Each call asks every partition and uses many RUs. Fix: pass the partition key, or keep a second container shaped for that query.
4. **Unbounded arrays inside a document.** A post with every comment inside it grows past the size limit. Fix: store comments as their own documents, with the post id as the partition key.
5. **Treating NoSQL as schema-free.** Old and new documents have different fields, and code breaks. Fix: add a `schemaVersion` field and handle old shapes, or migrate them.

## Compare with

| | SQL Server | MongoDB | Cosmos DB for NoSQL |
| --- | --- | --- | --- |
| Data shape | Tables, fixed columns | Documents (BSON) | Documents (JSON) |
| Joins | Yes, any table | `$lookup`, limited | Only inside one document |
| Schema | Enforced | Optional validation | Not enforced |
| Transactions | Full ACID | Multi-document since 4.0 | Inside one logical partition |
| Scale-out | Mostly scale up; read replicas | Sharding | Automatic partitions |
| On Azure | Azure SQL Database, Managed Instance | MongoDB Atlas, Cosmos DB for MongoDB | Native Azure service |

See also: [SQL vs NoSQL: how to choose](sql-vs-nosql-how-to-choose.md) and [Redis as a cache and data store](redis-as-a-cache-and-data-store.md).

## Where I used this

- Has your team used Cosmos DB or MongoDB? For which data, and why not SQL Server?
- If you had to move your product catalog to Cosmos DB, what would the partition key be?
- Have you seen 429 errors or a large Cosmos DB bill? What caused it?
- Which data in your current app is read as one unit and could be a document?

## Remember this

- NoSQL types: document, key-value, wide-column, graph.
- Embed what is read together and bounded. Reference what is shared or grows forever.
- Cosmos DB: partition key decides scale and cost. You cannot change it later.
- RU = cost of work. A 1 KB point read is about 1 RU. Too many RUs gives 429.
- Five consistency levels. Session is the default and usual choice.
