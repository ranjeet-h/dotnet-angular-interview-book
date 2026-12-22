# UNION, INTERSECT and EXCEPT

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your company has two tables of customers: one from the old WebForms app and one from the new Angular app. The manager asks three questions.

- Give me one list of all customers from both apps.
- Which customers use both apps?
- Which old customers have not moved to the new app?

You could write three complex joins. Or you could use three short set operators: `UNION`, `INTERSECT` and `EXCEPT`. Interviewers like these because they test whether you think in sets.

## The idea in plain words

Think of two class lists for a school trip: one for the bus to Lonavala and one for the bus to Mahabaleshwar.

- **UNION:** every student going on any trip. A student on both lists appears once.
- **UNION ALL:** both lists stapled together. A student on both lists appears twice.
- **INTERSECT:** students going on both trips.
- **EXCEPT:** students on the Lonavala list but not on the Mahabaleshwar list.

A **set operator** joins the results of two `SELECT` queries into one result. It stacks rows on top of each other. A `JOIN` puts columns side by side instead.

## How it works

1. **SQL Server runs both queries.** Each one returns some rows.
2. **It checks the shape.** Both queries must have the same number of columns, and each column pair must have compatible types.
3. **It combines the rows** by the rule of the operator.
4. **It removes duplicates,** except for `UNION ALL`. This step needs a sort or a hash, so it costs extra time.
5. **It names the columns** from the first query.
6. **It sorts at the end,** only if you write one `ORDER BY` after the last query.

| Operator | Returns | Duplicates | Order of queries matters? |
| --- | --- | --- | --- |
| `UNION` | Rows in either query | Removed | No |
| `UNION ALL` | Rows in either query | Kept | No |
| `INTERSECT` | Rows in both queries | Removed | No |
| `EXCEPT` | Rows in the first query but not in the second | Removed | Yes |

Two rules surprise people:

- **NULLs count as equal** in set operators. So `NULL` in both queries matches for `INTERSECT` and `EXCEPT`. With `=` in a `WHERE`, `NULL = NULL` is not true.
- **INTERSECT runs before UNION and EXCEPT** when you mix them without brackets. `UNION` and `EXCEPT` run left to right.

```mermaid
flowchart LR
    A[Query A rows] --> U[UNION: in A or B]
    B[Query B rows] --> U
    A --> I[INTERSECT: in A and B]
    B --> I
    A --> E[A EXCEPT B: in A, not in B]
    B --> E
```

## Code you would write at work

Sample data used in all examples:

```sql
CREATE TABLE #OldApp (Email VARCHAR(50));
CREATE TABLE #NewApp (Email VARCHAR(50));
INSERT INTO #OldApp VALUES ('ravi@x.in'), ('asha@x.in'), ('asha@x.in'), ('meena@x.in'), (NULL);
INSERT INTO #NewApp VALUES ('asha@x.in'), ('meena@x.in'), ('john@x.in'), (NULL);
```

The three questions from the manager:

```sql
-- 1. All customers, each once: NULL, asha, john, meena, ravi (5 rows)
SELECT Email FROM #OldApp
UNION
SELECT Email FROM #NewApp
ORDER BY Email;          -- one ORDER BY, at the very end; NULL sorts first

-- 2. Customers in both apps: NULL, asha, meena (3 rows; the NULLs match)
SELECT Email FROM #OldApp
INTERSECT
SELECT Email FROM #NewApp;

-- 3. Old customers not in the new app: ravi (1 row)
SELECT Email FROM #OldApp
EXCEPT
SELECT Email FROM #NewApp;
```

`UNION ALL` keeps every row. Use it when you know there are no duplicates, or when you want them. It is faster because it skips the duplicate check:

```sql
-- 9 rows: 5 from OldApp + 4 from NewApp; asha appears 3 times
SELECT Email, 'Old' AS Source FROM #OldApp
UNION ALL
SELECT Email, 'New' FROM #NewApp;    -- column names come from the first query
```

Find every difference between two copies of a table, like production and staging:

```sql
(SELECT Id, Name, Price FROM dbo.Products_Prod
 EXCEPT
 SELECT Id, Name, Price FROM dbo.Products_Staging)   -- in prod, missing or different in staging
UNION ALL
(SELECT Id, Name, Price FROM dbo.Products_Staging
 EXCEPT
 SELECT Id, Name, Price FROM dbo.Products_Prod);     -- in staging, missing or different in prod
```

The same ideas in LINQ. These work in .NET Framework 4.x and modern .NET:

```csharp
var all      = oldEmails.Union(newEmails);      // like UNION: no duplicates
var stacked  = oldEmails.Concat(newEmails);     // like UNION ALL: keeps duplicates
var both     = oldEmails.Intersect(newEmails);  // like INTERSECT
var oldOnly  = oldEmails.Except(newEmails);     // like EXCEPT
// .NET 6 and later: compare objects by one property
var byEmail  = oldCustomers.ExceptBy(newCustomers.Select(c => c.Email), c => c.Email);
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2000 | `UNION` and `UNION ALL` only. "Not in the other table" needed `NOT EXISTS` or a `LEFT JOIN`. | "Old code uses NOT EXISTS where today we might use EXCEPT." |
| SQL Server 2005 and later, Azure SQL Database | `INTERSECT` and `EXCEPT` added. Rules have stayed the same since then. SQL Server has no `INTERSECT ALL` or `EXCEPT ALL`. | "INTERSECT and EXCEPT always remove duplicates in SQL Server." |
| SQL Server 2022 and later | `IS DISTINCT FROM` lets a `WHERE` compare values and treat NULLs as equal, like set operators do. | "Before 2022, set operators were the easy way to compare columns that may be NULL." |
| Other databases | Oracle calls `EXCEPT` by the name `MINUS`. PostgreSQL also supports `INTERSECT ALL` and `EXCEPT ALL`. | "In SQL Server it is EXCEPT. MINUS is the Oracle name." |
| EF6 and EF Core | LINQ `Union`, `Concat`, `Intersect` and `Except` can be translated to SQL. Support for complex shapes differs by version, so check the SQL that EF creates. | "I check the SQL with logging or ToQueryString, because complex set queries may not translate." |
| LINQ to Objects | `Union`, `Intersect`, `Except` use `Equals` and `GetHashCode`. .NET 6 added `UnionBy`, `IntersectBy` and `ExceptBy`. | "For classes I pass a comparer, or use ExceptBy on .NET 6 and later." |

## Interview questions

### Q1. What is the difference between UNION and UNION ALL?

**Say this first:** `UNION` combines two results and removes duplicate rows. `UNION ALL` combines them and keeps every row. `UNION ALL` is faster, because SQL Server does not need to sort or hash the rows to find duplicates.

<details>
<summary>Deeper answer</summary>

In the plan, `UNION` adds a step like a **Sort (Distinct)** or a **Hash Match (Aggregate)**. On millions of rows this is costly. If the two queries can never return the same row, for example `WHERE Year = 2025` and `WHERE Year = 2026`, use `UNION ALL`. The result is the same, and the cost is lower.

`UNION` also removes duplicates that come from inside one query, not just across the two.

</details>

**Follow-ups:**
- Which one would you use to merge sales tables of two years?
- Does `UNION` sort the result? (Not reliably. Only `ORDER BY` guarantees order.)

**Avoid saying:** "UNION ALL is wrong because it gives duplicates." Often it is the right choice.

### Q2. What are the rules for writing a UNION?

**Say this first:** Both queries must have the same number of columns. Matching columns must have compatible types. Column names come from the first query, and only one `ORDER BY` is allowed, at the very end.

<details>
<summary>Deeper answer</summary>

When column types differ, SQL Server converts to the type with higher **data type precedence**. For example, `INT` wins over `VARCHAR`:

```sql
SELECT 1 UNION SELECT 'a';
-- Error: Conversion failed when converting the varchar value 'a' to data type int.
```

More rules:
- `ORDER BY` uses the names or aliases of the first query.
- With `SELECT ... INTO`, the `INTO` goes in the first query.
- Columns of type `xml`, `text` or `image` cannot be in a plain `UNION`, because they cannot be compared. `UNION ALL` works, because it does not compare rows.

</details>

**Follow-ups:**
- Can you use `ORDER BY` inside each part? (Not directly. Only with `TOP` inside a derived table.)

**Avoid saying:** "The column names must be the same in both queries." Only the count and types must match.

### Q3. What do INTERSECT and EXCEPT do?

**Say this first:** `INTERSECT` returns the distinct rows that both queries return. `EXCEPT` returns the distinct rows from the first query that the second query does not return. For `EXCEPT`, the order of the two queries matters.

<details>
<summary>Deeper answer</summary>

`A EXCEPT B` and `B EXCEPT A` give different answers. In the sample data, `#OldApp EXCEPT #NewApp` gives `ravi`. `#NewApp EXCEPT #OldApp` gives `john`.

Both operators compare **whole rows**: every column in the select list. If you select `Id, Name` and only the name changed, the row counts as different.

</details>

**Follow-ups:**
- Is `EXCEPT` the same as `MINUS`? (Yes in meaning. `MINUS` is the Oracle name.)
- How does `INTERSECT` treat NULLs? (As equal.)

**Avoid saying:** "INTERSECT is the same as INNER JOIN." A join returns duplicates and can return columns from both sides. `INTERSECT` returns distinct rows from one side.

### Q4. How do you find rows in table A that are not in table B?

**Say this first:** Three ways: `EXCEPT`, `NOT EXISTS`, or `LEFT JOIN ... WHERE B.Id IS NULL`. I prefer `NOT EXISTS` when I compare on a key but return other columns. I prefer `EXCEPT` when I compare all the selected columns.

<details>
<summary>Deeper answer</summary>

```sql
-- NOT EXISTS: compare on the key, return any columns from A
SELECT a.CustomerId, a.Name, a.City
FROM dbo.CustomersA AS a
WHERE NOT EXISTS (SELECT 1 FROM dbo.CustomersB AS b WHERE b.CustomerId = a.CustomerId);

-- LEFT JOIN: same result here
SELECT a.CustomerId, a.Name, a.City
FROM dbo.CustomersA AS a
LEFT JOIN dbo.CustomersB AS b ON b.CustomerId = a.CustomerId
WHERE b.CustomerId IS NULL;
```

Avoid `NOT IN` when the inner column can be NULL. See the next question.

</details>

**Follow-ups:**
- Which one is fastest? (Often the same plan, an anti semi join. Check the plan.)

**Avoid saying:** "Always use NOT IN." It breaks when there are NULLs.

### Q5. Why does NOT IN return no rows when the list has a NULL?

**Say this first:** `x NOT IN (1, 2, NULL)` means `x <> 1 AND x <> 2 AND x <> NULL`. Any comparison with NULL is unknown, not true. So the whole condition is never true, and no rows come back.

<details>
<summary>Deeper answer</summary>

```sql
SELECT Email FROM #OldApp
WHERE Email NOT IN (SELECT Email FROM #NewApp);   -- 0 rows, because #NewApp has a NULL

SELECT Email FROM #OldApp
EXCEPT
SELECT Email FROM #NewApp;                        -- 'ravi', because EXCEPT treats NULLs as equal
```

Fixes: use `NOT EXISTS` or `EXCEPT`, or add `WHERE Email IS NOT NULL` inside the subquery.

</details>

**Follow-ups:**
- Does `IN` have the same problem? (No. `x IN (1, NULL)` is still true when `x = 1`.)

**Avoid saying:** "NOT IN and NOT EXISTS are always the same." They differ when NULLs exist.

### Q6. What is the result of mixing UNION, INTERSECT and EXCEPT without brackets?

**Say this first:** `INTERSECT` runs first. Then `UNION` and `EXCEPT` run from left to right. I always add brackets, so the reader does not need to know the rule.

<details>
<summary>Deeper answer</summary>

```sql
SELECT 1 UNION SELECT 2 INTERSECT SELECT 2;
-- Read as: SELECT 1 UNION (SELECT 2 INTERSECT SELECT 2)
-- Result: 1, 2

SELECT 1 UNION SELECT 2 EXCEPT SELECT 2;
-- Read as: (SELECT 1 UNION SELECT 2) EXCEPT SELECT 2
-- Result: 1
```

</details>

**Follow-ups:**
- How do you control the order? (Brackets around each part.)

**Avoid saying:** "They always run from left to right."

### Q7. What is the difference between UNION and JOIN?

**Say this first:** `UNION` stacks rows from two queries into one longer result, with the same columns. `JOIN` matches rows from two tables and puts their columns side by side, so the result is wider. Use `UNION` for "more rows", `JOIN` for "more columns".

<details>
<summary>Deeper answer</summary>

| | UNION | JOIN |
| --- | --- | --- |
| Combines | Rows, vertically | Columns, horizontally |
| Needs | Same number and types of columns | A join condition |
| Duplicates | Removed (`UNION`) or kept (`UNION ALL`) | Kept, and can multiply |
| Example | Sales 2025 plus sales 2026 | Orders with their customer names |

</details>

**Follow-ups:**
- Can you do a full outer join with UNION? (Yes: a LEFT JOIN `UNION` a RIGHT JOIN, though `FULL OUTER JOIN` is simpler.)

**Avoid saying:** "UNION is a type of join."

## Mistakes in real projects

1. **`UNION` where `UNION ALL` is correct.** A report of two months' sales runs slowly and also drops real rows that look the same. Fix: use `UNION ALL` when every row counts.
2. **`ORDER BY` inside each part.** You get a syntax error. Fix: one `ORDER BY` at the end, or `TOP` inside a derived table.
3. **Columns in a different order in the second query.** Names land under the wrong headers, or you get a conversion error. Fix: list columns in the same order in both parts.
4. **`NOT IN` with a nullable column.** The query returns nothing in production, where NULLs exist. Fix: use `NOT EXISTS` or `EXCEPT`.
5. **Using `EXCEPT` to find changes, then wanting to know which column changed.** `EXCEPT` only says the row differs. Fix: join on the key and compare each column.

## Compare with

| | `EXCEPT` | `NOT EXISTS` | `LEFT JOIN ... IS NULL` |
| --- | --- | --- | --- |
| Compares | Every selected column | Any condition you write | The join condition |
| Returns columns from | First query only | Outer table, any columns | Both tables |
| Duplicates | Removed | Kept | Kept |
| NULL handling | NULLs match | You decide in the condition | NULLs do not match with `=` |
| Best for | Comparing two sets of rows | "Missing by key" checks | Same as NOT EXISTS, older style |

## Where I used this

- Have you combined data from two systems or two years into one report? Did you use `UNION` or `UNION ALL`?
- Did you ever compare data between two environments, like UAT and production? How?
- Have you hit the `NOT IN` and NULL trap? What did you see?
- Where in your C# code do you use LINQ `Union`, `Concat` or `Except`?

## Remember this

- `UNION` removes duplicates. `UNION ALL` keeps them and is faster.
- `INTERSECT` = in both. `EXCEPT` = in the first but not the second, so order matters.
- Same number of columns, compatible types, names from the first query, one `ORDER BY` at the end.
- Set operators treat NULLs as equal. `NOT IN` with a NULL returns no rows.
- `INTERSECT` runs before `UNION` and `EXCEPT`. Use brackets.
