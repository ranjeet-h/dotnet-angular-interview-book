# API versioning, pagination and filtering

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your Orders API has one mobile app and two partner companies as clients. The business wants to rename the `amount` field to `totalAmount`. If you change it today, the old mobile app breaks for every user who has not updated. You need a way to change the API without breaking old clients. That is **versioning**.

The same API has a `GET /orders` call. In the first month it returned 200 rows. After two years it returns 2 lakh rows, and the page takes 40 seconds to load. You need to send data in small pieces. That is **pagination**. Users also want "only pending orders from Pune, newest first". That is **filtering** and **sorting**.

## The idea in plain words

Think of a railway timetable book. A new edition comes out every year. Old stations still keep the old edition until people switch. Both editions are valid for a while. That is versioning: `v1` and `v2` live side by side.

Now think of a bank passbook. The bank does not print all ten years of entries on one page. It prints a few entries per page, and you turn pages. That is pagination. When you ask the clerk "show only cash deposits from March", that is filtering.

- **API versioning** means you give each breaking change a new version number. Old clients keep using the old version until they move.
- **Pagination** means the API returns a fixed number of rows per call, plus a way to ask for the next rows.
- **Filtering** means the client sends conditions, and the API returns only matching rows.

## How it works

**Versioning**

1. You decide where the client sends the version. The four common places are the URL path (`/api/v2/orders`), the query string (`?api-version=2.0`), a header (`x-api-version: 2.0`) or the media type (`Accept: application/json;v=2.0`).
2. You mark each controller or endpoint with the versions it supports.
3. The versioning library reads the version from the request and sends it to the matching endpoint.
4. If the client sends no version, you can fall back to a default version.
5. When a version is old, you mark it as deprecated. The library adds a response header that lists supported and deprecated versions. Then you remove it after a notice period.

A **breaking change** is any change that can break an existing client. Examples: you remove or rename a field, change a field's type, or make an optional field required. Adding a new optional field is not breaking, so it does not need a new version.

**Pagination**

1. The client sends `page` and `pageSize` (offset paging), or a `cursor` (keyset paging).
2. The API sorts the rows in a fixed order. Without a fixed order, pages can repeat or skip rows.
3. The API skips the earlier rows and takes only `pageSize` rows.
4. The API returns the rows plus extra details: total count, current page, and a link or cursor for the next page.

```mermaid
flowchart LR
    C[Client: GET /api/v1/orders?status=Pending&page=2&pageSize=20] --> V[Versioning picks v1 controller]
    V --> F[Apply filters: WHERE Status = Pending]
    F --> S[Apply sort: ORDER BY CreatedOn DESC, OrderId DESC]
    S --> P[Apply paging: OFFSET 20 ROWS FETCH NEXT 20]
    P --> R[Return 20 rows + totalCount + page info]
```

**Offset paging** uses "skip N rows, take M rows". It is easy and lets users jump to page 50. But SQL Server still reads all the skipped rows, so deep pages get slow.

**Keyset paging** (also called **cursor paging** or **seek paging**) uses "give me rows after the last ID I saw". It uses the index directly, so page 5000 is as fast as page 1. But users cannot jump to a random page.

## Code you would write at work

Versioning with the `Asp.Versioning.Mvc` package (ASP.NET Core 6 and later). The older package name was `Microsoft.AspNetCore.Mvc.Versioning`.

```csharp
// Program.cs
builder.Services.AddApiVersioning(options =>
{
    options.DefaultApiVersion = new ApiVersion(1, 0);
    options.AssumeDefaultVersionWhenUnspecified = true; // old clients that send no version still work
    options.ReportApiVersions = true;                   // adds api-supported-versions header
    options.ApiVersionReader = ApiVersionReader.Combine(
        new UrlSegmentApiVersionReader(),
        new HeaderApiVersionReader("x-api-version"));
}).AddMvc();
```

```csharp
[ApiController]
[ApiVersion("1.0", Deprecated = true)] // still works, but clients see it is going away
[ApiVersion("2.0")]
[Route("api/v{version:apiVersion}/orders")]
public class OrdersController : ControllerBase
{
    [HttpGet, MapToApiVersion("1.0")]
    public IActionResult GetV1() => Ok(new { amount = 500 });

    [HttpGet, MapToApiVersion("2.0")]
    public IActionResult GetV2() => Ok(new { totalAmount = 500 }); // the renamed field
}
```

Pagination and filtering with EF Core. The query stays an `IQueryable`, so SQL Server does the work, not C#.

```csharp
public record OrderQuery(string? Status, string? City, int Page = 1, int PageSize = 20);
public record PagedResult<T>(IReadOnlyList<T> Items, int Page, int PageSize, int TotalCount);

[HttpGet, MapToApiVersion("2.0")]
public async Task<PagedResult<OrderDto>> GetOrders([FromQuery] OrderQuery q, CancellationToken ct)
{
    var pageSize = Math.Clamp(q.PageSize, 1, 100); // never let a client ask for 1 million rows
    var page = Math.Max(q.Page, 1);

    IQueryable<Order> query = _db.Orders.AsNoTracking();
    if (!string.IsNullOrEmpty(q.Status)) query = query.Where(o => o.Status == q.Status);
    if (!string.IsNullOrEmpty(q.City)) query = query.Where(o => o.City == q.City);

    var total = await query.CountAsync(ct); // count after filters, before paging

    var items = await query
        .OrderByDescending(o => o.CreatedOn).ThenByDescending(o => o.OrderId) // fixed, unique order
        .Skip((page - 1) * pageSize).Take(pageSize)
        .Select(o => new OrderDto(o.OrderId, o.Status, o.TotalAmount))
        .ToListAsync(ct);

    return new PagedResult<OrderDto>(items, page, pageSize, total);
}
```

The same paging in T-SQL (SQL Server 2012 and later). Keyset paging is shown second.

```sql
-- Offset paging: page 3, 20 rows per page
SELECT OrderId, Status, TotalAmount
FROM dbo.Orders
WHERE Status = @Status
ORDER BY CreatedOn DESC, OrderId DESC
OFFSET (@Page - 1) * @PageSize ROWS FETCH NEXT @PageSize ROWS ONLY;

-- Keyset paging: rows after the last OrderId the client saw
SELECT TOP (@PageSize) OrderId, Status, TotalAmount
FROM dbo.Orders
WHERE Status = @Status AND OrderId < @LastOrderId
ORDER BY OrderId DESC;
```

Sorting by a column name from the client needs an allow-list. Never build SQL text from the raw value.

```csharp
// Only these sort keys are allowed; anything else falls back to the default
query = q.SortBy switch
{
    "total" => query.OrderBy(o => o.TotalAmount).ThenBy(o => o.OrderId),
    "city"  => query.OrderBy(o => o.City).ThenBy(o => o.OrderId),
    _       => query.OrderByDescending(o => o.CreatedOn).ThenByDescending(o => o.OrderId)
};
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: Web API 2 | No built-in versioning. Teams used route prefixes like `api/v1`, or the `Microsoft.AspNet.WebApi.Versioning` package (later renamed under `Asp.Versioning`). Paging with EF6 `Skip` and `Take`. OData (`[EnableQuery]`) for `$filter`, `$top`, `$skip`. | "In Web API 2 we used the versioning package with `[ApiVersion]`. EF6 forced us to call OrderBy before Skip." |
| .NET Framework 4.x: SQL Server before 2012 | No `OFFSET FETCH`. Paging used `ROW_NUMBER() OVER (ORDER BY ...)` in a subquery. | "On old SQL Server we paged with ROW_NUMBER." |
| ASP.NET Core 1.0 to 5 | `Microsoft.AspNetCore.Mvc.Versioning` package. `services.AddApiVersioning()` in `Startup`. | "Same idea, older package name." |
| ASP.NET Core 6 and later | Package renamed to `Asp.Versioning.Mvc` (controllers) and `Asp.Versioning.Http` (minimal APIs). Minimal APIs use API version sets. | "Since .NET 6 the package is `Asp.Versioning`. It works with controllers and minimal APIs." |
| ASP.NET Core 7 to 10 and later | No big change to versioning or paging. EF Core warns in logs when you use `Skip` or `Take` without `OrderBy`. | "The approach is stable. The main choices are URL vs header versioning, and offset vs keyset paging." |

## Interview questions

### Q1. What are the ways to version a REST API?

**Say this first:** There are four common ways: the URL path, the query string, a header and the media type. I prefer the URL path for public APIs because it is easy to see, test and cache. Header versioning keeps URLs clean, but it is harder to test in a browser.

<details>
<summary>Deeper answer</summary>

| Way | Example | Good | Bad |
| --- | --- | --- | --- |
| URL path | `/api/v2/orders` | Clear, works with caches and browser | URL changes per version |
| Query string | `/api/orders?api-version=2.0` | Easy to add, Azure APIs use this style | Easy to forget |
| Header | `x-api-version: 2.0` | Clean URLs | Hidden; harder to test |
| Media type | `Accept: application/json;v=2.0` | Most "pure" REST | Hardest for clients |

The `Asp.Versioning` library can read more than one at once with `ApiVersionReader.Combine`. Azure API Management also supports versions by path, query or header, so you can match the gateway to the API.

</details>

**Follow-ups:**
- When do you need a new version, and when not?
- How do you tell clients that a version is going away?

**Avoid saying:** "We make a new version for every change." A new optional field is not breaking, so it needs no new version.

### Q2. How do you retire an old API version?

**Say this first:** I mark it as deprecated first, so the response header tells clients it is going away. Then I tell the client teams a date, watch the logs to see who still calls it, and remove it after that date.

<details>
<summary>Deeper answer</summary>

With `[ApiVersion("1.0", Deprecated = true)]` and `ReportApiVersions = true`, responses carry `api-deprecated-versions: 1.0`. Logging the version per call (for example in Application Insights) shows which clients still use v1. You can then contact those partners. Keep the old version's code small. Often v1 maps the new model back to the old shape, so the business logic lives in one place.

</details>

**Follow-ups:**
- How do you avoid copying all the code for each version?
- How do you show both versions in Swagger?

**Avoid saying:** "We delete v1 as soon as v2 is live." Mobile apps and partners update slowly.

### Q3. What is the difference between offset paging and keyset paging?

**Say this first:** Offset paging says "skip 40 rows, take 20". It is easy and supports page numbers, but deep pages are slow because SQL Server still reads the skipped rows. Keyset paging says "give me 20 rows after ID 5000". It stays fast on any page but cannot jump to page 50.

<details>
<summary>Deeper answer</summary>

Offset paging also has a data problem. If a new order is inserted while the user is on page 1, every row shifts by one. Page 2 then shows one row again. Keyset paging does not have this problem, because it remembers the last row, not a position.

Use offset paging for admin grids with page numbers and modest data. Use keyset paging for infinite scroll, mobile feeds, exports and very large tables. Keyset needs an index on the sort columns, and the sort must be unique. Add the primary key as the last sort column to make it unique.

When you sort by a date, send back both values of the last row:

```sql
SELECT TOP (@PageSize) OrderId, CreatedOn, Status
FROM dbo.Orders
WHERE CreatedOn < @LastCreatedOn
   OR (CreatedOn = @LastCreatedOn AND OrderId < @LastOrderId)
ORDER BY CreatedOn DESC, OrderId DESC;
```

</details>

**Follow-ups:**
- How do you do keyset paging when you sort by date, which is not unique?
- How does `OFFSET FETCH` perform on page 10,000?

**Avoid saying:** "Paging is done in C# with `ToList()` and then `Skip`." That loads the whole table into memory first.

### Q4. What should a paged API response contain?

**Say this first:** The rows, plus the page details the client needs. For offset paging, that is page number, page size and total count. For keyset paging, it is a next cursor or a flag that says more rows exist.

<details>
<summary>Deeper answer</summary>

There are two common styles. One is an envelope in the body:

```json
{ "items": [ ... ], "page": 2, "pageSize": 20, "totalCount": 431 }
```

The other keeps the body as a plain array and puts page details in headers, like a `Link` header with the next URL. The envelope is easier for Angular clients to read.

`COUNT(*)` on a huge filtered table can be slow. Some APIs skip the total and return only `hasMore`. To get `hasMore` cheaply, fetch `pageSize + 1` rows and check if the extra row exists.

</details>

**Follow-ups:**
- Why might you leave out the total count?
- How does the Angular grid use this response?

**Avoid saying:** "Angular pages the full list on the client." The browser then downloads every row, and the database does all the work.

### Q5. How do you build filtering when most filters are optional?

**Say this first:** I start with an `IQueryable` and add a `Where` only for the filters the client sent. EF Core turns the final query into one SQL statement with only those conditions. The values become SQL parameters, so it is safe from SQL injection.

<details>
<summary>Deeper answer</summary>

This is shown in the code above. Each `if` adds one `Where`. Nothing runs until `CountAsync` or `ToListAsync`. This is called deferred execution.

For a stored procedure, the classic pattern is `WHERE (@Status IS NULL OR Status = @Status)`. This can give a poor cached plan, because one plan must serve every mix of filters. Common fixes are `OPTION (RECOMPILE)` or building dynamic SQL with `sp_executesql` and parameters.

For many complex filters, some teams use OData. It lets clients send `$filter`, `$orderby`, `$top` and `$skip` in the URL.

</details>

**Follow-ups:**
- What is the problem with `(@Status IS NULL OR Status = @Status)`?
- When would you choose OData?

**Avoid saying:** "We build the WHERE clause by adding strings together." That opens SQL injection unless every value is a parameter.

### Q6. How do you let clients sort by any column safely?

**Say this first:** I keep an allow-list of sort keys and map each key to a fixed expression. Any unknown key falls back to the default sort. I never put the client's text straight into SQL.

<details>
<summary>Deeper answer</summary>

A column name cannot be a SQL parameter. So if you use dynamic SQL, you must check the name against a list, or wrap it with `QUOTENAME` after checking it. In EF Core, a `switch` on the key is the simplest safe way. Always add a unique tie-breaker, like `ThenBy(o => o.OrderId)`, so pages stay stable.

</details>

**Follow-ups:**
- Why does an unstable sort break paging?
- How would you support sort on two columns?

**Avoid saying:** "We pass the column name to `ORDER BY` in a string." That is SQL injection.

### Q7. Why must you sort before you page?

**Say this first:** SQL Server does not promise any row order without `ORDER BY`. Without a fixed order, page 2 can return rows you already saw on page 1. That is why EF6 throws an error, and EF Core logs a warning, when you page without `OrderBy`.

<details>
<summary>Deeper answer</summary>

In T-SQL, `OFFSET FETCH` is part of the `ORDER BY` clause, so you cannot write it without one. The order must also be unique. If many orders share the same `CreatedOn`, add `OrderId` as a second sort column. In EF6, `Skip` without `OrderBy` throws "The method 'Skip' is only supported for sorted input in LINQ to Entities".

</details>

**Follow-ups:**
- What index would you add for this query?
- Does `ORDER BY` with an index make paging fast?

**Avoid saying:** "Rows come back in insert order anyway." Sometimes they do, but it is not guaranteed, and it changes with plans and parallelism.

## Mistakes in real projects

1. **No page size limit.** A client sends `pageSize=100000` and the server runs out of memory. Fix: clamp the page size, for example to 100.
2. **Calling `ToList()` before filtering or paging.** The whole table comes into memory. Fix: keep the query as `IQueryable` until the last step.
3. **Paging without a unique order.** Rows repeat or go missing between pages. Fix: sort by the business column, then by the primary key.
4. **A new version for every small change.** The team ends up maintaining five copies of the same controller. Fix: version only for breaking changes, and share the business logic.
5. **Deep offset pages on large tables.** Page 5000 takes seconds. Fix: switch to keyset paging, or limit how far users can go.

## Compare with

| | Offset paging | Keyset (cursor) paging |
| --- | --- | --- |
| Request | `page=3&pageSize=20` | `after=5000&pageSize=20` |
| SQL | `OFFSET ... FETCH NEXT ...` | `WHERE Id < @LastId` with `TOP` |
| Jump to any page | Yes | No |
| Speed on deep pages | Gets slower | Stays fast |
| Rows inserted during paging | Can repeat or skip rows | Stable |
| Good for | Admin grids with page numbers | Infinite scroll, feeds, exports |

## Where I used this

- Which list screen in your project returns the most rows? How is it paged today?
- Did your Web API 2 project have a versioning scheme? Was it URL or header based?
- Did you ever see a slow grid because of a deep page or a missing index on the sort column?
- Did a partner or mobile app break after an API change? What did you do?

## Remember this

- Version only for breaking changes. URL path versioning is the easiest to see and test.
- Package: `Asp.Versioning.Mvc` (.NET 6+), formerly `Microsoft.AspNetCore.Mvc.Versioning`.
- Offset paging is easy but slow on deep pages. Keyset paging is fast but has no page jumps.
- Always sort by a unique order before you page, and clamp the page size.
- Build filters on `IQueryable` so SQL Server filters, not C#.
