# SQL Server versions

> Type: Guide · Checked on: 2026-12-22

## In one line

Know which features arrived in which version, and which versions are out of support.

## Release facts

| Version | Compatibility level | Extended support ends |
|---|---|---|
| 2016 | 130 | 14 July 2026 (ended) |
| 2017 | 140 | 12 October 2027 |
| 2019 | 150 | 8 January 2030 |
| 2022 | 160 | 11 January 2033 |
| 2025 | 170 | 6 January 2036 |

SQL Server 2025 became generally available in November 2025. After support ends, paid Extended Security Updates may be available.

## What changed that matters

| Version | Features to remember |
|---|---|
| 2012 | `OFFSET` / `FETCH`, `LAG` and `LEAD`, `THROW`, sequences |
| 2014 | In-Memory OLTP |
| 2016 | Query Store, temporal tables, JSON functions, `STRING_SPLIT`, row-level security |
| 2017 | Runs on Linux, `STRING_AGG`, `TRIM` |
| 2019 | Intelligent query processing, better table variable plans, UTF-8 |
| 2022 | Parameter sensitive plan optimisation, `GREATEST`, `LEAST`, `DATETRUNC`, `GENERATE_SERIES`, ledger |
| 2025 | `vector` type, native `json` type, regular expression functions, optimized locking |

**Compatibility level** makes a newer server behave like an older one for queries. You can upgrade the server first, then raise the level later.

```sql
-- Check the level of each database
SELECT name, compatibility_level FROM sys.databases;
```

Azure SQL Database is updated by Microsoft, so you do not pick a yearly version there.

### One example per generation

```sql
-- 2012 and later: paging
SELECT Id, Name FROM Customers
ORDER BY Name, Id
OFFSET 20 ROWS FETCH NEXT 10 ROWS ONLY;
```

```sql
-- 2016 SP1 and later: no separate existence check
CREATE OR ALTER PROCEDURE dbo.GetOrder @Id int
AS SELECT * FROM dbo.Orders WHERE Id = @Id;
```

```sql
-- 2017 and later: join rows into one string
SELECT OrderId, STRING_AGG(ProductName, ', ') AS Items
FROM dbo.OrderLines
GROUP BY OrderId;
```

```sql
-- 2022 and later (level 160): largest of several values
SELECT GREATEST(CreatedOn, UpdatedOn) AS LastChange FROM dbo.Orders;
```

### Upgrading a server

1. Back up and test a restore.
2. Upgrade or move the database, and keep the old compatibility level.
3. Turn on Query Store and collect a normal week of work.
4. Raise the compatibility level in a test system, then in production.
5. Compare slow queries, and force an old plan if needed.

A database backup from a newer version cannot be restored on an older server. Plan your rollback with that in mind.

### Lifecycle words

**Mainstream support** includes fixes and features of the service. **Extended support** gives security fixes only. After that, only paid Extended Security Updates remain.

## What interviewers ask

### Q1. Which SQL Server version do you use, and what did it give you?

**Say this first:** Name your real version, then one or two features you used. For example, "We are on 2019, and we used Query Store to find a slow plan."

<details>
<summary>Deeper answer</summary>

Run `SELECT @@VERSION` before the interview, so you know. Also check the compatibility level. See [query tuning](../06-data/execution-plans-and-query-tuning.md).

</details>

**Follow-ups:**
- What is Query Store?

**Avoid saying:** A feature you never used. Follow-up questions will show it.

### Q2. What is the compatibility level?

**Say this first:** A database setting that controls query behaviour and some T-SQL features. It lets you upgrade the server without changing how queries run straight away.

<details>
<summary>Deeper answer</summary>

Raise it in a test environment first. A new optimiser can change plans. Query Store helps you spot slower queries after the change.

</details>

**Follow-ups:**
- How do you roll back a bad plan?

**Avoid saying:** "It changes the file format." It controls behaviour, not storage.

### Q3. What is new in SQL Server 2025?

**Say this first:** A vector type for AI search, a native JSON type and regular expression functions. It also has optimized locking to reduce blocking.

<details>
<summary>Deeper answer</summary>

Some items, such as vector indexes, were still in preview at release. Check the docs before you plan around them.

</details>

**Follow-ups:**
- What is a vector used for?

**Avoid saying:** "All the AI features are fully released." Some are previews.

### Q4. Your server is SQL Server 2016. What do you tell the manager?

**Say this first:** Support ended in July 2026. We need an upgrade plan, or paid security updates while we plan.

<details>
<summary>Deeper answer</summary>

Give the options: a newer SQL Server, Azure SQL Database or Azure SQL Managed Instance. Add the effort and the risk of staying.

</details>

**Follow-ups:**
- What could break during the move?

### Q5. What is Parameter Sensitive Plan optimisation?

**Say this first:** SQL Server 2022 can keep more than one plan for one query. It picks by the size of the parameter value.

<details>
<summary>Deeper answer</summary>

It helps with parameter sniffing, where one cached plan suits some values badly. It needs compatibility level 160.

</details>

**Follow-ups:**
- How did you handle parameter sniffing before?

### Q6. What is Intelligent Query Processing?

**Say this first:** A group of optimiser features that adjust plans without code changes. Most need a newer compatibility level.

<details>
<summary>Deeper answer</summary>

Examples are memory grant feedback and batch mode on row storage. See [execution plans](../06-data/execution-plans-and-query-tuning.md).

</details>

**Follow-ups:**
- How do you check if a plan changed?

### Q7. How is Azure SQL Database different from SQL Server on a virtual machine?

**Say this first:** Azure SQL Database is managed for you. Patching and backups are handled. A virtual machine gives full control and more work.

<details>
<summary>Deeper answer</summary>

Managed Instance sits between them and is closer to full SQL Server. Pick it when you need features such as SQL Agent.

</details>

**Follow-ups:**
- What would stop you choosing Azure SQL Database?

### Q8. What is a temporal table used for?

**Say this first:** It keeps the history of rows by itself. You can query the data as it was at a past time.

<details>
<summary>Deeper answer</summary>

It suits audits and "who changed the price" questions. It does not record the user by itself, so keep that in a column.

</details>

**Avoid saying:** "It replaces backups." It does not.

## Common mistakes

- Saying you use a 2022 function on a database at level 150, without checking it works.
- Upgrading the server and the compatibility level on the same night.
- Expecting to restore a newer backup on an older server.
- Claiming all SQL Server 2025 AI features are final.
- Not knowing your own server version in the interview.

## Remember this

- 2016 support ended in July 2026.
- Query Store came in 2016; `STRING_AGG` in 2017.
- Compatibility levels: 150 is 2019, 160 is 2022, 170 is 2025.
- Say only what you have used.
