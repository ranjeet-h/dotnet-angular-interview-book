# SQL injection and parameterized queries

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A login page builds its SQL like this: `"SELECT * FROM Users WHERE Name = '" + name + "'"`. A tester types `' OR 1=1 --` in the name box. The query now returns every user, and the tester is logged in as the first one, often the admin.

The same trick can read salary tables, delete data, or run commands on the server. This is **SQL injection**. It is one of the oldest and most common web attacks. Every backend interview asks about it, and every security review checks for it.

## The idea in plain words

Think of a bank deposit slip. The slip has fixed boxes: account number, amount, name. The cashier reads each box as data. If you write "and also give me 10,000 rupees" in the name box, the cashier does not follow it. It is only a strange name.

Now imagine the bank had no slip. You just tell the cashier one long sentence, and the cashier does whatever the sentence says. Anyone can add an extra order to the sentence.

- The slip with boxes is a **parameterized query**.
- The long spoken sentence is SQL built by joining strings.
- The cashier is SQL Server.

**SQL injection** happens when user input becomes part of the SQL text, so the input can change what the query does. A **parameterized query** sends the SQL text and the values separately. SQL Server always treats the values as data, never as code.

## How it works

1. **The unsafe way.** Your code joins strings to build SQL. The input `' OR 1=1 --` closes the quote, adds a condition that is always true, and comments out the rest with `--`.
2. **SQL Server cannot tell the difference.** It receives one string of SQL. It parses all of it as code, including the attacker's part.
3. **The safe way.** You write the SQL with placeholders like `@Name`. You send the value in a separate parameter.
4. **SQL Server parses first, then fills in.** The query shape is fixed before the value arrives. Whatever the user types, it can only be a value in the `WHERE` clause.
5. **A bonus: plan reuse.** The SQL text is the same for every user. So SQL Server compiles the plan once and reuses it from the **plan cache**, which is the memory where it keeps compiled plans.

```mermaid
flowchart TD
    A[User input] --> B{How is SQL built?}
    B -->|String join| C[Input becomes SQL code]
    C --> D[Attacker controls the query]
    B -->|Parameter| E[SQL text fixed, value sent separately]
    E --> F[Input is only data]
```

Under the hood, SqlClient sends a parameterized query as a call to `sp_executesql`. It passes the SQL text, the parameter types and the values as separate arguments.

## Code you would write at work

**Unsafe and safe ADO.NET, side by side.** This works on .NET Framework 4.x and modern .NET:

```csharp
// UNSAFE: input becomes part of the SQL text
var sql = "SELECT Id, Name FROM dbo.Users WHERE Email = '" + email + "'";

// SAFE: the SQL text never changes; the value travels separately
using (var cmd = new SqlCommand(
    "SELECT Id, Name FROM dbo.Users WHERE Email = @Email", conn))
{
    // Give the type and size. AddWithValue would guess nvarchar(length of value)
    cmd.Parameters.Add("@Email", SqlDbType.VarChar, 256).Value = email;
    using (var reader = cmd.ExecuteReader()) { /* read rows */ }
}
```

**EF Core.** LINQ is always parameterized. For raw SQL, use the interpolated methods:

```csharp
// EF Core 7 and later: FromSql takes a FormattableString and makes {email} a parameter
var users = await db.Users
    .FromSql($"SELECT * FROM dbo.Users WHERE Email = {email}")
    .ToListAsync();

// UNSAFE: FromSqlRaw with string interpolation. The $ string is built first, then sent as SQL
var bad = db.Users.FromSqlRaw($"SELECT * FROM dbo.Users WHERE Email = '{email}'");

// SAFE with FromSqlRaw: use numbered placeholders and pass values
var ok = db.Users.FromSqlRaw("SELECT * FROM dbo.Users WHERE Email = {0}", email);
```

**Dapper.** Pass an anonymous object. Dapper turns each property into a parameter:

```csharp
var user = await conn.QuerySingleOrDefaultAsync<User>(
    "SELECT Id, Name FROM dbo.Users WHERE Email = @Email",
    new { Email = email });
```

**Dynamic SQL inside a stored procedure.** `EXEC(@sql)` with joined input is unsafe. Use `sp_executesql` with parameters. Use `QUOTENAME` and an allow-list for names, because names cannot be parameters:

```sql
CREATE OR ALTER PROCEDURE dbo.SearchOrders
    @Status NVARCHAR(20),
    @SortColumn SYSNAME
AS
BEGIN
    SET NOCOUNT ON;
    -- Only known column names are allowed; anything else falls back to OrderDate
    IF @SortColumn NOT IN (N'OrderDate', N'Total', N'CustomerName')
        SET @SortColumn = N'OrderDate';

    DECLARE @sql NVARCHAR(MAX) = N'SELECT Id, CustomerName, Total, OrderDate
        FROM dbo.Orders WHERE Status = @Status
        ORDER BY ' + QUOTENAME(@SortColumn) + N';';

    -- The value goes in as a real parameter, not as text
    EXEC sys.sp_executesql @sql, N'@Status NVARCHAR(20)', @Status = @Status;
END
```

`CREATE OR ALTER` needs SQL Server 2016 SP1 or later. On older servers, use `DROP` then `CREATE`, or `ALTER`.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: ADO.NET | `SqlCommand.Parameters`. Same rules as today. | "Parameters have been the fix since the first ADO.NET. The API did not change." |
| .NET Framework 4.x: EF6 | LINQ is parameterized. Raw SQL with `Database.SqlQuery<T>` and `ExecuteSqlCommand` takes `SqlParameter` objects or `@p0` placeholders with values. | "In EF6 I passed SqlParameter objects to SqlQuery. I never joined strings." |
| .NET Framework 4.x: WebForms | Same ADO.NET rules. `SqlDataSource` controls use `<SelectParameters>`. | "Even with SqlDataSource, values went through parameters." |
| EF Core 1.x and 2.x | `FromSql` and `ExecuteSqlCommand`. From 2.0 they also accept an interpolated string and make parameters from it. | "The old names were FromSql and ExecuteSqlCommand. They were renamed in 3.0." |
| EF Core 3.0 to 6 | `FromSqlRaw` and `FromSqlInterpolated`, `ExecuteSqlRaw` and `ExecuteSqlInterpolated`. | "Interpolated methods turn each {value} into a parameter. Raw methods need placeholders." |
| EF Core 7 to 10 and later | `FromSql` and `ExecuteSql` take a `FormattableString`, so interpolation is safe. EF Core 8 lets `Database.SqlQuery<T>` return unmapped types. | "In new code I use FromSql with $ strings. It is safe because it is a FormattableString." |

## Interview questions

### Q1. What is SQL injection, and how do you prevent it?

**Say this first:** SQL injection is when user input becomes part of the SQL text, so the user can change what the query does. The main fix is parameterized queries. Then SQL Server treats input only as data. I also use least-privilege database accounts and never show raw SQL errors to users.

<details>
<summary>Deeper answer</summary>

Layers of defence:

1. **Parameters everywhere.** ADO.NET parameters, Dapper parameters, EF LINQ or `FromSql`.
2. **Allow-lists for names.** Table names, column names and sort direction cannot be parameters. Check them against a fixed list.
3. **Least privilege.** The app's login can read and write its own tables only. It is not `db_owner` and not `sa`. Then even a successful attack does less damage.
4. **Hide errors.** Detailed SQL errors help attackers learn the schema. Log them and show a general message.
5. **Input validation.** Check length and format, for example that an ID is a number. This helps, but it is not the main fix.

</details>

**Follow-ups:**
- Is escaping single quotes enough?
- How do you test an app for SQL injection?

**Avoid saying:** "We validate input on the Angular side, so we are safe." Anyone can call the API directly and skip the browser.

### Q2. Are stored procedures safe from SQL injection?

**Say this first:** Not by themselves. A stored procedure with fixed SQL and parameters is safe. But if the procedure builds dynamic SQL by joining input and runs it with `EXEC`, it is just as unsafe. Also, the C# code that calls the procedure must use parameters.

<details>
<summary>Deeper answer</summary>

Two unsafe patterns:

```sql
-- Unsafe inside the procedure
SET @sql = N'SELECT * FROM dbo.Orders WHERE Status = ''' + @Status + N'''';
EXEC (@sql);
```

```csharp
// Unsafe call from C#: the procedure name and argument are joined into text
var cmd = new SqlCommand("EXEC dbo.GetOrders '" + status + "'", conn);
```

The fix inside the procedure is `sp_executesql` with a parameter list. The fix in C# is `CommandType.StoredProcedure` with `Parameters.Add`.

</details>

**Follow-ups:**
- What is the difference between `EXEC` and `sp_executesql`?
- How do you sort by a column name that the user picks?

**Avoid saying:** "We use only stored procedures, so injection cannot happen." Dynamic SQL inside them can still be injected.

### Q3. Why can you not use a parameter for a table name or column name? How do you handle it?

**Say this first:** Parameters hold values, not parts of the query structure. SQL Server must know the tables and columns to build a plan. For names, I use an allow-list of known names. In dynamic SQL, I also wrap the name with `QUOTENAME`.

<details>
<summary>Deeper answer</summary>

In C#, map the user's choice to a known column with a dictionary. If the key is not found, use a default:

```csharp
private static readonly Dictionary<string, string> SortColumns =
    new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase)
    {
        ["date"] = "OrderDate", ["total"] = "Total"
    };

var column = SortColumns.TryGetValue(sortBy, out var c) ? c : "OrderDate";
var direction = descending ? "DESC" : "ASC";   // never take this text from the user
var sql = $"SELECT Id, Total FROM dbo.Orders ORDER BY {column} {direction}";
```

This interpolation is safe because `column` and `direction` come only from your own fixed values. In EF Core, use LINQ `OrderBy` with a switch instead of raw SQL.

</details>

**Follow-ups:**
- What does `QUOTENAME` do? (wraps the name in square brackets and escapes any `]` inside)
- How do you build a dynamic search with many optional filters safely?

**Avoid saying:** "I put the column name in a parameter." SQL Server would treat it as a text value and sort by that constant.

### Q4. Is EF Core safe from SQL injection?

**Say this first:** LINQ queries in EF Core are always parameterized, so they are safe. The risk is raw SQL. `FromSql` and `ExecuteSql` with an interpolated string are safe, because EF turns each value into a parameter. `FromSqlRaw` with string interpolation or concatenation is unsafe.

<details>
<summary>Deeper answer</summary>

The trick is the type. `FromSql` takes a `FormattableString`. The C# compiler keeps the text and the values apart, so EF can make parameters. `FromSqlRaw` takes a plain `string`. If you write `$"... '{email}'"` there, C# builds the full string first. EF only sees one finished string with the value inside.

Newer EF Core versions include an analyzer that warns about some of these cases. If your version has it, treat that warning as a build error.

The same rule applies in EF6. `Database.SqlQuery<T>` is safe with `SqlParameter` objects or `@p0` placeholders. It is unsafe with joined strings.

</details>

**Follow-ups:**
- What is a `FormattableString`?
- How do you pass a list of IDs to raw SQL safely?

**Avoid saying:** "EF is an ORM, so it is always safe." Raw SQL methods can still be misused.

### Q5. What is wrong with `Parameters.AddWithValue`?

**Say this first:** It is safe from injection, but it guesses the SQL type from the .NET value. A C# string becomes `nvarchar` with the exact length of the value. If the column is `varchar`, SQL Server converts every row, so it may scan the table instead of using the index. Different lengths also create many cached plans.

<details>
<summary>Deeper answer</summary>

```csharp
// Guesses nvarchar(5) for "Delhi" and nvarchar(6) for "Mumbai": two plans
cmd.Parameters.AddWithValue("@City", city);

// Fixed type and size: one plan, and it matches the varchar column
cmd.Parameters.Add("@City", SqlDbType.VarChar, 50).Value = city;
```

The problem is an **implicit conversion**. When types differ, SQL Server converts one side so they match. Here it converts the column, which blocks an index seek. You can see a warning about it in the execution plan. For dates, `AddWithValue` sends `DateTime` as `datetime`, which may not match a `datetime2` column.

</details>

**Follow-ups:**
- How do you find implicit conversions in an execution plan?
- What is plan cache bloat?

**Avoid saying:** "AddWithValue is unsafe." It is safe from injection. The problem is performance and type mismatch.

### Q6. How do you pass a list of values, like many IDs, to an IN clause safely?

**Say this first:** Do not join the IDs into a string. In EF Core, use LINQ `Contains`, and EF makes it parameterized. In ADO.NET or Dapper, use a table-valued parameter. A small fixed list can also use one parameter for each item.

<details>
<summary>Deeper answer</summary>

Options:

- **EF Core:** `db.Orders.Where(o => ids.Contains(o.Id))`. EF Core 8 sends the list as one JSON parameter and reads it with `OPENJSON`. Other versions use other forms, but all of them are parameterized.
- **Dapper:** `conn.Query<Order>("SELECT * FROM dbo.Orders WHERE Id IN @Ids", new { Ids = ids })`. Dapper expands it into `@Ids1, @Ids2, ...`.
- **Table-valued parameter (TVP):** create a user-defined table type in SQL Server. Pass a `DataTable` as a parameter with `SqlDbType.Structured`. This is best for big lists.
- **STRING_SPLIT:** pass one comma-separated parameter and split it in SQL. It needs SQL Server 2016 or later, with database compatibility level 130 or higher.

</details>

**Follow-ups:**
- What is a table-valued parameter?
- Why does a list of 2,000 IDs cause trouble? (SQL Server allows about 2,100 parameters per call)

**Avoid saying:** "`string.Join(",", ids)` is fine because IDs are numbers." The list type may change later. Also each list makes a new plan.

### Q7. What is second-order SQL injection?

**Say this first:** The attacker's input is saved safely in the database first. Later, another part of the app reads that value and puts it into dynamic SQL without parameters. The attack runs at that second step. So data from your own database also needs parameters.

<details>
<summary>Deeper answer</summary>

Example: a user signs up with the name `x'; DROP TABLE dbo.Logs; --`. The sign-up uses parameters, so the name is saved as text. A nightly report job then builds SQL with that name joined into the string. The job runs the attacker's command with the job's higher rights.

The rule: every value is data, wherever it comes from. User input, database rows, config files and other services all go through parameters.

</details>

**Follow-ups:**
- Why are background jobs often more dangerous here? (they often run with more rights)

**Avoid saying:** "Data from our own tables is trusted." Users put it there.

### Q8. How do you find SQL injection in an existing codebase?

**Say this first:** I search for SQL built with `+`, `string.Format`, `$"` or `StringBuilder` near `SqlCommand`, `FromSqlRaw` and `ExecuteSqlRaw`. In SQL Server, I search procedures for `EXEC(` with joined input. I also run a static analysis tool in the Azure DevOps pipeline, so new cases fail the build.

<details>
<summary>Deeper answer</summary>

Practical steps:

1. Code search for risky patterns in C#.
2. Search stored procedures for dynamic SQL:

```sql
SELECT OBJECT_SCHEMA_NAME(object_id) AS SchemaName, OBJECT_NAME(object_id) AS ProcName
FROM sys.sql_modules
WHERE definition LIKE N'%EXEC%(%@%' OR definition LIKE N'%sp_executesql%';
```

3. Turn on Roslyn security analyzers, such as the .NET code analysis rules for SQL. CA2100 warns about SQL text built from variables.
4. Run a dynamic scan against a test site, for example OWASP ZAP.
5. Check the database account's rights. Remove `db_owner` from app logins.

</details>

**Follow-ups:**
- What would you put in a pull request checklist for this?
- What rights should the app's SQL login have?

**Avoid saying:** "Our WAF blocks it." A web application firewall helps, but attackers often find a way around its rules.

## Mistakes in real projects

1. **`FromSqlRaw` with `$"..."`.** It looks safe but the value is pasted into the text. Fix: use `FromSql` (EF Core 7 and later) or `FromSqlInterpolated`.
2. **Escaping quotes by hand.** Code like `name.Replace("'", "''")` misses other tricks and other types. Fix: use parameters.
3. **Sort or filter column taken from the query string.** `ORDER BY` + user text is injection. Fix: an allow-list mapped to real column names.
4. **App login is `db_owner` or `sa`.** One injection becomes full control of the database. Fix: a login with only the rights it needs. On Azure SQL, use a managed identity with limited roles.
5. **Raw SQL error shown on the page.** It tells the attacker table and column names. Fix: global error handling that logs details and shows a general message.

## Compare with

| | String concatenation | Parameterized query |
| --- | --- | --- |
| What SQL Server receives | One string with the values inside | SQL text and values separately |
| Injection | Possible | Not possible for values |
| Plan cache | New plan for each new value | One plan reused |
| Types | Everything is text | Each parameter has a type |
| Names (tables, columns) | Can be built, but must be allow-listed | Cannot be parameters; use an allow-list |

## Where I used this

- Did you ever find string-built SQL in a code review? What did you change it to?
- Does your app have a search screen with a user-chosen sort column? How is the column checked?
- Which login does your app use for SQL Server or Azure SQL? What rights does it have?
- Did a security scan or audit ever flag SQL injection in your project? How did you fix it?

## Remember this

- Injection = input becomes SQL code. Fix = parameters, so input stays data.
- Stored procedures are safe only if they do not join input into dynamic SQL. Use `sp_executesql`.
- Table and column names cannot be parameters. Use an allow-list and `QUOTENAME`.
- EF Core: `FromSql($"...")` is safe. `FromSqlRaw($"...")` is not.
- Prefer `Parameters.Add` with type and size over `AddWithValue`.
