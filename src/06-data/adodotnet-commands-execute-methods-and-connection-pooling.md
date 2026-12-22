# ADO.NET: commands, execute methods and connection pooling

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your .NET Framework app calls SQL Server hundreds of times a minute. One day, under load, every page fails with "Timeout expired. The timeout period elapsed prior to obtaining a connection from the pool." The database is fine. The CPU is fine. The bug is a missing `using` around one `SqlConnection`.

Another day, a developer uses `ExecuteNonQuery` to read a count. It always returns -1. These are small API choices, but they break real systems. Interviewers ask about them to see if you have written raw data code yourself.

## The idea in plain words

Think of a taxi stand outside a railway station. Building a new taxi for every trip would be slow and costly. So the stand keeps a few taxis waiting. You take one, finish your trip, and bring it back. The next person uses the same taxi.

- The taxi is a real network connection to SQL Server.
- The stand is the **connection pool**.
- "Bring it back" is calling `Close()` or `Dispose()` on your `SqlConnection`.
- If nobody brings taxis back, the stand runs empty and people wait in a queue. That is the timeout error.

**ADO.NET** is the low-level .NET library for talking to databases. A **command** (`SqlCommand`) holds one SQL statement or stored procedure call. An **execute method** runs it and decides what you get back. **Connection pooling** keeps real connections open and reuses them, so opening a connection in code is cheap.

## How it works

1. **Create a connection.** `new SqlConnection(connectionString)` creates a small object. It does not touch the network yet.
2. **Open it.** `Open()` asks the pool for a free real connection. If the pool has one, you get it at once. If not, and the pool is not full, ADO.NET makes a new one.
3. **Create a command.** `SqlCommand` holds the SQL text, the connection, the parameters and the timeout. `CommandType` says if the text is plain SQL (`Text`) or a stored procedure name (`StoredProcedure`).
4. **Pick an execute method.** The method depends on what you expect back:

| Method | Returns | Use it for |
| --- | --- | --- |
| `ExecuteNonQuery()` | `int`: rows affected, or -1 | INSERT, UPDATE, DELETE, DDL, procs that return no rows |
| `ExecuteScalar()` | `object`: first column of the first row | `COUNT(*)`, a new ID, one value |
| `ExecuteReader()` | `SqlDataReader`: a forward-only stream of rows | SELECT queries that return rows |
| `ExecuteXmlReader()` | `XmlReader` (SQL Server only) | Queries with `FOR XML` |

5. **Close it.** `Dispose()` (through `using`) gives the real connection back to the pool. The real connection stays open in the pool for the next caller.
6. **Reset on reuse.** Before the next caller gets the connection, SQL Server resets its session state. This clears temp tables and most session settings from the last user.

```mermaid
flowchart LR
    A[new SqlConnection] --> B[Open]
    B -->|free one in pool| C[Reuse real connection]
    B -->|pool not full| D[Create new real connection]
    B -->|pool full| E[Wait until Connect Timeout, then error]
    C --> F[Run command]
    D --> F
    F --> G[Dispose: back to the pool]
```

How the pool decides things:

- **One pool per connection string.** The string must match exactly, character by character. With Windows authentication (`Integrated Security=true`), each Windows user also gets a separate pool.
- **Max Pool Size** is 100 by default. **Min Pool Size** is 0 by default.
- **Connect Timeout** is 15 seconds by default. This is how long `Open()` waits for a free connection.
- **CommandTimeout** is 30 seconds by default. This is how long one command may run. It is a property on `SqlCommand`, not part of the connection string.
- Pools are per process. Two web servers, or two IIS app pools, have separate pools.

## Code you would write at work

**Read rows with a reader.** This works on .NET Framework 4.5 and later, and on modern .NET:

```csharp
public async Task<List<Customer>> GetCustomersAsync(string city)
{
    var result = new List<Customer>();
    using (var conn = new SqlConnection(_connectionString))
    using (var cmd = new SqlCommand(
        "SELECT Id, Name FROM dbo.Customers WHERE City = @City", conn))
    {
        // Typed parameter: safe from SQL injection, and the plan is reused
        cmd.Parameters.Add("@City", SqlDbType.NVarChar, 50).Value = city;
        await conn.OpenAsync();            // takes a connection from the pool

        using (var reader = await cmd.ExecuteReaderAsync())
        {
            while (await reader.ReadAsync())
            {
                result.Add(new Customer
                {
                    Id = reader.GetInt32(0),
                    Name = reader.GetString(1)
                });
            }
        }
    }                                      // Dispose returns it to the pool, even on error
    return result;
}
```

**Insert a row and get the new ID back.** `OUTPUT INSERTED.Id` returns the ID in the same statement:

```csharp
using (var conn = new SqlConnection(_connectionString))
using (var cmd = new SqlCommand(
    "INSERT INTO dbo.Orders (CustomerId, Total) OUTPUT INSERTED.Id VALUES (@CustomerId, @Total)", conn))
{
    cmd.Parameters.Add("@CustomerId", SqlDbType.Int).Value = order.CustomerId;
    var total = cmd.Parameters.Add("@Total", SqlDbType.Decimal);
    total.Precision = 18; total.Scale = 2; total.Value = order.Total;

    conn.Open();
    int newId = (int)cmd.ExecuteScalar();  // first column of the first row
}
```

**Call a stored procedure with an output parameter and a transaction:**

```csharp
using (var conn = new SqlConnection(_connectionString))
{
    conn.Open();
    using (var tx = conn.BeginTransaction())
    using (var cmd = new SqlCommand("dbo.TransferStock", conn, tx)) // command must join the tx
    {
        cmd.CommandType = CommandType.StoredProcedure;
        cmd.Parameters.Add("@ProductId", SqlDbType.Int).Value = productId;
        var moved = cmd.Parameters.Add("@RowsMoved", SqlDbType.Int);
        moved.Direction = ParameterDirection.Output;   // proc sets this value

        cmd.ExecuteNonQuery();
        tx.Commit();                                  // if we never reach here, Dispose rolls back
        int rows = (int)moved.Value;
    }
}
```

A connection string for SQL Server with pool settings. Put it in `web.config` (Framework) or `appsettings.json` (modern .NET):

```text
Server=tcp:myserver.database.windows.net,1433;Database=Shop;Authentication=Active Directory Default;
Max Pool Size=200;Connect Timeout=30;Application Name=ShopApi;
```

`Application Name` lets the DBA see your app by name in SQL Server. `Authentication=Active Directory Default` uses Microsoft Entra ID with no password. It needs `Microsoft.Data.SqlClient`, not the old `System.Data.SqlClient`.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 1.x to 4.0 | `System.Data.SqlClient` is part of the framework. Only sync methods like `ExecuteReader`. | "Old code used sync calls, so threads waited on the database." |
| .NET Framework 4.5 to 4.8 | Adds `OpenAsync`, `ExecuteReaderAsync`, `ExecuteNonQueryAsync`, `ExecuteScalarAsync`. Pooling works the same. | "On 4.6.1 we can already use async ADO.NET with async controllers." |
| .NET Core 1.0 to 3.x | `System.Data.SqlClient` ships as a NuGet package. `DataSet` returns in .NET Core 2.0. | "The API stayed the same, so our ADO.NET code moved with few changes." |
| `Microsoft.Data.SqlClient` 1.0 (2019) and later | The new home for SqlClient, for Framework and modern .NET. New features land only here, such as Entra ID sign-in. Version 4.0 changed `Encrypt` to default to true. | "We moved to Microsoft.Data.SqlClient. After 4.0 we had to fix certificates or set TrustServerCertificate for local servers." |
| .NET 5 to 10 and later | `System.Data.SqlClient` is in maintenance only. Use `Microsoft.Data.SqlClient`. EF Core uses it under the hood. | "For new code I use Microsoft.Data.SqlClient. The pooling rules did not change." |

## Interview questions

### Q1. What is the difference between ExecuteNonQuery, ExecuteScalar and ExecuteReader?

**Say this first:** `ExecuteNonQuery` runs a command and returns the number of rows affected. `ExecuteScalar` returns only the first column of the first row. `ExecuteReader` returns a data reader that streams all the rows.

<details>
<summary>Deeper answer</summary>

- `ExecuteNonQuery` is for INSERT, UPDATE, DELETE and DDL. For other statements, such as a SELECT, it returns -1. It also returns -1 when the stored procedure has `SET NOCOUNT ON`.
- `ExecuteScalar` returns `object`. It returns `null` when there are no rows. It returns `DBNull.Value` when the row exists but the value is NULL. So check both before you cast.
- `ExecuteReader` returns a `SqlDataReader`. It is forward-only and read-only. The connection stays busy until you close the reader.
- Each has an async version from .NET Framework 4.5: `ExecuteNonQueryAsync`, `ExecuteScalarAsync`, `ExecuteReaderAsync`.

```csharp
object value = cmd.ExecuteScalar();
int count = (value == null || value == DBNull.Value) ? 0 : Convert.ToInt32(value);
```

</details>

**Follow-ups:**
- Why might `ExecuteNonQuery` return -1 for an UPDATE in a stored procedure?
- How do you read two result sets from one command? (`reader.NextResult()`)

**Avoid saying:** "ExecuteScalar is faster because it reads less from the database." The query still runs fully on the server. Only the client reads less.

### Q2. What is connection pooling, and how does it work in ADO.NET?

**Say this first:** Opening a real database connection is slow, because it needs a network handshake and a login. Connection pooling keeps real connections open and reuses them. When you call `Close` or `Dispose`, the connection goes back to the pool, not to the server.

<details>
<summary>Deeper answer</summary>

- Pooling is on by default for SqlClient.
- There is one pool for each unique connection string. With Windows authentication, there is also one pool for each Windows user.
- The pool grows up to `Max Pool Size`, which is 100 by default. When all 100 are in use, `Open()` waits. After `Connect Timeout` (15 seconds by default) it throws.
- Before reuse, SQL Server resets the session. So temp tables and most session settings do not leak to the next caller.
- The pool removes broken or idle connections after some time.
- You can clear a pool with `SqlConnection.ClearPool(conn)` or `SqlConnection.ClearAllPools()`. This helps after a database failover.

</details>

**Follow-ups:**
- What causes pool fragmentation?
- What happens to an open transaction if you return a connection to the pool?

**Avoid saying:** "We keep one static SqlConnection open for the whole app." `SqlConnection` is not thread-safe. The pool already gives you reuse.

### Q3. You get "Timeout expired... obtaining a connection from the pool". What do you check?

**Say this first:** This means all pooled connections are in use and the pool is at its max size. Usually the code is leaking connections, so I look for connections or readers that are never disposed. Raising `Max Pool Size` only hides the leak.

<details>
<summary>Deeper answer</summary>

Steps I follow:

1. Search the code for `SqlConnection` and `SqlDataReader` without `using`. Also look for an early `return` or an exception before `Close()`.
2. Look for slow queries. Long queries hold connections longer, so the pool fills up. Check them in Query Store or with `sys.dm_exec_requests`.
3. Look for sync-over-async code, such as `.Result` on a task. This can hold threads and connections at the same time.
4. Count sessions by app in SQL Server. Set `Application Name` in the connection string first.

```sql
SELECT program_name, COUNT(*) AS Sessions
FROM sys.dm_exec_sessions
WHERE is_user_process = 1
GROUP BY program_name;
```

If the count stays near 100 and grows with traffic, it is a leak. If load is high but the code is clean, then raising `Max Pool Size` is a fair fix.

</details>

**Follow-ups:**
- How would you see this in Azure? (Application Insights dependency failures and Azure SQL metrics)
- Can `CommandBehavior.CloseConnection` help here?

**Avoid saying:** "Increase Max Pool Size to 1000." This moves the problem to SQL Server and hides the real bug.

### Q4. What is pool fragmentation?

**Say this first:** Fragmentation means the app ends up with many small pools instead of one shared pool. It happens when connection strings differ, or when each Windows user gets their own pool. Each pool holds its own open connections, so the server sees far more connections than needed.

<details>
<summary>Deeper answer</summary>

Common causes:

- **Integrated security with impersonation.** Each user of the web app connects with their own Windows identity. Each identity gets a separate pool.
- **One database per tenant.** Each tenant has its own connection string, so each gets a pool. A common fix is one connection string to a shared database. Then the code switches with `USE` or uses schemas. Check this with your DBA, because it changes the security model.
- **Small string changes.** Extra spaces or a different order of keywords create a new pool. Build the string in one place, for example with `SqlConnectionStringBuilder`.

</details>

**Follow-ups:**
- Why do most web apps use one service account instead of the end user's Windows login?

**Avoid saying:** "Pools are shared by the whole server." They are per process and per connection string.

### Q5. Why should you always use `using` with SqlConnection, SqlCommand and SqlDataReader?

**Say this first:** These objects hold unmanaged resources, like a network connection. `using` calls `Dispose` even when an exception happens. For a connection, `Dispose` returns it to the pool. Without it, the connection stays out until the garbage collector runs, and the pool empties.

<details>
<summary>Deeper answer</summary>

`using` compiles to a `try` and `finally` block. The `finally` calls `Dispose`. For `SqlConnection`, `Close` and `Dispose` both return the connection to the pool. In C# 8 and later you can write `using var conn = ...;` and the object is disposed at the end of the method.

If you return a `SqlDataReader` from a method, the caller cannot close the connection. Use `ExecuteReader(CommandBehavior.CloseConnection)`. Then closing the reader also closes the connection.

See the C# page on IDisposable for how `using` works: [IDisposable, using, Dispose vs Finalize](../01-csharp/idisposable-using-dispose-vs-finalize.md).

</details>

**Follow-ups:**
- What is the difference between `Close` and `Dispose` on a connection?
- Does the garbage collector return a leaked connection to the pool?

**Avoid saying:** "Close is enough, using is optional." Close is skipped when an exception happens before it.

### Q6. How do you call a stored procedure and read its output parameter and return value?

**Say this first:** I set `CommandType` to `StoredProcedure` and add the parameters. For output values I set `Direction` to `Output` or `ReturnValue`. I read their `Value` after the command finishes.

<details>
<summary>Deeper answer</summary>

```csharp
cmd.CommandType = CommandType.StoredProcedure;
var ret = cmd.Parameters.Add("@ReturnCode", SqlDbType.Int);
ret.Direction = ParameterDirection.ReturnValue;   // the RETURN value of the proc
cmd.ExecuteNonQuery();
int code = (int)ret.Value;
```

With a reader, output parameters are filled only after you close the reader. This is because SQL Server sends them at the end of the stream. Many people miss this.

</details>

**Follow-ups:**
- Why is my output parameter null when I read it inside the reader loop?
- What is the difference between a return value and an output parameter?

**Avoid saying:** "A stored procedure can return only one value." It can return a code, many output parameters and many result sets.

### Q7. How do you run several commands in one transaction in ADO.NET?

**Say this first:** I open the connection and call `BeginTransaction`. Each command gets the transaction through its `Transaction` property. Then I call `Commit`. If an exception happens, the transaction is disposed without a commit, so it rolls back.

<details>
<summary>Deeper answer</summary>

Every command on that connection must have its `Transaction` set. If not, SqlClient throws an error. You can also use `TransactionScope` from `System.Transactions`. It wraps any connection opened inside it. But with two connections it may turn into a distributed transaction. Use one connection to avoid that.

Async code needs care with `TransactionScope`. Use `TransactionScopeAsyncFlowOption.Enabled`, which exists from .NET Framework 4.5.1. Without it, the transaction does not follow the `await`.

</details>

**Follow-ups:**
- What isolation level does `BeginTransaction()` use by default? (Read Committed)
- When does a `TransactionScope` become a distributed transaction?

**Avoid saying:** "We do not need a transaction for three statements." Each statement is atomic on its own. A group of statements is not.

### Q8. What is the difference between System.Data.SqlClient and Microsoft.Data.SqlClient?

**Say this first:** Both are the SQL Server driver for .NET with the same API. `System.Data.SqlClient` is the old one, built into .NET Framework, and now gets only fixes. `Microsoft.Data.SqlClient` is the new NuGet package where all new features go. New projects and EF Core use the new one.

<details>
<summary>Deeper answer</summary>

Moving is mostly a change of `using` lines and one NuGet package. Watch two things:

- **Encryption default.** From version 4.0, `Encrypt` is true by default. If your SQL Server uses a self-signed certificate, the connection fails. Fix the certificate, or set `TrustServerCertificate=True` only for local or test servers.
- **Microsoft Entra ID sign-in.** Options like `Authentication=Active Directory Managed Identity` are in the new driver. This is how an Azure App Service connects to Azure SQL with no password.

</details>

**Follow-ups:**
- How does an Azure App Service connect to Azure SQL without a password?
- Why is `TrustServerCertificate=True` risky in production?

**Avoid saying:** "Microsoft.Data.SqlClient is only for .NET Core." It also supports .NET Framework. Recent versions need 4.6.2 or later, so check the package page for your version.

## Mistakes in real projects

1. **No `using` on connections or readers.** The pool empties under load. Fix: wrap every connection, command and reader in `using`.
2. **`ExecuteNonQuery` used to read a value.** It returns rows affected, not data. Fix: use `ExecuteScalar` for one value.
3. **Casting `ExecuteScalar` directly.** `(int)cmd.ExecuteScalar()` throws on `null` or `DBNull.Value`. Fix: check both first.
4. **Building SQL by string concatenation.** This allows SQL injection and creates a new query plan for every value. Fix: use parameters with explicit types.
5. **Raising `CommandTimeout` to 600 for a slow report.** The query still blocks other users. Fix: tune the query and add the right index. Move heavy reports to a read replica if you have one.

## Compare with

| | ADO.NET (`SqlCommand`) | Dapper | EF Core |
| --- | --- | --- | --- |
| You write SQL | Yes, all of it | Yes, all of it | Mostly LINQ; SQL when needed |
| Mapping rows to objects | By hand with the reader | Automatic, by column name | Automatic, from the model |
| Change tracking | No | No | Yes |
| Speed | Fastest, most code | Close to ADO.NET | A bit slower, least code |
| Connection pooling | SqlClient pool | Same SqlClient pool | Same SqlClient pool |

## Where I used this

- Which part of your .NET Framework 4.6.1 app still uses raw ADO.NET? Why was it not moved to EF?
- Did you ever see a pool timeout or "max pool size reached" error? How did you find the leak?
- Name one stored procedure you called with output parameters. What did it return?
- Did you change a connection string for Azure SQL, such as Entra ID sign-in or `Encrypt`?

## Remember this

- NonQuery = rows affected. Scalar = first cell. Reader = stream of rows.
- `ExecuteScalar` can return `null` (no rows) or `DBNull.Value` (NULL value).
- One pool per exact connection string. Max Pool Size 100, Connect Timeout 15 seconds, CommandTimeout 30 seconds by default.
- `Dispose` returns the connection to the pool. A missing `using` empties the pool.
- New code uses `Microsoft.Data.SqlClient`. From 4.0, `Encrypt` is true by default.
