# Indexes

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

The orders screen took 0.2 seconds when the table had 10,000 rows. Two years later the table has 30 million rows. The same screen now takes 25 seconds, and users complain every morning.

The query did not change. SQL Server now reads every row to find the 20 rows it needs. An index lets it jump straight to those 20 rows. Indexes are the first thing interviewers ask about when they ask "how do you make a query faster?"

## The idea in plain words

Think of a big school library.

- The books stand on the shelves in order of book number. That order is the **clustered index**. There can be only one, because the books can stand in only one order.
- At the front desk there is a card box sorted by author name. Each card says the author and the book number. That card box is a **non-clustered index**. You can have many card boxes: one by author, one by subject.
- If the card has everything you need, you never walk to the shelf. That is a **covering index**.
- If you need more, you take the book number from the card and walk to the shelf. That walk is a **key lookup**.

An **index** is a separate sorted structure that helps SQL Server find rows without reading the whole table. It makes reads faster and writes a little slower.

## How it works

1. **Data lives in 8 KB pages.** A **page** is the unit SQL Server reads from disk and keeps in memory.
2. **An index is a B-tree.** A **B-tree** (balanced tree) has a root page at the top, middle pages and leaf pages at the bottom. To find a key, SQL Server starts at the root and follows the right branch down. Even for millions of rows, this takes only 3 or 4 page reads.
3. **Clustered index:** the leaf pages are the table rows themselves, sorted by the clustered key. A table without a clustered index is called a **heap**.
4. **Non-clustered index:** the leaf pages hold the index key plus a pointer to the full row. On a table with a clustered index, the pointer is the clustered key. On a heap, it is a **row id (RID)**, the physical address of the row.
5. **Seek or scan.** An **index seek** goes down the tree to the needed rows only. An **index scan** reads all leaf pages from start to end.
6. **Lookup.** Sometimes the non-clustered index does not hold every column the query needs. Then SQL Server does a **key lookup** for each row, or a **RID lookup** on a heap. Many lookups are slow.
7. **Statistics.** SQL Server keeps **statistics**, which are summaries of how values are spread in a column. It uses them to guess row counts and to decide between a seek and a scan.

```mermaid
flowchart TD
    Root[Root page: keys 1 to 30M] --> M1[Middle page: 1 to 10M]
    Root --> M2[Middle page: 10M to 20M]
    Root --> M3[Middle page: 20M to 30M]
    M2 --> L1[Leaf pages: rows or index entries]
    L1 -.->|non-clustered only: key lookup| CI[Clustered index row]
```

Main kinds of indexes:

| Kind | What it is | Use it for |
| --- | --- | --- |
| Clustered | The table itself, sorted by the key. One per table. | A narrow, unique, ever-increasing key like an `INT IDENTITY` |
| Non-clustered | A separate sorted copy of some columns plus a pointer | Columns in `WHERE`, `JOIN` and `ORDER BY` |
| Composite | An index on more than one column | Queries that filter on several columns together |
| Covering | An index that holds every column a query needs, often with `INCLUDE` | Hot queries, to avoid key lookups |
| Unique | Does not allow duplicate keys | Business keys like email or PAN number |
| Filtered | An index on some rows only, with a `WHERE` | Sparse data, like only active rows |
| Columnstore | Stores data by column, compressed | Reports and analytics over millions of rows |

## Code you would write at work

A typical order table and the indexes it needs. This runs on SQL Server 2008 and later because of the filtered index.

```sql
CREATE TABLE dbo.Orders (
    OrderId     INT IDENTITY(1,1) NOT NULL,
    CustomerId  INT NOT NULL,
    Status      TINYINT NOT NULL,
    OrderDate   DATETIME2 NOT NULL,
    Amount      DECIMAL(12,2) NOT NULL,
    CONSTRAINT PK_Orders PRIMARY KEY CLUSTERED (OrderId)  -- narrow, unique, always growing
);

-- Composite + covering: "orders of one customer, newest first, with amount"
CREATE NONCLUSTERED INDEX IX_Orders_CustomerId_OrderDate
ON dbo.Orders (CustomerId, OrderDate DESC)   -- equality column first, then the range/sort column
INCLUDE (Amount, Status);                    -- stored only at the leaf; avoids key lookups

-- Filtered: only 2% of rows are pending, so this index stays tiny
CREATE NONCLUSTERED INDEX IX_Orders_Pending
ON dbo.Orders (OrderDate)
WHERE Status = 1;
```

The query that uses the composite index with a seek and no lookup:

```sql
SELECT TOP (20) OrderId, OrderDate, Amount, Status
FROM dbo.Orders
WHERE CustomerId = @CustomerId          -- seek on the first key column
ORDER BY OrderDate DESC;                -- already sorted in the index, so no Sort step
```

The same index in EF Core code-first (EF Core 5 and later for `IncludeProperties`, a SQL Server-only option):

```csharp
modelBuilder.Entity<Order>()
    .HasIndex(o => new { o.CustomerId, o.OrderDate })
    .IncludeProperties(o => new { o.Amount, o.Status }); // becomes INCLUDE (...)
```

Checking fragmentation and deciding what to do:

```sql
SELECT OBJECT_NAME(ips.object_id) AS TableName, i.name AS IndexName,
       ips.avg_fragmentation_in_percent, ips.page_count
FROM sys.dm_db_index_physical_stats(DB_ID(), NULL, NULL, NULL, 'LIMITED') AS ips
JOIN sys.indexes AS i ON i.object_id = ips.object_id AND i.index_id = ips.index_id
WHERE ips.page_count > 1000;   -- small indexes do not matter

-- Common rule of thumb: 5-30% REORGANIZE, above 30% REBUILD
ALTER INDEX IX_Orders_CustomerId_OrderDate ON dbo.Orders REORGANIZE;
ALTER INDEX IX_Orders_CustomerId_OrderDate ON dbo.Orders REBUILD WITH (ONLINE = ON); -- ONLINE needs Enterprise or Azure SQL
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2005 | `INCLUDE` columns for covering indexes. Missing index DMVs added. A **DMV** (dynamic management view) is a system view that shows server state. | "INCLUDE lets me cover a query without making the key wide." |
| SQL Server 2008 | **Filtered indexes** and up to 999 non-clustered indexes per table. | "For sparse values I use a filtered index." |
| SQL Server 2012 and 2014 | 2012 added non-clustered columnstore indexes, read-only at first. 2014 added updatable clustered columnstore and inline `INDEX` syntax in `CREATE TABLE`. | "Columnstore is for reports, not for OLTP lookups." |
| SQL Server 2016 and 2017 | Non-clustered index key size up to 1,700 bytes (clustered stays 900). Updatable non-clustered columnstore on row tables. 2017 added resumable online index rebuild. | "On big tables we rebuild online, and on 2017+ we can pause and resume a rebuild." |
| SQL Server 2019 and later, Azure SQL Database | `OPTIMIZE_FOR_SEQUENTIAL_KEY` helps when many sessions insert at the end of an identity index. Resumable online index create. | "For heavy inserts on an identity key, 2019 has OPTIMIZE_FOR_SEQUENTIAL_KEY." |
| EF6 on .NET Framework | `[Index]` attribute (EF 6.1 and later) or `HasIndex` through `IndexAnnotation`. No `INCLUDE` support. | "In EF6 we wrote covering indexes in migration SQL by hand." |
| EF Core 5 to 10 | `HasIndex`, `IsUnique`, `HasFilter`, `IncludeProperties`. EF Core 5 added the `[Index]` attribute on the class. | "In EF Core I define indexes in the model, so migrations create them." |

## Interview questions

### Q1. What is the difference between a clustered and a non-clustered index?

**Say this first:** A clustered index sorts the table rows themselves by the key, so there is only one per table. A non-clustered index is a separate sorted structure that points back to the row. A table can have many non-clustered indexes.

<details>
<summary>Deeper answer</summary>

| | Clustered | Non-clustered |
| --- | --- | --- |
| How many per table | 1 | Up to 999 (SQL Server 2008 and later) |
| Leaf level holds | The full data rows | Index key + included columns + row pointer |
| Extra storage | None, it is the table | Yes, a separate copy |
| Created by default with | `PRIMARY KEY` (if no clustered index exists) | `UNIQUE` constraint |
| Best key | Narrow, unique, static, ever-increasing | Columns used to filter, join and sort |

Every non-clustered index stores the clustered key as its pointer. So a wide clustered key, like a long string, makes every other index bigger too.

</details>

**Follow-ups:**
- Can a primary key be non-clustered? (Yes: `PRIMARY KEY NONCLUSTERED`.)
- What is a heap, and when is it fine?
- What does a non-clustered index on a heap point to? (A RID.)

**Avoid saying:** "A primary key and a clustered index are the same thing." A primary key is a rule (unique, not null). The clustered index is how rows are stored. They are often on the same column, but not always.

### Q2. What is a covering index, and what does INCLUDE do?

**Say this first:** A covering index holds every column a query needs. So SQL Server answers the query from the index alone, with no key lookups. `INCLUDE` adds columns only at the leaf level, so they cover the query without making the key wider.

<details>
<summary>Deeper answer</summary>

Key columns are sorted and used for seeks. Included columns are not sorted. They are only carried along at the leaf. Put columns in the key if you filter or sort on them. Put columns in `INCLUDE` if you only select them.

Without `INCLUDE`, the plan for `SELECT Amount FROM Orders WHERE CustomerId = 5` is an index seek plus a key lookup for each row. With `INCLUDE (Amount)`, it is just the seek.

</details>

**Follow-ups:**
- Why not include every column? (The index becomes a second copy of the table, and every write updates it.)
- How do you spot a key lookup? (It is an operator in the actual execution plan.)

**Avoid saying:** "INCLUDE columns can be used for seeks." Only key columns support seeks.

### Q3. In a composite index, does the column order matter?

**Say this first:** Yes, a lot. The index is sorted by the first column, then by the second column within it. SQL Server can seek only when the query filters on the leading column. I put equality columns first, then range or sort columns.

<details>
<summary>Deeper answer</summary>

Index on `(CustomerId, OrderDate)`:

| Query filter | Can it seek? |
| --- | --- |
| `WHERE CustomerId = 5` | Yes |
| `WHERE CustomerId = 5 AND OrderDate >= '2026-01-01'` | Yes, on both columns |
| `WHERE OrderDate >= '2026-01-01'` | No, it must scan, because `OrderDate` is not the leading column |

It is like a phone book sorted by surname, then first name. You can find "Sharma, Priya" fast. You cannot find every "Priya" fast.

</details>

**Follow-ups:**
- Is an index on `(A, B)` the same as two indexes on `A` and on `B`?
- When would you put the more selective column first? (When both columns use equality, and the selective one helps other queries too.)

**Avoid saying:** "SQL Server reorders the columns for you."

### Q4. Why are too many indexes bad?

**Say this first:** Every insert, update and delete must also update each index on the table. So writes get slower, and the database uses more disk and memory. I add indexes for real slow queries and remove unused ones.

<details>
<summary>Deeper answer</summary>

To find unused indexes, check `sys.dm_db_index_usage_stats`. An index with many `user_updates` but almost no `user_seeks`, `user_scans` or `user_lookups` is a cost with no benefit. These numbers reset when SQL Server restarts, so check after the server has run a full business cycle.

Also check the missing index DMVs, like `sys.dm_db_missing_index_details`. They are hints, not orders. They often suggest overlapping indexes that you should merge into one.

</details>

**Follow-ups:**
- How do you find missing indexes?
- What is an overlapping or duplicate index?

**Avoid saying:** "Add an index on every column to be safe."

### Q5. What makes a query unable to use an index (non-SARGable)?

**Say this first:** A **SARGable** query is one where SQL Server can use an index seek on the filter. A function on the column, a leading wildcard, or a type mismatch makes it non-SARGable. Then SQL Server must scan.

<details>
<summary>Deeper answer</summary>

| Non-SARGable | SARGable rewrite |
| --- | --- |
| `WHERE YEAR(OrderDate) = 2026` | `WHERE OrderDate >= '2026-01-01' AND OrderDate < '2027-01-01'` |
| `WHERE LEFT(Name, 3) = 'Ram'` | `WHERE Name LIKE 'Ram%'` |
| `WHERE Name LIKE '%kumar'` | No easy fix. Consider full-text search. |
| `WHERE Amount * 1.18 > 1000` | `WHERE Amount > 1000 / 1.18` |
| `varchar` column compared with an `nvarchar` parameter | Use the same type as the column |

The last one often comes from .NET. `AddWithValue("@code", "A1")` sends `nvarchar`. If the column is `varchar`, SQL Server converts the column, not the parameter, and may scan. Fix: `cmd.Parameters.Add("@code", SqlDbType.VarChar, 10).Value = "A1";`. In EF, map such columns as non-Unicode.

</details>

**Follow-ups:**
- How do you see an implicit conversion? (A warning on the plan's root operator.)
- What does SARG stand for? (Search ARGument.)

**Avoid saying:** "LIKE never uses an index." `LIKE 'abc%'` can seek. Only a leading `%` cannot.

### Q6. Why is a GUID a poor clustered key?

**Say this first:** `NEWID()` makes random values, so each new row goes into a random place in the clustered index. That causes page splits and fragmentation. A GUID is also 16 bytes, so every non-clustered index gets bigger.

<details>
<summary>Deeper answer</summary>

A **page split** happens when a new row must go into a full page. SQL Server moves half the rows to a new page. This is extra work and leaves pages half empty.

Options:
- Keep the GUID as a non-clustered primary key, and cluster on an `INT IDENTITY` or `BIGINT IDENTITY`.
- Use `NEWSEQUENTIALID()` as a column default. It gives ever-increasing GUIDs on one machine.
- Generate sequential GUIDs in .NET. EF Core already does this for GUID keys by default.

</details>

**Follow-ups:**
- What is fill factor? (How full SQL Server fills each leaf page on rebuild. Leaving space can reduce page splits.)

**Avoid saying:** "GUIDs are always bad." They are fine as keys. They are a poor choice for the clustered key when random.

### Q7. What is the difference between index rebuild and reorganize?

**Say this first:** Reorganize fixes the order of leaf pages in place. It is light, always online and can be stopped anytime. Rebuild drops and recreates the index, fixes all fragmentation and updates its statistics. It is heavier, and it is online only on Enterprise edition or Azure SQL.

<details>
<summary>Deeper answer</summary>

**Fragmentation** means the logical order of pages does not match the physical order, or pages are half empty. The classic rule of thumb: reorganize between 5% and 30%, rebuild above 30%, ignore small indexes. On modern SSD storage, many DBAs care more about page fullness and fresh statistics than about the percentage.

A rebuild updates statistics for that index with a full scan. A reorganize does not update statistics, so run `UPDATE STATISTICS` after it. Many teams run Ola Hallengren's free maintenance scripts as a SQL Agent job.

</details>

**Follow-ups:**
- How often do you update statistics?
- What happens to a query plan when statistics are stale?

**Avoid saying:** "Rebuild every index every night." It wastes time and log space on indexes that do not need it.

### Q8. What are columnstore indexes?

**Say this first:** A columnstore index stores data column by column, compressed, instead of row by row. A report that sums one column over 100 million rows reads much less data. It is for analytics, not for single-row lookups.

<details>
<summary>Deeper answer</summary>

A normal index is a **rowstore**: each page holds whole rows. A **columnstore** groups about 1 million rows into a **rowgroup**, and stores each column of that group separately and compressed. Queries also run in **batch mode**, which processes many rows at once. Use a clustered columnstore for a big fact table in a data warehouse. Use a non-clustered columnstore on an OLTP table for real-time reports.

</details>

**Follow-ups:**
- When would you not use a columnstore? (Small tables, single-row lookups, very frequent single-row updates.)

**Avoid saying:** "Columnstore makes every query faster."

## Mistakes in real projects

1. **Function on an indexed column in `WHERE`.** For example `YEAR(OrderDate) = 2026` or `ISNULL(Status, 0) = 1`. The index is not used for a seek. Fix: use a range or a plain comparison on the raw column.
2. **`AddWithValue` with `varchar` columns.** The `nvarchar` parameter forces a conversion and a scan. Fix: give the exact `SqlDbType` and size.
3. **Composite index in the wrong order.** The range column comes first, so equality queries scan. Fix: equality columns first, then range and sort columns.
4. **Adding every "missing index" suggestion.** The table ends up with 20 overlapping indexes and slow inserts. Fix: merge suggestions and test with real workload.
5. **Random GUID as the clustered key.** Inserts cause page splits and fragmentation. Fix: cluster on an identity or a sequential GUID.

## Compare with

| | Clustered index | Non-clustered index | Columnstore index |
| --- | --- | --- | --- |
| Stores | The full rows, sorted | Key + included columns + pointer | Columns separately, compressed |
| Per table | One | Many | One clustered, or one non-clustered |
| Good for | Range reads on the key, the main access path | Filters, joins and sorts on other columns | Big aggregates and reports |
| Poor for | Random keys | Low-selectivity columns, like a yes/no flag | Single-row lookups |

## Where I used this

- Which slow query did you fix with an index? What did the plan show before and after?
- What is the clustered key of your biggest table? Is it a good choice?
- Have you removed an index? How did you prove nobody used it?
- Who runs index maintenance in your team, and how often?

## Remember this

- Clustered = the table itself, sorted, one per table. Non-clustered = a separate sorted copy plus a pointer.
- Covering index = no key lookups. `INCLUDE` adds columns at the leaf only.
- Composite index: equality columns first. Seeks need the leading column.
- Non-SARGable: functions on columns, leading `%`, type mismatch (`AddWithValue` and `varchar`).
- Every index speeds reads and slows writes. Remove unused ones.
