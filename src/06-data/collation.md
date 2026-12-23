# Collation

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A user signs up as `Ravi@Mail.com`. Later the same user logs in as `ravi@mail.com`. Should the database treat these as the same email? Your answer depends on the collation.

Another team copies a database to a new server. Now a stored procedure that joins a temp table fails with "Cannot resolve the collation conflict". Nothing in the code changed. Only the server default changed.

Collation decides how SQL Server compares and sorts text. You meet it in login checks, unique indexes, `ORDER BY`, joins and server moves.

## The idea in plain words

Think of a school register. One teacher writes names in A to Z order and treats "anil" and "Anil" as one student. Another teacher keeps capital and small letters apart. A third teacher also treats "José" and "Jose" as different. Each teacher follows a different rule book.

A **collation** is that rule book for text in SQL Server. It sets the sort order, whether case matters, whether accents matter, and which code page stores `char` and `varchar` text.

## How it works

1. **The name tells you the rules.** Take `Latin1_General_CI_AS`. `Latin1_General` is the language rule set. `CI` means case-insensitive. `AS` means accent-sensitive.
2. **The common flags.** `CS` means case matters. `AI` means accents do not matter. `KS` (kana-sensitive) and `WS` (width-sensitive) matter for Japanese text. `_BIN2` compares the raw code point of each character. `_UTF8` stores `varchar` as UTF-8.
3. **Collation has four levels.** The server level is set at install. It is used by system databases, including `tempdb`. Each database has its own default. Each text column can have its own collation. One expression can use another collation with the `COLLATE` clause.
4. **The closest level wins.** A column collation beats the database default. A `COLLATE` clause in a query beats the column.
5. **Two families exist.** Windows collations look like `Latin1_General_CI_AS`. SQL collations start with `SQL_`, like `SQL_Latin1_General_CP1_CI_AS`. SQL collations are older and kept for backward compatibility.
6. **Setup picks a default from the Windows locale.** On a US English machine, it is `SQL_Latin1_General_CP1_CI_AS`. Many servers you meet at work have this default.

```mermaid
flowchart TD
    S[Server collation: set at install, used by tempdb] --> D[Database default collation]
    D --> C[Column collation]
    C --> E[COLLATE clause in one expression]
    E --> R[The closest level decides the comparison]
```

## Code you would write at work

Check the collation at each level (works on SQL Server 2005 and later, and on Azure SQL):

```sql
SELECT SERVERPROPERTY('Collation') AS ServerCollation;
SELECT DATABASEPROPERTYEX(DB_NAME(), 'Collation') AS DatabaseCollation;

SELECT name, collation_name
FROM sys.columns
WHERE object_id = OBJECT_ID('dbo.Users') AND collation_name IS NOT NULL; -- only text columns
```

Run a case-sensitive check in a case-insensitive database. You change one comparison, not the whole column:

```sql
-- The database is CI, but the password reset token must match exactly
SELECT UserId
FROM dbo.ResetTokens
WHERE Token = @Token COLLATE Latin1_General_CS_AS;
```

Fix the temp table collation conflict. `tempdb` uses the server collation, so a temp table may not match your database:

```sql
CREATE TABLE #Codes
(
    Code VARCHAR(20) COLLATE DATABASE_DEFAULT  -- use this database's collation, not tempdb's
);

SELECT p.ProductId
FROM dbo.Products p
JOIN #Codes c ON c.Code = p.Code;               -- no "collation conflict" error now
```

Set a collation on a column, and change one later:

```sql
CREATE TABLE dbo.Users
(
    UserId INT IDENTITY PRIMARY KEY,
    Email  NVARCHAR(256) COLLATE Latin1_General_CI_AS NOT NULL,
    CONSTRAINT UQ_Users_Email UNIQUE (Email)   -- 'A@x.com' and 'a@x.com' count as the same value
);

-- To change a column you must drop and re-create the indexes and constraints that use it first
ALTER TABLE dbo.Users DROP CONSTRAINT UQ_Users_Email;
ALTER TABLE dbo.Users ALTER COLUMN Email NVARCHAR(256) COLLATE Latin1_General_CS_AS NOT NULL;
ALTER TABLE dbo.Users ADD CONSTRAINT UQ_Users_Email UNIQUE (Email);
```

In EF Core 5 and later, you can set the collation from C#:

```csharp
protected override void OnModelCreating(ModelBuilder modelBuilder)
{
    modelBuilder.UseCollation("Latin1_General_CI_AS");          // database default
    modelBuilder.Entity<ResetToken>()
        .Property(t => t.Token)
        .UseCollation("Latin1_General_CS_AS");                  // this column is case-sensitive
}

// One query only: EF.Functions.Collate (EF Core 5 and later)
var user = await db.Users
    .Where(u => EF.Functions.Collate(u.Email, "Latin1_General_CS_AS") == email)
    .FirstOrDefaultAsync();
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2005 and older | Collation levels and the `COLLATE` clause already exist. Older collation versions (80 and 90) are used. | "Collation is an old feature. The rules have been the same for years." |
| SQL Server 2008 | Version 100 collations arrive, such as `Latin1_General_100_CI_AS`. They have newer sort rules. | "For a new database I pick a newer collation version, not the old default, if the team agrees." |
| SQL Server 2012 | Supplementary character collations (`_SC`) arrive. They handle emoji and rare characters correctly in functions like `LEN`. | "With `_SC`, string functions treat emoji as one character, not two." |
| SQL Server 2017 | Version 140 collations arrive for Japanese. | "Newer versions add more language collations. I check the docs when I need one." |
| SQL Server 2019 and later | UTF-8 collations (`_UTF8`) arrive. A `varchar` column can then store any Unicode text. | "With a UTF-8 collation, `varchar` can hold Hindi or Marathi text. Before that we needed `nvarchar`." |
| Azure SQL Database | Default is `SQL_Latin1_General_CP1_CI_AS`. You choose the collation when you create the database. Changing it later is hard, so check the docs. | "In Azure SQL we set collation at create time, in the Bicep or ARM template, so every environment matches." |
| .NET Framework and .NET | C# `==` on strings is always ordinal and case-sensitive. The database collation does not change C# rules. | "EF sends the comparison to SQL Server, so the collation decides. In memory, C# decides." |

## Interview questions

### Q1. What is collation in SQL Server?

**Say this first:** Collation is the set of rules SQL Server uses to compare and sort text. It decides if case matters, if accents matter, and the sort order. For `char` and `varchar` it also decides the code page.

<details>
<summary>Deeper answer</summary>

Collation affects every place where SQL Server compares text. That includes `WHERE`, `JOIN`, `ORDER BY`, `GROUP BY`, `DISTINCT`, unique indexes and primary keys on text columns.

For example, in `SQL_Latin1_General_CP1_CI_AS`:

- `CP1` means code page 1252 for non-Unicode text.
- `CI` means `'abc' = 'ABC'` is true.
- `AS` means `'resume' = 'résumé'` is false.

It also affects storage. For `varchar` columns, the code page decides which characters can be stored at all. A character outside the code page becomes `?`.

</details>

**Follow-ups:**
- At what levels can you set collation?
- What collation does your project use?

**Avoid saying:** "Collation is the character set." It includes the character set for `varchar`, but it is mainly about comparing and sorting.

### Q2. What do CI, CS, AI and AS mean?

**Say this first:** CI is case-insensitive and CS is case-sensitive. AI is accent-insensitive and AS is accent-sensitive. Most databases use CI and AS, so `'Ravi' = 'ravi'` is true but `'José' = 'Jose'` is false.

<details>
<summary>Deeper answer</summary>

There are a few more flags:

- **KS** (kana-sensitive) and **WS** (width-sensitive) matter for Japanese text.
- **BIN** and **BIN2** are binary collations. They compare the raw code values. `BIN2` is the newer and correct one to use.
- **SC** supports supplementary characters, like emoji.
- **UTF8** stores `varchar` data as UTF-8 (SQL Server 2019 and later).

If a flag is missing in the name, the default is "insensitive". For example, without `KS`, kana differences are ignored.

</details>

**Follow-ups:**
- Which flag would you use for a password hash or token column?
- What is the difference between BIN and BIN2?

**Avoid saying:** "SQL Server is case-insensitive." The default collation usually is, but a database or column can be case-sensitive.

### Q3. At which levels can you set collation, and which one wins?

**Say this first:** There are four levels: server, database, column and expression. The closest level wins. A `COLLATE` clause in the query beats the column, and the column beats the database default.

<details>
<summary>Deeper answer</summary>

- **Server:** set at install. System databases use it, including `tempdb`. Changing it means rebuilding the system databases.
- **Database:** set in `CREATE DATABASE ... COLLATE`. New columns get this default.
- **Column:** set in `CREATE TABLE` or `ALTER TABLE ... ALTER COLUMN`.
- **Expression:** `WHERE Name = @Name COLLATE Latin1_General_CS_AS` for one comparison.

Variables and string literals take the database default collation.

</details>

**Follow-ups:**
- If you change the database collation, do old columns change?
- Why does `tempdb` collation matter?

**Avoid saying:** "The server collation always decides." The server level is only the starting default.

### Q4. You get the error "Cannot resolve the collation conflict". What is the cause and the fix?

**Say this first:** Two text values with different collations are compared, and SQL Server cannot choose one. It often happens when you join a temp table to a real table. The fix is `COLLATE DATABASE_DEFAULT` on the temp table columns, or a `COLLATE` clause in the join.

<details>
<summary>Deeper answer</summary>

Temp tables live in `tempdb`, so their text columns get the server collation by default. If your database has a different collation, a join fails.

```sql
-- Fix 1: create the temp table with the right collation
CREATE TABLE #T (Code VARCHAR(20) COLLATE DATABASE_DEFAULT);

-- Fix 2: change only the comparison
SELECT * FROM dbo.Products p
JOIN #T t ON t.Code = p.Code COLLATE DATABASE_DEFAULT;
```

It also happens across databases. For example, it happens when you join `SalesDb.dbo.Customers` to `CrmDb.dbo.Customers` and each database has a different collation.

</details>

**Follow-ups:**
- Why did this start after a server move?
- Does fix 2 stop SQL Server from using an index?

**Avoid saying:** "Change the server collation." That is a big, risky change for a small bug.

### Q5. How do you do a case-sensitive search when the database is case-insensitive?

**Say this first:** Add a `COLLATE` clause to that one comparison, for example `WHERE Token = @Token COLLATE Latin1_General_CS_AS`. If the column must always be case-sensitive, change the column collation instead.

<details>
<summary>Deeper answer</summary>

A `COLLATE` clause on the column side can stop SQL Server from using an index seek. The index is sorted by the old collation. For a hot query, there are two better options:

- Make the column itself case-sensitive or `_BIN2`.
- Use the CI index to find candidate rows first, then filter exactly:

```sql
WHERE Token = @Token                                 -- index seek with the CI collation
  AND Token = @Token COLLATE Latin1_General_CS_AS    -- exact check on the few rows found
```

In C#, string `==` is already case-sensitive. So the same check in memory does not need anything extra.

</details>

**Follow-ups:**
- Can a `COLLATE` clause make a query slower?
- How would you store a token safely? (store a hash, compare in a binary collation)

**Avoid saying:** "Use `UPPER()` on both sides." It works but it hides the index and it is not the clean fix.

### Q6. How do you change the collation of an existing database?

**Say this first:** `ALTER DATABASE MyDb COLLATE Latin1_General_100_CI_AS` changes only the default for new objects. Old columns keep their old collation. You must change each text column with `ALTER TABLE ... ALTER COLUMN`.

<details>
<summary>Deeper answer</summary>

The steps for a full change:

1. Take a backup and plan downtime.
2. Script out the indexes, constraints and computed columns that use text columns. Drop them.
3. Run `ALTER COLUMN` for each text column with the new collation.
4. Re-create the indexes and constraints.
5. Test unique keys. A unique key that was fine in CS may fail in CI, because two values become equal.

Another way is to create a new database with the new collation and move the data across. Teams often do this when they move to Azure SQL.

</details>

**Follow-ups:**
- How do you change the server collation? (rebuild the system databases)
- What can break after the change?

**Avoid saying:** "ALTER DATABASE COLLATE changes all the data." It does not touch existing columns.

### Q7. Can collation affect performance?

**Say this first:** Yes. A `COLLATE` clause on an indexed column can turn a seek into a scan. Comparing a `varchar` column with an `nvarchar` value can also cause a scan, mainly with `SQL_` collations. Binary collations are the fastest to compare.

<details>
<summary>Deeper answer</summary>

The common real bug: the column is `VARCHAR(50)`, but .NET sends the parameter as `NVARCHAR`. C# strings are Unicode, so ADO.NET sends `nvarchar` by default. SQL Server must convert the column to `nvarchar` to compare. With a `SQL_` collation, this often stops an index seek. With a Windows collation, SQL Server can still seek, but with extra work.

The fix in .NET is to set the parameter type:

```csharp
cmd.Parameters.Add("@Code", SqlDbType.VarChar, 50).Value = code; // matches the column, so the index is used
```

In EF Core, map the column as `varchar` with `.IsUnicode(false)`. Then EF sends the right type.

</details>

**Follow-ups:**
- How do you spot an implicit conversion in an execution plan? (a `CONVERT_IMPLICIT` warning)
- Why does `AddWithValue` cause this?

**Avoid saying:** "Collation has no effect on speed." It can decide between a seek and a scan.

### Q8. Why does `'Ravi'` match `'ravi'` in EF but not in a C# list?

**Say this first:** With EF, the `Where` runs in SQL Server, so the database collation decides. Our database is CI, so the match is true. With a list in memory, C# `==` is ordinal and case-sensitive, so the match is false.

<details>
<summary>Deeper answer</summary>

This confuses people in unit tests. A test with an in-memory list fails, but production works. The fix is to say clearly what you want in each place:

- In C#, use `string.Equals(a, b, StringComparison.OrdinalIgnoreCase)`.
- In SQL, rely on the column collation, or set it with `UseCollation`.

The EF Core in-memory provider and SQLite also follow different rules from SQL Server. So test text matching against a real SQL Server, for example in a Docker container.

</details>

**Follow-ups:**
- What does `StringComparison.OrdinalIgnoreCase` do?
- How do you test database behaviour in CI pipelines? (a SQL Server container in the Azure DevOps pipeline)

**Avoid saying:** "EF is case-insensitive." EF has no rule of its own here. The database decides.

## Mistakes in real projects

1. **Temp table joins fail after a server move.** The new server has another collation. Fix: add `COLLATE DATABASE_DEFAULT` to temp table text columns.
2. **Duplicate emails in a CS database.** `Ravi@x.com` and `ravi@x.com` both get saved. Fix: use a CI collation on the email column, or store a lower-case copy with a unique index.
3. **Hindi or Marathi text saved as `???`.** The column is `varchar` with code page 1252. Fix: use `nvarchar`, or a `_UTF8` collation on SQL Server 2019 and later.
4. **Index scans from `nvarchar` parameters.** `AddWithValue` sends `nvarchar` to a `varchar` column. Fix: set `SqlDbType.VarChar` and the size.
5. **Dev, test and prod use different collations.** Bugs show only in one place. Fix: set the collation in the database creation script or the Azure template, and check it in the pipeline.

## Compare with

| | Collation | Data type (`varchar` vs `nvarchar`) |
| --- | --- | --- |
| What it decides | How text is compared and sorted | How text is stored and how many bytes it uses |
| Case and accent rules | Yes | No |
| Which characters fit | Only for `varchar`, through the code page | `nvarchar` always holds Unicode |
| Set where | Server, database, column, expression | Column, variable, parameter |

## Where I used this

- Which collation does your production database use? Run `SELECT DATABASEPROPERTYEX(DB_NAME(), 'Collation')` and remember it.
- Did you ever see a "collation conflict" error? Which tables were involved and how did you fix it?
- Did a login or search fail because of case? What did you change, the query or the column?
- Did you store Indian language text? Did you use `nvarchar` or a UTF-8 collation?

## Remember this

- Collation is the rule book for comparing and sorting text: case, accents, sort order, code page.
- `CI` = case-insensitive, `AS` = accent-sensitive. `SQL_Latin1_General_CP1_CI_AS` is the common default.
- Levels: server, database, column, expression. The closest level wins.
- Temp tables use the `tempdb` collation. Use `COLLATE DATABASE_DEFAULT` to avoid conflicts.
- `ALTER DATABASE ... COLLATE` does not change existing columns.
