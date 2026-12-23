# RDBMS basics, keys and constraints

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An order screen saves an order for customer 501. But customer 501 was deleted last week. Now the report shows an order with no customer name. Another bug: two customers have the same email, so password reset goes to the wrong person.

The code had checks for both cases. But a batch job and a second app wrote to the same tables and skipped those checks. Keys and constraints put the rules inside the database. Then every app, script and job must follow them.

## The idea in plain words

Think of a housing society register at the main gate.

- Every flat has one flat number. No two flats share it, and no flat is without one. That is the **primary key**.
- A visitor entry must name a flat that really exists. The guard will not accept "Flat 9999". That is the **foreign key**.
- The guard will not write a visit time like "25:70". That is a **check constraint**.
- If the visitor gives no purpose, the guard writes "Personal". That is a **default**.

A **relational database (RDBMS)** stores data in tables of rows and columns. Tables link to each other through keys. A **constraint** is a rule the database checks on every insert and update, so bad data cannot get in.

## How it works

1. **Tables, rows, columns.** A table holds one kind of thing, like `Customers`. A row is one customer. A column is one fact about it, like `Email`. In theory books, a table is a **relation**, a row is a **tuple** and a column is an **attribute**.
2. **Keys identify rows.** A key is a column, or a set of columns, whose values point to exactly one row.
3. **Keys link tables.** The `Orders` table stores `CustomerId`. That value must match a row in `Customers`. This link is a **relationship**.
4. **Constraints guard the data.** SQL Server checks each constraint when a row is inserted or updated. If a rule fails, the whole statement fails with an error.
5. **SQL talks to it.** You use SQL (Structured Query Language) to create tables and read and change data. SQL Server uses its own dialect, called **T-SQL**.

### The kinds of keys

| Key | What it means | Example in a Customers table |
| --- | --- | --- |
| Super key | Any set of columns that is unique for every row | `CustomerId`, or `CustomerId + Email` |
| Candidate key | A smallest super key: remove any column and it stops being unique | `CustomerId`, `Email`, `PAN` |
| Primary key | The one candidate key you choose as the main ID. Unique and never NULL | `CustomerId` |
| Alternate key | A candidate key you did not choose as primary. Usually gets a UNIQUE constraint | `Email`, `PAN` |
| Composite key | A key made of two or more columns | `OrderId + LineNumber` in `OrderLines` |
| Foreign key | A column that points to a key in another table | `Orders.CustomerId` |
| Natural key | A key that has meaning in the real world | `PAN`, `Email` |
| Surrogate key | A made-up ID with no meaning, like an IDENTITY number or a GUID | `CustomerId INT IDENTITY` |

### The six constraints in SQL Server

| Constraint | Rule | Note |
| --- | --- | --- |
| `PRIMARY KEY` | Unique and NOT NULL. One per table | Creates a clustered index by default, if the table has none |
| `UNIQUE` | No duplicate values | Allows only **one** NULL in SQL Server |
| `FOREIGN KEY` | Value must exist in the parent table, or be NULL | Does **not** create an index for you |
| `CHECK` | A true or false rule, like `Price >= 0` | A NULL value passes the check |
| `DEFAULT` | Value to use when the insert gives none | Not used if you insert NULL on purpose |
| `NOT NULL` | The column must have a value | Strictly a column property, but asked as a constraint |

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_LINES : contains
    PRODUCTS ||--o{ ORDER_LINES : "appears in"
    CUSTOMERS {
        int CustomerId PK
        nvarchar Email UK
    }
    ORDERS {
        int OrderId PK
        int CustomerId FK
    }
    ORDER_LINES {
        int OrderId PK
        int LineNumber PK
        int ProductId FK
    }
```

### Relationship types

- **One-to-many:** one customer has many orders. Put the foreign key on the "many" side (`Orders.CustomerId`).
- **One-to-one:** one employee has one passport record. Put a foreign key that is also UNIQUE, or share the same primary key.
- **Many-to-many:** a student takes many courses, and a course has many students. Use a third table, called a **junction table** (`StudentCourses`), with two foreign keys.

## Code you would write at work

Creating tables with keys and constraints (works on SQL Server 2008 and later, and Azure SQL):

```sql
CREATE TABLE dbo.Customers
(
    CustomerId INT IDENTITY(1,1) NOT NULL,
    Email      NVARCHAR(256)     NOT NULL,
    Pan        CHAR(10)          NULL,
    CreatedAt  DATETIME2(0)      NOT NULL
        CONSTRAINT DF_Customers_CreatedAt DEFAULT SYSUTCDATETIME(), -- app need not send it
    CONSTRAINT PK_Customers PRIMARY KEY CLUSTERED (CustomerId),
    CONSTRAINT UQ_Customers_Email UNIQUE (Email)          -- alternate key
);

CREATE TABLE dbo.Orders
(
    OrderId    INT IDENTITY(1,1) NOT NULL,
    CustomerId INT               NOT NULL,
    Amount     DECIMAL(12,2)     NOT NULL
        CONSTRAINT CK_Orders_Amount CHECK (Amount >= 0),  -- no negative orders
    CONSTRAINT PK_Orders PRIMARY KEY (OrderId),
    CONSTRAINT FK_Orders_Customers FOREIGN KEY (CustomerId)
        REFERENCES dbo.Customers (CustomerId)             -- default is NO ACTION
);

-- SQL Server does not index foreign keys for you. Joins and deletes need this.
CREATE INDEX IX_Orders_CustomerId ON dbo.Orders (CustomerId);
```

Name every constraint yourself. If you do not, SQL Server makes a random name like `PK__Customer__A4AE64D8...`. Then your deploy scripts differ on every server.

Allowing many NULLs but no duplicate values. A UNIQUE constraint allows only one NULL, so use a **filtered unique index** (SQL Server 2008 and later):

```sql
-- PAN is optional, but if two customers give a PAN, it must not repeat.
CREATE UNIQUE INDEX UX_Customers_Pan
    ON dbo.Customers (Pan)
    WHERE Pan IS NOT NULL;
```

Adding a constraint to a table that already has data. `WITH CHECK` makes SQL Server check old rows too:

```sql
ALTER TABLE dbo.Orders WITH CHECK
    ADD CONSTRAINT CK_Orders_Amount_Max CHECK (Amount <= 10000000);

-- Find constraints that were added WITH NOCHECK. The optimizer cannot trust them.
SELECT name, is_not_trusted FROM sys.foreign_keys   WHERE is_not_trusted = 1;
SELECT name, is_not_trusted FROM sys.check_constraints WHERE is_not_trusted = 1;
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2005 to 2008 R2 | Keys and the six constraints work as today. 2005 added `SET NULL` and `SET DEFAULT` as foreign key actions. 2008 added filtered indexes. | "Keys and constraints have not changed much. Filtered unique indexes came in 2008." |
| SQL Server 2012 | Added `SEQUENCE` objects, an ID generator that is not tied to one table. | "For an ID shared by several tables, we can use a SEQUENCE instead of IDENTITY." |
| SQL Server 2016 | Added `DROP TABLE IF EXISTS` and system-versioned temporal tables, which keep the history of every row. | "Temporal tables need a primary key. They save old row versions for us." |
| SQL Server 2019 | Added UTF-8 collations, so `VARCHAR` can store Unicode text. | "We still use NVARCHAR for names in many languages. UTF-8 VARCHAR is an option from 2019." |
| SQL Server 2022, 2025 and Azure SQL | Same keys and constraints. 2022 added `IS [NOT] DISTINCT FROM` to compare values where NULL equals NULL. Azure SQL Database runs the newest engine. | "The rules are the same on Azure SQL. Constraints are part of the schema we deploy from Azure DevOps." |
| EF6 and EF Core | The ORM creates keys from your classes. `[Key]` or `HasKey` sets the primary key. A property named `Id` or `<Class>Id` becomes the key by convention. | "EF creates the constraints through migrations. We still check the generated SQL." |

## Interview questions

### Q1. What is the difference between a primary key and a unique key?

**Say this first:** Both stop duplicate values. A primary key cannot be NULL, and a table has only one. A unique key allows one NULL in SQL Server, and a table can have many unique keys.

<details>
<summary>Deeper answer</summary>

By default, a primary key creates a **clustered index** if the table has no clustered index yet. A unique constraint creates a **non-clustered** unique index by default. You can change both with the `CLUSTERED` or `NONCLUSTERED` word.

SQL Server treats two NULLs as equal for a UNIQUE constraint. So a second NULL fails. Other databases, like PostgreSQL, allow many NULLs. In SQL Server, you get that with a filtered unique index: `WHERE Col IS NOT NULL`.

A foreign key can point to either a primary key or a unique key.

</details>

**Follow-ups:**
- Can a primary key be made of two columns? (Yes, a composite key.)
- Can a primary key be non-clustered? (Yes, with `PRIMARY KEY NONCLUSTERED`.)

**Avoid saying:** "A unique key allows any number of NULLs." That is true in some databases, but not in SQL Server.

### Q2. What is a foreign key, and what happens when you delete the parent row?

**Say this first:** A foreign key is a column that must match a key in another table. It keeps links valid. By default, SQL Server blocks the delete of a parent row that still has child rows.

<details>
<summary>Deeper answer</summary>

The default action is `NO ACTION`. The delete fails with error 547, a "conflicted with the REFERENCE constraint" message. You can choose other actions:

- `ON DELETE CASCADE` deletes the child rows too.
- `ON DELETE SET NULL` sets the child column to NULL.
- `ON DELETE SET DEFAULT` sets it to the column's default.

The same four choices exist for `ON UPDATE`. Use CASCADE with care. One delete can remove thousands of rows. SQL Server also refuses some designs with "multiple cascade paths", where two cascade routes reach the same table.

A foreign key column can be NULL. A NULL means "no parent yet", and SQL Server does not check it.

</details>

**Follow-ups:**
- Does a foreign key create an index? (No. Add one yourself.)
- How do you load data when foreign keys get in the way? (Load parents first, or disable and re-enable the constraint `WITH CHECK`.)

**Avoid saying:** "Foreign keys slow the database, so we never use them." They cost a little on writes, but they prevent orphan rows.

### Q3. What are candidate, alternate, composite and surrogate keys?

**Say this first:** A candidate key is any smallest set of columns that can identify a row. We pick one as the primary key, and the others become alternate keys. A composite key uses more than one column. A surrogate key is a made-up ID, like an IDENTITY number.

<details>
<summary>Deeper answer</summary>

In a `Customers` table, `CustomerId`, `Email` and `PAN` are all candidate keys. We choose `CustomerId` as the primary key. `Email` and `PAN` are alternate keys, so we add UNIQUE on them.

A **super key** is any unique set, even with extra columns. `CustomerId + Email` is a super key, but not a candidate key, because `CustomerId` alone is enough.

A **natural key** has real meaning, like PAN or a vehicle number. Natural keys can change, and they are often long. So most teams use a surrogate key as the primary key and a UNIQUE constraint on the natural key.

</details>

**Follow-ups:**
- When would you use a natural key as the primary key? (Small lookup tables, like country codes `IN`, `US`.)
- What is a super key?

**Avoid saying:** "A composite key is a foreign key." They are different ideas. A composite key is just a key with many columns.

### Q4. IDENTITY, SEQUENCE or GUID: which would you use for a primary key?

**Say this first:** For most tables I use `INT` or `BIGINT IDENTITY`. It is small, and new rows go to the end of the clustered index. I use a GUID when IDs must be made outside the database, like across many services or offline clients.

<details>
<summary>Deeper answer</summary>

- **IDENTITY:** the table makes the next number on insert. Read it back with `SCOPE_IDENTITY()` or an `OUTPUT` clause. Numbers can have gaps after a rollback or a restart.
- **SEQUENCE** (SQL Server 2012 and later): a separate object. You can get the next number before the insert with `NEXT VALUE FOR`. Several tables can share one sequence.
- **GUID** (`UNIQUEIDENTIFIER`, 16 bytes): unique everywhere. A random GUID from `NEWID()` lands anywhere in a clustered index. That causes **page splits**, which means SQL Server must split full pages to make room. `NEWSEQUENTIALID()` helps, but you can use it only as a column default.

A middle path: a GUID column for the public ID, with a UNIQUE constraint, and an `INT IDENTITY` as the clustered primary key.

</details>

**Follow-ups:**
- Why does IDENTITY have gaps?
- What is the difference between `SCOPE_IDENTITY()` and `@@IDENTITY`? (See [DELETE vs TRUNCATE vs DROP, identity values](delete-vs-truncate-vs-drop-identity-values.md).)

**Avoid saying:** "GUID keys are always bad." They are fine when you need IDs from many places. Just think about the clustered index.

### Q5. What does a CHECK constraint do with NULL?

**Say this first:** A CHECK constraint fails only when its rule is FALSE. With NULL, the rule is UNKNOWN, not FALSE, so the row is allowed. If the column must have a value, add NOT NULL too.

<details>
<summary>Deeper answer</summary>

SQL uses three-valued logic: TRUE, FALSE and UNKNOWN. `NULL >= 0` is UNKNOWN. A WHERE clause drops UNKNOWN rows. A CHECK constraint keeps them. That difference surprises people.

```sql
CREATE TABLE dbo.T (Price DECIMAL(10,2) CHECK (Price >= 0));
INSERT dbo.T VALUES (NULL); -- works
INSERT dbo.T VALUES (-5);   -- fails with error 547
```

A CHECK constraint can use many columns of the same row, like `CHECK (EndDate >= StartDate)`. To check other tables, people sometimes call a scalar function inside CHECK. That is slow and can miss changes, so prefer a foreign key or a trigger.

</details>

**Follow-ups:**
- Can a CHECK constraint look at another table?
- What is the difference between a CHECK constraint and a trigger?

**Avoid saying:** "CHECK rejects NULL." It does not.

### Q6. What is the difference between DBMS and RDBMS?

**Say this first:** A DBMS is any software that stores and manages data, like file-based or key-value stores. An RDBMS stores data in related tables, links them with keys, and uses SQL. It also enforces constraints and supports ACID transactions.

<details>
<summary>Deeper answer</summary>

Examples of RDBMS: SQL Server, Oracle, PostgreSQL, MySQL. In an RDBMS:

- Data lives in tables with a fixed schema.
- Relationships use primary and foreign keys.
- The database enforces integrity rules, like constraints.
- Transactions follow **ACID**: atomic, consistent, isolated and durable. The page [Transactions, ACID and isolation levels](transactions-acid-and-isolation-levels.md) covers ACID in detail.

E. F. Codd wrote the relational model and a list of rules for it. You do not need to list all his rules in an interview. Saying "data in tables, linked by keys, queried with SQL, with integrity rules" is enough.

</details>

**Follow-ups:**
- Is SQL Server a relational database? Is MongoDB? (Yes. No, MongoDB is a document database.)
- What is the difference between SQL and T-SQL?

**Avoid saying:** "RDBMS means the data is stored in memory." Storage is not the difference. The relational model is.

### Q7. What are DDL, DML, DCL and TCL?

**Say this first:** They are groups of SQL commands. DDL defines objects: CREATE, ALTER, DROP, TRUNCATE. DML works with data: SELECT, INSERT, UPDATE, DELETE. DCL controls access: GRANT, REVOKE, DENY. TCL controls transactions: COMMIT, ROLLBACK, SAVE TRANSACTION.

<details>
<summary>Deeper answer</summary>

Some books put SELECT in its own group, **DQL** (data query language). Both answers are accepted.

`TRUNCATE` is DDL because it removes all rows by freeing data pages, not row by row. In SQL Server, DDL can run inside a transaction and be rolled back. That is different from Oracle, where DDL commits on its own.

`DENY` is special to SQL Server. It blocks a permission even if the user gets it through a role.

</details>

**Follow-ups:**
- Can you roll back a TRUNCATE in SQL Server? (Yes, inside a transaction.)
- What is the difference between REVOKE and DENY?

**Avoid saying:** "DDL cannot be rolled back." That is true in Oracle, not in SQL Server.

### Q8. CHAR, VARCHAR or NVARCHAR: which would you use for a customer name?

**Say this first:** NVARCHAR, because names can be in Hindi, Marathi or other scripts. NVARCHAR stores Unicode. VARCHAR stores text in one code page, unless you use a UTF-8 collation. CHAR is fixed length, so I use it only for fixed codes like PAN.

<details>
<summary>Deeper answer</summary>

- `CHAR(10)` always uses 10 bytes. Short values are padded with spaces.
- `VARCHAR(100)` uses only what the value needs, plus 2 bytes for the length.
- `NVARCHAR(100)` stores Unicode as UTF-16. Most characters take 2 bytes.
- `VARCHAR(MAX)` and `NVARCHAR(MAX)` hold up to 2 GB.

Use the `N` prefix for Unicode string literals: `N'राम'`. Without it, the text can turn into question marks. Also match types in joins and WHERE. Comparing a VARCHAR column to an NVARCHAR parameter can stop SQL Server from using an index seek. This is a common problem with ADO.NET and EF, because .NET strings are sent as NVARCHAR by default.

</details>

**Follow-ups:**
- What does the `N` before a string mean?
- What is an implicit conversion, and why does it hurt performance?

**Avoid saying:** "Always use NVARCHAR(MAX) to be safe." MAX columns cannot be index keys, and they hurt memory grants.

## Mistakes in real projects

1. **No index on foreign key columns.** Deletes on the parent table and joins become slow. Fix: add a non-clustered index on each foreign key column you join or delete by.
2. **Constraints with system-made names.** Deploy scripts fail on another server because the name is different. Fix: name every constraint, like `FK_Orders_Customers`.
3. **Adding constraints `WITH NOCHECK` and forgetting them.** The constraint becomes **untrusted**, so old bad rows stay and the optimizer ignores it. Fix: clean the data, then run `ALTER TABLE ... WITH CHECK CHECK CONSTRAINT ...`.
4. **Rules only in C# code.** A second app or a manual script skips them. Fix: keep the core rules (unique email, valid parent, no negative price) in the database too.
5. **Using a natural key that changes as the primary key.** A customer changes a phone number, and every child table must change. Fix: use a surrogate key, and put a UNIQUE constraint on the natural key.

## Compare with

| | Primary key | Unique key | Foreign key |
| --- | --- | --- | --- |
| Purpose | Main ID of each row | Stop duplicates in another column | Link to a row in another table |
| NULL allowed | No | One NULL in SQL Server | Yes, any number |
| How many per table | One | Many | Many |
| Index made for you | Clustered by default | Non-clustered unique | None |

## Where I used this

- Which table in your project has a composite key? Why did the team choose it?
- Did you ever find orphan rows because a foreign key was missing? How did you clean them up?
- Did you choose INT IDENTITY or GUID keys? What was the reason?
- Name one rule you moved from C# code into a CHECK or UNIQUE constraint. What bug did it stop?

## Remember this

- Primary key: unique, not NULL, one per table, clustered by default.
- Unique key: many per table, allows only one NULL in SQL Server.
- Foreign keys do not create indexes. Add them yourself.
- CHECK allows NULL, because NULL makes the rule UNKNOWN, not FALSE.
- Name every constraint, and keep the core rules in the database.
