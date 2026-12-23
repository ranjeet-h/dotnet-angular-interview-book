# Normalization and denormalization

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A small shop keeps all orders in one wide table. Each row has the order, the customer name, the customer phone and the product name. A customer changes her phone number. The developer updates one row but misses the other 40 orders. Now the same customer has two phone numbers in the system.

Then the shop deletes the only order for a product. The product name disappears from the system too. These bugs come from storing one fact in many places. Normalization fixes this by giving each fact one home.

## The idea in plain words

Think of a school office. There is one student register with each student's address. The fee book only writes the roll number, not the address. When a family moves, the clerk changes the address in one place, and every book is correct.

Now think of the board outside the principal's room. It shows "Class 10 toppers" with names and marks copied from the registers. It is quick to read, but someone must update it when marks change. That board is **denormalized** data.

**Normalization** means splitting data into tables so that each fact is stored once. **Denormalization** means copying some data back together on purpose, to make reads faster.

## How it works

We start with one wide table and fix it step by step. Each step is called a **normal form** (NF).

Starting table, `OrderSheet`:

| OrderId | CustomerName | CustomerPhone | Products | City | Pincode |
| --- | --- | --- | --- | --- | --- |
| 1 | Asha | 98450 11111 | Pen x2, Book x1 | Pune | 411001 |
| 2 | Asha | 98450 11111 | Bag x1 | Pune | 411001 |

1. **First normal form (1NF).** Each cell holds one value, and each row has a key. "Pen x2, Book x1" breaks this rule. So we make one row per product, with a `Quantity` column. The key becomes `OrderId + ProductId`.
2. **Second normal form (2NF).** Be in 1NF, and every non-key column must depend on the **whole** key. `CustomerName` depends only on `OrderId`, not on `ProductId`. That is a **partial dependency**. So we move order facts to `Orders` and keep only line facts in `OrderLines`.
3. **Third normal form (3NF).** Be in 2NF, and non-key columns must not depend on other non-key columns. In `Orders`, `CustomerPhone` depends on the customer, not on the order. That is a **transitive dependency**: OrderId decides CustomerId, and CustomerId decides the phone. So we move customer facts to `Customers`. In the same way, `City` depends on `Pincode`. A strict design moves it to a `Pincodes` table.
4. **Boyce-Codd normal form (BCNF).** A stricter 3NF. Every column that decides another column must be a candidate key. Q3 below shows the rare case where a table is in 3NF but not in BCNF.
5. **Fourth and fifth normal forms (4NF, 5NF).** These remove rarer problems, such as two independent lists in one table. Most business apps stop at 3NF or BCNF.

A short way to remember 1NF to 3NF: every column depends on "the key, the whole key, and nothing but the key".

The result:

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_LINES : has
    PRODUCTS ||--o{ ORDER_LINES : "sold in"
    CUSTOMERS {
        int CustomerId PK
        nvarchar Name
        varchar Phone
    }
    ORDERS {
        int OrderId PK
        int CustomerId FK
        date OrderDate
    }
    ORDER_LINES {
        int OrderId PK
        int ProductId PK
        int Quantity
    }
    PRODUCTS {
        int ProductId PK
        nvarchar Name
    }
```

### The three anomalies normalization removes

An **anomaly** is a bug that the table design causes.

- **Update anomaly:** one fact is in many rows, and you change only some of them. The phone number bug above.
- **Insert anomaly:** you cannot save a fact without another fact. You cannot add a new product until someone orders it.
- **Delete anomaly:** deleting one fact deletes another. Deleting the last order removes the product name.

### When to denormalize

Normalized tables are great for writes. But a dashboard may need five joins and a SUM over millions of rows. Then teams copy data on purpose:

- A `TotalAmount` column in `Orders`, so lists do not sum lines every time.
- A summary table, like `DailySales`, filled by a nightly job.
- An **indexed view**, which SQL Server keeps up to date for you.
- A reporting database with a **star schema**: one big **fact table** (sales) and small **dimension tables** (date, product, store).

Every copy needs a plan to stay correct. Use a transaction, a trigger, an indexed view or a scheduled job.

## Code you would write at work

The normalized design in T-SQL (SQL Server 2008 and later, Azure SQL):

```sql
CREATE TABLE dbo.Customers (
    CustomerId INT IDENTITY PRIMARY KEY,
    Name       NVARCHAR(100) NOT NULL,
    Phone      VARCHAR(15)   NOT NULL);

CREATE TABLE dbo.Products (
    ProductId INT IDENTITY PRIMARY KEY,
    Name      NVARCHAR(100) NOT NULL,
    Price     DECIMAL(10,2) NOT NULL);

CREATE TABLE dbo.Orders (
    OrderId    INT IDENTITY PRIMARY KEY,
    CustomerId INT  NOT NULL REFERENCES dbo.Customers (CustomerId),
    OrderDate  DATE NOT NULL);

CREATE TABLE dbo.OrderLines (
    OrderId   INT NOT NULL REFERENCES dbo.Orders (OrderId),
    ProductId INT NOT NULL REFERENCES dbo.Products (ProductId),
    Quantity  INT NOT NULL CHECK (Quantity > 0),
    UnitPrice DECIMAL(10,2) NOT NULL, -- copied on purpose: price at the time of sale
    PRIMARY KEY (OrderId, ProductId));
```

`UnitPrice` looks like a copy of `Products.Price`, but it is a different fact. It is the price on the day of the order. Product prices change later. So this is correct design, not a normalization mistake.

Controlled denormalization with an indexed view. SQL Server keeps the totals correct on every insert, update and delete:

```sql
CREATE VIEW dbo.vOrderTotals
WITH SCHEMABINDING                     -- required for an indexed view
AS
SELECT ol.OrderId,
       SUM(ol.Quantity * ol.UnitPrice) AS TotalAmount,
       COUNT_BIG(*)                    AS LineCount -- required with GROUP BY
FROM dbo.OrderLines AS ol
GROUP BY ol.OrderId;
GO
CREATE UNIQUE CLUSTERED INDEX IX_vOrderTotals ON dbo.vOrderTotals (OrderId);
```

This works only if `Quantity` and `UnitPrice` are NOT NULL, because an indexed view cannot SUM a nullable expression. Indexed views have many rules. The [Views](views.md) page covers them.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| All SQL Server versions | Normal forms are theory. They do not change with the version. | "Normalization rules are the same everywhere. Only the tools for denormalizing changed." |
| SQL Server 2000 and later | Indexed views help you store totals safely. SQL Server 2005 added persisted computed columns. | "We used an indexed view so the totals could never drift." |
| SQL Server 2012 to 2016 | Columnstore indexes arrived in 2012 (read-only). 2014 made clustered columnstore updatable. 2016 added JSON functions like `OPENJSON` and `JSON_VALUE`. | "For reports on big tables, a columnstore index often beats a summary table." |
| SQL Server 2025 and Azure SQL | A native `json` data type is available. Check the docs for your version and edition. | "JSON columns are fine for flexible extra fields, but core fields stay in normal columns." |
| EF6 and EF Core | EF maps one class to one table by default. EF Core 7 and later can map an owned type to a JSON column with `ToJson()`. | "EF does not normalize for you. We design the tables, then map classes to them." |

## Interview questions

### Q1. What is normalization, and why do we do it?

**Say this first:** Normalization means splitting data into related tables so each fact is stored only once. It stops update, insert and delete anomalies. It also keeps the data consistent and the tables smaller.

<details>
<summary>Deeper answer</summary>

Without normalization, the same customer phone may sit in 40 order rows. Updating it in one place leaves 39 wrong copies. With normalization, the phone lives in `Customers` only. Orders point to the customer by `CustomerId`.

The cost is more joins when you read. For most OLTP apps, which means apps with many small reads and writes, 3NF is the right default.

</details>

**Follow-ups:**
- What are the three anomalies?
- How far do you normalize in real projects? (Usually 3NF or BCNF.)

**Avoid saying:** "Normalization makes queries faster." It makes writes safe. Reads can get slower because of joins.

### Q2. Explain 1NF, 2NF and 3NF with an example.

**Say this first:** 1NF: one value per cell and a key for each row. 2NF: every non-key column depends on the whole key, not part of a composite key. 3NF: non-key columns depend only on the key, not on other non-key columns.

<details>
<summary>Deeper answer</summary>

Use the order example:

- A cell with "Pen x2, Book x1" breaks 1NF. Split it into one row per product.
- With key `OrderId + ProductId`, a `CustomerName` column breaks 2NF. It depends only on `OrderId`. Move it to `Orders`.
- In `Orders`, `CustomerPhone` breaks 3NF. It depends on `CustomerId`, which is not the key. Move it to `Customers`.

2NF problems happen only with a composite key. A table with a single-column key that is in 1NF is already in 2NF.

</details>

**Follow-ups:**
- What is a partial dependency? What is a transitive dependency?
- Is a table with a single-column primary key always in 2NF? (Yes, if it is in 1NF.)

**Avoid saying:** "2NF means no duplicate rows." Duplicate rows are a 1NF and key issue.

### Q3. What is BCNF, and how is it different from 3NF?

**Say this first:** BCNF is a stricter 3NF. In BCNF, every column that decides another column must be a candidate key. 3NF allows one exception, when the decided column is part of a candidate key.

<details>
<summary>Deeper answer</summary>

A classic example: a table `(Student, Subject, Teacher)`. Each teacher teaches one subject. A student takes a subject from one teacher. The key is `Student + Subject`. But `Teacher` decides `Subject`, and `Teacher` is not a candidate key. The table is in 3NF but not BCNF.

To fix it, split into `(Teacher, Subject)` and `(Student, Teacher)`. Most real tables that are in 3NF are already in BCNF. This case is rare.

</details>

**Follow-ups:**
- What is 4NF? (No two independent multi-valued facts in one table.)
- Have you ever needed BCNF in a real project?

**Avoid saying:** "BCNF and 3NF are the same." They are close, but BCNF is stricter.

### Q4. What is denormalization, and when would you use it?

**Say this first:** Denormalization means storing some data more than once, on purpose, to make reads faster. I use it for dashboards and reports, where joins and sums over big tables are too slow. Every copy needs a way to stay correct.

<details>
<summary>Deeper answer</summary>

Common ways in SQL Server:

- A stored total, like `Orders.TotalAmount`, updated in the same transaction as the lines.
- An **indexed view**, which SQL Server maintains on every change.
- A summary table filled by a SQL Agent job or an Azure Data Factory pipeline.
- A separate reporting database or data warehouse with a star schema.
- A cache, like Redis, for data read many times.

Before you denormalize, check indexes and the execution plan. Many slow queries only need the right index.

</details>

**Follow-ups:**
- How do you keep a denormalized column correct?
- Is a cache a kind of denormalization? (Yes, it is a copy for faster reads.)

**Avoid saying:** "Denormalization is bad design." It is a trade-off. Bad design is copying data with no plan to keep it correct.

### Q5. What is the difference between OLTP and OLAP design?

**Say this first:** OLTP systems handle many small reads and writes, like placing orders. They are normalized, usually to 3NF. OLAP systems handle big reports over history. They are denormalized into a star or snowflake schema.

<details>
<summary>Deeper answer</summary>

- **OLTP** (online transaction processing): short transactions, many users, row-level work. Our order app on SQL Server or Azure SQL Database.
- **OLAP** (online analytical processing): few users, big scans, sums and groups. A data warehouse, for example in Azure Synapse or Microsoft Fabric.

A **star schema** has one fact table, like `FactSales`, with keys and numbers. Dimension tables, like `DimDate` and `DimProduct`, hold names and attributes. A **snowflake schema** normalizes the dimensions further.

</details>

**Follow-ups:**
- What is a fact table? What is a dimension table?
- How do you move data from OLTP to OLAP? (An ETL job, such as SSIS or Azure Data Factory.)

**Avoid saying:** "OLAP is just a bigger OLTP database." The design goal is different.

### Q6. Is storing the unit price in OrderLines a normalization mistake?

**Say this first:** No. The price on the day of the sale is a different fact from today's product price. If I join to `Products` for the price, old invoices would change when the price changes. So storing `UnitPrice` in the line is correct.

<details>
<summary>Deeper answer</summary>

Normalization removes copies of the **same** fact. A price history is a new fact. The same is true for a shipping address saved on an order. The customer may move later, but the old order must keep the old address.

Interviewers ask this to see if you follow rules blindly or think about the business.

</details>

**Follow-ups:**
- How would you keep product price history? (A `ProductPrices` table with start and end dates, or a temporal table.)
- What else should be copied onto an order at the time of sale?

**Avoid saying:** "Yes, it should always come from the Products table." That would change old invoices.

### Q7. Would you store a list of values as comma-separated text in one column?

**Say this first:** Usually no. It breaks 1NF. You cannot index the values, you cannot add foreign keys, and searching needs `LIKE` or string splitting. I use a child table instead.

<details>
<summary>Deeper answer</summary>

Search like `WHERE Tags LIKE '%sql%'` cannot use a normal index seek. It also matches wrong values, like "nosql". A child table `ProductTags (ProductId, Tag)` is easy to index and join.

Two cases where a list in one column is fine:

- The app always reads and writes the whole list together, and never searches inside it.
- Flexible extra data that changes shape often. Store it as JSON, read it with `OPENJSON`, and keep searched fields in real columns.

</details>

**Follow-ups:**
- How do you split a comma-separated string in SQL Server? (`STRING_SPLIT`, SQL Server 2016 and later.)
- When would you use a JSON column?

**Avoid saying:** "It saves space, so it is better." It costs much more in queries and bugs.

## Mistakes in real projects

1. **Storing the same fact in many tables with no sync plan.** Names and totals drift apart. Fix: keep one source, or use an indexed view, a trigger or one transaction for the copy.
2. **Normalizing too far.** Splitting address into five tables makes every screen do eight joins. Fix: stop at 3NF for most tables, and think about how the data is read.
3. **Joining to live master data for history.** Old invoices change when a product price changes. Fix: copy the price and address onto the order at the time of sale.
4. **Comma-separated IDs in one column.** No foreign keys, no indexes, slow searches. Fix: a child or junction table.
5. **Denormalizing before tuning.** The team builds summary tables when an index would do. Fix: check the execution plan first.

## Compare with

| | Normalized | Denormalized |
| --- | --- | --- |
| Each fact stored | Once | Sometimes more than once |
| Writes | Simple and safe | Must update every copy |
| Reads | More joins | Fewer joins, faster |
| Best for | OLTP apps, like order entry | Reports, dashboards, data warehouses |
| Risk | Slow reports | Data drift between copies |

## Where I used this

- Think of a table in your project that has a repeated value. Is it a real copy or a history fact?
- Did you ever add a summary table or an indexed view for a slow report? What did it replace?
- Did you ever find two different values for the same fact, like a customer name? How did you fix it?
- Does your project have a separate reporting database? How does data reach it?

## Remember this

- Normalize so each fact lives in one place. Stop at 3NF or BCNF for most apps.
- 1NF: one value per cell. 2NF: depends on the whole key. 3NF: nothing but the key.
- The three anomalies: update, insert and delete.
- Denormalize on purpose, for reads, and always with a plan to stay correct.
- A price or address saved at the time of sale is history, not a copy.
