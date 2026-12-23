# Database design round

> Type: D · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

The interviewer says: "Design the database for an online shopping app." You get 30 to 45 minutes and a whiteboard or a shared document. This page shows how to run that round, with one full design and short notes for other common apps.

## Ask first

Do not start drawing tables at once. Spend 3 to 5 minutes on questions. Each answer changes the design.

1. **What are the main actions?** For example: sign up, browse products, add to cart, place an order, pay, track delivery, cancel.
2. **Who uses it?** Customers only, or also sellers and admins? Many sellers means a marketplace. That adds a `Sellers` table and changes who owns a product.
3. **How big is it?** About how many orders per day, and how many products? A few thousand orders a day fits easily in one Azure SQL database. Millions per day need more planning.
4. **What must never change after the fact?** An order must keep the price and address from the day it was placed, even if they change later.
5. **What history is needed?** Order status history, price history, audit of who changed what?
6. **Delete or keep?** Can a product or customer be deleted, or only made inactive?
7. **Money and time.** One currency or many? One time zone or many?
8. **Reports.** Does the business want daily sales reports from the same database?

Say your assumptions out loud: "I will assume one currency, INR, about 10,000 orders a day, and one seller."

## The key decision

**Normalize the main tables, and copy (snapshot) the values that must not change later.**

**Normalize** means each fact lives in one place. The customer's email lives only in `Customers`. You do not repeat it in every order. This avoids update bugs. Aim for **third normal form (3NF)**: every column depends on the key, the whole key, and nothing but the key.

But an order is a record of a moment. If the product price changes from 500 to 600 tomorrow, yesterday's order must still show 500. So `OrderItems` stores its own `UnitPrice`. The order also stores a copy of the delivery address. This is a planned **snapshot**, not a mistake in normalization.

Interviewers check if you know both rules and when each one applies.

## Big picture diagram

```mermaid
erDiagram
    Customers ||--o{ Addresses : has
    Customers ||--o{ Orders : places
    Categories ||--o{ Products : groups
    Products ||--|| Inventory : "stock of"
    Orders ||--|{ OrderItems : contains
    Products ||--o{ OrderItems : "appears in"
    Orders ||--o{ Payments : "paid by"
    Orders ||--o{ OrderStatusHistory : "moves through"
```

How to read the lines: `||--o{` means "one to zero or many". For example, one customer has zero or many orders. `||--|{` means "one to one or many". An order has at least one item.

## Choices and trade-offs

| Choice | Option A | Option B | What I pick and why |
| --- | --- | --- | --- |
| Primary key | `INT IDENTITY` | `UNIQUEIDENTIFIER` (GUID) | `INT` or `BIGINT IDENTITY`. It is small and keeps the clustered index in order. I use a GUID only when IDs are made outside the database, like in an offline app. |
| Public order number | Show the `OrderId` | A separate `OrderNumber` like `ORD-2026-000123` | A separate number. It hides how many orders we have and is easy to read on the phone. |
| Money | `DECIMAL(12,2)` | `FLOAT` | `DECIMAL`. `FLOAT` cannot store 0.1 exactly, so totals drift by a paisa. |
| Order status | `VARCHAR` with a `CHECK` | An `OrderStatuses` lookup table | A `CHECK` for a short, fixed list. A lookup table when admins add statuses. |
| Delete | Hard delete | Soft delete (`IsDeleted` or `IsActive`) | Soft delete for products and customers, because old orders point to them. |
| Dates | `DATETIME2` in UTC | `DATETIMEOFFSET` | `DATETIME2` in UTC for most columns. The app converts to India time for display. |
| Order total | Compute from items every time | Store `TotalAmount` on the order | Store it. It is a snapshot too, and list pages stay fast. |
| Reads at scale | One database | Read replica in Azure SQL, plus Redis for product pages | Start with one database. Add Redis cache for the product catalog when reads grow. |

## Deep dive

**Customers and products.** Note the filtered unique index. A soft-deleted customer must not block a new sign-up with the same email:

```sql
CREATE TABLE dbo.Customers
(
    CustomerId INT IDENTITY(1,1) CONSTRAINT PK_Customers PRIMARY KEY,
    FullName   NVARCHAR(100) NOT NULL,           -- NVARCHAR, so Indian language names work
    Email      NVARCHAR(256) NOT NULL,
    Phone      VARCHAR(15)   NULL,
    IsDeleted  BIT           NOT NULL CONSTRAINT DF_Customers_IsDeleted DEFAULT 0,
    CreatedAt  DATETIME2(0)  NOT NULL CONSTRAINT DF_Customers_CreatedAt DEFAULT SYSUTCDATETIME()
);
CREATE UNIQUE INDEX UX_Customers_Email ON dbo.Customers (Email) WHERE IsDeleted = 0; -- unique among active rows

-- dbo.Categories (CategoryId, Name) is created before this table
CREATE TABLE dbo.Products
(
    ProductId  INT IDENTITY(1,1) CONSTRAINT PK_Products PRIMARY KEY,
    CategoryId INT NOT NULL CONSTRAINT FK_Products_Categories REFERENCES dbo.Categories (CategoryId),
    Sku        VARCHAR(30)   NOT NULL CONSTRAINT UQ_Products_Sku UNIQUE,
    Name       NVARCHAR(200) NOT NULL,
    Price      DECIMAL(10,2) NOT NULL CONSTRAINT CK_Products_Price CHECK (Price >= 0),
    IsActive   BIT NOT NULL CONSTRAINT DF_Products_IsActive DEFAULT 1,  -- hide, never delete
    RowVer     ROWVERSION                                                -- for optimistic concurrency in EF
);
```

**Orders and order items.** The order keeps a copy of the address, and each item keeps its price:

```sql
CREATE TABLE dbo.Orders
(
    OrderId      BIGINT IDENTITY(1,1) CONSTRAINT PK_Orders PRIMARY KEY,
    OrderNumber  VARCHAR(20) NOT NULL CONSTRAINT UQ_Orders_OrderNumber UNIQUE,
    CustomerId   INT NOT NULL CONSTRAINT FK_Orders_Customers REFERENCES dbo.Customers (CustomerId),
    Status       VARCHAR(20) NOT NULL CONSTRAINT CK_Orders_Status
                 CHECK (Status IN ('Pending', 'Paid', 'Shipped', 'Delivered', 'Cancelled')),
    ShipToName   NVARCHAR(100) NOT NULL,          -- snapshot: the address as it was on order day
    ShipToLine1  NVARCHAR(200) NOT NULL,
    ShipToPin    CHAR(6)       NOT NULL,
    TotalAmount  DECIMAL(12,2) NOT NULL,
    OrderedAt    DATETIME2(0)  NOT NULL CONSTRAINT DF_Orders_OrderedAt DEFAULT SYSUTCDATETIME()
);

CREATE TABLE dbo.OrderItems
(
    OrderId   BIGINT NOT NULL CONSTRAINT FK_OrderItems_Orders REFERENCES dbo.Orders (OrderId),
    ProductId INT    NOT NULL CONSTRAINT FK_OrderItems_Products REFERENCES dbo.Products (ProductId),
    Quantity  INT    NOT NULL CONSTRAINT CK_OrderItems_Qty CHECK (Quantity > 0),
    UnitPrice DECIMAL(10,2) NOT NULL,                        -- price on order day, not today's price
    CONSTRAINT PK_OrderItems PRIMARY KEY (OrderId, ProductId)
);

-- SQL Server does not index foreign keys for you. "My orders" needs this one.
CREATE INDEX IX_Orders_CustomerId_OrderedAt
    ON dbo.Orders (CustomerId, OrderedAt DESC) INCLUDE (Status, TotalAmount);
CREATE INDEX IX_OrderItems_ProductId ON dbo.OrderItems (ProductId);
```

**Payments.** A payment gateway can call your webhook twice for one payment. A unique key on the gateway's reference stops a double entry:

```sql
CREATE TABLE dbo.Payments
(
    PaymentId        BIGINT IDENTITY(1,1) CONSTRAINT PK_Payments PRIMARY KEY,
    OrderId          BIGINT NOT NULL CONSTRAINT FK_Payments_Orders REFERENCES dbo.Orders (OrderId),
    GatewayReference VARCHAR(100) NOT NULL CONSTRAINT UQ_Payments_GatewayRef UNIQUE, -- same callback twice fails safely
    Amount           DECIMAL(12,2) NOT NULL,
    Method           VARCHAR(20)   NOT NULL,      -- UPI, Card, NetBanking, COD
    Status           VARCHAR(20)   NOT NULL,
    PaidAt           DATETIME2(0)  NULL
);
```

**Stock without overselling.** Two customers buy the last phone at the same second. The `WHERE` check and the update run as one atomic statement, so only one of them wins:

```sql
CREATE TABLE dbo.Inventory
(
    ProductId      INT NOT NULL CONSTRAINT PK_Inventory PRIMARY KEY
                   CONSTRAINT FK_Inventory_Products REFERENCES dbo.Products (ProductId),
    QuantityOnHand INT NOT NULL CONSTRAINT CK_Inventory_Qty CHECK (QuantityOnHand >= 0)
);

BEGIN TRAN;
UPDATE dbo.Inventory
SET QuantityOnHand = QuantityOnHand - @Qty
WHERE ProductId = @ProductId
  AND QuantityOnHand >= @Qty;          -- the check and the change happen together

IF @@ROWCOUNT = 0
BEGIN
    ROLLBACK;
    THROW 50001, 'Not enough stock', 1;
END;
-- ... insert the order and the order items here ...
COMMIT;
```

**How to run the 45 minutes.**

1. Ask questions and say your assumptions (5 minutes).
2. List the nouns from the actions. They become tables: customer, product, order, payment (5 minutes).
3. Draw the relationships. Mark one-to-many and many-to-many. A many-to-many needs a junction table, like `OrderItems` between orders and products (10 minutes).
4. Write the key columns with types, keys and constraints for the 3 or 4 main tables (10 minutes).
5. Add indexes for the top queries: "my orders", "products in a category", "orders today" (5 minutes).
6. Talk about scale, history and failures (5 to 10 minutes).

**Other designs interviewers ask.** The same steps work for each one. The last column is the part they really test.

| App | Main tables | The tricky part |
| --- | --- | --- |
| Library management | `Books`, `BookCopies`, `Members`, `Loans` | A book title has many physical copies. A loan points to a copy, not a title. Fines come from `DueDate` and `ReturnedAt`. |
| Leave management | `Employees`, `LeaveTypes`, `LeaveBalances`, `LeaveRequests` | Balance per employee, per type, per year. Block overlapping requests. Store who approved and when. |
| Movie ticket booking | `Movies`, `Screens`, `Seats`, `Shows`, `Bookings`, `BookingSeats` | A unique key on `(ShowId, SeatId)` in `BookingSeats` makes double booking impossible. Hold a seat for a few minutes with an expiry time. |
| Hospital appointments | `Doctors`, `Patients`, `Slots`, `Appointments` | One appointment per slot, with a unique key. Patient data is sensitive: limit access and audit reads. |
| Multi-tenant SaaS | `Tenants`, plus `TenantId` on every table | Every query must filter by tenant. SQL Server 2016 and later has **row-level security** to enforce this in the database. |
| Employee hierarchy | `Employees` with `ManagerId` pointing to the same table | A **self-reference**. Read the full tree with a recursive CTE. |

## What can fail

1. **Overselling.** Two requests read "stock = 1" and both sell. Fix: the single conditional `UPDATE` above, or a `rowversion` check.
2. **Old orders change.** An order reads the price from `Products`, and a price change rewrites history. Fix: store `UnitPrice` and the address on the order.
3. **Deleting a product breaks orders.** The foreign key blocks the delete, or a cascade deletes order history. Fix: soft delete with `IsActive`, and keep foreign keys on `NO ACTION`.
4. **Double payment rows.** The gateway retries its webhook. Fix: a unique key on `GatewayReference`, and handle the duplicate error as "already done".
5. **Slow joins and deadlocks.** Foreign key columns have no index. Fix: index each foreign key used in joins or deletes.
6. **Time zone bugs.** Some rows save India time and some save UTC. "Today's orders" is wrong for 5.5 hours of the day. Fix: always save UTC, and convert at display time.
7. **One table grows too big.** `Orders` and `AuditLog` grow every day. Fix: archive old rows to another table or database, or use table partitioning by date.

## Good vs average answer

| Area | Average answer | Good answer |
| --- | --- | --- |
| Start | Draws tables at once | Asks about actions, scale, history and deletes first |
| Keys | Every table has an `Id` | Picks `INT` or `BIGINT IDENTITY`, explains GUID trade-offs, adds a public order number |
| Prices | `Price` only in `Products` | `UnitPrice` snapshot in `OrderItems`, and says why |
| Data types | `FLOAT` for money, `VARCHAR` for names | `DECIMAL` for money, `NVARCHAR` for names, `DATETIME2` in UTC |
| Rules | Rules only in C# code | `CHECK`, `UNIQUE` and foreign keys in the database too |
| Indexes | Not mentioned | Indexes the foreign keys and the top 3 queries |
| Concurrency | Not mentioned | Conditional update for stock, unique key for payments |
| Scale | "Use NoSQL" | One Azure SQL database first. Then Redis for reads, a read replica for reports, then archiving. |

## Interview questions

### Q1. How do you model a many-to-many relationship?

**Say this first:** I add a third table, called a junction table, with a foreign key to each side. In this design, `OrderItems` links orders and products. Facts about the link, like quantity and price, live in that table.

<details>
<summary>Deeper answer</summary>

The primary key is often the two foreign keys together. If the same pair can repeat, I use its own `IDENTITY` key instead.

In EF Core 5 and later, a plain many-to-many needs no join class. When the link has its own data, make the join table a real entity.

</details>

**Follow-ups:**
- Which index would you add to a junction table? (The key covers the first column. Add one that starts with the second.)

**Avoid saying:** "I put a comma-separated list of IDs in one column." You lose foreign keys and fast search.

### Q2. How do you keep the history of price or status changes?

**Say this first:** For values that the business asks about, I add a history table with the old value, the time and the user. For full row history, SQL Server temporal tables do it for me.

<details>
<summary>Deeper answer</summary>

`OrderStatusHistory` gets one row for each status change. The `Orders` row keeps only the current status, so reads stay simple.

A temporal table (SQL Server 2016 and later) keeps old row versions by itself. It does not record who made the change, so add a `ModifiedBy` column.

</details>

**Follow-ups:**
- How do you see the data as it was last month? (`FOR SYSTEM_TIME AS OF` on a temporal table.)

### Q3. How would the design change for many sellers or tenants?

**Say this first:** I add a `TenantId` or `SellerId` column to every table that belongs to one of them. I put it first in the main indexes. The app or row-level security filters every query by it.

<details>
<summary>Deeper answer</summary>

Three common choices:

- **Shared tables with a `TenantId`.** Cheapest to run. A missing filter leaks data.
- **One schema per tenant.** More separation, more scripts to run.
- **One database per tenant.** Best separation and easy restore. It costs more, so Azure elastic pools help.

In EF Core, a global query filter on `TenantId` stops most missing filters.

</details>

**Follow-ups:**
- What can still leak data with a query filter? (Raw SQL, or code that calls `IgnoreQueryFilters()`.)

**Avoid saying:** "Each developer remembers to add `WHERE TenantId`." One miss shows another company's data.

### Q4. How do you change the schema of a live system without downtime?

**Say this first:** I use the expand and contract method. First I add the new column or table. Then I move the data and switch the code. I remove the old part only in a later release.

<details>
<summary>Deeper answer</summary>

Example: splitting `FullName` into two columns.

1. Add `FirstName` and `LastName` as nullable columns.
2. Release code that writes both old and new columns.
3. Fill old rows in small batches.
4. Release code that reads only the new columns.
5. In a later release, drop `FullName`.

Each step works with the version of the app before it. So a rollback stays safe.

</details>

**Follow-ups:**
- Why fill old rows in batches? (To keep locks short and the log small.)

**Avoid saying:** "We rename the column and deploy the code at the same time." Old app instances fail during the release.

### Q5. How do you stop two people from booking the same seat?

**Say this first:** I let the database enforce it, with a unique key on show and seat. The second insert fails, and the app shows "seat taken". A check in C# alone is not enough.

<details>
<summary>Deeper answer</summary>

A read-then-insert has a gap between the two steps. Two requests can both see the seat as free. A `UNIQUE (ShowId, SeatId)` constraint closes the gap.

For a short hold, store an expiry time on the booking row. A background job frees holds that were not paid.

</details>

**Follow-ups:**
- What error number does SQL Server return for a duplicate key? (2627 for a unique constraint, 2601 for a unique index.)

## Remember this

- Ask first: actions, users, scale, history, deletes, money and time.
- Normalize to 3NF. Snapshot what must not change: price, address, total.
- Put rules in the database: primary keys, foreign keys, `UNIQUE`, `CHECK`.
- `DECIMAL` for money, `NVARCHAR` for names, `DATETIME2` in UTC, `IDENTITY` keys.
- Index foreign keys. Use a unique key to stop double booking and double payments.
