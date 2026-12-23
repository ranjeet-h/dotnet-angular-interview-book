# Views

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Five reports in your app join the same four tables to show "active customers with their city and plan". Each developer wrote the join a little differently. One forgot to skip deleted customers. Now two reports show different customer counts, and the business asks which one is right.

At the same time, the support team needs to read customer data, but must not see salary or PAN columns. A **view** solves both problems. You write the query once, give it a name, and let people read the view instead of the tables.

## The idea in plain words

Think of a railway enquiry board at a station. The full railway system has thousands of trains, platforms and staff records. The board shows only what passengers need: train, time and platform. The data still lives in the main system. The board is a window onto it.

- The board does not keep its own copy of the data. It reads the main system each time.
- Passengers see only some columns. They never see staff records.
- If the railway changes how it stores data, the board can stay the same.

A **view** is a saved SELECT query with a name. You query it like a table, but it stores no data. SQL Server runs the saved query each time. The one exception is an **indexed view**, which does store its result.

## How it works

1. **Create.** `CREATE VIEW dbo.vActiveCustomers AS SELECT ...`. SQL Server saves the query text and the list of columns.
2. **Query.** You write `SELECT * FROM dbo.vActiveCustomers WHERE City = 'Pune'`.
3. **Expand.** The optimizer replaces the view name with its saved query. This is called **view expansion**. Then it builds one plan for the whole thing, as if you had written the join yourself.
4. **Run.** SQL Server reads the base tables. The base tables are the real tables that the view selects from. Filters from your query are pushed down into the view's query.
5. **Indexed views are different.** If you add a unique clustered index to a view, SQL Server stores the result on disk. It updates that stored result on every insert, update and delete in the base tables.

```mermaid
flowchart LR
    Q[Your query on the view] --> E[Optimizer expands the view text]
    E --> P[One plan over the base tables]
    P --> T1[(Customers)]
    P --> T2[(Plans)]
    P --> T3[(Cities)]
    IV[Indexed view] -.stores its own rows.-> D[(Data on disk, kept up to date)]
```

### Why teams use views

- **One place for shared logic.** Every report uses the same joins and filters.
- **Security.** Give users SELECT on the view but not on the tables. They see only the columns and rows the view shows.
- **Hide changes.** Split a table into two, and keep the old name as a view. Old code keeps working.
- **Simpler queries for reports.** Report tools like SSRS or Power BI read a clean, flat view.

### View options you should know

| Option | What it does |
| --- | --- |
| `WITH SCHEMABINDING` | Locks the base tables' structure. You cannot drop or change a used column while the view exists. Needed for indexed views |
| `WITH CHECK OPTION` | Inserts and updates through the view must still match the view's WHERE clause |
| `WITH ENCRYPTION` | Hides the view text from `sp_helptext`. It is weak protection, not real security |
| `WITH VIEW_METADATA` | Makes client libraries see the view's columns, not the base tables' columns |

## Code you would write at work

A view for shared logic and safe columns (SQL Server 2016 SP1 and later, because of `CREATE OR ALTER`):

```sql
CREATE OR ALTER VIEW dbo.vActiveCustomers
AS
SELECT c.CustomerId, c.Name, c.Email, ci.CityName, p.PlanName   -- no PAN, no internal flags
FROM dbo.Customers AS c
JOIN dbo.Cities    AS ci ON ci.CityId = c.CityId
JOIN dbo.Plans     AS p  ON p.PlanId  = c.PlanId
WHERE c.IsDeleted = 0;                                            -- every report skips deleted rows
GO
GRANT SELECT ON dbo.vActiveCustomers TO SupportRole;              -- no rights on the tables needed
```

On versions before 2016 SP1, use `IF OBJECT_ID('dbo.vActiveCustomers', 'V') IS NOT NULL DROP VIEW ...` and then `CREATE VIEW`. Dropping removes the grants, so script them again.

`WITH CHECK OPTION` stops changes that would make a row leave the view:

```sql
CREATE VIEW dbo.vPuneCustomers
AS
SELECT CustomerId, Name, CityId FROM dbo.Customers WHERE CityId = 1
WITH CHECK OPTION;
GO
UPDATE dbo.vPuneCustomers SET CityId = 2 WHERE CustomerId = 10; -- fails: the row would leave the view
```

An indexed view for a heavy total. SQL Server keeps it up to date:

```sql
CREATE VIEW dbo.vDailySales
WITH SCHEMABINDING                                 -- required
AS
SELECT o.OrderDate,
       SUM(o.Amount) AS TotalAmount,               -- Amount must be NOT NULL
       COUNT_BIG(*)  AS OrderCount                 -- required with GROUP BY
FROM dbo.Orders AS o                               -- two-part names are required
GROUP BY o.OrderDate;
GO
CREATE UNIQUE CLUSTERED INDEX IX_vDailySales ON dbo.vDailySales (OrderDate); -- this stores the data
GO   -- the index must exist before a query can use the NOEXPAND hint

-- Standard edition: ask for the stored data with NOEXPAND, or SQL Server reads the base table.
SELECT TotalAmount FROM dbo.vDailySales WITH (NOEXPAND) WHERE OrderDate = '2026-12-01';
```

Mapping a view in EF Core (3.0 and later). A view usually has no key, so mark the entity as keyless:

```csharp
public class ActiveCustomer
{
    public int CustomerId { get; set; }
    public string Name { get; set; } = "";
    public string CityName { get; set; } = "";
}

protected override void OnModelCreating(ModelBuilder modelBuilder)
{
    modelBuilder.Entity<ActiveCustomer>()
        .HasNoKey()                       // read-only, no change tracking
        .ToView("vActiveCustomers");      // migrations will not try to create a table
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2000 to 2008 R2 | Views, `SCHEMABINDING`, `CHECK OPTION` and indexed views all exist. Since 2005, `TOP 100 PERCENT ... ORDER BY` in a view no longer sorts the output. | "We never rely on ORDER BY inside a view. The caller sorts." |
| SQL Server 2012 and 2014 | No big change to views. | "Views have been stable for a long time." |
| SQL Server 2016 | `CREATE OR ALTER` (2016 SP1). Row-level security, which filters rows by user without a view per user. 2016 SP1 also brought many Enterprise features to Standard edition. | "For per-tenant filtering, row-level security can replace many filter views." |
| SQL Server 2017 to 2025 and Azure SQL | Same view rules. Automatic matching of indexed views is an Enterprise and Azure SQL feature. Other editions need `NOEXPAND`. Check the docs for your edition. | "On Standard edition, we add NOEXPAND to read the indexed view." |
| EF6 and EF Core | EF6: map a view like a table, often with a key set on a unique column. EF Core 2.1 added "query types". EF Core 3.0 replaced them with keyless entities, `HasNoKey()` and `ToView()`. | "In EF Core we map views as keyless entities, so they are read-only." |

## Interview questions

### Q1. What is a view, and why would you use one?

**Say this first:** A view is a saved SELECT query with a name. You query it like a table, but it stores no data. I use views to keep shared joins in one place, to hide columns for security, and to give reports a simple, stable shape.

<details>
<summary>Deeper answer</summary>

When you query a view, the optimizer expands it into its saved query and builds one plan. So a simple view costs nothing extra.

Good uses:

- Shared business rules, like "active customers".
- Security: grant on the view, not the tables.
- Backward compatibility after a table is split or renamed.
- Clean inputs for SSRS, Power BI or Excel users.

</details>

**Follow-ups:**
- Does a view store data? (No, except an indexed view.)
- Is a view faster than writing the query? (No. It becomes the same query.)

**Avoid saying:** "Views make queries faster because they are precompiled." A normal view is expanded into the main query. Only indexed views store results.

### Q2. Can you insert, update or delete through a view?

**Say this first:** Yes, if each change touches only one base table. The view columns must map straight to table columns, with no aggregates, DISTINCT or GROUP BY. For complex views, an INSTEAD OF trigger can make them updatable.

<details>
<summary>Deeper answer</summary>

Rules for an updatable view:

- The INSERT, UPDATE or DELETE must change columns of only one base table.
- The changed columns must be plain columns, not `Price * Qty` or `SUM(...)`.
- No `GROUP BY`, `HAVING` or `DISTINCT` affects those columns.
- An insert must give values for every NOT NULL column without a default. The view may not show them all.

An **INSTEAD OF trigger** runs in place of the change. It can split one insert into two tables. Use it sparingly, because hidden logic is hard to debug.

</details>

**Follow-ups:**
- What does WITH CHECK OPTION do?
- What is an INSTEAD OF trigger? (A trigger that replaces the original action. It works on views too.)

**Avoid saying:** "Views are always read-only." Simple ones are updatable.

### Q3. What is an indexed view, and when would you use it?

**Say this first:** An indexed view is a view with a unique clustered index. SQL Server stores its result on disk and keeps it up to date on every change to the base tables. I use it for heavy totals that many reads need and that change less often.

<details>
<summary>Deeper answer</summary>

Main rules:

- `WITH SCHEMABINDING`, and two-part names like `dbo.Orders`.
- The first index must be **unique clustered**.
- With GROUP BY, include `COUNT_BIG(*)`. You cannot use `AVG`, `MIN` or `MAX`, or `SUM` on a nullable expression.
- No outer joins, no subqueries, no `TOP`, no `DISTINCT`, no `UNION`.
- Only deterministic expressions. `GETDATE()` is not allowed.
- Certain SET options must be ON, such as `ANSI_NULLS` and `QUOTED_IDENTIFIER`.

The cost: every insert, update and delete on the base table also updates the view. On a busy OLTP table, that can slow writes and cause blocking.

On Enterprise edition and Azure SQL, the optimizer can use the indexed view even when the query names the base table. On other editions, query the view with `WITH (NOEXPAND)`.

</details>

**Follow-ups:**
- Why is COUNT_BIG required? (SQL Server uses it to maintain the groups when rows are deleted.)
- What is the "materialized view" in other databases? (The same idea. In SQL Server, it is an indexed view.)

**Avoid saying:** "Indexed views are free speed." They slow down writes.

### Q4. What does WITH SCHEMABINDING do?

**Say this first:** It binds the view to the base tables' structure. You cannot drop a table, or change or drop a column the view uses, until you change or drop the view. Indexed views need it.

<details>
<summary>Deeper answer</summary>

With SCHEMABINDING:

- You must use two-part names: `dbo.Customers`, not `Customers`.
- You cannot use `SELECT *`. List each column.
- Deploys that change those columns fail, which protects you from silent breaks.

Schema binding also helps scalar functions. A schema-bound function that touches no data can be marked deterministic. That can help performance.

</details>

**Follow-ups:**
- What happens to a normal view when a column it uses is dropped? (The view breaks at run time with an error.)
- How do you find views that depend on a table? (`sys.sql_expression_dependencies`, or View Dependencies in SSMS.)

**Avoid saying:** "SCHEMABINDING makes the view faster." It protects structure. Speed comes from the index, in indexed views.

### Q5. Why should you not use SELECT * in a view?

**Say this first:** SQL Server saves the column list when you create the view. If someone adds a column to the table later, the view does not show it. If columns are dropped or reordered, the view can show wrong data under the wrong names. So I list columns.

<details>
<summary>Deeper answer</summary>

The view's metadata is fixed at creation time. After a table change, run `EXEC sp_refreshview 'dbo.MyView'` to rebuild the metadata. Better still, list the columns. Or use SCHEMABINDING, which does not allow `SELECT *`.

`SELECT *` also returns columns that the caller does not need. That can block the use of covering indexes.

</details>

**Follow-ups:**
- What does sp_refreshview do?
- How do you keep views correct in a deploy pipeline? (Script them in a database project and deploy from Azure DevOps.)

**Avoid saying:** "SELECT * picks up new columns automatically." Not in a view.

### Q6. Can a view have ORDER BY?

**Say this first:** Only with TOP, OFFSET or FOR XML, and even then the output order is not guaranteed. A view is a set, and sets have no order. Put ORDER BY in the query that reads the view.

<details>
<summary>Deeper answer</summary>

Older code often has `SELECT TOP 100 PERCENT ... ORDER BY Name` in a view. Since SQL Server 2005, the optimizer can ignore that ORDER BY. The ORDER BY with TOP only decides **which** rows are picked, not the order they are shown.

```sql
SELECT Name, CityName
FROM dbo.vActiveCustomers
ORDER BY Name;   -- the only place where sort order is guaranteed
```

</details>

**Follow-ups:**
- Why is `TOP 100 PERCENT` useless in a view?
- Does a CTE allow ORDER BY? (Same rule: only with TOP, OFFSET or FOR XML.)

**Avoid saying:** "TOP 100 PERCENT makes the view sorted." It does not.

### Q7. What is the difference between a view, a stored procedure and a function?

**Say this first:** A view is one saved SELECT with no parameters, used like a table. A stored procedure can take parameters, run many statements and change data. A table-valued function takes parameters and returns a table, so it is like a view with parameters.

<details>
<summary>Deeper answer</summary>

| | View | Stored procedure | Inline table-valued function |
| --- | --- | --- | --- |
| Parameters | No | Yes | Yes |
| Use in a SELECT or JOIN | Yes | No | Yes |
| Many statements | No | Yes | No, one SELECT |
| Change data | Through it, with limits | Yes | No |
| Transactions and error handling | No | Yes | No |

When someone asks for a "view with parameters", the answer is an **inline table-valued function**. The optimizer expands it like a view.

</details>

**Follow-ups:**
- What is the difference between inline and multi-statement table-valued functions?
- Can you call a stored procedure from a view? (No.)

**Avoid saying:** "A view and a stored procedure are the same thing." They do different jobs.

### Q8. How do views help with security?

**Say this first:** You grant SELECT on the view and give no rights on the base tables. Users see only the columns and rows that the view shows. This works through ownership chaining, when the view and tables have the same owner, like `dbo`.

<details>
<summary>Deeper answer</summary>

**Ownership chaining:** when a view and its tables have the same owner, SQL Server checks permission on the view only. It skips the check on the tables. If the owners differ, the user needs rights on the tables too.

Other tools for the same goal:

- **Row-level security** (SQL Server 2016 and later) filters rows by user or tenant, with a security policy.
- **Dynamic data masking** (SQL Server 2016 and later) shows masked values, like `XXXX1234`, to some users.
- **Column permissions**: `GRANT SELECT (Name, Email) ON dbo.Customers`.

</details>

**Follow-ups:**
- What is ownership chaining?
- When would you choose row-level security over views?

**Avoid saying:** "WITH ENCRYPTION makes a view secure." It only hides the view text, and it can be decoded.

## Mistakes in real projects

1. **Views on top of views on top of views.** Plans become huge, and the optimizer gives up on good choices. Fix: keep nesting to one or two levels, or join the base tables directly.
2. **`SELECT *` in a view.** A new or moved column breaks reports silently. Fix: list columns, and run `sp_refreshview` after table changes.
3. **Expecting ORDER BY in a view to sort.** Reports show rows in random order after an upgrade. Fix: sort in the outer query.
4. **An indexed view on a write-heavy table.** Inserts slow down and blocking grows. Fix: measure writes before and after, or use a summary table filled by a job.
5. **A filter in the view that some callers do not want.** Teams copy the view with small changes, and now there are five versions. Fix: keep views small and clear, or use an inline table-valued function with parameters.

## Compare with

| | View | Indexed view | Table |
| --- | --- | --- | --- |
| Stores data | No | Yes | Yes |
| Kept up to date | Always live, reads base tables | Automatically, on every change | By your inserts and updates |
| Read speed | Same as the query | Fast, reads stored result | Fast with indexes |
| Write cost | None | Extra work on every base table change | Normal |
| Main use | Shared logic, security | Heavy totals read often | Real data |

## Where I used this

- Which views does your project have? Are they for reports, security or old code?
- Did you ever see a report break after a table change because of a view? What was the fix?
- Did you use an indexed view, or a summary table, for a slow dashboard? Why that choice?
- How does your EF or ADO.NET code read from views? Is the entity read-only?

## Remember this

- A view is a saved SELECT. It stores nothing, except an indexed view.
- Updatable only when a change touches one base table and plain columns.
- Indexed views need SCHEMABINDING, a unique clustered index and COUNT_BIG with GROUP BY.
- No `SELECT *` and no trusted ORDER BY inside views.
- A "view with parameters" is an inline table-valued function.
