# Stored procedures vs functions

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your team has the same "get order total" logic in five places. Two copies are in C#. Three copies are in SQL queries. One day the tax rule changes, and someone forgets one copy. Customers see two different totals.

So you move the logic into the database. Now you must choose: a stored procedure or a function? The two look alike, but they have very different rules. Interviewers ask this question in almost every SQL Server round.

## The idea in plain words

Think of a bank branch.

- A **stored procedure** is like the bank clerk. You give the clerk a form, and the clerk can do many things. The clerk can open an account, move money, print a statement and hand you several papers back.
- A **function** is like the currency rate board on the wall. You look at it to get one answer. Looking at it never changes anything in the bank.

A **stored procedure** is a saved, named batch of T-SQL that you run with `EXEC`. It can read and change data, and it can return many result sets.

A **user-defined function (UDF)** is a saved piece of T-SQL that returns a value or a table. You use it inside a query, like `SELECT dbo.GetTax(Amount)`. It must not change data in the database.

## How it works

1. **You create it once.** `CREATE PROCEDURE` or `CREATE FUNCTION` saves the code in the database. Since SQL Server 2016 SP1, you can write `CREATE OR ALTER` so the same script works the first time and every time after.
2. **SQL Server compiles it on first use.** It builds an **execution plan**, which is its step-by-step recipe for running the query. It keeps that plan in the **plan cache**, a memory area for plans, and reuses it.
3. **You call a procedure with `EXEC`.** It can take input parameters, `OUTPUT` parameters and return an integer status code. It can send back zero, one or many result sets.
4. **You call a function inside a query.** It works in `SELECT`, `WHERE`, `JOIN` and `CROSS APPLY`. SQL Server has three kinds:
   - **Scalar function:** returns one value, like a number or a string.
   - **Inline table-valued function (iTVF):** returns a table from one `SELECT`. SQL Server treats it like a view with parameters.
   - **Multi-statement table-valued function (MSTVF):** fills a table variable over many statements, then returns it.

```mermaid
flowchart TD
    Q{What do you need?}
    Q -->|Change data, many steps, transactions| P[Stored procedure]
    Q -->|One value inside a query| S[Scalar function]
    Q -->|A table you can join, filtered by a parameter| I[Inline table-valued function]
    I -.->|Prefer over| M[Multi-statement TVF]
```

## Code you would write at work

A stored procedure that places an order. It changes two tables, so it needs a transaction. This runs on SQL Server 2012 and later because of `THROW`.

```sql
CREATE OR ALTER PROCEDURE dbo.PlaceOrder   -- CREATE OR ALTER needs SQL Server 2016 SP1+
    @CustomerId INT,
    @ProductId  INT,
    @Quantity   INT,
    @OrderId    INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;     -- stops "1 row affected" messages; less network chatter
    SET XACT_ABORT ON;  -- any error rolls back the whole transaction

    BEGIN TRY
        BEGIN TRANSACTION;
        INSERT INTO dbo.Orders (CustomerId, ProductId, Quantity, CreatedAt)
        VALUES (@CustomerId, @ProductId, @Quantity, SYSUTCDATETIME());

        SET @OrderId = SCOPE_IDENTITY();  -- the id created by this insert only

        UPDATE dbo.Stock SET Available = Available - @Quantity
        WHERE ProductId = @ProductId;
        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;  -- send the original error back to the caller
    END CATCH
END;
```

An inline table-valued function. It reads only, so you can join it like a table:

```sql
CREATE OR ALTER FUNCTION dbo.OrdersForCustomer (@CustomerId INT)
RETURNS TABLE
AS
RETURN
    SELECT o.OrderId, o.Quantity, o.CreatedAt
    FROM dbo.Orders AS o
    WHERE o.CustomerId = @CustomerId;  -- one SELECT, so the optimizer can inline it
GO

-- Use it like a table
SELECT c.Name, x.OrderId
FROM dbo.Customers AS c
CROSS APPLY dbo.OrdersForCustomer(c.CustomerId) AS x;
```

Calling the procedure from C# with ADO.NET. This works the same on .NET Framework 4.x and modern .NET:

```csharp
using (var conn = new SqlConnection(connectionString))
using (var cmd = new SqlCommand("dbo.PlaceOrder", conn))
{
    cmd.CommandType = CommandType.StoredProcedure; // not plain text
    cmd.Parameters.Add("@CustomerId", SqlDbType.Int).Value = customerId;
    cmd.Parameters.Add("@ProductId", SqlDbType.Int).Value = productId;
    cmd.Parameters.Add("@Quantity", SqlDbType.Int).Value = quantity;
    var idParam = cmd.Parameters.Add("@OrderId", SqlDbType.Int);
    idParam.Direction = ParameterDirection.Output; // read it after ExecuteNonQuery

    conn.Open();
    cmd.ExecuteNonQuery();
    int orderId = (int)idParam.Value;
}
```

With EF Core 3.0 and later, `FromSqlInterpolated` turns the values into parameters, so it is safe from SQL injection:

```csharp
var orders = await db.Orders
    .FromSqlInterpolated($"EXEC dbo.GetOrdersByCustomer {customerId}")
    .AsNoTracking()
    .ToListAsync(); // EF cannot add a WHERE around EXEC; filter in SQL or after the call
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2005 to 2008 R2 | Procedures, scalar UDFs, inline TVFs and multi-statement TVFs all exist. `TRY...CATCH` arrived in 2005. Use `RAISERROR` to raise errors. | "The core rules have not changed since 2005. Functions read; procedures do the work." |
| SQL Server 2012 and 2014 | `THROW` added in 2012. In 2014 the new cardinality estimator guesses 100 rows for a multi-statement TVF, not 1. A **cardinality estimate** is the optimizer's guess of how many rows come back. | "I use THROW in new code. A multi-statement TVF still gets a fixed row guess, so plans can be bad." |
| SQL Server 2016 and 2017 | 2016 SP1 added `CREATE OR ALTER`. 2017 added **interleaved execution**: SQL Server runs the multi-statement TVF first, then uses the real row count to plan the rest. | "CREATE OR ALTER makes deployment scripts re-runnable. 2017 made multi-statement TVFs less risky." |
| SQL Server 2019 and later, Azure SQL Database | **Scalar UDF inlining**: many simple scalar functions are turned into part of the main query, so they no longer run row by row. It needs database compatibility level 150 or higher. Not every function qualifies. | "Since 2019, simple scalar UDFs can be inlined. I still check the plan, because not all of them qualify." |
| EF6 on .NET Framework | `Database.SqlQuery<T>("EXEC ...")` for reads, `Database.ExecuteSqlCommand` for writes. EDMX can import procedures as function imports. | "In EF6 we mapped procedures as function imports or called them with SqlQuery." |
| EF Core 3.0 to 10 | `FromSqlRaw` / `FromSqlInterpolated` for entity results, `ExecuteSqlRaw` / `ExecuteSqlInterpolated` for commands. EF Core 7 added `FromSql` taking an interpolated string. Map a UDF with `HasDbFunction` to use it in LINQ. | "In EF Core I call procedures with FromSqlInterpolated, which parameterizes the values." |

## Interview questions

### Q1. What is the difference between a stored procedure and a function?

**Say this first:** A function must return a value or a table, and it cannot change data in the database. I can use it inside `SELECT` or `WHERE`. A procedure may return nothing or many result sets, can change data and use transactions, but I must call it with `EXEC`.

<details>
<summary>Deeper answer</summary>

| Point | Stored procedure | Function |
| --- | --- | --- |
| Return | Optional. Int status, `OUTPUT` params, many result sets | Must return one value or one table |
| Change data (INSERT, UPDATE, DELETE on real tables) | Yes | No. Only on a table variable declared inside it |
| Use in SELECT, WHERE, JOIN | No | Yes |
| Transactions (`BEGIN TRAN`) | Yes | No |
| `TRY...CATCH` | Yes | No |
| Temp tables (`#temp`) | Yes | No. Table variables only |
| Dynamic SQL (`EXEC`, `sp_executesql`) | Yes | No |
| Call the other one | Can call functions | Cannot call procedures |
| Side-effecting built-ins like `NEWID()` | Yes | No |

A short way to remember: a function is a question, a procedure is a job.

</details>

**Follow-ups:**
- Can you call a procedure from a function? (No.)
- Can a function return a table? (Yes, an inline or multi-statement TVF.)
- How do you get the result set of a procedure into a table? (`INSERT INTO #t EXEC dbo.MyProc`.)

**Avoid saying:** "Functions are faster than procedures." Speed depends on the plan. A scalar function can be much slower because it can run once per row.

### Q2. What are the types of user-defined functions?

**Say this first:** Three types. A scalar function returns one value. An inline table-valued function returns a table from one `SELECT`. A multi-statement table-valued function builds a table variable over several statements and returns it.

<details>
<summary>Deeper answer</summary>

The optimizer can see inside an **inline TVF** and treat it like a view, so it uses indexes and good row estimates. A **multi-statement TVF** is a black box. Before SQL Server 2014 the optimizer guessed 1 row, and from 2014 it guessed 100 rows. If the real answer is 1 million rows, the plan is poor. SQL Server 2017 improved this with interleaved execution. Still, prefer an inline TVF whenever the logic fits in one query.

```sql
-- Multi-statement TVF: avoid when one SELECT can do the job
CREATE FUNCTION dbo.TopCustomers (@MinTotal MONEY)
RETURNS @result TABLE (CustomerId INT, Total MONEY)
AS
BEGIN
    INSERT INTO @result
    SELECT CustomerId, SUM(Amount) FROM dbo.Orders
    GROUP BY CustomerId HAVING SUM(Amount) >= @MinTotal;
    RETURN;
END;
```

</details>

**Follow-ups:**
- Why is an inline TVF faster than a multi-statement TVF?
- What is the difference between an inline TVF and a view? (The TVF takes parameters.)

**Avoid saying:** "All table-valued functions perform the same." Inline and multi-statement TVFs are planned very differently.

### Q3. Why can scalar functions make a query slow?

**Say this first:** Before SQL Server 2019, a scalar UDF in a `SELECT` or `WHERE` runs once for every row. It also stops the query from running in parallel. On a large table this turns a fast query into a slow one.

<details>
<summary>Deeper answer</summary>

Suppose `SELECT dbo.GetTax(Amount) FROM dbo.Orders` reads 2 million rows. The function runs 2 million times, and the plan hides its cost, so the plan looks cheap. Fixes, in order:

1. Rewrite the logic inline in the query, or as an inline TVF with `CROSS APPLY`.
2. On SQL Server 2019 and later, check if **scalar UDF inlining** applies. The view `sys.sql_modules` has an `is_inlineable` column.
3. Never put a scalar function on a column in the `WHERE` clause. It also blocks index seeks.

</details>

**Follow-ups:**
- What is scalar UDF inlining?
- How would you find that a function is the slow part? (Actual plan, `SET STATISTICS TIME ON`, Query Store.)

**Avoid saying:** "The plan shows 0% for the function, so it is fine." Plans hide the real cost of a scalar UDF.

### Q4. Why do we use stored procedures? Are they still needed with an ORM?

**Say this first:** Procedures give one place for data logic, reduce network round trips and allow tight security. With EF Core, most simple CRUD does not need them. I still use them for heavy reports, bulk work and logic many apps share.

<details>
<summary>Deeper answer</summary>

Benefits:
- **Security:** the app user can get only `EXECUTE` permission, with no direct table access. This is called **ownership chaining**.
- **Fewer round trips:** many steps run on the server in one call.
- **Plan reuse:** the plan is cached. Note that parameterized queries from EF are cached too, so this is not unique to procedures.
- **One copy of logic** for several apps, like an old WebForms app and a new API.

Costs:
- Business logic spread across C# and SQL is harder to test and version.
- Harder to unit test. You need integration tests against a real database.

In practice: EF Core for normal reads and writes, procedures for set-based heavy work.

</details>

**Follow-ups:**
- How do you keep procedures in source control? (A SQL Server Database Project with a DACPAC, or migration scripts in Azure DevOps.)
- How do you test a procedure? (tSQLt, or integration tests against a test database.)

**Avoid saying:** "Stored procedures prevent SQL injection by themselves." A procedure that builds dynamic SQL with string concatenation is still open to injection.

### Q5. What is parameter sniffing?

**Say this first:** On the first call, SQL Server looks at the parameter values and builds a plan that suits them. It then reuses that plan for every later call. If later values need a very different plan, those calls become slow.

<details>
<summary>Deeper answer</summary>

Example: `dbo.GetOrdersByCity @City`. The first call uses a small city with 10 rows, so SQL Server picks an index seek with lookups. The next call is for Mumbai with 2 million rows, and it reuses the same plan. That plan is now very slow.

Fixes:
- `OPTION (RECOMPILE)` on the statement: a new plan each call. Costs CPU.
- `OPTION (OPTIMIZE FOR (@City UNKNOWN))`: plan for an average value.
- `OPTION (OPTIMIZE FOR (@City = 'Mumbai'))`: plan for a typical value.
- On SQL Server 2022 and later, **Parameter Sensitive Plan optimization** can keep several plans for one query. It needs compatibility level 160.
- Query Store can force a known good plan.

</details>

**Follow-ups:**
- Why does the query run fast in SSMS but slow from the app? (Different `SET` options, like `ARITHABORT`, give a different cached plan.)
- When would you use `WITH RECOMPILE` on the whole procedure?

**Avoid saying:** "Parameter sniffing is a bug." It is normal behaviour and is good most of the time.

### Q6. Why should you not name procedures with the sp_ prefix?

**Say this first:** SQL Server treats `sp_` as a system procedure prefix. It first looks for the procedure in the `master` database, then in your database. That wastes a little time, and a future system procedure with the same name can hide yours.

<details>
<summary>Deeper answer</summary>

Use a clear name with the schema, like `dbo.usp_GetOrders` or `sales.GetOrders`. Always call with the schema name too (`EXEC dbo.GetOrders`). This saves a name lookup and avoids running the wrong object.

</details>

**Follow-ups:**
- Why use `SET NOCOUNT ON` in a procedure?

**Avoid saying:** "sp_ means stored procedure, so it is the standard." It means system procedure.

### Q7. How do you return data from a stored procedure?

**Say this first:** Three ways. A result set from a `SELECT`, an `OUTPUT` parameter, and the `RETURN` value. `RETURN` only gives an integer, so I use it for a status code, not for data.

<details>
<summary>Deeper answer</summary>

```sql
CREATE OR ALTER PROCEDURE dbo.GetCustomer @Id INT, @Name NVARCHAR(100) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT @Name = Name FROM dbo.Customers WHERE CustomerId = @Id;
    IF @Name IS NULL RETURN 1;   -- 1 = not found, by our team's rule
    SELECT OrderId, Amount FROM dbo.Orders WHERE CustomerId = @Id; -- result set
    RETURN 0;                    -- 0 = success
END;
```

In ADO.NET, read the return value with a parameter whose `Direction` is `ParameterDirection.ReturnValue`.

</details>

**Follow-ups:**
- Can a procedure return two result sets? How do you read them in C#? (`SqlDataReader.NextResult()`.)

**Avoid saying:** "A procedure can return only one table." It can return many.

### Q8. Can you use a function in a CHECK constraint or a computed column?

**Say this first:** Yes, a scalar function can be used in both. But it runs for every row that is inserted or updated. If the function reads other tables, inserts become slow and the check can miss changes in those other tables.

<details>
<summary>Deeper answer</summary>

To **persist** or index a computed column that uses a function, the function must be **deterministic**. Deterministic means the same input always gives the same output. It must also be created `WITH SCHEMABINDING`, which locks the tables and columns it uses so nobody can change them underneath. A function that reads data from tables cannot be used in a persisted, indexed computed column.

</details>

**Follow-ups:**
- What does `WITH SCHEMABINDING` do?

**Avoid saying:** "Functions cannot be used in table definitions."

## Mistakes in real projects

1. **Scalar UDF in a big `WHERE` clause.** The query reads every row and runs the function each time. Fix: rewrite the logic inline or as an inline TVF.
2. **Dynamic SQL built by string concatenation inside a procedure.** This brings SQL injection back. Fix: use `sp_executesql` with parameters.
3. **No `SET NOCOUNT ON`.** Old ADO.NET code that reads the "rows affected" count can break, and extra messages travel over the network. Fix: add it at the top of every procedure.
4. **Starting a transaction with no error handling.** An error leaves the transaction open and tables stay locked. Fix: use `SET XACT_ABORT ON` with `TRY...CATCH` and roll back in `CATCH`.
5. **Business rules hidden in hundreds of procedures with no source control.** Nobody knows which version is live. Fix: keep them in a database project in Git and deploy through an Azure DevOps pipeline.

## Compare with

| | Stored procedure | Function | View |
| --- | --- | --- | --- |
| Takes parameters | Yes | Yes | No |
| Can change data | Yes | No | Only through simple updatable views |
| Use inside SELECT | No | Yes | Yes |
| Returns | Many result sets, OUTPUT params, int | One value or one table | One table |
| Best for | Jobs with many steps | Reusable calculations and filters | A saved query everyone reads |

## Where I used this

- Which procedure in your current .NET Framework project is the most important? What does it do, and why is it in SQL and not in C#?
- Did you ever replace a slow scalar function? What did you change, and how much faster did it get?
- How do you call procedures from your code: ADO.NET, EF6 or Dapper?
- How are your procedures deployed: by hand, by script, or through Azure DevOps?

## Remember this

- Function = a question, used inside a query, no data changes. Procedure = a job, run with `EXEC`, can change data.
- Prefer an inline TVF over a multi-statement TVF.
- Scalar UDFs can run once per row. SQL Server 2019 can inline simple ones.
- Procedures: `SET NOCOUNT ON`, `SET XACT_ABORT ON`, `TRY...CATCH`, `THROW`.
- Parameter sniffing: one cached plan for all values. Fixes: `OPTION (RECOMPILE)`, `OPTIMIZE FOR`, Query Store.
