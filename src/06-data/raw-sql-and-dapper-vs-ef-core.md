# Raw SQL and Dapper vs EF Core

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your team uses EF Core for all data access. Then a sales report needs a query with window functions, a CTE and a table hint. The LINQ for it is hard to write, and the SQL that EF makes is slow. A DBA already has a fast stored procedure for it.

Also, many Indian service companies have old projects full of stored procedures. You must call them from .NET. So interviewers ask: "When do you use EF, when do you write SQL yourself, and what is Dapper?"

## The idea in plain words

Think of travelling from Pune to Mumbai.

- **EF Core** is a tour package. You say where you want to go. The agency books the bus, the hotel and the food. Easy, but you follow their plan.
- **Dapper** is booking only the train ticket yourself. You plan the trip. The ticket system only gets you a seat fast.
- **Raw ADO.NET** is driving your own car. Full control, but you do every step yourself.

**EF Core** is an ORM. An **ORM** (object-relational mapper) writes the SQL for you from LINQ, and tracks changes to save them. **Dapper** is a **micro-ORM**. You write the SQL. Dapper only runs it and maps the result columns to your C# objects. **Raw SQL** means you write the SQL text yourself, inside EF or with ADO.NET.

## How it works

There are four ways to run SQL from .NET:

1. **EF Core LINQ.** You write `db.Orders.Where(...)`. EF turns it into SQL, runs it and builds entities. It can track them for `SaveChanges`.
2. **EF Core raw SQL.** You write the SQL. EF runs it and maps the rows to entities or other types. Methods: `FromSql`, `FromSqlRaw`, `FromSqlInterpolated`, `ExecuteSql`, `ExecuteSqlRaw`, `Database.SqlQuery<T>`.
3. **Dapper.** You write the SQL. Dapper adds extension methods to `IDbConnection`, such as `Query<T>` and `Execute`. It maps columns to properties by name. It has no change tracking, no LINQ and no migrations.
4. **ADO.NET.** You create `SqlConnection`, `SqlCommand` and `SqlDataReader` yourself. You read each column by hand. EF and Dapper both use ADO.NET inside.

The main safety rule is the same for all four. **Never put user input into the SQL text.** Always send it as a **parameter**. A parameter is a value sent to SQL Server separately from the SQL text, so it can never run as code. Concatenating user input into the SQL text allows **SQL injection**.

```mermaid
flowchart TD
    A[Need data access] --> B{Normal CRUD on your own tables?}
    B -->|Yes| EF[EF Core LINQ]
    B -->|No| C{Complex read, report or existing stored procedure?}
    C -->|Yes, want entities or tracking| RAW[EF Core FromSql / SqlQuery]
    C -->|Yes, want speed and full SQL control| D[Dapper]
    C -->|Bulk load, streaming, special SQL Server features| ADO[ADO.NET: SqlBulkCopy, SqlDataReader]
```

## Code you would write at work

**EF Core raw SQL, safe with interpolation.** EF turns each `{value}` into a SQL parameter:

```csharp
// EF Core 7 and later: FromSql takes an interpolated string and parameterizes it
var orders = await _db.Orders
    .FromSql($"SELECT * FROM dbo.Orders WHERE CustomerId = {customerId}")
    .Where(o => o.Status == OrderStatus.Open)   // allowed: EF wraps the SQL as a subquery
    .AsNoTracking()
    .ToListAsync();

// EF Core 3.0 to 6: the same thing is called FromSqlInterpolated
```

**Calling a stored procedure from EF Core.** SQL Server cannot add more SQL around an `EXEC`, so do not add `Where` after it:

```csharp
var report = await _db.SalesRows
    .FromSql($"EXEC dbo.GetMonthlySales @Year = {year}, @Month = {month}")
    .ToListAsync(); // filter in memory after this, not before

// EF Core 8 and later: map to a type that is not in the model
var totals = await _db.Database
    .SqlQuery<RegionTotal>($"SELECT Region, SUM(Total) AS Total FROM dbo.Orders GROUP BY Region")
    .ToListAsync();
```

**Dapper** (this style compiles on .NET Framework 4.6.1 with C# 7.3 and on modern .NET):

```csharp
using Dapper;
using System.Data.SqlClient; // on modern .NET, use Microsoft.Data.SqlClient instead

public async Task<IEnumerable<OrderRow>> GetOrdersAsync(int customerId, DateTime from)
{
    const string sql = @"
        SELECT Id, CreatedAt, Total
        FROM dbo.Orders
        WHERE CustomerId = @CustomerId AND CreatedAt >= @From
        ORDER BY CreatedAt DESC";

    using (var conn = new SqlConnection(_connectionString)) // Dapper opens and closes it for you
    {
        // The anonymous object becomes SQL parameters: no injection risk
        return await conn.QueryAsync<OrderRow>(sql, new { CustomerId = customerId, From = from });
    }
}
```

**Dapper with a stored procedure and an output parameter:**

```csharp
var p = new DynamicParameters();
p.Add("@CustomerId", customerId);
p.Add("@Total", order.Total);
p.Add("@NewId", dbType: DbType.Int32, direction: ParameterDirection.Output);

await conn.ExecuteAsync("dbo.CreateOrder", p, commandType: CommandType.StoredProcedure);
int newId = p.Get<int>("@NewId"); // read after the call finishes
```

**EF6 on .NET Framework 4.6.1:**

```csharp
// Read into any class. SqlParameter keeps it safe.
var rows = db.Database.SqlQuery<SalesRow>(
    "EXEC dbo.GetMonthlySales @Year, @Month",
    new SqlParameter("@Year", year),
    new SqlParameter("@Month", month)).ToList();

int changed = db.Database.ExecuteSqlCommand(
    "UPDATE dbo.Orders SET Status = 3 WHERE CreatedAt < @Cutoff",
    new SqlParameter("@Cutoff", cutoff));
```

**The unsafe version. Never do this:**

```csharp
// SQL injection: a name like  x' OR 1=1 --  returns every customer
var bad = _db.Customers.FromSqlRaw("SELECT * FROM dbo.Customers WHERE Name = '" + name + "'");

// Safe FromSqlRaw: pass values as parameters, not as part of the text
var good = _db.Customers.FromSqlRaw("SELECT * FROM dbo.Customers WHERE Name = {0}", name);
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ADO.NET (.NET Framework 1.0 onward) | `SqlConnection`, `SqlCommand`, `SqlDataReader`, `DataSet`. In `System.Data.SqlClient`. | "Old modules used ADO.NET with stored procedures. Everything else is built on it." |
| EF6 (.NET Framework 4.x) | `Database.SqlQuery<T>`, `DbSet.SqlQuery`, `Database.ExecuteSqlCommand`. Stored procedures can be imported into the EDMX as function imports. | "In EF6 we called stored procedures with Database.SqlQuery and SqlParameter." |
| EF Core 1.0 to 2.x | `FromSql` and `ExecuteSqlCommand`. One method name took both plain and interpolated strings, which caused injection bugs. | "The old FromSql was easy to misuse, so EF Core 3 split it." |
| EF Core 3.0 to 6 | `FromSqlRaw` and `FromSqlInterpolated`, `ExecuteSqlRaw` and `ExecuteSqlInterpolated`. | "Raw takes placeholders. Interpolated turns each value into a parameter." |
| EF Core 7 | `FromSql` and `ExecuteSql` come back, and they accept only an interpolated string, so they are safe. `Database.SqlQuery<T>` for scalar values. | "On EF Core 7 and later I use FromSql with interpolation." |
| EF Core 8 to 10 and later | `Database.SqlQuery<T>` can return types that are not in the model. | "For reports I map raw SQL straight to a DTO with SqlQuery." |
| SqlClient | `Microsoft.Data.SqlClient` is the current SQL Server driver. `System.Data.SqlClient` gets no new features. EF Core uses the new one. | "New code uses Microsoft.Data.SqlClient. Its default for Encrypt changed in version 4, so check connection strings when you upgrade." |
| Dapper | A NuGet package from the Stack Overflow team. Same API on .NET Framework and modern .NET. Check the package page for supported frameworks. | "Dapper works the same in our .NET Framework and .NET 8 code." |

## Interview questions

### Q1. When would you use raw SQL or Dapper instead of EF Core LINQ?

**Say this first:** I use EF Core for normal CRUD, because it is fast to write and safe. I use raw SQL or Dapper for complex reports, heavy read paths and existing stored procedures. Many projects use both.

<details>
<summary>Deeper answer</summary>

Good reasons to write SQL yourself:

- The LINQ is hard to read, or EF makes slow SQL for it.
- You need SQL Server features that LINQ does not cover well, like table hints, `MERGE`, `PIVOT` or some window functions.
- A DBA owns tuned stored procedures that you must call.
- A hot read path where every millisecond matters.

Reasons to stay with EF:

- Change tracking, relationships and migrations come free.
- LINQ is checked by the compiler. Renaming a property breaks the build, not production.
- Less code to write and review.

A common setup is **EF for writes, Dapper for reads**. This is close to the CQRS idea, where reads and writes use different models.

</details>

**Follow-ups:**
- Have you used both in one project? How did you share the connection?
- What is CQRS?

**Avoid saying:** "EF is slow, so we never use it." Most slow EF code comes from bad queries, not from EF itself.

### Q2. What is Dapper, and how is it different from EF Core?

**Say this first:** Dapper is a micro-ORM. I write the SQL, and Dapper maps the result rows to my C# objects. It has no change tracking, no LINQ, no migrations and no relationship handling. That makes it small and very fast.

<details>
<summary>Deeper answer</summary>

| | EF Core | Dapper |
| --- | --- | --- |
| Who writes SQL | EF, from LINQ | You |
| Change tracking | Yes | No |
| Migrations | Yes | No |
| Relationships | `Include`, navigation properties | Multi-mapping by hand |
| Speed | Good, with AsNoTracking and projection | Very close to raw ADO.NET |
| Database support | Provider per database | Any ADO.NET connection |

Main Dapper methods: `Query<T>`, `QueryFirstOrDefault<T>`, `QuerySingle<T>`, `Execute`, `ExecuteScalar<T>`, `QueryMultiple`. Each has an `Async` version.

</details>

**Follow-ups:**
- How does Dapper map columns to properties? (By name, ignoring case.)
- How do you pass a list to `IN` with Dapper? (`WHERE Id IN @Ids` with `new { Ids = ids }`. Dapper expands it.)

**Avoid saying:** "Dapper is a full ORM like EF." It only maps results. You still write and own all the SQL.

### Q3. What is the difference between FromSqlRaw, FromSqlInterpolated and FromSql?

**Say this first:** All three run your SQL and map it to entities. `FromSqlRaw` takes a plain string, so you must pass values as parameters yourself. `FromSqlInterpolated`, and `FromSql` in EF Core 7 and later, take an interpolated string and turn each `{value}` into a SQL parameter.

<details>
<summary>Deeper answer</summary>

```csharp
// Safe: {id} becomes @p0
_db.Orders.FromSql($"SELECT * FROM dbo.Orders WHERE Id = {id}");

// Safe: {0} is a placeholder, id is sent as a parameter
_db.Orders.FromSqlRaw("SELECT * FROM dbo.Orders WHERE Id = {0}", id);

// UNSAFE: the value becomes part of the SQL text
_db.Orders.FromSqlRaw($"SELECT * FROM dbo.Orders WHERE Id = {id}");
```

The last line is a common trap. `FromSqlRaw` gets a finished string. The interpolation happens in C# before EF sees it, so EF cannot make a parameter. Use `FromSqlRaw` only when you build parts of the SQL that cannot be parameters, like a column name from a safe allow list.

</details>

**Follow-ups:**
- How do you pass a column name safely? (Check it against a fixed list of allowed names.)
- What does `ExecuteSql` return? (The number of rows affected.)

**Avoid saying:** "Any raw SQL is open to injection." Raw SQL with parameters is safe.

### Q4. How do you call a stored procedure from .NET?

**Say this first:** In EF Core I use `FromSql` for a procedure that returns entity rows, and `ExecuteSql` for one that returns nothing. In EF6 I use `Database.SqlQuery<T>` or `ExecuteSqlCommand`. With Dapper I pass the procedure name and `commandType: CommandType.StoredProcedure`.

<details>
<summary>Deeper answer</summary>

Output parameters in EF Core use a `SqlParameter` with a direction:

```csharp
var newId = new SqlParameter("@NewId", SqlDbType.Int) { Direction = ParameterDirection.Output };
await _db.Database.ExecuteSqlRawAsync(
    "EXEC dbo.CreateOrder @CustomerId, @NewId OUTPUT",
    new SqlParameter("@CustomerId", customerId), newId);
int id = (int)newId.Value;
```

Rules for `FromSql` with a procedure:

- The result must have a column for every property of the entity, with matching names.
- You cannot compose more LINQ on it on SQL Server. Call `ToListAsync()` first.
- In EF Core 8 and later, use `Database.SqlQuery<T>` to map to a DTO that is not an entity.

In ADO.NET, set `cmd.CommandType = CommandType.StoredProcedure` and add `SqlParameter` objects.

</details>

**Follow-ups:**
- How do you read multiple result sets? (Dapper `QueryMultiple`, or `SqlDataReader.NextResult()`.)
- How do you pass a table-valued parameter? (A `SqlParameter` with `SqlDbType.Structured`, or Dapper's `AsTableValuedParameter`.)

**Avoid saying:** "EF Core cannot call stored procedures." It can, with raw SQL methods.

### Q5. Can you add LINQ after FromSql?

**Say this first:** Yes, if the SQL is a plain `SELECT`. EF wraps your SQL as a subquery and adds `WHERE`, `ORDER BY` or `Include` around it. It does not work with a stored procedure call, because SQL Server cannot put an `EXEC` inside another query.

<details>
<summary>Deeper answer</summary>

```csharp
// SQL that EF sends, roughly:
// SELECT ... FROM (SELECT * FROM dbo.Orders WHERE CustomerId = @p0) AS o WHERE o.Status = 1
_db.Orders.FromSql($"SELECT * FROM dbo.Orders WHERE CustomerId = {id}")
          .Where(o => o.Status == OrderStatus.Open);
```

Results of `FromSql` on a `DbSet` are tracked by default. Add `AsNoTracking()` for read-only use. Global query filters, like soft delete, also apply to them. Use `IgnoreQueryFilters()` to skip the filters.

</details>

**Follow-ups:**
- What happens with `Include` after an `EXEC`? (EF throws, or SQL Server gives a syntax error.)
- Do query filters apply to raw SQL? (Yes, on `DbSet` raw queries.)

**Avoid saying:** "FromSql results are never tracked." On a `DbSet`, they are tracked unless you say otherwise.

### Q6. How do you use EF Core and Dapper in the same transaction?

**Say this first:** I get the connection from the `DbContext` with `Database.GetDbConnection()`. I start the transaction on the context. Then I pass the same transaction object to Dapper. Both now run in one SQL Server transaction.

<details>
<summary>Deeper answer</summary>

```csharp
await using var tx = await _db.Database.BeginTransactionAsync();

_db.Orders.Add(order);
await _db.SaveChangesAsync(); // EF part

var conn = _db.Database.GetDbConnection();           // same open connection
var dbTx = tx.GetDbTransaction();                     // the ADO.NET transaction underneath
await conn.ExecuteAsync(
    "UPDATE dbo.Stock SET Qty = Qty - @Qty WHERE ProductId = @Pid",
    new { Qty = 1, Pid = order.ProductId }, dbTx);    // Dapper part, same transaction

await tx.CommitAsync(); // both commit, or neither does
```

If you forget to pass the transaction to Dapper, SqlClient throws an `InvalidOperationException`. It says the command needs a transaction, because the connection has an open one.

</details>

**Follow-ups:**
- What about `TransactionScope`? (It works, but needs care with async: use `TransactionScopeAsyncFlowOption.Enabled`.)
- What happens if the Dapper update fails?

**Avoid saying:** "Open a new SqlConnection for Dapper." A new connection is outside the EF transaction.

### Q7. Is Dapper faster than EF Core?

**Say this first:** Dapper usually has less overhead, because it does not track or translate LINQ. The gap is much smaller in modern EF Core, especially with `AsNoTracking` and projections. I pick based on measured need, not on general claims.

<details>
<summary>Deeper answer</summary>

The time of a query is mostly the database work and the network. The mapping layer is a small part. A missing index costs far more than EF versus Dapper.

To compare fairly, write the same query both ways. Measure with BenchmarkDotNet or Application Insights on real data. If EF is close enough, keep EF for its safety and productivity.

</details>

**Follow-ups:**
- How would you benchmark it?
- What makes EF queries slow? (N+1, tracking, loading too many columns.)

**Avoid saying:** "Dapper is 10 times faster than EF." Old numbers from EF6 days do not hold for modern EF Core.

### Q8. How do you map a one-to-many result with Dapper?

**Say this first:** Dapper does not load related data by itself. I either use multi-mapping with `splitOn`, or I run two queries with `QueryMultiple` and join them in C#. For one-to-many, `QueryMultiple` is often simpler.

<details>
<summary>Deeper answer</summary>

```csharp
const string sql = @"
    SELECT Id, CustomerId, Total FROM dbo.Orders WHERE Id = @Id;
    SELECT Id, OrderId, ProductId, Qty FROM dbo.OrderItems WHERE OrderId = @Id;";

using var grid = await conn.QueryMultipleAsync(sql, new { Id = orderId });
var order = await grid.ReadSingleAsync<Order>();
order.Items = (await grid.ReadAsync<OrderItem>()).ToList(); // second result set
```

Multi-mapping reads one joined result into two types:

```csharp
var orders = await conn.QueryAsync<Order, Customer, Order>(
    "SELECT o.Id, o.Total, c.Id, c.Name FROM dbo.Orders o JOIN dbo.Customers c ON c.Id = o.CustomerId",
    (o, c) => { o.Customer = c; return o; },
    splitOn: "Id"); // the second "Id" column starts the Customer part
```

</details>

**Follow-ups:**
- What does `splitOn` do?
- How do you avoid duplicate parent objects in multi-mapping? (Keep a dictionary by parent id.)

**Avoid saying:** "Dapper has Include." It does not. You write the join or the second query.

## Mistakes in real projects

1. **String concatenation in raw SQL.** A search box goes straight into `FromSqlRaw` or `SqlCommand`. Fix: always use parameters, or `FromSql` with interpolation.
2. **Using `FromSqlRaw` with `$"..."`.** It looks safe, but it is not. Fix: use `FromSql` or `FromSqlInterpolated` for interpolated strings.
3. **SELECT * in Dapper for a big table.** It pulls columns you never use. Fix: name only the columns you need.
4. **Dapper and EF on two connections in one "transaction".** One part commits and the other rolls back. Fix: share the EF connection and pass the transaction.
5. **New SQL text for every value.** Building SQL with values inside creates a new query plan each time in SQL Server, and Dapper caches each text. Fix: keep the SQL text fixed and pass values as parameters.

## Compare with

| | EF Core LINQ | EF Core raw SQL | Dapper | ADO.NET |
| --- | --- | --- | --- | --- |
| You write SQL | No | Yes | Yes | Yes |
| Maps to objects | Yes | Yes | Yes | No, by hand |
| Change tracking | Yes | Yes for `DbSet` results | No | No |
| Compile-time checks | Yes | No | No | No |
| Best for | CRUD, business logic | Complex reads inside EF | Fast reads, reports, stored procedures | Bulk copy, streaming, full control |

See also: [SQL injection and parameterized queries](sql-injection-and-parameterized-queries.md), [Stored procedures vs functions](stored-procedures-vs-functions.md) and [ADO.NET: commands, execute methods and connection pooling](adodotnet-commands-execute-methods-and-connection-pooling.md).

## Where I used this

- Did your project call stored procedures? Which tool did it use: EF6, Dapper or ADO.NET?
- Name one query you moved from LINQ to SQL. Why, and what was the gain?
- Did you ever find a SQL injection risk in a code review? How did you fix it?
- If you used EF and Dapper together, how did you share connections and transactions?

## Remember this

- EF for CRUD. Raw SQL or Dapper for complex reads, reports and stored procedures.
- Dapper = you write SQL, it maps rows to objects. No tracking, no LINQ, no migrations.
- Always parameters. `FromSql($"...")` is safe. `FromSqlRaw($"...")` is not.
- You cannot add LINQ after `EXEC` on SQL Server. Call `ToListAsync()` first.
- To share a transaction, use `GetDbConnection()` and pass `GetDbTransaction()` to Dapper.
