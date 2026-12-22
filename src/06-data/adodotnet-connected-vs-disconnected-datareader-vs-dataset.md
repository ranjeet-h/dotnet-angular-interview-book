# ADO.NET: connected vs disconnected, DataReader vs DataSet

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A product list page needs 500 rows from SQL Server, to show once and forget. An admin screen needs to load 50 rows, let the user edit them for ten minutes, then save all the changes together. You should not keep a database connection open for those ten minutes.

ADO.NET gives you two ways to work for these two needs. The **connected** way streams rows while the connection is open. The **disconnected** way copies rows into memory, closes the connection, and saves changes later. Interviewers ask this on almost every .NET Framework project, because a lot of old code uses both.

## The idea in plain words

Think of water. A **DataReader** is like drinking from a tap. Water flows only while the tap is open, and only forward. You cannot go back to the water that already passed. It is fast and needs no storage.

A **DataSet** is like filling a big water tank. You fill it once and close the tap. Then you can use the water any way you like, in any order, for as long as you want. But the tank takes space.

**ADO.NET** is the set of .NET classes for talking to a database. **Connected** means you read while the connection is open, with a `SqlDataReader`. **Disconnected** means you copy data into a `DataSet` or `DataTable`, close the connection, and work on the copy.

## How it works

The main objects, for SQL Server:

| Object | Job |
| --- | --- |
| `SqlConnection` | Opens a connection to the database. |
| `SqlCommand` | Holds the SQL text or stored procedure name, and its parameters. |
| `SqlDataReader` | Reads rows one by one, forward-only and read-only. Connected. |
| `SqlDataAdapter` | The bridge. It fills a `DataSet` and later saves its changes. |
| `DataSet` | An in-memory copy of one or more tables, with relations between them. Disconnected. |
| `DataTable` | One in-memory table with rows and columns. |

**Connected flow:**

1. Open the `SqlConnection`.
2. Run `cmd.ExecuteReader()` to get a `SqlDataReader`.
3. Call `reader.Read()` in a loop. Each call moves to the next row. It returns `false` when no rows are left.
4. Close the reader and the connection, usually with `using`.

**Disconnected flow:**

1. Create a `SqlDataAdapter` with a `SELECT` command.
2. Call `adapter.Fill(dataSet)`. The adapter opens the connection, reads all rows into the `DataSet`, and closes the connection again.
3. Work with the data in memory. Each `DataRow` tracks its **RowState**: `Unchanged`, `Added`, `Modified` or `Deleted`.
4. Call `adapter.Update(table)`. The adapter opens the connection and runs an `INSERT`, `UPDATE` or `DELETE` for each changed row.

```mermaid
flowchart LR
    subgraph Connected
        C1[SqlConnection open] --> C2[SqlCommand] --> C3[SqlDataReader: read row by row] --> C4[Close]
    end
    subgraph Disconnected
        D1[SqlDataAdapter.Fill] --> D2[DataSet in memory, connection closed]
        D2 --> D3[Edit rows: RowState changes]
        D3 --> D4[SqlDataAdapter.Update saves changes]
    end
```

A `DataSet` does not know which database it came from. It is plain .NET data, so you can serialize it to XML and send it over a web service.

## Code you would write at work

Connected: read rows with a `SqlDataReader`. This is .NET Framework 4.6.1 with C# 7.3, so it uses `using` blocks:

```csharp
// .NET Framework 4.x, System.Data.SqlClient
public List<Product> GetProducts(int categoryId)
{
    var products = new List<Product>();
    const string sql = "SELECT ProductId, Name, Price FROM dbo.Products WHERE CategoryId = @CategoryId";

    using (var conn = new SqlConnection(_connectionString))
    using (var cmd = new SqlCommand(sql, conn))
    {
        cmd.Parameters.Add("@CategoryId", SqlDbType.Int).Value = categoryId; // a parameter, never string concat
        conn.Open();
        using (SqlDataReader reader = cmd.ExecuteReader())
        {
            while (reader.Read())                       // false when no rows are left
            {
                products.Add(new Product
                {
                    ProductId = reader.GetInt32(0),
                    Name = reader.GetString(1),
                    Price = reader.GetDecimal(2)
                });
            }
        }
    }   // the connection goes back to the pool here
    return products;
}
```

Disconnected: fill two tables into one `DataSet` and link them with a relation:

```csharp
var ds = new DataSet();
using (var conn = new SqlConnection(_connectionString))
{
    var adapter = new SqlDataAdapter(
        "SELECT CustomerId, Name FROM dbo.Customers; SELECT OrderId, CustomerId, Amount FROM dbo.Orders", conn);
    adapter.TableMappings.Add("Table", "Customers");   // first result set
    adapter.TableMappings.Add("Table1", "Orders");     // second result set
    adapter.Fill(ds);                                  // opens and closes the connection by itself
}

ds.Relations.Add("CustomerOrders",
    ds.Tables["Customers"].Columns["CustomerId"],
    ds.Tables["Orders"].Columns["CustomerId"]);

foreach (DataRow customer in ds.Tables["Customers"].Rows)
    foreach (DataRow order in customer.GetChildRows("CustomerOrders"))
        Console.WriteLine($"{customer["Name"]}: {order["Amount"]}");
```

Disconnected: edit rows in memory, then save only the changes:

```csharp
using (var conn = new SqlConnection(_connectionString))
{
    var adapter = new SqlDataAdapter("SELECT ProductId, Name, Price FROM dbo.Products", conn);
    var builder = new SqlCommandBuilder(adapter);  // writes INSERT/UPDATE/DELETE; the SELECT needs the primary key

    var table = new DataTable();
    adapter.Fill(table);

    table.Rows[0]["Price"] = 499m;                 // RowState becomes Modified
    table.Rows[1].Delete();                        // RowState becomes Deleted

    int saved = adapter.Update(table);             // one statement per changed row, then AcceptChanges
}
```

Modern .NET 8 and later, with the `Microsoft.Data.SqlClient` package. The ideas are the same, and the code is async:

```csharp
// .NET 8+, Microsoft.Data.SqlClient, C# 12
await using var conn = new SqlConnection(_connectionString);
await conn.OpenAsync(ct);

await using var cmd = new SqlCommand(sql, conn);
cmd.Parameters.Add("@CategoryId", SqlDbType.Int).Value = categoryId;

await using var reader = await cmd.ExecuteReaderAsync(ct);
int nameCol = reader.GetOrdinal("Name");             // find columns by name once, not by guessed index
int descCol = reader.GetOrdinal("Description");
while (await reader.ReadAsync(ct))
{
    string name = reader.GetString(nameCol);
    string? desc = reader.IsDBNull(descCol) ? null : reader.GetString(descCol); // GetString on NULL throws
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 1.0 to 4.8 | `System.Data.SqlClient` is part of the framework. Visual Studio has a designer for **typed DataSets** (`.xsd` files). Old ASMX and WCF services often return a `DataSet`. | "Our .NET Framework app used DataReaders for fast reads and DataSets on some old admin screens." |
| .NET Framework 4.5 and later | Async methods arrive: `OpenAsync`, `ExecuteReaderAsync`, `ReadAsync`. | "From 4.5 we could use async ADO.NET with async and await." |
| .NET Core 1.x | SqlClient comes as a NuGet package. `DataSet`, `DataTable` and `DataAdapter` are missing. | "Early .NET Core had no DataSet, which pushed teams to DataReader, EF Core or Dapper." |
| .NET Core 2.0 and later | `DataSet`, `DataTable` and the data adapters come back. | "DataSet works in modern .NET, but we rarely choose it for new code." |
| 2019 onward, .NET Core 3.1 to .NET 10 | `Microsoft.Data.SqlClient` is the new SqlClient. It gets new features, like Microsoft Entra ID sign-in. Microsoft now marks the old `System.Data.SqlClient` package as deprecated. | "For new code I use Microsoft.Data.SqlClient. The class names are the same, only the namespace changes." |
| `Microsoft.Data.SqlClient` 4.0 and later | `Encrypt` is `true` by default. A server without a trusted certificate gives a certificate error. | "After the upgrade we got a certificate error. The right fix is a trusted certificate. `TrustServerCertificate=True` is only for local development." |

## Interview questions

### Q1. What is ADO.NET, and what are its main objects?

**Say this first:** ADO.NET is the set of .NET classes for working with databases. The main objects are Connection, Command, DataReader, DataAdapter, DataSet and DataTable. For SQL Server, they are `SqlConnection`, `SqlCommand`, `SqlDataReader` and `SqlDataAdapter`.

<details>
<summary>Deeper answer</summary>

ADO.NET has two parts:

- **Data providers:** classes for one kind of database. `SqlClient` is for SQL Server. Others exist for Oracle, MySQL and PostgreSQL. Each has its own connection, command, reader and adapter classes.
- **DataSet classes:** `DataSet`, `DataTable`, `DataRow`, `DataColumn`, `DataRelation` and `DataView`. These do not depend on any database.

All providers share base classes like `DbConnection` and `DbDataReader`. EF6, EF Core and Dapper all use these ADO.NET classes underneath.

</details>

**Follow-ups:**
- What is the difference between ADO and ADO.NET? (ADO was the older COM library, used from classic ASP and VB6)
- Which namespace do you use for SQL Server in .NET 8?

**Avoid saying:** "ADO.NET is old and replaced by EF." EF is built on top of ADO.NET. It did not replace it.

### Q2. What is the difference between connected and disconnected architecture?

**Say this first:** In connected architecture, the connection stays open while you read, as with a `SqlDataReader`. In disconnected architecture, a `SqlDataAdapter` copies data into a `DataSet` and closes the connection. You work on the copy and save the changes later with `Update`.

<details>
<summary>Deeper answer</summary>

| | Connected | Disconnected |
| --- | --- | --- |
| Main classes | `SqlConnection`, `SqlCommand`, `SqlDataReader` | `SqlDataAdapter`, `DataSet`, `DataTable` |
| Connection | Open while you read | Open only during `Fill` and `Update` |
| Data | Streamed, one row at a time | All rows copied into memory |
| Changes | Run your own `INSERT`/`UPDATE` commands | Edit rows, then `adapter.Update` |

Disconnected was very useful in WinForms apps. A screen could load data, let the user edit offline, then save everything. In web apps, each request is short, so the connected way is more common.

</details>

**Follow-ups:**
- Which one is better for a web API?
- Does `Fill` need you to open the connection? (No. If it is closed, `Fill` opens and closes it.)

**Avoid saying:** "Disconnected means there is no connection at all." The adapter still opens a connection to fill and to save.

### Q3. DataReader vs DataSet: which is faster, and when do you use each?

**Say this first:** The DataReader is faster and uses less memory, because it streams rows and keeps only one row at a time. A DataSet loads everything into memory and tracks changes. I use the DataReader for read-only lists, and a DataSet only when I need in-memory editing or several related tables offline.

<details>
<summary>Deeper answer</summary>

The DataReader is a **forward-only, read-only** stream. People call it a "firehose" cursor. It has no change tracking and no copy of old rows. A `DataSet` builds `DataRow` objects for every row and keeps original and current values for each changed row.

Use a **DataReader** for:

- API responses and list pages.
- Large reports, written out row by row.
- Mapping rows into your own C# classes.

Use a **DataSet** or **DataTable** for:

- Old code and old services that already pass `DataSet`.
- WinForms grids that edit many rows and save together.
- Passing a table to a stored procedure as a table-valued parameter (a `DataTable` works for this).

</details>

**Follow-ups:**
- How do you load a DataReader into a DataTable? (`table.Load(reader)`)
- What does `adapter.Fill` use underneath? (a DataReader)

**Avoid saying:** "DataSet is faster because it is in memory." Filling it costs more, because it uses a DataReader underneath and then builds objects.

### Q4. Can you use a DataReader after you close the connection?

**Say this first:** No. A DataReader needs its connection open the whole time. If you close the connection, reading throws an error. Also, while a reader is open, that connection cannot run another command, unless MARS is turned on.

<details>
<summary>Deeper answer</summary>

**MARS** (Multiple Active Result Sets) lets one connection have more than one open reader. You turn it on with `MultipleActiveResultSets=True` in the connection string. Without it, you get "There is already an open DataReader associated with this Command which must be closed first."

`CommandBehavior.CloseConnection` closes the connection when you close the reader. It helps when a method returns a reader to its caller:

```csharp
// The caller must dispose the reader; that also closes the connection
return cmd.ExecuteReader(CommandBehavior.CloseConnection);
```

Returning a live reader from a method is risky. A caller that forgets to dispose it leaks a connection. It is usually safer to map rows to a list inside the method.

</details>

**Follow-ups:**
- What happens if you forget to dispose connections? (the pool runs out)
- How do you read two result sets from one command? (`reader.NextResult()`)

**Avoid saying:** "The DataReader caches the rows, so it works after closing." It holds only the current row.

### Q5. How does `SqlDataAdapter.Update` know what to save?

**Say this first:** Every `DataRow` has a `RowState`: `Added`, `Modified`, `Deleted` or `Unchanged`. `Update` runs the `InsertCommand` for added rows, the `UpdateCommand` for modified rows and the `DeleteCommand` for deleted rows. After saving, it calls `AcceptChanges`, so the rows become `Unchanged`.

<details>
<summary>Deeper answer</summary>

You can write the three commands yourself, or let `SqlCommandBuilder` create them from the `SELECT`. The builder needs the primary key in the `SELECT`, and works for one table only.

A `DataRow` keeps two versions: `DataRowVersion.Original` and `DataRowVersion.Current`. The builder's `UPDATE` uses the original values in its `WHERE` clause. If another user changed the row in the meantime, no row matches. Then `Update` throws a `DBConcurrencyException`. This is **optimistic concurrency**.

Other useful methods:

- `table.GetChanges()` returns only the changed rows.
- `row.RejectChanges()` undoes the edits on a row.
- Do not call `AcceptChanges()` before `Update`. The rows become `Unchanged`, and nothing gets saved.

</details>

**Follow-ups:**
- What is the difference between `row.Delete()` and `table.Rows.Remove(row)`? (`Delete` marks the row for deletion in the database; `Remove` drops it from memory only)
- How do you save changes from two related tables in the right order?

**Avoid saying:** "Update saves the whole table again." It saves only rows whose `RowState` changed.

### Q6. What is the difference between DataSet and DataTable? What is a typed DataSet?

**Say this first:** A `DataTable` is one in-memory table. A `DataSet` is a container for many `DataTable` objects, plus relations and constraints between them. A typed DataSet is a generated class, so you write `row.Name` instead of `row["Name"]`.

<details>
<summary>Deeper answer</summary>

- Use a `DataTable` when you need one result.
- Use a `DataSet` for several tables, like customers and their orders, with a `DataRelation` to move from parent to child rows.
- A **typed DataSet** comes from an `.xsd` file and the Visual Studio designer in .NET Framework. Misspelled column names become compile errors instead of runtime errors. It also includes table adapters with generated queries.
- A `DataView` gives a sorted or filtered view of one `DataTable`, often bound to a grid.

</details>

**Follow-ups:**
- How do you sort or filter a `DataTable`? (`DataView` with `Sort` and `RowFilter`, or `table.Select(...)`)
- Can you use LINQ on a `DataTable`? (yes, with `AsEnumerable()` and `Field<T>()`)

**Avoid saying:** "DataSet and DataTable are the same thing." One holds the other.

### Q7. How do you handle NULL values with a DataReader?

**Say this first:** I check `reader.IsDBNull(ordinal)` before I call a typed getter like `GetString`. If the value is `NULL`, `GetString` throws an exception. With the indexer, `reader["Col"]` returns `DBNull.Value`, which is not the same as C# `null`.

<details>
<summary>Deeper answer</summary>

```csharp
int col = reader.GetOrdinal("Description");
string desc = reader.IsDBNull(col) ? null : reader.GetString(col);

// In a DataRow, the Field<T> extension turns DBNull into null for you
string desc2 = row.Field<string>("Description");
```

When you send a `NULL` parameter, set `DBNull.Value`, not `null`. A parameter with `null` as its value is treated as "not supplied".

</details>

**Follow-ups:**
- What is `DBNull.Value`?
- How does Dapper or EF Core handle this? (they map `NULL` to `null` for nullable types)

**Avoid saying:** "Compare with null." `reader["Col"] == null` is false for a database `NULL`.

### Q8. Is ADO.NET still used in modern .NET?

**Say this first:** Yes. EF Core and Dapper run on top of ADO.NET. We still write plain ADO.NET for bulk work with `SqlBulkCopy`, for hot paths, and in old code. In .NET 8 and later, I use the `Microsoft.Data.SqlClient` package with async methods.

<details>
<summary>Deeper answer</summary>

When to pick each:

- **EF Core:** most CRUD work, with change tracking and LINQ.
- **Dapper:** fast reads with hand-written SQL, mapped to classes. It adds only a little on top of a DataReader.
- **Plain ADO.NET:** `SqlBulkCopy`, table-valued parameters, very hot queries, or code that already exists.

In Azure, the connection string can use Microsoft Entra ID instead of a password. For example, use `Authentication=Active Directory Managed Identity` for an App Service with a managed identity. This needs `Microsoft.Data.SqlClient`.

</details>

**Follow-ups:**
- What is connection pooling?
- Why move from `System.Data.SqlClient` to `Microsoft.Data.SqlClient`?

**Avoid saying:** "Nobody uses ADO.NET now." Every .NET data library uses it underneath.

## Mistakes in real projects

1. **Connections not disposed.** After some time you get "Timeout expired ... prior to obtaining a connection from the pool". Fix: wrap every connection, command and reader in `using`. See [IDisposable and using](../01-csharp/idisposable-using-dispose-vs-finalize.md).
2. **SQL built with string concatenation.** `"... WHERE Name = '" + name + "'"` allows SQL injection. Fix: always use parameters with `SqlDbType` and size.
3. **DataSet for big read-only lists.** Memory grows and pages get slow. Fix: use a DataReader, Dapper or EF Core with `AsNoTracking`.
4. **Reading by position, like `GetString(3)`.** Someone adds a column to the `SELECT`, and the wrong data shows up. Fix: get positions once with `GetOrdinal("Name")`.
5. **Slow work inside the read loop.** Calling an API for each row keeps the connection open and can hold locks. Fix: read everything into a list first, close the reader, then do the slow work.

## Compare with

| | `SqlDataReader` (connected) | `DataSet` / `DataTable` (disconnected) | EF Core |
| --- | --- | --- | --- |
| Connection | Open while reading | Open only in `Fill` and `Update` | Opened and closed for you |
| Direction | Forward only | Any order, any time | Any order (it is a list of objects) |
| Editing | Read-only | Edit in memory, track `RowState` | Change tracking on your own classes |
| Memory | One row at a time | All rows | All rows you load |
| Speed | Fastest | Slower | Close to Dapper with `AsNoTracking` |
| Best for | Lists, reports, APIs | Old code, WinForms, offline edits | Most new CRUD code |

## Where I used this

- Find one DataReader and one DataSet in your current .NET Framework project. What does each one do, and would you change it?
- Did you ever see a connection pool timeout? What was not disposed?
- Did you use `SqlDataAdapter.Update` or a typed DataSet? On which screen?
- If you moved a project to .NET Core, did you switch to `Microsoft.Data.SqlClient`? What broke?

## Remember this

- Connected = `SqlDataReader`: fast, forward-only, read-only, connection stays open.
- Disconnected = `SqlDataAdapter` + `DataSet`: copy in memory, connection closed, save with `Update`.
- `Update` uses `RowState`: Added, Modified, Deleted, Unchanged.
- Always use `using` and parameters. Check `IsDBNull` before typed getters.
- New code: `Microsoft.Data.SqlClient`, async methods, and EF Core or Dapper on top.
