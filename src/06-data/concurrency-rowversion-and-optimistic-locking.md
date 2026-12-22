# Concurrency: rowversion and optimistic locking

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Two admins open the same product in the Angular app. The price is 500. Asha changes the price to 450 and saves. A minute later, Ravi changes the stock to 20 and saves. Ravi's form still had the old price, 500. Ravi's save writes 500 back. Asha's change is gone, and nobody gets an error.

This is the **lost update** problem. It happens in every app where two people can edit the same row. Interviewers ask about it to see if you think about real users, not only one user at a time.

## The idea in plain words

Think of a shared Google Sheet that shows a version number at the top. You open it at version 7. When you save, the system checks: "Is it still version 7?" If yes, your save goes in, and the version becomes 8. If someone else already saved version 8, your save is refused. You must reload and try again.

That version number is the SQL Server **rowversion** column. Checking it at save time is **optimistic concurrency**. It is called optimistic because it hopes conflicts are rare. It does not lock anything while you edit. It only checks at the end.

**Pessimistic concurrency** is the opposite. It locks the row while you work, like taking the only key to a room. Nobody else can change it until you give the key back.

## How it works

1. The table has a `rowversion` column. SQL Server changes its value on every insert and update of that row. You never set it yourself.
2. When you read a row, you also read its `RowVersion`, for example `0x00000000000007D1`.
3. The user edits the data. Your app keeps the original `RowVersion` it read.
4. At save time, the `UPDATE` has an extra condition: `WHERE Id = @Id AND RowVersion = @OriginalRowVersion`.
5. If nobody changed the row, the condition matches. One row is updated, and SQL Server gives the row a new `RowVersion`.
6. If someone else saved first, the `RowVersion` is different. The condition matches no row. Zero rows are updated.
7. EF sees "0 rows affected" where it expected 1. It throws `DbUpdateConcurrencyException`. Your code then decides what to do.

Facts about `rowversion` in SQL Server:

- It is 8 bytes of binary data. It is not a date or time.
- Each database has one counter. Every insert or update in any table with a `rowversion` column takes the next value.
- A table can have only one `rowversion` column.
- The old name is `timestamp`. That name is deprecated, so use `rowversion` in new code.

```mermaid
sequenceDiagram
    participant A as Asha
    participant R as Ravi
    participant DB as SQL Server
    A->>DB: Read product (RowVersion = v1)
    R->>DB: Read product (RowVersion = v1)
    A->>DB: UPDATE ... WHERE RowVersion = v1
    DB-->>A: 1 row updated, RowVersion is now v2
    R->>DB: UPDATE ... WHERE RowVersion = v1
    DB-->>R: 0 rows updated
    Note over R: EF throws DbUpdateConcurrencyException.<br/>App returns 409 and asks Ravi to reload.
```

## Code you would write at work

**The table in T-SQL:**

```sql
CREATE TABLE dbo.Products (
    Id         INT IDENTITY(1,1) PRIMARY KEY,
    Name       NVARCHAR(200) NOT NULL,
    Price      DECIMAL(10,2) NOT NULL,
    Stock      INT NOT NULL,
    RowVersion ROWVERSION NOT NULL   -- SQL Server sets and changes this value
);
```

**The entity in EF Core** (EF6 uses the same attribute):

```csharp
public class Product
{
    public int Id { get; set; }
    public string Name { get; set; } = "";
    public decimal Price { get; set; }
    public int Stock { get; set; }

    [Timestamp] // maps to rowversion; EF adds it to the WHERE of every UPDATE and DELETE
    public byte[] RowVersion { get; set; } = null!;
}

// Same thing with the Fluent API:
// modelBuilder.Entity<Product>().Property(p => p.RowVersion).IsRowVersion();
```

**A Web API update from an Angular form** (ASP.NET Core with EF Core):

```csharp
[HttpPut("{id}")]
public async Task<IActionResult> Update(int id, ProductUpdateDto dto)
{
    var product = await _db.Products.FindAsync(id);
    if (product is null) return NotFound();

    product.Price = dto.Price;
    product.Stock = dto.Stock;

    // Use the version the USER saw, not the one just loaded. Otherwise the check is useless.
    _db.Entry(product).Property(p => p.RowVersion).OriginalValue = dto.RowVersion;

    try
    {
        await _db.SaveChangesAsync();
        return Ok(new { product.Id, product.RowVersion }); // send the new version back to Angular
    }
    catch (DbUpdateConcurrencyException)
    {
        return Conflict("This product was changed by someone else. Please reload.");
    }
}
```

The `byte[]` goes to Angular as a Base64 string in JSON. Angular keeps it in the form model and sends it back on save.

**The same check with Dapper or ADO.NET.** You write the condition yourself:

```sql
UPDATE dbo.Products
SET Price = @Price, Stock = @Stock
WHERE Id = @Id AND RowVersion = @RowVersion;

IF @@ROWCOUNT = 0
    THROW 50001, 'The product was changed by someone else.', 1;
```

**Selling the last item without a race.** For counters like stock, one atomic `UPDATE` is better than read-then-write:

```sql
-- Succeeds only if enough stock is left. Two buyers cannot both get the last item.
UPDATE dbo.Products
SET Stock = Stock - @Qty
WHERE Id = @Id AND Stock >= @Qty;

-- @@ROWCOUNT = 0 means "out of stock". Tell the user.
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server (all supported versions) | The `rowversion` type. `timestamp` is the old, deprecated name for the same type. | "We use a rowversion column. It changes on every update." |
| EF6 (.NET Framework 4.x) | `[Timestamp]` or `IsRowVersion()`, `[ConcurrencyCheck]` or `IsConcurrencyToken()`. Conflicts throw `DbUpdateConcurrencyException` from `System.Data.Entity.Infrastructure`. | "In EF6 it works the same way. Only the namespaces differ." |
| EF Core 1.0 to 6 | Same attributes and Fluent methods. `DbUpdateConcurrencyException` is in `Microsoft.EntityFrameworkCore`. | "The pattern moved from EF6 to EF Core with no real change." |
| EF Core 7 to 10 and later | Same. `ExecuteUpdate` and `ExecuteDelete` do not check concurrency tokens by themselves. Add the version to the `Where` and check the returned row count. | "Bulk updates skip the concurrency check, so we add it by hand." |
| Other databases | PostgreSQL and MySQL have no `rowversion` type. Use a version number column that you increase, or a provider feature. For example, the PostgreSQL EF provider can use the `xmin` system column. Check your provider docs. | "On PostgreSQL we used a version column, not rowversion." |

## Interview questions

### Q1. What is the difference between optimistic and pessimistic concurrency?

**Say this first:** Optimistic concurrency does not lock the row. It checks at save time that nobody else changed it, usually with a rowversion. Pessimistic concurrency locks the row while you work, so others must wait. Web apps mostly use optimistic, because users can keep a form open for minutes.

<details>
<summary>Deeper answer</summary>

| | Optimistic | Pessimistic |
| --- | --- | --- |
| Locks | None while editing | Row lock until commit |
| When the conflict is found | At save time | Before the change, others wait |
| Good for | Web forms, few conflicts | Short critical work with many conflicts |
| Risk | Users must retry | Blocking, deadlocks, timeouts |

Pessimistic locking in SQL Server uses lock hints inside a transaction:

```sql
BEGIN TRAN;
SELECT Stock FROM dbo.Products WITH (UPDLOCK, ROWLOCK) WHERE Id = @Id; -- others asking for UPDLOCK wait
UPDATE dbo.Products SET Stock = Stock - 1 WHERE Id = @Id;
COMMIT;
```

Never hold such a lock while waiting for a user. Keep the transaction to a few milliseconds.

</details>

**Follow-ups:**
- What is the lost update problem?
- What is `UPDLOCK`, and why not plain `SELECT`?

**Avoid saying:** "Optimistic means there are no conflicts." Conflicts still happen. It only finds them late and cheaply.

### Q2. What is rowversion in SQL Server?

**Say this first:** `rowversion` is an 8-byte binary column that SQL Server changes on every insert and update of the row. It comes from one counter per database. We use it as a concurrency token, because any change to the row gives it a new value.

<details>
<summary>Deeper answer</summary>

- It is not a date. You cannot get the time of a change from it.
- One `rowversion` column per table at most.
- The old name `timestamp` is deprecated.
- `@@DBTS` returns the current counter value for the database.
- Because values only grow, it is also used for **change detection**. For example, a sync job can ask for "rows with RowVersion greater than the last value I saw".

</details>

**Follow-ups:**
- Can you use a `DateTime` `ModifiedAt` column instead? (Possible, but two updates in the same moment can get the same value. Rowversion is safer.)
- Is `rowversion` unique? (Unique within a database, yes.)

**Avoid saying:** "Timestamp stores the date and time of the update." In SQL Server it stores no time at all.

### Q3. How do you set up optimistic concurrency in Entity Framework?

**Say this first:** I add a `byte[] RowVersion` property with the `[Timestamp]` attribute, or `IsRowVersion()` in the Fluent API. EF then adds the original value to the `WHERE` of every update and delete. If no row matches, EF throws `DbUpdateConcurrencyException`.

<details>
<summary>Deeper answer</summary>

There are two kinds of concurrency tokens:

- **`[Timestamp]` / `IsRowVersion()`:** the database creates and changes the value. On SQL Server this is a `rowversion` column. This is the usual choice.
- **`[ConcurrencyCheck]` / `IsConcurrencyToken()`:** any normal column becomes part of the check. For example, mark `Email` so an update fails if someone else changed the email.

If your database has no `rowversion`, use an app-managed token. For example, a `Guid Version` column marked `IsConcurrencyToken()`. Your code sets a new `Guid` before each save.

</details>

**Follow-ups:**
- What SQL does EF send? (`UPDATE ... SET ... WHERE Id = @p1 AND RowVersion = @p2`, then it reads the new rowversion back.)
- How do you add this to an existing table? (A migration adds the `rowversion` column. SQL Server fills it for old rows.)

**Avoid saying:** "EF checks concurrency by default." Without a concurrency token, the last save wins silently.

### Q4. What do you do when DbUpdateConcurrencyException happens?

**Say this first:** It depends on the business. Most often I tell the user the data changed and show the latest values, so they can redo their edit. In some cases the code can retry with "client wins" or merge the changes.

<details>
<summary>Deeper answer</summary>

The three usual strategies:

1. **Store wins.** Throw away the user's change. Reload the latest values and show them.
2. **Client wins.** Take the new database version and save the user's values again. This overwrites the other person's change, so use it with care.
3. **Merge.** Compare field by field. Keep both changes when they touch different fields. Ask the user when they touch the same field.

Client wins in EF Core:

```csharp
catch (DbUpdateConcurrencyException ex)
{
    var entry = ex.Entries.Single();
    var dbValues = await entry.GetDatabaseValuesAsync(); // null means someone deleted the row
    if (dbValues is null) return NotFound();

    entry.OriginalValues.SetValues(dbValues); // now the WHERE uses the latest RowVersion
    await _db.SaveChangesAsync();             // the user's values win
}
```

</details>

**Follow-ups:**
- How do you know the row was deleted, not changed? (`GetDatabaseValuesAsync` returns null.)
- Would you retry in a loop? (Only a limited number of times, and only for "client wins" cases.)

**Avoid saying:** "Catch the exception and ignore it." Then the user thinks the save worked, but it did not.

### Q5. How do you handle concurrency in a Web API with an Angular front end?

**Say this first:** The API sends the `RowVersion` to Angular with the data, as a Base64 string. Angular sends it back with the update. The API sets it as the original value before `SaveChanges`. On a conflict, the API returns 409 Conflict, and Angular shows a "reload" message.

<details>
<summary>Deeper answer</summary>

The key line is setting the original value:

```csharp
_db.Entry(product).Property(p => p.RowVersion).OriginalValue = dto.RowVersion;
```

Without it, EF uses the version it just loaded. That version is always current, so the check never fails.

A more REST-style way uses HTTP headers:

- The GET response has an `ETag` header with the version.
- The PUT request sends it back in an `If-Match` header.
- If it does not match, the API returns **412 Precondition Failed**.

Both 409 and 412 are fine if the team uses one of them every time.

</details>

**Follow-ups:**
- Why not keep the version in server session?
- How does Angular show the conflict? (An HTTP interceptor or the component catches 409 and shows a dialog.)

**Avoid saying:** "Load the entity and save it. EF will handle concurrency." Not across HTTP requests, unless you pass the user's version.

### Q6. Does the READ COMMITTED isolation level prevent lost updates?

**Say this first:** No. Read committed only stops you from reading uncommitted data. Two users can read the same committed row and both write later. You need a concurrency token, an atomic update, or stronger locking.

<details>
<summary>Deeper answer</summary>

SQL Server has four locking isolation levels: `READ UNCOMMITTED`, `READ COMMITTED` (the default), `REPEATABLE READ` and `SERIALIZABLE`. Two more options use row versions: `SNAPSHOT` and read committed snapshot.

- In web apps, the read and the write are in different HTTP requests. So they are in different transactions. No isolation level can join them.
- `SNAPSHOT` isolation does detect a write conflict inside one transaction. SQL Server then fails with an update conflict error, and you retry.
- **Read committed snapshot (RCSI)** stops readers from blocking writers. It does not detect write conflicts.

So for user edits, rowversion is the right tool. Isolation levels protect work inside one transaction.

</details>

**Follow-ups:**
- What is the default isolation level in SQL Server? (Read committed. Azure SQL Database turns on RCSI by default.)
- What is a dirty read?

**Avoid saying:** "Use SERIALIZABLE everywhere." It causes heavy blocking and does not help across requests.

### Q7. Two users try to buy the last item at the same time. How do you stop both from getting it?

**Say this first:** I use one atomic `UPDATE` with a condition: `SET Stock = Stock - 1 WHERE Id = @Id AND Stock >= 1`. SQL Server runs it as one step. Only one buyer gets one row affected. The other gets zero and sees "out of stock".

<details>
<summary>Deeper answer</summary>

The bug comes from read-then-write:

1. User A reads Stock = 1.
2. User B reads Stock = 1.
3. Both write Stock = 0. Two orders, one item.

Fixes, best first:

1. **Atomic conditional update.** No lock is held while you wait. In EF Core 7 and later, `ExecuteUpdateAsync` with a `Where` on `Stock >= qty` does this.
2. **Rowversion on the stock row.** The second save fails. Retry or show an error.
3. **`UPDLOCK` in a short transaction.** The second buyer waits, then reads the new value.

For flash sales with huge traffic, teams also hold stock in Redis with an atomic `DECR`, then save to SQL Server.

</details>

**Follow-ups:**
- How do you handle the payment if the stock update fails?
- What if the order spans two databases?

**Avoid saying:** "Check stock in C# first, then update." The gap between check and update is the bug.

### Q8. Does ExecuteUpdate check the rowversion?

**Say this first:** No. `ExecuteUpdate` and `ExecuteDelete` send one SQL statement and skip the change tracker. They do not add concurrency tokens by themselves. If I need the check, I add the version to the `Where` and check the returned row count.

<details>
<summary>Deeper answer</summary>

```csharp
// EF Core 7 and later
int rows = await _db.Products
    .Where(p => p.Id == id && p.RowVersion == dto.RowVersion) // manual concurrency check
    .ExecuteUpdateAsync(s => s.SetProperty(p => p.Price, dto.Price));

if (rows == 0) return Conflict();
```

</details>

**Follow-ups:**
- What else does `ExecuteUpdate` skip? (Your `SaveChanges` overrides, such as audit fields.)
- Is the tracked entity in memory updated? (No.)

**Avoid saying:** "All EF writes check concurrency tokens." Only `SaveChanges` does.

## Mistakes in real projects

1. **Not passing the user's version.** The API loads the row and saves it, but never sets `OriginalValue` from the request. The check always passes. Fix: send the version to the client and set it back before saving.
2. **Using a `DateTime` column as the version.** Two quick updates get the same value, or time zones break the compare. Fix: use `rowversion`.
3. **Catching the exception and saving again blindly.** This is "client wins" without anyone choosing it. Fix: decide the strategy with the business owner.
4. **Long transactions with `UPDLOCK`.** The code locks a row, then calls a slow payment API. Other users time out. Fix: keep transactions short, and use optimistic checks across slow steps.
5. **Read, check in C#, then write for counters.** Stock or seat counts go below zero under load. Fix: one atomic conditional `UPDATE`.

## Compare with

| | rowversion (optimistic) | UPDLOCK (pessimistic) | Atomic conditional UPDATE | SNAPSHOT isolation |
| --- | --- | --- | --- | --- |
| Blocks other users | No | Yes, until commit | Only for the statement | No |
| Works across HTTP requests | Yes | No | Yes, one request | No |
| Conflict result | 0 rows, exception | Others wait | 0 rows, you handle it | Update conflict error |
| Best for | Edit forms | Short critical code | Counters, stock, seats | Long reads with consistent data |

See also: [Transactions, ACID and isolation levels](transactions-acid-and-isolation-levels.md) and [Locks, blocking and deadlocks](locks-blocking-and-deadlocks.md).

## Where I used this

- Which tables in your project can two users edit at once? Did they have a `rowversion`?
- Did you ever see a lost update in production? How did you find it?
- How did your Angular app show a conflict message to the user?
- Have you handled stock, seats or balances? Did you use an atomic update or a lock?

## Remember this

- Lost update: two users read the same row, the last save wins, and the first change is gone.
- `rowversion` changes on every update. Add it to the `WHERE` at save time.
- EF: `[Timestamp] byte[] RowVersion`. Conflict = `DbUpdateConcurrencyException`.
- In a Web API, send the version to Angular and set it as `OriginalValue` before saving. Return 409 or 412.
- For counters, use one atomic `UPDATE ... WHERE Stock >= @Qty`.
