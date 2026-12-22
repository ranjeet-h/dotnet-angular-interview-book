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

## Remember this

- 2016 support ended in July 2026.
- Query Store came in 2016; `STRING_AGG` in 2017.
- Compatibility levels: 150 is 2019, 160 is 2022, 170 is 2025.
- Say only what you have used.
