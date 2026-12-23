# PostgreSQL and MySQL vs SQL Server

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

You have worked on SQL Server for years. The new company uses PostgreSQL, or a client project runs on MySQL. The interviewer asks: "Have you used PostgreSQL? What is different from SQL Server?"

You do not need to be an expert in all three. You need to know that the core SQL is the same, and you need to know the 10 or 15 things that change. Then you can say, "I know SQL Server well, and I know what to watch for in PostgreSQL." That answer gets you through.

## The idea in plain words

Think of three Indian languages that share many words, like Hindi, Marathi and Gujarati. If you speak one well, you can follow the others. But some words, grammar and spellings differ. If you use your own words everywhere, people misunderstand you.

SQL is the shared language. **T-SQL** is SQL Server's version. **PL/pgSQL** is PostgreSQL's language for functions. MySQL has its own small differences. `SELECT`, `JOIN`, `GROUP BY` and indexes work the same in all three. Paging, identity columns, string rules, case sensitivity and upserts differ.

- **SQL Server**: Microsoft's commercial database. Free editions: Express and Developer.
- **PostgreSQL** (often "Postgres"): free and open source, known for standards, extensions and `jsonb`.
- **MySQL**: free and open source, owned by Oracle, very common for PHP and web apps. **MariaDB** is a fork of MySQL.

## How it works

The differences you will meet first, in the order you meet them:

1. **Paging.** SQL Server uses `TOP` and `OFFSET ... FETCH`. PostgreSQL and MySQL use `LIMIT` and `OFFSET`.
2. **Auto-increment keys.** SQL Server uses `IDENTITY(1,1)`. PostgreSQL uses `GENERATED ALWAYS AS IDENTITY` (or the older `SERIAL`). MySQL uses `AUTO_INCREMENT`.
3. **Getting the new id.** SQL Server: `SCOPE_IDENTITY()` or `OUTPUT INSERTED.Id`. PostgreSQL: `RETURNING id`. MySQL: `LAST_INSERT_ID()`.
4. **Case sensitivity of data.** SQL Server's default collation is case-insensitive. PostgreSQL compares text case-sensitively, so `'Asha' = 'asha'` is false. Use `ILIKE` or `lower()` there. MySQL's default collation is case-insensitive.
5. **Names of tables and columns.** PostgreSQL turns unquoted names into lowercase. `SELECT * FROM Orders` looks for `orders`. If the table was created as `"Orders"` with quotes, you must quote it every time. So Postgres teams use `snake_case` names, like `order_items`.
6. **Quoting names.** SQL Server: `[Order]`. PostgreSQL: `"Order"`. MySQL: `` `Order` ``.
7. **Strings.** SQL Server has `VARCHAR` and `NVARCHAR` (Unicode). PostgreSQL has `text` and `varchar`, both Unicode in a UTF-8 database. In MySQL, use the `utf8mb4` character set. The older `utf8` in MySQL cannot store emoji.
8. **Booleans.** SQL Server: `BIT`. PostgreSQL: a real `boolean`. MySQL: `BOOLEAN` is a `TINYINT(1)`.
9. **Upsert** (insert, or update if the row exists). SQL Server: `MERGE`, or `UPDATE` then `INSERT`. PostgreSQL: `INSERT ... ON CONFLICT`. MySQL: `INSERT ... ON DUPLICATE KEY UPDATE`.
10. **How rows are stored.** In SQL Server, a table usually has a **clustered index**, so rows are stored in key order. MySQL's InnoDB engine always stores rows in primary key order. PostgreSQL stores rows in a **heap**, with no order. All its indexes point into the heap.
11. **Readers and writers.** PostgreSQL uses **MVCC** (multi-version concurrency control). An update writes a new version of the row, and readers see the old one. So readers do not block writers. A cleanup process called **VACUUM** removes old versions. SQL Server, by default, uses locks, so readers can wait for writers. It behaves like PostgreSQL only when read committed snapshot (RCSI) is on.
12. **Default isolation level.** SQL Server and PostgreSQL: `READ COMMITTED`. MySQL InnoDB: `REPEATABLE READ`.

```mermaid
flowchart LR
    App[.NET app with EF Core] --> P{Provider package}
    P -->|UseSqlServer| SS[(SQL Server / Azure SQL)]
    P -->|UseNpgsql| PG[(PostgreSQL / Azure Database for PostgreSQL)]
    P -->|UseMySql| MY[(MySQL / Azure Database for MySQL)]
```

The LINQ stays the same. The provider writes the right SQL for each database. Raw SQL, stored procedures and migrations must change.

## Code you would write at work

**Paging and the newest 10 orders:**

```sql
-- SQL Server (T-SQL). OFFSET/FETCH needs ORDER BY.
SELECT Id, Total FROM dbo.Orders ORDER BY CreatedAt DESC
OFFSET 20 ROWS FETCH NEXT 10 ROWS ONLY;

-- PostgreSQL and MySQL
SELECT id, total FROM orders ORDER BY created_at DESC
LIMIT 10 OFFSET 20;
```

**Create a table with an auto-increment key:**

```sql
-- SQL Server
CREATE TABLE dbo.Customers (
    Id INT IDENTITY(1,1) PRIMARY KEY,
    Email NVARCHAR(256) NOT NULL,
    IsActive BIT NOT NULL DEFAULT 1
);

-- PostgreSQL 10 and later
CREATE TABLE customers (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email TEXT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

-- MySQL (InnoDB, utf8mb4)
CREATE TABLE customers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(256) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);
```

**Insert and get the new id:**

```sql
-- SQL Server
INSERT INTO dbo.Customers (Email) OUTPUT INSERTED.Id VALUES (@Email);

-- PostgreSQL
INSERT INTO customers (email) VALUES (@email) RETURNING id;

-- MySQL
INSERT INTO customers (email) VALUES (@email);
SELECT LAST_INSERT_ID();
```

**Upsert:**

```sql
-- PostgreSQL 9.5 and later: needs a unique constraint on email
INSERT INTO customers (email, is_active) VALUES (@email, TRUE)
ON CONFLICT (email) DO UPDATE SET is_active = EXCLUDED.is_active;

-- MySQL
INSERT INTO customers (email, is_active) VALUES (@email, TRUE)
ON DUPLICATE KEY UPDATE is_active = TRUE;
```

**Switching the EF Core provider.** Only the registration changes:

```csharp
// SQL Server: package Microsoft.EntityFrameworkCore.SqlServer
options.UseSqlServer(cs);

// PostgreSQL: package Npgsql.EntityFrameworkCore.PostgreSQL
options.UseNpgsql(cs);

// MySQL: package Pomelo.EntityFrameworkCore.MySql (community, widely used)
// Oracle also ships MySql.EntityFrameworkCore. Check which one supports your EF Core version.
options.UseMySql(cs, ServerVersion.AutoDetect(cs));
```

Migrations are made per provider. You cannot run SQL Server migrations on PostgreSQL. Create a fresh set.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2012 | `OFFSET ... FETCH`, `SEQUENCE`, `THROW`, `CONCAT`. Before this, paging used `ROW_NUMBER()`. | "Since 2012, paging in T-SQL is close to LIMIT and OFFSET." |
| SQL Server 2016 and 2017 | 2016: JSON functions (`OPENJSON`, `JSON_VALUE`), temporal tables, Query Store. 2017: runs on Linux, `STRING_AGG`. | "SQL Server also runs on Linux and in Docker now, so it is not Windows-only." |
| SQL Server 2019 and 2022 | 2019: UTF-8 collations for `VARCHAR`. 2022: `GREATEST`, `LEAST`, `IS DISTINCT FROM`. | "Newer T-SQL keeps adding functions that PostgreSQL already had." |
| SQL Server 2025 and Azure SQL | A native `json` type and a `vector` type. Check the docs for your version and service tier. | "Azure SQL and SQL Server 2025 add a real JSON type, like jsonb in Postgres." |
| PostgreSQL 9.4 to 11 | 9.4: `jsonb`. 9.5: `ON CONFLICT`. 10: identity columns. 11: procedures and `INCLUDE` columns in indexes. PostgreSQL ships a new major version every year. | "jsonb with GIN indexes is a strong reason teams pick Postgres." |
| MySQL 8.0 and later | Window functions, CTEs, `utf8mb4` by default. Older MySQL 5.x had no window functions. | "Before MySQL 8, there was no ROW_NUMBER, so top-N-per-group queries were painful." |
| Azure | Azure SQL Database, Azure SQL Managed Instance, SQL Server on Azure VMs. Azure Database for PostgreSQL flexible server. Azure Database for MySQL flexible server. | "All three run as managed services on Azure, so the choice is not about the cloud." |

## Interview questions

### Q1. What are the main differences between SQL Server, PostgreSQL and MySQL?

**Say this first:** The core SQL is the same in all three. The differences are licence and cost, the procedure language, paging and identity syntax, case sensitivity, and how they handle concurrency. SQL Server is commercial with great tools. PostgreSQL and MySQL are open source.

<details>
<summary>Deeper answer</summary>

| | SQL Server | PostgreSQL | MySQL |
| --- | --- | --- | --- |
| Licence | Commercial; free Express and Developer | Open source (PostgreSQL License) | Open source (GPL) plus Oracle commercial editions |
| Procedure language | T-SQL | PL/pgSQL, plus others | MySQL stored procedures |
| Text compare | Case-insensitive by default | Case-sensitive | Case-insensitive by default |
| Row storage | Clustered index on the key | Heap, VACUUM cleans old versions | InnoDB, ordered by primary key |
| Concurrency | Locks by default; RCSI optional | MVCC | MVCC in InnoDB |
| Strong points | Tooling (SSMS, Query Store), BI stack, .NET fit | Standards, extensions, jsonb, PostGIS | Simple, fast reads, huge web hosting base |

</details>

**Follow-ups:**
- Which would you pick for a new .NET project, and why?
- What is MariaDB?

**Avoid saying:** "PostgreSQL and MySQL work just like SQL Server." The syntax differences break real code.

### Q2. How do you get the top 10 rows, or one page of rows, in each database?

**Say this first:** In SQL Server I use `TOP 10`, or `OFFSET ... FETCH NEXT` with an `ORDER BY` for paging. In PostgreSQL and MySQL I use `LIMIT 10 OFFSET n`. Always add an `ORDER BY`, or the page content can change between calls.

<details>
<summary>Deeper answer</summary>

`OFFSET` gets slow on deep pages, in all three. The database must read and throw away all skipped rows. For large tables, use **keyset paging**: `WHERE CreatedAt < @LastSeen ORDER BY CreatedAt DESC`, with an index on `CreatedAt`. It works the same way in all three databases.

</details>

**Follow-ups:**
- What is keyset (seek) paging?
- How did you page in SQL Server 2008? (`ROW_NUMBER()` in a CTE.)

**Avoid saying:** "SQL Server does not support OFFSET." It does, since SQL Server 2012.

### Q3. How do you get the id of a row you just inserted?

**Say this first:** In SQL Server I use `SCOPE_IDENTITY()` or `OUTPUT INSERTED.Id`. In PostgreSQL I add `RETURNING id` to the insert. In MySQL I call `LAST_INSERT_ID()` on the same connection.

<details>
<summary>Deeper answer</summary>

In SQL Server, avoid `@@IDENTITY`. It returns the last identity in the session, which can come from a trigger on another table. `SCOPE_IDENTITY()` returns the last identity in your own scope.

EF Core does this for you on every provider. After `SaveChanges`, the entity's `Id` is filled in.

</details>

**Follow-ups:**
- What is the difference between `SCOPE_IDENTITY()` and `@@IDENTITY`?
- What is a sequence, and when would you use one?

**Avoid saying:** "Run SELECT MAX(Id) after the insert." Another user can insert in between.

### Q4. Your query works in SQL Server but returns no rows in PostgreSQL. What could be wrong?

**Say this first:** First I check case sensitivity. PostgreSQL compares text case-sensitively, so `WHERE email = 'Asha@x.com'` does not match `asha@x.com`. I also check name quoting, because Postgres turns unquoted names into lowercase.

<details>
<summary>Deeper answer</summary>

Fixes for case:

- Compare `lower(email) = lower(@email)`, with an index on `lower(email)`.
- Use `ILIKE` for case-insensitive pattern search.
- Use the `citext` extension type for columns like email.
- In PostgreSQL 12 and later, use a non-deterministic collation. Check the docs for the details.

Other common causes when moving from SQL Server:

- Trailing spaces. SQL Server ignores them when it compares with `=`. PostgreSQL `text` does not.
- Date and time zone types. `timestamp` and `timestamptz` behave differently.

</details>

**Follow-ups:**
- What does a SQL Server collation like `SQL_Latin1_General_CP1_CI_AS` mean? (CI = case-insensitive, AS = accent-sensitive.)
- Is MySQL case-sensitive? (Data compare usually no. Table names depend on the operating system and settings.)

**Avoid saying:** "PostgreSQL has a bug with strings." It is a design choice that you must plan for.

### Q5. What is MVCC, and why does PostgreSQL need VACUUM?

**Say this first:** MVCC means the database keeps more than one version of a row. An update writes a new version, and readers keep reading the old one until they finish. So readers do not block writers. Old versions stay in the table until VACUUM, usually autovacuum, cleans them.

<details>
<summary>Deeper answer</summary>

If VACUUM falls behind, tables **bloat**. They grow with dead rows, and queries slow down. Postgres DBAs tune autovacuum for busy tables.

SQL Server works differently. By default, it uses locks. A reader can wait for a writer under `READ COMMITTED`. If you turn on read committed snapshot (RCSI) or snapshot isolation, SQL Server also keeps row versions, but in `tempdb`, not in the table. Azure SQL Database has RCSI on by default.

MySQL InnoDB also uses MVCC. It keeps old versions in its undo logs.

</details>

**Follow-ups:**
- What is RCSI in SQL Server?
- What does bloat mean for performance?

**Avoid saying:** "PostgreSQL never locks." Writers still lock the rows they change, so two writers on the same row still wait.

### Q6. What changes when you move a .NET app from SQL Server to PostgreSQL?

**Say this first:** With EF Core, the LINQ mostly stays. I change the provider to Npgsql and create new migrations. The real work is stored procedures, raw SQL, data types, naming and case sensitivity.

<details>
<summary>Deeper answer</summary>

A checklist I would follow:

1. **Provider:** `UseSqlServer` becomes `UseNpgsql`. Create a fresh migration set.
2. **Naming:** pick `snake_case`. A naming-convention package for EF Core can map `OrderItems` to `order_items`.
3. **Types:** `NVARCHAR` to `text`, `BIT` to `boolean`, `UNIQUEIDENTIFIER` to `uuid`, `DATETIME2` to `timestamp` or `timestamptz`, `VARBINARY` to `bytea`.
4. **T-SQL code:** rewrite stored procedures and functions in PL/pgSQL. `TOP`, `ISNULL`, `GETDATE()`, `#temp` tables and `MERGE` all change.
5. **Concurrency:** no `rowversion`. Use a version column, or the provider's `xmin` support.
6. **Data move:** use a migration tool, or export and import. Test row counts and spot-check values.
7. **Testing:** run the full integration test suite against PostgreSQL, in an Azure DevOps pipeline with a Postgres container.

</details>

**Follow-ups:**
- How would you move the data with no downtime?
- What would you do with 200 stored procedures? (Move logic to C# where it makes sense, rewrite the rest.)

**Avoid saying:** "Change the connection string and it works." Only simple LINQ-only apps get that lucky.

### Q7. Why would a company choose PostgreSQL over SQL Server?

**Say this first:** The biggest reason is cost. PostgreSQL has no licence fee, which matters on many servers and many cores. Teams also like its extensions, such as PostGIS for maps, its `jsonb` type and that every cloud runs it the same way.

<details>
<summary>Deeper answer</summary>

Reasons to stay with SQL Server:

- The team and DBAs know it well.
- Tooling: SSMS, Query Store, SQL Server Agent, SSIS and SSRS.
- Close fit with .NET, Windows authentication and Microsoft Entra ID.
- Azure SQL features, like automatic tuning and built-in high availability.

On Azure, both are managed services. So the choice is about cost, skills and features, not about the cloud.

</details>

**Follow-ups:**
- What is PostGIS?
- What is `jsonb`, and how is it different from `json`? (`jsonb` is stored in binary form and can be indexed.)

**Avoid saying:** "PostgreSQL is better than SQL Server" or the reverse. Show the trade-offs.

### Q8. How does upsert work in each database?

**Say this first:** PostgreSQL has `INSERT ... ON CONFLICT DO UPDATE`. MySQL has `INSERT ... ON DUPLICATE KEY UPDATE`. SQL Server has `MERGE`, but many teams prefer an `UPDATE`, then an `INSERT` if no row changed, inside a transaction with locks.

<details>
<summary>Deeper answer</summary>

The safe T-SQL pattern:

```sql
BEGIN TRAN;
UPDATE dbo.Customers WITH (UPDLOCK, SERIALIZABLE)
SET IsActive = 1 WHERE Email = @Email;

IF @@ROWCOUNT = 0
    INSERT INTO dbo.Customers (Email, IsActive) VALUES (@Email, 1);
COMMIT;
```

The `UPDLOCK, SERIALIZABLE` hints lock the key range. So two sessions cannot both insert the same email. `MERGE` without such hints can also hit this race under load.

All three need a unique index on the matching column, or duplicates can still get in.

</details>

**Follow-ups:**
- Why is `MERGE` sometimes avoided in SQL Server?
- What does EF Core do for upsert? (It has no general upsert method in the versions most teams use. Load and check, or use raw SQL.)

**Avoid saying:** "Check if it exists in C#, then insert." Two requests can both see "not exists".

## Mistakes in real projects

1. **Mixed-case names in PostgreSQL.** EF creates `"Orders"` with quotes. Now every hand-written query must quote names. Fix: use `snake_case` names from the start.
2. **Case-sensitive logins.** After moving to Postgres, users cannot log in with a capital letter in the email. Fix: store emails lowercase, or use `citext` or `lower()` with an index.
3. **MySQL `utf8` instead of `utf8mb4`.** Names in some scripts and emoji fail to save. Fix: use `utf8mb4` for the database, tables and connection.
4. **Copying T-SQL to another database.** `TOP`, `ISNULL`, `GETDATE()` and `#temp` fail. Fix: keep a short translation list and test every raw query.
5. **Ignoring autovacuum.** A busy Postgres table grows huge and slow. Fix: watch dead rows and tune autovacuum for that table.

## Compare with

| Task | SQL Server (T-SQL) | PostgreSQL | MySQL |
| --- | --- | --- | --- |
| First N rows | `TOP (10)` | `LIMIT 10` | `LIMIT 10` |
| Auto-increment | `IDENTITY(1,1)` | `GENERATED ALWAYS AS IDENTITY` | `AUTO_INCREMENT` |
| New id | `SCOPE_IDENTITY()`, `OUTPUT` | `RETURNING id` | `LAST_INSERT_ID()` |
| Null replace | `ISNULL`, `COALESCE` | `COALESCE` | `IFNULL`, `COALESCE` |
| Now | `GETDATE()`, `SYSUTCDATETIME()` | `now()` | `NOW()`, `UTC_TIMESTAMP()` |
| Join strings in a group | `STRING_AGG` (2017+) | `string_agg` | `GROUP_CONCAT` |
| Temp table | `#Temp` | `CREATE TEMP TABLE` | `CREATE TEMPORARY TABLE` |
| Query plan | Actual plan in SSMS | `EXPLAIN ANALYZE` | `EXPLAIN` |
| Default schema | `dbo` | `public` | the database itself |

See also: [Collation](collation.md), [Indexes](indexes.md) and [Transactions, ACID and isolation levels](transactions-acid-and-isolation-levels.md).

## Where I used this

- Have you used PostgreSQL or MySQL, even in a side project or a client system? What surprised you?
- If your company moved off SQL Server, which parts of your app would be hardest to move?
- How many stored procedures does your main app have? How much logic is in them?
- Which Azure database services has your team used, and why that one?

## Remember this

- Same core SQL. Different paging, identity, new-id, upsert and string rules.
- PostgreSQL is case-sensitive for text and lowercases unquoted names. Use `snake_case`.
- PostgreSQL uses MVCC with VACUUM. SQL Server uses locks by default, unless RCSI is on.
- In EF Core, switch the provider and create new migrations. Raw SQL and procedures must be rewritten.
- On Azure: Azure SQL, Azure Database for PostgreSQL and Azure Database for MySQL are all managed.
