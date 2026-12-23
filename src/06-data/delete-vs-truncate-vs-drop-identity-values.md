# DELETE vs TRUNCATE vs DROP, identity values

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A tester asks you to clear a staging table before each test run. You run `DELETE FROM dbo.ImportStaging`. It takes 10 minutes on 20 million rows, and the log file grows by 15 GB. A senior colleague says, "Use TRUNCATE." It finishes in one second.

The next week, someone uses `TRUNCATE` on a table with an audit trigger, and the audit has no record of it. Another person runs `DROP` by mistake, and the table is gone with all its indexes and permissions. These three commands look alike but do very different things. This is one of the most common SQL questions in Indian interviews.

## The idea in plain words

Think of a register book in an office.

- **DELETE** is like striking out entries one by one with a pen. You can choose which lines to strike. Each strike is written in a log. It is slow for a thick book. The page numbers keep going from where they stopped.
- **TRUNCATE** is like tearing out all the filled pages at once and keeping the cover. It is fast. The numbering starts again from page 1.
- **DROP** is like throwing the whole book away, cover and all. There is no book left to write in.

**DELETE** removes rows, all of them or only the ones matching a `WHERE`.

**TRUNCATE TABLE** removes all rows by freeing the data pages, and resets the identity counter.

**DROP TABLE** removes the table itself: its data, structure, indexes, triggers and permissions.

An **identity column** is a number column that SQL Server fills by itself on each insert, like `OrderId INT IDENTITY(1,1)`. The first number is the **seed** and the step is the **increment**.

## How it works

1. **DELETE is a DML command.** DML means Data Manipulation Language, the commands that change rows. It finds each matching row, writes it to the transaction log, and removes it. It fires DELETE triggers. The identity counter does not change.
2. **TRUNCATE is a DDL command.** DDL means Data Definition Language, the commands that change structure. It does not touch rows one by one. It frees the data pages and logs only that the pages were freed. It resets the identity counter to the seed.
3. **DROP is a DDL command.** It removes the table and everything attached to it.
4. **All three can be rolled back** if you run them inside an explicit transaction. In SQL Server, DDL commands are transactional too.

| Point | DELETE | TRUNCATE | DROP |
| --- | --- | --- | --- |
| Type | DML | DDL | DDL |
| Removes | Some or all rows | All rows | The whole table |
| `WHERE` allowed | Yes | No (2016+ can truncate chosen partitions) | No |
| Logging | Every row | Only page deallocations | Only page deallocations and metadata |
| Speed on big tables | Slow | Very fast | Very fast |
| Fires DELETE triggers | Yes | No | No |
| Identity counter | Keeps going | Resets to the seed | Gone with the table |
| Table referenced by a foreign key | Works, if no child rows break | Not allowed | Not allowed |
| Rollback inside a transaction | Yes | Yes | Yes |
| Permission needed | `DELETE` | `ALTER` on the table | `ALTER` on the schema, or `CONTROL` on the table |
| Structure, indexes, permissions | Kept | Kept | Removed |

```mermaid
flowchart TD
    Q{What do you want to remove?}
    Q -->|Some rows| D[DELETE with WHERE]
    Q -->|All rows, keep the table| T{Foreign keys point to it, or triggers must fire?}
    T -->|Yes| D2[DELETE in batches]
    T -->|No| TR[TRUNCATE TABLE]
    Q -->|The table itself| DR[DROP TABLE]
```

## Code you would write at work

How identity values behave after each command. This runs on SQL Server 2005 and later.

```sql
CREATE TABLE dbo.Demo (Id INT IDENTITY(1,1) PRIMARY KEY, Name VARCHAR(10));
INSERT INTO dbo.Demo (Name) VALUES ('A'), ('B'), ('C');   -- Ids 1, 2, 3

DELETE FROM dbo.Demo;                        -- table empty, counter still at 3
INSERT INTO dbo.Demo (Name) VALUES ('D');    -- Id = 4

TRUNCATE TABLE dbo.Demo;                     -- table empty, counter back to the seed
INSERT INTO dbo.Demo (Name) VALUES ('E');    -- Id = 1
```

Deleting many old rows without filling the log or locking the whole table:

```sql
DECLARE @BatchSize INT = 4000;   -- under about 5,000 locks, so no lock escalation
WHILE 1 = 1
BEGIN
    DELETE TOP (@BatchSize) FROM dbo.AuditLog
    WHERE CreatedAt < DATEADD(year, -2, SYSUTCDATETIME());
    IF @@ROWCOUNT < @BatchSize BREAK;   -- last batch done
END;
```

Getting the new identity value back in C#. `SCOPE_IDENTITY()` returns a `numeric` type, so cast it:

```csharp
// .NET Framework 4.x and modern .NET
const string sql = @"INSERT INTO dbo.Orders (CustomerId, Amount) VALUES (@CustomerId, @Amount);
                     SELECT CAST(SCOPE_IDENTITY() AS INT);";  // the id from THIS insert only
using (var cmd = new SqlCommand(sql, conn))
{
    cmd.Parameters.Add("@CustomerId", SqlDbType.Int).Value = customerId;
    cmd.Parameters.Add("@Amount", SqlDbType.Decimal).Value = amount;
    int newId = (int)cmd.ExecuteScalar();
}
```

For many rows at once, use `OUTPUT` with `INTO`. A plain `OUTPUT` is not allowed if the table has a trigger.

```sql
DECLARE @NewIds TABLE (OrderId INT);
INSERT INTO dbo.Orders (CustomerId, Amount)
OUTPUT inserted.OrderId INTO @NewIds        -- works even when the table has triggers
SELECT CustomerId, Amount FROM dbo.ImportStaging;
SELECT OrderId FROM @NewIds;
```

Safe re-runnable scripts (SQL Server 2016 and later):

```sql
DROP TABLE IF EXISTS dbo.ImportStaging;   -- no error if it is already gone
```

In EF Core 7 and later, `ExecuteDelete` sends one `DELETE` to SQL Server without loading rows:

```csharp
await db.AuditLogs.Where(a => a.CreatedAt < cutoff).ExecuteDeleteAsync(); // no change tracking
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2005 to 2008 R2 | DELETE, TRUNCATE and DROP as in the table above. `SCOPE_IDENTITY()`, `@@IDENTITY`, `IDENT_CURRENT()`. `OUTPUT` clause added in 2005. | "The rules for these three have not changed in years." |
| SQL Server 2012 | `SEQUENCE` objects added. Identity values are cached, so after a restart or failover you may see a jump, like 1000 extra for `INT`. | "Identity gaps after a restart are normal from 2012. Identity is not a gap-free counter." |
| SQL Server 2016 | `DROP ... IF EXISTS`. `TRUNCATE TABLE ... WITH (PARTITIONS (...))` to truncate only some partitions. | "On 2016+ our scripts use DROP TABLE IF EXISTS." |
| SQL Server 2017 and later, Azure SQL Database | `ALTER DATABASE SCOPED CONFIGURATION SET IDENTITY_CACHE = OFF` stops the restart jumps, with some insert speed cost. | "If the business hates gaps, we can turn off the identity cache, but gaps from rollbacks still happen." |
| EF6 on .NET Framework | EF reads the new key with `SCOPE_IDENTITY()`. Deleting means loading entities, then `Remove`, then `SaveChanges`. | "In EF6, bulk deletes were slow, so we used a stored procedure or ExecuteSqlCommand." |
| EF Core 7 to 10 | `ExecuteDelete` and `ExecuteUpdate` run set-based SQL. EF reads new keys with `OUTPUT`. `UseHiLo()` can hand out keys from a sequence in blocks. | "In EF Core 7+, I use ExecuteDelete for bulk deletes." |

## Interview questions

### Q1. What is the difference between DELETE, TRUNCATE and DROP?

**Say this first:** DELETE removes rows one by one, can use `WHERE`, fires triggers and keeps the identity counter. TRUNCATE removes all rows at once by freeing pages, resets the identity and does not fire triggers. DROP removes the whole table, including its structure.

<details>
<summary>Deeper answer</summary>

Also mention:
- TRUNCATE cannot be used on a table that a foreign key points to. DELETE can, as long as no child rows would break.
- TRUNCATE needs `ALTER` permission, which is more than `DELETE` permission.
- TRUNCATE also cannot be used on a table that is part of an indexed view, or that is published for replication.
- All three can be rolled back inside a transaction.

</details>

**Follow-ups:**
- Which one is faster, and why?
- Which one resets the identity?
- Can you truncate a table with a foreign key? (Not if another table's foreign key points to it.)

**Avoid saying:** "TRUNCATE cannot be rolled back." In SQL Server it can, inside a transaction. That is true for some other databases, like Oracle.

### Q2. Can TRUNCATE be rolled back?

**Say this first:** Yes. In SQL Server, TRUNCATE is logged, but it logs page deallocations, not each row. If it runs inside `BEGIN TRANSACTION`, a `ROLLBACK` brings all the rows back.

<details>
<summary>Deeper answer</summary>

```sql
BEGIN TRANSACTION;
TRUNCATE TABLE dbo.Demo;
SELECT COUNT(*) FROM dbo.Demo;   -- 0
ROLLBACK;
SELECT COUNT(*) FROM dbo.Demo;   -- back to the old count
```

The freed pages are not reused until the transaction commits. That is how SQL Server can undo it. After a commit, only a backup can bring the rows back.

</details>

**Follow-ups:**
- Is TRUNCATE minimally logged? (It logs only page deallocations, so it writes very little to the log.)

**Avoid saying:** "TRUNCATE is not logged at all." It is logged, just very lightly.

### Q3. What is the difference between SCOPE_IDENTITY, @@IDENTITY and IDENT_CURRENT?

**Say this first:** `SCOPE_IDENTITY()` gives the last identity created in my session and my scope, so it is the safe choice. `@@IDENTITY` gives the last one in my session from any scope, so a trigger can change it. `IDENT_CURRENT('table')` gives the last one for a table from any session.

<details>
<summary>Deeper answer</summary>

Example: you insert into `Orders` and get Id 100. An audit trigger then inserts into `OrderAudit` and gets Id 5000.

| Function | Returns | Why |
| --- | --- | --- |
| `SCOPE_IDENTITY()` | 100 | Same session, same scope (your statement) |
| `@@IDENTITY` | 5000 | Same session, but the trigger's insert came last |
| `IDENT_CURRENT('dbo.Orders')` | 100, or higher if another user inserted after you | Any session |

For many rows at once, use the `OUTPUT` clause. It returns every new id, not just the last one.

</details>

**Follow-ups:**
- Why is `IDENT_CURRENT` unsafe for "my new id"? (Another user may insert between your insert and your read.)
- How does EF get the new id?

**Avoid saying:** "@@IDENTITY is the same as SCOPE_IDENTITY." They differ when a trigger inserts into another identity table.

### Q4. Why are there gaps in identity values?

**Say this first:** Identity is not a gap-free counter. Values are used even when an insert fails or rolls back. Deleted rows leave gaps. From SQL Server 2012, a restart can also jump the counter by up to 1000 for `INT`, because values are cached.

<details>
<summary>Deeper answer</summary>

```sql
BEGIN TRAN;
INSERT INTO dbo.Demo (Name) VALUES ('X');   -- say the last Id was 1: X takes Id 2
ROLLBACK;
INSERT INTO dbo.Demo (Name) VALUES ('Y');   -- Y gets Id 3; 2 is never reused
```

Sometimes the business needs a gap-free number, like an invoice series with no missing numbers. Do not use identity for that. Keep a separate counter table and update it inside the same transaction as the invoice insert. That costs some speed, because inserts must wait for the counter row.

</details>

**Follow-ups:**
- How do you turn off the identity cache? (`IDENTITY_CACHE = OFF`, SQL Server 2017 and later.)
- Is an identity column always unique? (Only with a primary key or unique constraint. `RESEED` or `IDENTITY_INSERT` can create duplicates.)

**Avoid saying:** "Identity guarantees numbers with no gaps."

### Q5. How do you reset or set an identity value?

**Say this first:** I use `DBCC CHECKIDENT` with `RESEED` to change the counter. To insert my own value into an identity column, I turn on `SET IDENTITY_INSERT` for that table. Then I insert with a column list and turn it off again.

<details>
<summary>Deeper answer</summary>

```sql
DBCC CHECKIDENT ('dbo.Demo', NORESEED);    -- show the current value, change nothing
DBCC CHECKIDENT ('dbo.Demo', RESEED, 0);   -- set the current value to 0

SET IDENTITY_INSERT dbo.Demo ON;           -- only one table per session at a time
INSERT INTO dbo.Demo (Id, Name) VALUES (500, 'Moved'); -- column list is required
SET IDENTITY_INSERT dbo.Demo OFF;
```

A tricky detail with `RESEED, 0`:
- If rows were inserted since the table was created, and you then emptied it with DELETE, the next insert gets **1** (seed value plus increment).
- If the table is new, or was emptied with TRUNCATE, the next insert gets **0** (the reseed value itself).

</details>

**Follow-ups:**
- When would you use `IDENTITY_INSERT`? (Copying data between environments and keeping the same ids.)

**Avoid saying:** "TRUNCATE and RESEED 0 give the same result." After TRUNCATE, `RESEED 0` makes the next id 0, not 1.

### Q6. What is the difference between IDENTITY and SEQUENCE?

**Say this first:** Identity belongs to one column of one table. A `SEQUENCE`, from SQL Server 2012, is a separate object that many tables can share. I can get the next value before inserting, with `NEXT VALUE FOR`.

<details>
<summary>Deeper answer</summary>

```sql
CREATE SEQUENCE dbo.InvoiceNumbers AS INT START WITH 1000 INCREMENT BY 1;
DECLARE @No INT = NEXT VALUE FOR dbo.InvoiceNumbers;   -- know the number before the insert
INSERT INTO dbo.Invoices (InvoiceNo, Amount) VALUES (@No, 2500);
```

| | IDENTITY | SEQUENCE |
| --- | --- | --- |
| Belongs to | One column in one table | The schema; any table can use it |
| Get value before insert | No | Yes |
| Restart | `DBCC CHECKIDENT` | `ALTER SEQUENCE ... RESTART` |
| Gaps | Yes | Yes |

EF Core's `UseHiLo()` uses a sequence to give out blocks of keys. So the app knows ids before it saves.

</details>

**Follow-ups:**
- Can a sequence cycle back to the start? (Yes, with `CYCLE`.)

**Avoid saying:** "SEQUENCE has no gaps." It caches values too, so it can have gaps.

### Q7. How do you delete duplicate rows and keep one?

**Say this first:** I number the rows in each duplicate group with `ROW_NUMBER()` in a CTE. Then I delete the rows where the number is greater than 1. The CTE lets me delete through it straight from the table.

<details>
<summary>Deeper answer</summary>

```sql
WITH Numbered AS (
    SELECT ROW_NUMBER() OVER (PARTITION BY Email ORDER BY CreatedAt) AS rn
    FROM dbo.Customers
)
DELETE FROM Numbered WHERE rn > 1;   -- keeps the oldest row for each email
```

After cleaning, add a unique index on `Email`, so duplicates cannot come back.

</details>

**Follow-ups:**
- How would you only find duplicates? (`GROUP BY Email HAVING COUNT(*) > 1`.)

**Avoid saying:** "Use TRUNCATE and reload." That loses all the data and is risky in production.

## Mistakes in real projects

1. **One huge `DELETE` on a big table.** The log fills up, the table gets locked and users wait. Fix: delete in batches, or `TRUNCATE` when you need to clear everything.
2. **`DELETE` without `WHERE` on production.** Every row is gone. Fix: write the `WHERE` first, run it as a `SELECT` to check the count, and wrap the change in a transaction.
3. **`@@IDENTITY` after an insert on a table with a trigger.** The app gets the trigger's id and links rows wrongly. Fix: use `SCOPE_IDENTITY()` or `OUTPUT`.
4. **Using identity as an invoice number.** Auditors find gaps. Fix: a separate counter table updated in the same transaction.
5. **Expecting `TRUNCATE` to fire an audit trigger.** The audit misses the change. Fix: control `TRUNCATE` with permissions, or use `DELETE` where audit matters.

## Compare with

| | `SCOPE_IDENTITY()` | `@@IDENTITY` | `IDENT_CURRENT('t')` | `OUTPUT inserted.Id` |
| --- | --- | --- | --- | --- |
| Session | Mine | Mine | Any | Mine |
| Scope | Mine | Any, including triggers | Any | My statement |
| Rows | Last one | Last one | Last one | Every new row |
| Use it for | The id of my single insert | Almost never | Admin checks only | Multi-row inserts |

## Where I used this

- How do you clear staging or test tables in your project: DELETE or TRUNCATE? Why?
- How does your code get the new id after an insert, in ADO.NET or EF6?
- Did you ever see identity gaps or jumps? How did you explain them to the business?
- Have you deleted millions of old rows? How did you avoid blocking?

## Remember this

- DELETE: rows, `WHERE`, triggers fire, identity keeps going, logs every row.
- TRUNCATE: all rows, fast, resets identity, no triggers, not allowed if a foreign key points to the table.
- DROP: the whole table is gone. All three can be rolled back inside a transaction.
- Use `SCOPE_IDENTITY()` or `OUTPUT`, not `@@IDENTITY`.
- Identity has gaps. It is not for gap-free numbers like invoices.
