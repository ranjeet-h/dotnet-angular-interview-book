# SQL vs NoSQL: how to choose

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

In a design round, the interviewer asks you to design the backend for a food delivery app, and to pick a database. Many candidates say "MongoDB, because NoSQL scales better." The interviewer then asks about payments, refunds and reports, and the answer falls apart.

Choosing a database is one of the costliest decisions in a project. Changing it later means rewriting data access and moving all the data. Interviewers want to hear a reasoned choice based on the data and the queries, not on fashion.

## The idea in plain words

Think of two ways to keep records.

A **bank ledger** has fixed columns: date, account, debit, credit, balance. Every entry is checked against others. Money cannot vanish between two accounts. You can ask any question of it later, like "all debits above 10,000 in March". That is a **SQL (relational) database**.

A **courier company's parcel folders** work differently. Each folder holds everything about one parcel: sender, receiver, route and scans. Folders sit in the branch that handles them, so more branches can handle more parcels. You find a folder fast by its tracking number. But asking "all parcels across India that weighed over 2 kg" means opening every folder in every branch. That is a **NoSQL document database**.

- **SQL database:** data in tables with a fixed schema, linked by keys, queried with joins, with strong ACID transactions. Examples: SQL Server, Azure SQL, PostgreSQL, MySQL.
- **NoSQL database:** data as documents, key-value pairs, wide columns or graphs. Usually a flexible schema, built to spread across many servers by a key. Examples: Cosmos DB, MongoDB, Redis, Cassandra.

## How it works

Ask these questions in order. Most choices become clear by question 4.

1. **What does the data look like?** Many linked entities, like customers, orders, payments and invoices, fit tables. Self-contained records with varied fields, like a product catalog or user settings, fit documents.
2. **How strict must correctness be?** Money, stock and bookings need ACID transactions across many rows. **ACID** has four parts. Atomic: all or nothing. Consistent: the rules always hold. Isolated: transactions do not see each other's half-done work. Durable: saved data survives a crash. SQL databases give this everywhere. Document databases give it within limits, like one document or one partition.
3. **Do you know all the queries up front?** If the business will ask new questions and reports every month, SQL is safer. Joins let you ask anything. NoSQL works best when the access patterns are known and few, because you shape the data for them.
4. **How big and how global is the load?** One SQL Server or Azure SQL database handles a lot more than most apps need. If you need huge write volumes, or low delay in many regions at once, NoSQL that spreads data by a key helps.
5. **What does the team know, and what will it cost?** A team of SQL Server experts will build a better system on SQL Server than on a database they learn on the job.

Two terms come up in this discussion:

- **BASE** is the style of many NoSQL systems. It stands for basic availability, soft state and eventual consistency. Copies of the data agree in the end, not at every moment.
- **CAP theorem:** when the network between servers breaks (a partition), a distributed system must choose consistency or availability. It cannot fully keep both during the break.

```mermaid
flowchart TD
    A[New data store needed] --> B{Money, stock or bookings?<br/>Multi-row transactions?}
    B -->|Yes| SQL[SQL Server / Azure SQL]
    B -->|No| C{Many ad hoc queries,<br/>reports, joins?}
    C -->|Yes| SQL
    C -->|No| D{Self-contained records,<br/>varied fields, known access by key?}
    D -->|Yes| E{Huge scale or many regions?}
    E -->|Yes| COS[Cosmos DB]
    E -->|No| F[SQL Server with a JSON column, or Cosmos DB]
    D -->|Temporary, very fast data| R[Redis]
```

Most real systems use more than one store. This is called **polyglot persistence**. For example: SQL Server for orders and payments, Cosmos DB for the product catalog, Redis for cache and sessions, and Azure Blob Storage for images.

## Code you would write at work

**The same order, two ways.** First as SQL Server tables:

```sql
CREATE TABLE dbo.Orders (
    Id INT IDENTITY(1,1) PRIMARY KEY,
    CustomerId INT NOT NULL REFERENCES dbo.Customers(Id), -- the database enforces the link
    CreatedAt DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    Status TINYINT NOT NULL
);
CREATE TABLE dbo.OrderLines (
    OrderId INT NOT NULL REFERENCES dbo.Orders(Id),
    LineNumber INT NOT NULL,           -- LineNo is a reserved word in T-SQL
    ProductId INT NOT NULL REFERENCES dbo.Products(Id),
    Qty INT NOT NULL CHECK (Qty > 0),
    Price DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (OrderId, LineNumber)
);
```

Then as one document in Cosmos DB, with partition key `/customerId`:

```json
{
  "id": "ord-1001",
  "customerId": "cust-42",
  "status": "Placed",
  "lines": [
    { "productId": "p-7", "name": "Steel tiffin box", "qty": 2, "price": 349 }
  ]
}
```

The document reads in one call, with no join. But nothing stops a line from pointing to a product that does not exist. Your code must check that.

**SQL Server can hold flexible fields too.** A JSON column is often enough for "products have different attributes":

```sql
-- SQL Server 2016 and later
ALTER TABLE dbo.Products ADD Attributes NVARCHAR(MAX) NULL
    CONSTRAINT CK_Products_Attributes CHECK (ISJSON(Attributes) = 1);
GO   -- new columns are visible only to the next batch

-- Index one JSON field through a computed column, so this filter can seek
ALTER TABLE dbo.Products ADD RamGb AS CAST(JSON_VALUE(Attributes, '$.ramGb') AS INT);
GO
CREATE INDEX IX_Products_RamGb ON dbo.Products(RamGb);

SELECT Id, Name FROM dbo.Products WHERE RamGb = 8;
```

**Polyglot persistence in one .NET app** (ASP.NET Core 6 and later):

```csharp
// Orders and payments: relational, ACID
builder.Services.AddDbContext<OrdersDbContext>(o =>
    o.UseSqlServer(builder.Configuration.GetConnectionString("Orders")));

// Product catalog: documents, read by id and category
builder.Services.AddSingleton(_ => new CosmosClient(
    builder.Configuration["Cosmos:Endpoint"], new DefaultAzureCredential()));

// Cache and sessions: shared across all instances
builder.Services.AddStackExchangeRedisCache(o =>
    o.Configuration = builder.Configuration.GetConnectionString("Redis"));
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2012 and earlier | Pure relational. Flexible data meant XML columns or an entity-attribute-value table. | "In old systems, flexible fields were often an EAV table, which was slow and hard to query." |
| SQL Server 2016 and 2017 | 2016: JSON functions like `JSON_VALUE` and `OPENJSON`, stored in `NVARCHAR`. 2017: graph tables (node and edge) and Linux support. | "SQL Server can handle JSON and simple graphs, so many apps do not need a second database." |
| SQL Server 2022 and 2025, Azure SQL | 2022 adds JSON building functions like `JSON_OBJECT`. Azure SQL and SQL Server 2025 add a native `json` type and a `vector` type. Check the docs for your version. | "The gap between relational and document databases keeps shrinking." |
| EF Core 7 and 8 | EF Core 7 maps owned types to a JSON column with `ToJson()`. EF Core 8 maps primitive collections, like `List<string>`, to JSON. | "With EF Core we can keep a flexible part of an entity in one JSON column in SQL Server." |
| Cosmos DB and MongoDB | Cosmos DB launched in 2017 as the successor to DocumentDB. MongoDB added multi-document transactions in 4.0. Both keep adding features, like vector search. | "NoSQL stores have added transactions, and SQL stores have added JSON. Choose by the main need." |
| Azure options | Azure SQL Database (including the Hyperscale tier for very large data), Azure SQL Managed Instance, Azure Cosmos DB, Azure Cache for Redis or Azure Managed Redis, Azure Table storage, Azure Blob Storage. | "On Azure, I start with Azure SQL and add Cosmos DB or Redis only for a clear need." |

## Interview questions

### Q1. What is the difference between SQL and NoSQL databases?

**Say this first:** SQL databases store data in tables with a fixed schema and join them with keys. They give full ACID transactions. NoSQL databases store documents, key-values, wide columns or graphs, usually with a flexible schema. They are built to spread across many servers by a key.

<details>
<summary>Deeper answer</summary>

| | SQL | NoSQL (document) |
| --- | --- | --- |
| Data shape | Tables, rows, columns | JSON documents |
| Schema | Fixed, enforced on write | Flexible, checked by your code |
| Relationships | Foreign keys and joins | Embedded data, or references you follow in code |
| Transactions | Full ACID across tables | Per document, or within one partition |
| Scaling | Mostly scale up, plus read replicas | Scale out by partition key |
| Queries | Any query, any time | Best for the access patterns you designed for |

</details>

**Follow-ups:**
- What are the four types of NoSQL database?
- What does "schema-on-read" mean? (The shape is applied when your code reads the data, not when the database saves it.)

**Avoid saying:** "NoSQL has no schema." The database does not enforce one, but your code always expects one.

### Q2. How do you choose between SQL and NoSQL for a new project?

**Say this first:** I start from the data and the queries. If the data is relational, needs multi-row transactions, or the business needs many reports, I choose SQL. If the records are self-contained, the access is mostly by key, and the scale or global reach is large, I consider NoSQL. Often the answer is both, each for its own part.

<details>
<summary>Deeper answer</summary>

My questions, in order:

1. Is there money, stock or booking data? Then SQL for that part.
2. Will the business ask new questions often? Then SQL, because joins answer anything.
3. Are records read and written as one unit, with varied fields? Documents fit well.
4. Do we need many regions with low delay, or very high write volume? Cosmos DB helps.
5. What does the team know? Skills reduce risk.
6. What will it cost at our real load? Compare Azure SQL tiers with Cosmos DB RU costs.

I also say what I would avoid. I would not split data into two stores without a reason. Two stores mean two backups, two security setups and data to keep in sync.

</details>

**Follow-ups:**
- What would you choose for a chat app's message history? (A document or wide-column store, partitioned by conversation.)
- What would you choose for a banking ledger? (SQL, for ACID and audit.)

**Avoid saying:** "NoSQL, because it is modern and scales." That is not a reason. It is a slogan.

### Q3. What is the difference between ACID and BASE?

**Say this first:** ACID means a transaction is all or nothing, keeps the rules, does not see other half-done work, and survives a crash. BASE means basic availability, soft state and eventual consistency. Copies may disagree for a short time but agree in the end. SQL databases lean to ACID. Many distributed NoSQL systems lean to BASE.

<details>
<summary>Deeper answer</summary>

An example of each:

- **ACID:** moving 1,000 rupees from account A to B. The debit and the credit both happen, or neither does.
- **BASE:** a "likes" counter on a post. If one region shows 1,203 and another shows 1,205 for a second, nobody is harmed.

The line is not strict anymore. Cosmos DB offers strong consistency and transactions within a partition. SQL Server read replicas can be a little behind the primary.

</details>

**Follow-ups:**
- What does eventual consistency mean for a user who just saved data? (They may not see it for a moment, unless you use session consistency or read from the primary.)
- What is the CAP theorem?

**Avoid saying:** "NoSQL databases are not consistent." Many offer strong consistency options.

### Q4. What is the CAP theorem?

**Say this first:** CAP says that a distributed database cannot fully give consistency, availability and partition tolerance at the same time. Network breaks will happen, so partition tolerance is a must. During a break, the system must choose: refuse some requests to stay consistent, or answer with possibly old data to stay available.

<details>
<summary>Deeper answer</summary>

- **Consistency (C):** every read sees the latest write.
- **Availability (A):** every request gets an answer.
- **Partition tolerance (P):** the system keeps working when messages between servers are lost.

A common extension is **PACELC**. It says that even with no network break, you trade **latency** (speed) against consistency. Cosmos DB's five consistency levels are a practical version of this choice.

A single SQL Server with no replicas is not really a distributed system. So CAP is less useful there.

</details>

**Follow-ups:**
- Which consistency level would you use for a shopping cart?
- Is SQL Server CP or AP? (With synchronous replicas, it leans to consistency.)

**Avoid saying:** "You pick any two of the three." You always need P. So the real choice is between C and A during a break.

### Q5. Is it true that NoSQL scales and SQL does not?

**Say this first:** No. SQL databases scale very far. You can use a bigger server, read replicas, partitioning and sharding. Azure SQL Hyperscale handles very large databases. NoSQL makes scaling out easier, because it spreads data by a key from day one. But you pay with fewer joins and weaker multi-record transactions.

<details>
<summary>Deeper answer</summary>

Ways to scale SQL Server and Azure SQL:

- **Scale up:** more CPU and memory. Simple and often enough.
- **Read replicas:** send reports and reads to secondaries.
- **Caching:** Redis in front takes most reads away.
- **Table partitioning:** split a large table by date inside one database.
- **Sharding:** split customers across several databases. Harder, because cross-shard queries and transactions are hard.

Most business apps in Indian service and product companies never outgrow a well-tuned Azure SQL database. Indexes and caching come first.

</details>

**Follow-ups:**
- What is the difference between partitioning and sharding?
- What is a read replica, and what is replication lag?

**Avoid saying:** "SQL Server cannot handle big data." Large banks and airlines run on relational databases.

### Q6. Can SQL Server store flexible data like JSON?

**Say this first:** Yes. Since SQL Server 2016, you can store JSON in an `NVARCHAR` column and query it with `JSON_VALUE` and `OPENJSON`. You can index a field through a computed column. Azure SQL and SQL Server 2025 add a native `json` type. So flexible product attributes do not always need a NoSQL database.

<details>
<summary>Deeper answer</summary>

This mix is often the best of both:

- Fixed, important fields stay as real columns with constraints and indexes.
- Varied, less important fields go into one JSON column.

EF Core 7 and later can map an owned type to a JSON column with `ToJson()`. Then you write LINQ against it, and EF writes the JSON SQL.

Limits: JSON fields have no foreign keys, and complex filtering on them is slower than on real columns.

</details>

**Follow-ups:**
- How do you index a JSON property in SQL Server?
- What is an EAV (entity-attribute-value) table, and why is it painful?

**Avoid saying:** "Relational databases cannot store flexible data." They can, within limits.

### Q7. What is polyglot persistence? Give an example.

**Say this first:** Polyglot persistence means one system uses different databases for different needs. For example, an e-commerce app keeps orders and payments in Azure SQL. It keeps the catalog in Cosmos DB, cache and sessions in Redis, and images in Blob Storage.

<details>
<summary>Deeper answer</summary>

The cost of more stores:

- Data must stay in sync. For example, a product price change in SQL must reach the catalog in Cosmos DB. Use events, like the outbox pattern with Azure Service Bus.
- More things to back up, monitor, secure and pay for.
- The team must know each store well.

So add a new store only when it solves a real problem that the main database cannot solve well.

</details>

**Follow-ups:**
- How do you keep data in sync between two stores?
- What is the outbox pattern?

**Avoid saying:** "Use a different database for every microservice by default." Each service owns its data, but many services can still use SQL databases.

### Q8. You are designing a food delivery app. Which data stores would you use, and for what?

**Say this first:** Orders, payments and refunds go in Azure SQL, because they need ACID and reports. Restaurant menus can go in Cosmos DB or a SQL JSON column, because they are read a lot and have varied items. Live rider location and sessions go in Redis, because they change every few seconds and are short-lived.

<details>
<summary>Deeper answer</summary>

| Data | Store | Why |
| --- | --- | --- |
| Orders, payments, refunds | Azure SQL | Transactions, reports, audit |
| Menus and restaurant details | Cosmos DB, or SQL with cache | Read-heavy, varied structure |
| Rider location | Redis (geo commands) | Updates every few seconds, short-lived |
| Cart, sessions | Redis | Fast, temporary, shared by servers |
| Images | Azure Blob Storage, served through a CDN | Large files do not belong in a database |
| Search by dish name | Azure AI Search | Full-text search and ranking |

Then say how they connect. The order service writes SQL and publishes an event. Other parts update their stores from that event.

</details>

**Follow-ups:**
- How do you make sure an order is not lost if Redis fails?
- How would reports work across these stores? (Copy data to a reporting database or a data warehouse.)

**Avoid saying:** "Everything in MongoDB." Payments and refunds need strong transactions and audits.

### Q9. When is NoSQL a bad choice?

**Say this first:** When the data has many relationships and the business keeps asking new questions across them. Also when you need transactions across many records, like money transfers. And when the team has no NoSQL experience and the scale does not need it.

<details>
<summary>Deeper answer</summary>

Warning signs:

- You keep writing joins in code across many documents.
- Reports need data from every partition.
- You copy the same data into many documents and struggle to keep them in sync.
- Cross-partition queries make the Cosmos DB bill grow every month.

The reverse also exists. SQL is a poor fit for massive write streams, like IoT telemetry from millions of devices. It is also hard to keep data close to users in many regions at once.

</details>

**Follow-ups:**
- Have you seen a project move from NoSQL back to SQL? Why?
- How would you store IoT telemetry on Azure? (Cosmos DB, Azure Data Explorer or Event Hubs, depending on queries.)

**Avoid saying:** "NoSQL is never a good choice." It is the right choice for some parts of many systems.

## Mistakes in real projects

1. **Choosing by fashion.** A team picks MongoDB for an accounting app, then builds transactions and joins by hand. Fix: list the data, transactions and queries first, then choose.
2. **One SQL table per NoSQL container.** The team copies its SQL design into Cosmos DB and needs joins that do not exist. Fix: model documents around the queries.
3. **Adding a second store too early.** Cosmos DB is added for 10,000 products that one SQL table handles easily. Fix: start with SQL plus Redis, and add a store when you can name the problem it solves.
4. **No plan for syncing data.** A price changes in SQL but stays old in the catalog store. Fix: publish change events with the outbox pattern, and set a stale-data limit with the business.
5. **Forgetting reports.** All data is in documents, and the business asks for a monthly sales report across all partitions. Fix: plan a reporting path, like the change feed into SQL or a warehouse.

## Compare with

| Need | Best fit | Azure service |
| --- | --- | --- |
| Money, orders, bookings, audit | Relational | Azure SQL Database, Managed Instance |
| Catalog, profiles, content with varied fields | Document | Azure Cosmos DB for NoSQL |
| Cache, sessions, counters, leaderboards | Key-value in memory | Azure Cache for Redis or Azure Managed Redis |
| Simple key lookups at low cost | Key-value on disk | Azure Table storage |
| Files, images, backups | Object storage | Azure Blob Storage |
| Full-text search | Search index | Azure AI Search |
| Relationships many hops deep | Graph | Cosmos DB for Apache Gremlin, or SQL Server graph tables |

See also: [NoSQL basics: MongoDB and Cosmos DB](nosql-basics-mongodb-and-cosmos-db.md), [Redis as a cache and data store](redis-as-a-cache-and-data-store.md) and [Normalization and denormalization](normalization-and-denormalization.md).

## Where I used this

- Which data stores does your current project use? Why was each one chosen?
- Was there a part of your data that did not fit SQL Server well? What did the team do?
- If you designed your current app again, would you change any store choice? Why?
- Have you kept two stores in sync? How, and what went wrong?

## Remember this

- Choose by data shape, transactions, query needs, scale and team skills, in that order.
- SQL: tables, joins, ACID, any query. NoSQL: flexible records, scale by key, designed for known queries.
- "NoSQL scales, SQL does not" is wrong. Tune and cache SQL first.
- SQL Server handles JSON since 2016. Often a JSON column is enough.
- Real systems mix stores: SQL for money, Cosmos DB for catalogs, Redis for speed, Blob for files.
