# SQL injection

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A search page builds its query by adding the typed text into a string. Someone types `' OR 1=1 --`. The page now lists every customer in the database. A worse input can change or delete data.

This bug is old, well known and still found in real apps.

## The idea in plain words

You ask a clerk to fill a form: "Name: ____". The clerk should write whatever you say into the blank. With injection, the clerk treats your words as new orders and follows them.

**SQL injection** is when user input becomes part of the SQL command itself. A **parameter** keeps the input as a value, never as code.

## How it works

1. Unsafe code joins input into the SQL text.
2. The input contains a quote and more SQL.
3. SQL Server cannot tell your SQL from the attacker's SQL.
4. It runs both.

With parameters, the SQL text and the values travel separately. The server never reads a value as a command.

| Type | What the attacker sees |
| --- | --- |
| Classic | Data or errors right on the page |
| Blind | Only yes or no behaviour, guessed bit by bit |
| Time-based | A delay tells them the guess was right |
| Second-order | Saved input that runs later in another query |

## Code you would write at work

Unsafe, then safe, with ADO.NET (.NET Framework and modern .NET):

```csharp
// UNSAFE: input becomes SQL
var bad = "SELECT Id, Name FROM Customers WHERE Name = '" + name + "'";

// SAFE: input is only a value
using var cmd = new SqlCommand(
    "SELECT Id, Name FROM Customers WHERE Name = @name", connection);
cmd.Parameters.Add("@name", SqlDbType.NVarChar, 100).Value = name;
```

EF Core:

```csharp
// Safe: LINQ creates parameters
var a = await db.Customers.Where(c => c.Name == name).ToListAsync();

// Safe: the interpolated values become parameters (EF Core 7 and later)
var b = await db.Customers
    .FromSql($"SELECT * FROM Customers WHERE Name = {name}").ToListAsync();

// UNSAFE: the string is built before EF sees it
var c = await db.Customers
    .FromSqlRaw("SELECT * FROM Customers WHERE Name = '" + name + "'").ToListAsync();
```

A column name cannot be a parameter. Use an allow list in T-SQL:

```sql
-- Inside a procedure with @Sort NVARCHAR(50) and @City NVARCHAR(50)
IF @Sort NOT IN (N'Name', N'CreatedOn') SET @Sort = N'Name';

DECLARE @sql NVARCHAR(MAX) =
    N'SELECT Id, Name FROM dbo.Customers WHERE City = @City ORDER BY '
    + QUOTENAME(@Sort);

EXEC sp_executesql @sql, N'@City NVARCHAR(50)', @City = @City;
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: ADO.NET | Use `SqlParameter` for every value. | "No string joining, even for numbers." |
| .NET Framework 4.x: EF6 | LINQ is safe. Pass parameters to `Database.SqlQuery` and `ExecuteSqlCommand`. | "Raw SQL in EF6 needs placeholders such as @p0." |
| EF Core 2 | `FromSql` accepted both plain and interpolated strings, which confused people. | "I check which form the old code used." |
| EF Core 3 and later | `FromSqlRaw` and `FromSqlInterpolated`. EF Core 7 added `FromSql` for interpolated strings. | "Raw means I must parameterize myself." |

## Interview questions

### Q1. What is SQL injection and how do you prevent it?

**Say this first:** It happens when user input becomes part of the SQL command. I use parameterized queries or an ORM, so input stays data. I also limit what the database account may do.

<details>
<summary>Deeper answer</summary>

Add input checks as a second layer, not as the main fix. Use least privilege: the app account should not be `sa` or `db_owner`. Hide database errors from users.

</details>

**Follow-ups:**
- Show me unsafe and safe code.
- Is escaping quotes enough? (No, it is easy to get wrong.)

**Avoid saying:** "We validate in Angular." Attackers call the API directly.

### Q2. Do stored procedures prevent SQL injection?

**Say this first:** Only if they use the parameters as values. A procedure that builds SQL by joining strings is still unsafe.

<details>
<summary>Deeper answer</summary>

Inside dynamic SQL, use `sp_executesql` with parameters. Use `QUOTENAME` for object names, after an allow list. See [Stored procedures vs functions](../06-data/stored-procedures-vs-functions.md).

</details>

**Follow-ups:**
- What is dynamic SQL?
- What is the difference between `EXEC(@sql)` and `sp_executesql`?

**Avoid saying:** "Stored procedures are always safe." Dynamic SQL breaks that.

### Q3. Does Entity Framework protect you fully?

**Say this first:** LINQ queries are parameterized, so they are safe. Raw SQL methods are only safe if I pass values as parameters.

<details>
<summary>Deeper answer</summary>

Watch for `FromSqlRaw` and `ExecuteSqlRaw` with `+` or `$"..."`. Passing an interpolated string to a `Raw` method builds the text first, so it is unsafe. Analyzers warn about this.

</details>

**Follow-ups:**
- How do you log the SQL EF sends?
- How do you do dynamic sorting safely? (Map allowed names to expressions.)

**Avoid saying:** "We use an ORM, so it is impossible." One raw query is enough.

### Q4. What is second-order SQL injection?

**Say this first:** The bad input is saved safely first. Later, other code joins that stored value into SQL. It runs then.

<details>
<summary>Deeper answer</summary>

For example, a user name with a quote is saved with parameters. A night job then builds a report query by joining names. The rule is: parameterize every query, even with data from your own tables.

</details>

**Follow-ups:**
- Which jobs or reports might do this?
- How would you find such code?

**Avoid saying:** "Data from our database is trusted." Users wrote much of it.

### Q5. Besides parameters, what else limits damage?

**Say this first:** Least privilege for the database user, no detailed errors, and logging. A web app should not be able to drop tables.

<details>
<summary>Deeper answer</summary>

Grant only the needed tables or procedures. Use separate accounts for migrations and for the running app. A web application firewall can block common patterns, but it is only an extra layer.

</details>

**Follow-ups:**
- Which role does your app use today?
- What would you monitor?

**Avoid saying:** "The firewall handles injection." Filters can be bypassed.

### Q6. How do you find injection bugs in an old code base?

**Say this first:** I search for SQL strings joined with `+`, `String.Format` or interpolation. I check `sp_executesql` and `EXEC` in procedures. Then I run a security scanner.

<details>
<summary>Deeper answer</summary>

Turn on the .NET analyzer rules for SQL commands. Fix the pages that take input from anonymous users first. Add a test that sends a quote and expects a normal, empty result.

</details>

**Follow-ups:**
- What would you fix first?
- How do you test without harming data? (A test copy of the database.)

**Avoid saying:** "If nobody reported it, it is fine." Attackers do not report it.

### Q7. How do you write a safe search with many optional filters?

**Say this first:** I build the query step by step in LINQ, or add fixed SQL text and pass values as parameters. User text never becomes SQL text.

<details>
<summary>Deeper answer</summary>

```csharp
var query = db.Customers.AsQueryable();
if (!string.IsNullOrWhiteSpace(name)) query = query.Where(c => c.Name.StartsWith(name));
if (city != null) query = query.Where(c => c.City == city);
var result = await query.OrderBy(c => c.Id).Take(50).ToListAsync();
```

Each filter is added only when it is given. Every value still travels as a parameter.

</details>

**Follow-ups:**
- How do you do the same in a stored procedure?
- How do you limit the page size?

**Avoid saying:** "I join the conditions as strings, because it is shorter."

### Q8. What about `LIKE` searches?

**Say this first:** A parameter stops injection, but `%` and `_` still work as wildcards inside the value. I escape them when the user should search for them as plain text.

<details>
<summary>Deeper answer</summary>

```sql
-- @term holds the user's text
DECLARE @safe NVARCHAR(200) =
    REPLACE(REPLACE(REPLACE(REPLACE(@term, '\', '\\'),
        '%', '\%'), '_', '\_'), '[', '\[');
SELECT Id, Name FROM dbo.Customers
WHERE Name LIKE @safe + '%' ESCAPE '\';
```

A search for `%` alone could otherwise return every row. That is not injection, but it can be a data or speed problem.

</details>

**Follow-ups:**
- Does `[` also need escaping in SQL Server? (Yes, it starts a character set.)

**Avoid saying:** "Parameters also remove wildcards."

## Mistakes in real projects

- **Building `ORDER BY` from the query string.** Fix: map allowed names to columns.
- **Building an `IN (...)` list by joining ids.** Fix: use LINQ `Contains` or a table-valued parameter.
- **App connects as `sa`.** Fix: create a low-rights user.
- **Showing SQL errors to users.** Fix: log them and show a plain message.

## Compare with

| | SQL injection | XSS |
| --- | --- | --- |
| Code runs in | The database | The user's browser |
| Fix | Parameters | Output encoding |

See [SQL injection and parameterized queries](../06-data/sql-injection-and-parameterized-queries.md) for the data access view.

## Where I used this

- Did you find string-built SQL in your project? Where?
- How did you change it, and how did you test it?
- Which database account did the app use?
- Did a scan or review catch an injection risk?

## Remember this

- Never join input into SQL.
- Parameters for values, allow lists for names.
- Raw SQL in EF still needs parameters.
- Give the app the least rights it needs.
