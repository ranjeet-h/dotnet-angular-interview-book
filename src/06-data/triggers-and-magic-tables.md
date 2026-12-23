# Triggers and magic tables

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An auditor asks two questions. Who changed the price of this product last week? What was the old price? Your app has three ways to change prices. There is the admin screen, a nightly import job and a support team script. Only the admin screen writes an audit log.

You need something that runs every time the data changes, no matter which app or script changed it. A trigger does that. It lives in the database, so nobody can skip it by using a different app.

## The idea in plain words

Think of the security guard at your housing society gate. Every time a vehicle comes in or goes out, the guard writes it in a register. The guard does not care who is driving. Nobody needs to remind the guard. It happens on every entry and every exit.

- The gate is the table.
- A vehicle coming in or going out is an `INSERT`, `UPDATE` or `DELETE`.
- The guard is the **trigger**.
- The register is your audit table.

A **trigger** is a special stored procedure that SQL Server runs by itself when an event happens on a table, a view or the database. You never call it with `EXEC`.

**Magic tables** are two temporary tables named `inserted` and `deleted`. They exist only while the trigger runs. They hold the new rows and the old rows.

## How it works

1. **A statement changes data.** For example, `UPDATE dbo.Products SET Price = 120 WHERE CategoryId = 5` changes 40 rows.
2. **SQL Server fills the magic tables.**
   - `inserted` holds the new version of each changed row.
   - `deleted` holds the old version of each changed row.
3. **The trigger runs once for the whole statement,** not once per row. In this example it runs one time and sees 40 rows in each magic table.
4. **The trigger runs inside the same transaction** as the statement. If the trigger fails or calls `ROLLBACK`, the original `UPDATE` is undone too.

What each magic table holds:

| Statement | `inserted` | `deleted` |
| --- | --- | --- |
| INSERT | the new rows | empty |
| DELETE | empty | the removed rows |
| UPDATE | rows after the change | rows before the change |

SQL Server has three families of triggers:

- **DML triggers** run on `INSERT`, `UPDATE` or `DELETE`. DML means Data Manipulation Language.
  - **AFTER trigger** (also written `FOR`): runs after the change is done and constraints pass. Only on tables.
  - **INSTEAD OF trigger:** runs in place of the change. The original change does not happen unless the trigger does it. Works on tables and views.
- **DDL triggers** run on schema changes like `CREATE TABLE`, `ALTER TABLE` or `DROP TABLE`. DDL means Data Definition Language.
- **Logon triggers** run when someone logs in to the server.

```mermaid
sequenceDiagram
    participant App
    participant Table as dbo.Products
    participant Trg as AFTER UPDATE trigger
    participant Audit as dbo.PriceAudit
    App->>Table: UPDATE 40 rows
    Table->>Trg: fire once (inserted = 40 new, deleted = 40 old)
    Trg->>Audit: INSERT 40 audit rows in one statement
    Trg-->>App: done, same transaction commits
```

## Code you would write at work

An audit trigger for price changes. It works on every SQL Server version from 2005 onward.

```sql
CREATE TRIGGER trg_Products_PriceAudit
ON dbo.Products
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;           -- the app should not see extra "rows affected"
    IF NOT UPDATE(Price) RETURN;  -- Price was not in the SET list, so skip the work

    INSERT INTO dbo.PriceAudit (ProductId, OldPrice, NewPrice, ChangedBy, ChangedAt)
    SELECT d.ProductId, d.Price, i.Price, SUSER_SNAME(), SYSUTCDATETIME()
    FROM inserted AS i
    JOIN deleted  AS d ON d.ProductId = i.ProductId   -- match new and old by key
    WHERE i.Price <> d.Price;   -- set-based: handles 1 row or 10,000 rows
END;
```

`UPDATE(Price)` is true when `Price` is in the `SET` list, even if the value did not change. That is why the `WHERE` clause compares the old and new values too.

An `INSTEAD OF DELETE` trigger for a soft delete. A **soft delete** marks a row as deleted instead of removing it.

```sql
CREATE TRIGGER trg_Customers_SoftDelete
ON dbo.Customers
INSTEAD OF DELETE
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE c SET IsDeleted = 1, DeletedAt = SYSUTCDATETIME()
    FROM dbo.Customers AS c
    JOIN deleted AS d ON d.CustomerId = c.CustomerId;  -- the rows someone tried to delete
END;
```

A DDL trigger that stops anyone from dropping a table in production:

```sql
CREATE TRIGGER trg_BlockDropTable
ON DATABASE
FOR DROP_TABLE
AS
BEGIN
    PRINT 'Dropping tables is not allowed. Ask the DBA team.';
    ROLLBACK;  -- undoes the DROP TABLE
END;
```

EF Core 7 and later save data with an `OUTPUT` clause. SQL Server does not allow a plain `OUTPUT` clause on a table that has a trigger, so you must tell EF Core about the trigger:

```csharp
// EF Core 7 and later: EF then saves without the plain OUTPUT clause for this table
modelBuilder.Entity<Product>()
    .ToTable(tb => tb.HasTrigger("trg_Products_PriceAudit"));
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2000 | DML triggers with `inserted` and `deleted`. AFTER and INSTEAD OF. | "Magic tables have been there for a very long time." |
| SQL Server 2005 to 2008 R2 | DDL triggers and logon triggers added. The `OUTPUT` clause added in 2005 also gives access to `inserted` and `deleted`. 2008 added **Change Data Capture (CDC)**, a built-in way to record changes from the transaction log. | "For audit we can use a trigger, the OUTPUT clause, or CDC." |
| SQL Server 2016 and later, Azure SQL Database | **Temporal tables**: SQL Server keeps every old version of a row in a history table by itself. Since 2016 SP1, CDC also works in Standard edition. | "For a full history of a table, I prefer a temporal table over a hand-written audit trigger." |
| EF6 on .NET Framework | EF6 reads the new identity with `SCOPE_IDENTITY()`, so triggers do not break saves. | "With EF6 our audit triggers worked without any extra setup." |
| EF Core 7 to 10 | EF uses `OUTPUT` to read back values. A table with a trigger needs `HasTrigger(...)`, or `SaveChanges` fails. | "When we moved to EF Core 7, we added HasTrigger for tables with triggers." |

## Interview questions

### Q1. What are magic tables in SQL Server?

**Say this first:** Magic tables are the `inserted` and `deleted` tables. SQL Server creates them while a trigger runs. `inserted` has the new rows and `deleted` has the old rows, so an `UPDATE` fills both.

<details>
<summary>Deeper answer</summary>

They have the same columns as the table the trigger is on. You can read them, but you cannot change them. They are also available in the `OUTPUT` clause of `INSERT`, `UPDATE`, `DELETE` and `MERGE`, outside triggers:

```sql
-- This form fails if the table has an enabled trigger. Then use OUTPUT ... INTO a table.
UPDATE dbo.Products SET Price = Price * 1.10
OUTPUT deleted.Price AS OldPrice, inserted.Price AS NewPrice
WHERE CategoryId = 5;
```

</details>

**Follow-ups:**
- Which magic table is empty for an INSERT? (`deleted`.)
- Can you use magic tables outside a trigger? (Yes, in the `OUTPUT` clause.)

**Avoid saying:** "There is a magic table called updated." There is no `updated` table. An update fills `deleted` with old rows and `inserted` with new rows.

### Q2. What is the difference between AFTER and INSTEAD OF triggers?

**Say this first:** An AFTER trigger runs after the change has happened and passed the constraints. An INSTEAD OF trigger runs in place of the change, so the change only happens if the trigger does it. Only INSTEAD OF triggers work on views.

<details>
<summary>Deeper answer</summary>

| | AFTER (FOR) | INSTEAD OF |
| --- | --- | --- |
| When it runs | After the change and after constraints | Before constraints, in place of the change |
| On views | No | Yes |
| How many per action | Many per table | One per action per table or view |
| Typical use | Audit, keep a summary table in sync | Soft delete, make a complex view updatable |

If a constraint fails, an AFTER trigger never runs, because the statement fails first.

</details>

**Follow-ups:**
- How do you control the order of several AFTER triggers? (`sp_settriggerorder` can set the first and last one.)
- How do you make a view with a join updatable? (An INSTEAD OF trigger.)

**Avoid saying:** "INSTEAD OF runs before the change and then the change runs." The original change does not run at all.

### Q3. Does a trigger run once per row or once per statement?

**Say this first:** Once per statement. If an `UPDATE` changes 500 rows, the trigger runs one time and the magic tables hold 500 rows. So trigger code must be set-based and handle many rows.

<details>
<summary>Deeper answer</summary>

A common bug:

```sql
-- WRONG: picks one random row when many rows change
DECLARE @Id INT;
SELECT @Id = ProductId FROM inserted;
INSERT INTO dbo.PriceAudit (ProductId) VALUES (@Id);
```

This works in testing with one row. In production, a bulk update writes only one audit row. The fix is `INSERT ... SELECT ... FROM inserted JOIN deleted`, like the example above. A trigger also runs when zero rows change, so some teams check `IF @@ROWCOUNT = 0 RETURN;` as the very first line.

</details>

**Follow-ups:**
- How would you write the trigger to handle many rows?
- Does the trigger run if the UPDATE changes 0 rows? (Yes.)

**Avoid saying:** "SQL Server has row-level triggers like Oracle." SQL Server has only statement-level triggers.

### Q4. What are the disadvantages of triggers?

**Say this first:** Triggers are hidden. A developer reading the C# code does not know a trigger runs. They make every write slower, they hold locks longer and they are hard to debug. I use them only for audit or rules that must hold for every app.

<details>
<summary>Deeper answer</summary>

- **Hidden logic:** a bug in a trigger looks like a bug in the `INSERT`.
- **Longer transactions:** the trigger runs inside the same transaction, so locks are held until it ends.
- **Nesting:** a trigger can change another table that has its own trigger. SQL Server allows nesting up to 32 levels.
- **Not always fired:** `TRUNCATE TABLE` does not fire DELETE triggers. `BULK INSERT` and `SqlBulkCopy` do not fire triggers unless you ask with `FIRE_TRIGGERS`.
- **ORM issues:** EF Core 7 and later need `HasTrigger` on such tables.

Alternatives: temporal tables for history, CDC for change feeds, the `OUTPUT` clause, or logic in the application layer.

</details>

**Follow-ups:**
- What are nested and recursive triggers?
- Does `TRUNCATE` fire a delete trigger? (No.)

**Avoid saying:** "Triggers are always bad." They are the right tool when every app must follow a rule.

### Q5. What happens if you call ROLLBACK inside a trigger?

**Say this first:** It rolls back the whole transaction, including the statement that fired the trigger. SQL Server also stops the batch. The caller sees an error that says the transaction ended in the trigger.

<details>
<summary>Deeper answer</summary>

The trigger and the statement share one transaction. A `ROLLBACK` there undoes everything since the outer `BEGIN TRANSACTION`, not just the trigger's work. A cleaner way is to `THROW` an error with a clear message. That way the caller's `TRY...CATCH` decides what to do.

```sql
IF EXISTS (SELECT 1 FROM inserted WHERE Price < 0)
    THROW 50001, 'Price cannot be negative.', 1;
```

For a simple rule like this, a `CHECK` constraint is better than a trigger.

</details>

**Follow-ups:**
- When would you use a CHECK constraint instead of a trigger?

**Avoid saying:** "ROLLBACK in a trigger only undoes the trigger's own changes."

### Q6. What are DDL triggers and logon triggers used for?

**Say this first:** A DDL trigger runs on schema changes like `CREATE`, `ALTER` or `DROP`. Teams use it to log or block schema changes. A logon trigger runs when someone logs in, for example to limit logins outside office hours.

<details>
<summary>Deeper answer</summary>

DDL triggers do not have `inserted` and `deleted`. They read event details with the `EVENTDATA()` function, which returns XML. It holds the command text, the login and the time. Be careful with logon triggers. A bug in one can stop every login, including yours. The fix then is the **Dedicated Admin Connection (DAC)**, a special admin connection that skips logon triggers.

</details>

**Follow-ups:**
- What does `EVENTDATA()` return?

**Avoid saying:** "DDL triggers use the inserted table."

### Q7. How else can you audit changes without triggers?

**Say this first:** On SQL Server 2016 and later, I would use a temporal table. SQL Server keeps every old version of each row in a history table. I can then query the data as it was at any time with `FOR SYSTEM_TIME AS OF`.

<details>
<summary>Deeper answer</summary>

```sql
SELECT ProductId, Price
FROM dbo.Products
FOR SYSTEM_TIME AS OF '2026-12-01T00:00:00'  -- data as it was on that date (UTC)
WHERE ProductId = 42;
```

Other options:
- **Change Data Capture (CDC):** reads the transaction log and writes changes to change tables. Good for feeding other systems.
- **Change Tracking:** records only which rows changed, not the old values. Good for sync.
- **Application audit:** EF Core `SaveChanges` override, or an interceptor that writes audit rows. Easy to test, but scripts that skip the app are not audited.

Temporal tables do not record who made the change. You add a column for that, filled by the app.

</details>

**Follow-ups:**
- What is the difference between CDC and Change Tracking?
- How would you audit in EF Core? (Override `SaveChanges` or use a `SaveChangesInterceptor`.)

**Avoid saying:** "Only triggers can audit data."

## Mistakes in real projects

1. **Trigger that handles only one row.** It reads `inserted` into a variable. Bulk updates lose audit rows. Fix: use set-based `INSERT ... SELECT` with a join.
2. **Heavy work in a trigger.** Sending email or calling a linked server inside a trigger makes every insert slow and can block. Fix: write a row to a queue table, and let a background job do the work.
3. **Forgetting `SET NOCOUNT ON`.** Old ADO.NET code reads the wrong "rows affected" count. Fix: add it as the first line.
4. **Moving to EF Core 7 or later without `HasTrigger`.** `SaveChanges` starts failing on tables with triggers. Fix: configure `HasTrigger` for each such table.
5. **Expecting a trigger to run on `TRUNCATE` or bulk loads.** The audit has gaps. Fix: use `FIRE_TRIGGERS` for bulk loads, and block `TRUNCATE` with permissions.

## Compare with

| | Trigger | Stored procedure | CHECK constraint | Temporal table |
| --- | --- | --- | --- | --- |
| How it starts | By itself, on an event | You call it with `EXEC` | By itself, on every write | By itself, on every change |
| Can see old and new values | Yes, `deleted` and `inserted` | No | Only the new row | Keeps all old versions |
| Best for | Audit, cross-table rules | Jobs with many steps | Simple rules on one row | Full history of a table |

## Where I used this

- Does your current database have triggers? What does each one do, and who wrote them?
- Did a trigger ever cause a slow insert or a strange bug? How did you find it?
- How does your project audit data changes: triggers, temporal tables or app code?
- If you moved to EF Core, did you hit the `HasTrigger` error?

## Remember this

- `inserted` = new rows, `deleted` = old rows. An UPDATE fills both. There is no `updated` table.
- A trigger runs once per statement, inside the same transaction. Write it set-based.
- AFTER runs after the change. INSTEAD OF replaces it and works on views.
- `TRUNCATE` and default bulk loads do not fire triggers.
- Modern audit: temporal tables (2016+). EF Core 7+ needs `HasTrigger` on tables with triggers.
