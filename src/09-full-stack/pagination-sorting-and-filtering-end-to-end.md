# Pagination, sorting and filtering end to end

> Type: A · Level: Mid · Asked in: full stack, backend, frontend · Checked on: 2026-12-22

## Why this exists

An orders screen works well with 200 test rows. In production the table has 5 million rows. The API sends all of them, the browser freezes, and SQL Server reads the whole table on every click.

So every real list screen needs three things. **Paging** shows 20 rows at a time. **Sorting** lets the user click a column. **Filtering** lets the user search by name or status. All three must happen on the server, in SQL Server, not in the browser.

Interviewers ask this a lot, because it touches every layer. Angular keeps the state, the API checks the input, EF Core builds the query, and SQL Server needs the right index. For the API side alone, see [API versioning, pagination and filtering](../05-aspnet-core/api-versioning-pagination-and-filtering.md).

## The idea in plain words

Think of the token system at a big bank branch.

- Hundreds of people wait, but the screen shows only the next 10 tokens. This is **paging**.
- The tokens show in number order, every time. This is **sorting**. Without a fixed order, a person could be skipped or called twice.
- There are separate queues for "cash", "loans" and "accounts". This is **filtering**.
- The screen says "Now serving 41 to 50 of 300". This is the **total count**.

**Server-side paging, sorting and filtering** means the browser sends the page number, sort and filters to the API. SQL Server returns only the rows for that page, plus the total count.

## How it works

1. **State in the URL.** Angular keeps the list state in query parameters: `/orders?page=2&pageSize=20&sortBy=total&sortDir=desc&search=ram`. So refresh, the Back button and shared links all work.
2. **Read the state.** The component reads `ActivatedRoute.queryParamMap`. When the user changes page, sort or search, the component updates the URL with `router.navigate`.
3. **Call the API.** Each new URL state triggers one API call. `switchMap` cancels the old call if a new one starts. The search box uses `debounceTime(300)`, so it waits until the user stops typing.
4. **Bind and check.** The API binds the query string to an `OrderQuery` class with `[FromQuery]`. It caps `pageSize`, for example at 100. It accepts only known sort columns. This list of allowed values is a **whitelist**.
5. **Filter.** The API starts from `IQueryable<Order>` and adds a `Where` only for each filter the user sent. An **IQueryable** is a query that EF Core has not run yet, so you can keep adding to it.
6. **Count.** It runs `CountAsync()` after the filters and before paging. This gives the total for "page 2 of 50".
7. **Sort and page.** It adds `OrderBy` with a **tie-breaker** column, usually `Id`, so the order is always the same. Then `Skip((page - 1) * pageSize)` and `Take(pageSize)`.
8. **SQL Server.** EF Core sends `ORDER BY ... OFFSET @skip ROWS FETCH NEXT @take ROWS ONLY`. An index that matches the filter and the sort makes this fast.
9. **Response.** The API returns `{ items, totalCount, page, pageSize }`. Angular shows the rows and the pager.

```mermaid
sequenceDiagram
    participant U as User
    participant NG as Angular list component
    participant API as OrdersController
    participant DB as SQL Server
    U->>NG: types "ram", clicks Total column
    NG->>NG: debounce 300 ms, update URL (?search=ram&sortBy=total&page=1)
    NG->>API: GET /api/orders?search=ram&sortBy=total&sortDir=desc&page=1&pageSize=20
    API->>API: validate, cap pageSize, whitelist sortBy
    API->>DB: SELECT COUNT(*) ... WHERE CustomerName LIKE 'ram%'
    API->>DB: SELECT ... ORDER BY Total DESC, Id DESC OFFSET 0 ROWS FETCH NEXT 20 ROWS ONLY
    DB-->>API: 20 rows + total
    API-->>NG: { items, totalCount: 312, page: 1, pageSize: 20 }
    NG-->>U: table + "Page 1 of 16"
```

## Code you would write at work

**The API query object and response** (ASP.NET Core 6 and later):

```csharp
public class OrderQuery
{
    [Range(1, int.MaxValue)] public int Page { get; set; } = 1;
    [Range(1, 100)] public int PageSize { get; set; } = 20;   // a cap, so nobody asks for 1,000,000 rows
    public string? SortBy { get; set; }
    public string SortDir { get; set; } = "desc";
    [StringLength(100)] public string? Search { get; set; }
    public OrderStatus? Status { get; set; }
    public DateTime? From { get; set; }
}

public record PagedResult<T>(IReadOnlyList<T> Items, int TotalCount, int Page, int PageSize);
```

**The action.** Filters first, then count, then sort and page:

```csharp
[HttpGet]
public async Task<PagedResult<OrderListDto>> Get([FromQuery] OrderQuery q, CancellationToken ct)
{
    IQueryable<Order> query = db.Orders.AsNoTracking();

    // Add a WHERE only for filters the user actually sent
    if (!string.IsNullOrWhiteSpace(q.Search))
        query = query.Where(o => o.CustomerName.StartsWith(q.Search)); // LIKE 'ram%' can seek an index
    if (q.Status is not null) query = query.Where(o => o.Status == q.Status);
    if (q.From is not null) query = query.Where(o => o.CreatedOn >= q.From);

    var total = await query.CountAsync(ct);                // after filters, before paging

    var items = await ApplySort(query, q.SortBy, q.SortDir == "asc")
        .Skip((q.Page - 1) * q.PageSize)
        .Take(q.PageSize)
        .Select(o => new OrderListDto(o.Id, o.CustomerName, o.Total, o.Status, o.CreatedOn))
        .ToListAsync(ct);

    return new PagedResult<OrderListDto>(items, total, q.Page, q.PageSize);
}
```

**Safe dynamic sorting.** Only known columns, and always a tie-breaker:

```csharp
private static IQueryable<Order> ApplySort(IQueryable<Order> q, string? sortBy, bool asc) =>
    (sortBy?.ToLowerInvariant(), asc) switch
    {
        ("customer", true)  => q.OrderBy(o => o.CustomerName).ThenBy(o => o.Id),
        ("customer", false) => q.OrderByDescending(o => o.CustomerName).ThenByDescending(o => o.Id),
        ("total", true)     => q.OrderBy(o => o.Total).ThenBy(o => o.Id),
        ("total", false)    => q.OrderByDescending(o => o.Total).ThenByDescending(o => o.Id),
        (_, true)           => q.OrderBy(o => o.CreatedOn).ThenBy(o => o.Id),
        _                   => q.OrderByDescending(o => o.CreatedOn).ThenByDescending(o => o.Id) // default
    };
```

**What SQL Server runs, and the index that helps it.** The index matches the filter, then the sort:

```sql
-- Roughly what EF Core sends for status = Pending, newest first, page 3
SELECT o.Id, o.CustomerName, o.Total, o.Status, o.CreatedOn
FROM dbo.Orders AS o
WHERE o.Status = @status
ORDER BY o.CreatedOn DESC, o.Id DESC
OFFSET @skip ROWS FETCH NEXT @take ROWS ONLY;   -- SQL Server 2012 and later

-- Equality column first, then the sort columns. INCLUDE avoids lookups for the list columns.
CREATE INDEX IX_Orders_Status_CreatedOn
    ON dbo.Orders (Status, CreatedOn DESC, Id DESC)
    INCLUDE (CustomerName, Total);
```

**The same thing as a stored procedure,** with the total in one query (SQL Server 2016 SP1 and later for `CREATE OR ALTER`):

```sql
CREATE OR ALTER PROCEDURE dbo.GetOrdersPage
    @Page INT = 1, @PageSize INT = 20,
    @Search NVARCHAR(100) = NULL, @Status TINYINT = NULL
AS
BEGIN
    SET NOCOUNT ON;
    SELECT Id, CustomerName, Total, Status, CreatedOn,
           COUNT(*) OVER () AS TotalCount        -- rows after filters, repeated on each row
    FROM dbo.Orders
    WHERE (@Search IS NULL OR CustomerName LIKE @Search + N'%')
      AND (@Status IS NULL OR Status = @Status)
    ORDER BY CreatedOn DESC, Id DESC
    OFFSET (@Page - 1) * @PageSize ROWS FETCH NEXT @PageSize ROWS ONLY
    OPTION (RECOMPILE);                          -- optional filters: build a plan for this call's values
END
```

**Angular service** (Angular 17 and later):

```typescript
export interface OrderQuery {
  page: number; pageSize: number; sortBy: string; sortDir: 'asc' | 'desc'; search: string;
}
export interface PagedResult<T> { items: T[]; totalCount: number; page: number; pageSize: number; }

@Injectable({ providedIn: 'root' })
export class OrderService {
  private http = inject(HttpClient);

  getPage(q: OrderQuery) {
    let params = new HttpParams()
      .set('page', q.page).set('pageSize', q.pageSize)
      .set('sortBy', q.sortBy).set('sortDir', q.sortDir);
    if (q.search) params = params.set('search', q.search);   // skip empty filters
    return this.http.get<PagedResult<OrderListDto>>('/api/orders', { params });
  }
}
```

**Angular list component.** The URL is the one source of truth:

```typescript
export class OrderListComponent {
  private router = inject(Router);
  private api = inject(OrderService);
  search = new FormControl('', { nonNullable: true });

  private query$ = inject(ActivatedRoute).queryParamMap.pipe(map(p => ({
    page: Number(p.get('page') ?? 1),
    pageSize: Number(p.get('pageSize') ?? 20),
    sortBy: p.get('sortBy') ?? 'createdOn',
    sortDir: (p.get('sortDir') === 'asc' ? 'asc' : 'desc') as 'asc' | 'desc',
    search: p.get('search') ?? ''
  })));
  query = toSignal(this.query$, { requireSync: true });             // current state, for the template
  result = toSignal(this.query$.pipe(
    switchMap(q => this.api.getPage(q).pipe(                        // a new state cancels the old call
      catchError(() => of(null))))));                               // inside switchMap, so one error does not end the stream

  constructor() {
    this.search.setValue(this.query().search, { emitEvent: false }); // show the search from the URL
    this.search.valueChanges.pipe(debounceTime(300), distinctUntilChanged(), takeUntilDestroyed())
      .subscribe(search => this.go({ search, page: 1 }));          // a new filter goes back to page 1
  }

  sort(column: string) {
    const q = this.query();
    const sortDir = q.sortBy === column && q.sortDir === 'asc' ? 'desc' : 'asc';
    this.go({ sortBy: column, sortDir, page: 1 });
  }

  go(changes: Partial<OrderQuery>) {
    this.router.navigate([], { queryParams: changes, queryParamsHandling: 'merge' });
  }
}
```

With Angular Material, `MatPaginator` counts pages from 0, but this API counts from 1. Convert in one place: `(page)="go({ page: $event.pageIndex + 1, pageSize: $event.pageSize })"`.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS (1.x) | Often client-side: the `filter`, `orderBy` and `limitTo` filters on `ng-repeat`. Server paging used `$location.search()` for URL state. | "In AngularJS we filtered in the browser, which broke when data grew." |
| Angular 2 to 15 | `ActivatedRoute.queryParamMap`, `HttpParams`, `switchMap`. Angular Material `MatPaginator` and `MatSort`. | "We kept page and sort in query params and used `switchMap` for the call." |
| Angular 16 and later | `toSignal` and `takeUntilDestroyed`. Newer versions add `resource` and `httpResource` for signal-based loading. | "Now the query is a signal, and the result is a signal too." |
| SQL Server 2005 to 2008 R2 | No `OFFSET FETCH`. Paging used `ROW_NUMBER() OVER (ORDER BY ...)` in a CTE, then `WHERE RowNum BETWEEN`. | "On old SQL Server we paged with ROW_NUMBER in a CTE." |
| SQL Server 2012 and later | `ORDER BY ... OFFSET n ROWS FETCH NEXT m ROWS ONLY`. `OFFSET` needs an `ORDER BY`. | "OFFSET FETCH is the standard way, and it always needs ORDER BY." |
| .NET Framework 4.x: Web API 2 + EF6 | Bind the query object with `[FromUri]`, because complex types come from the body by default. EF6 throws if you call `Skip` without `OrderBy`. OData (`$top`, `$skip`, `$orderby`, `$filter`) was also common. | "In Web API 2 the query class needs `[FromUri]`, and EF6 needs `OrderBy` before `Skip`." |
| ASP.NET Core + EF Core | `[FromQuery]` binds the class. EF Core allows `Skip` without `OrderBy` but logs a warning, because the order is not guaranteed. | "EF Core warns about Skip without OrderBy. I always sort, with a tie-breaker." |

## Interview questions

### Q1. How do you build paging, sorting and filtering end to end?

**Say this first:** Angular keeps page, sort and filters in the URL and sends them as query parameters. The API validates them, builds an `IQueryable` with only the filters sent, counts, sorts with a tie-breaker, and uses `Skip` and `Take`. SQL Server runs `OFFSET FETCH`, and an index matches the filter and sort.

<details>
<summary>Deeper answer</summary>

Name one safety point per layer:

- **Angular:** `debounceTime` on search, `switchMap` to cancel old calls, page reset to 1 on a new filter.
- **API:** `[Range(1, 100)]` on page size, a whitelist of sort columns, `AsNoTracking` and projection to a DTO.
- **SQL Server:** an index with equality columns first and sort columns next. Check the plan for a scan.
- **Response:** `items`, `totalCount`, `page`, `pageSize`, so the UI can draw "Page 3 of 40".

</details>

**Follow-ups:**
- What would you change for a table with 50 million rows?
- How do you test this API?

**Avoid saying:** "We load everything and Angular Material does the paging." That only works for small, fixed lists.

### Q2. When is client-side paging fine, and when do you need server-side paging?

**Say this first:** Client-side paging is fine for small lists that do not grow much, like 200 countries. Server-side paging is needed when the data is large or grows, like orders or logs. The rule is simple: if you cannot load all rows quickly, page on the server.

<details>
<summary>Deeper answer</summary>

| | Client-side | Server-side |
| --- | --- | --- |
| Data sent | All rows, once | One page per call |
| Sort and search | Instant, in the browser | One API call each |
| Works for | Hundreds of rows | Thousands to millions |
| Risk | Slow first load, high memory | More calls, needs indexes |

Some screens mix them: load a small lookup list once, and page the big list on the server.

</details>

**Follow-ups:**
- What is virtual scrolling? (render only the visible rows, like CDK `cdk-virtual-scroll-viewport`)
- What is infinite scroll, and how does it page?

**Avoid saying:** "Client-side paging is always faster." It is only faster after you pay for loading everything.

### Q3. Why must you sort before paging, and why add a tie-breaker?

**Say this first:** Without `ORDER BY`, SQL Server can return rows in any order. Page 1 and page 2 may then repeat or skip rows. A tie-breaker like `Id` makes the order unique, so two rows with the same date always come in the same order.

<details>
<summary>Deeper answer</summary>

Say 30 orders have the same `CreatedOn`. With `ORDER BY CreatedOn` alone, their order can change between two calls. One order can show on page 1 and page 2, and another on neither.

`ORDER BY CreatedOn DESC, Id DESC` fixes this, because `Id` is unique. SQL Server needs `ORDER BY` for `OFFSET FETCH`. EF6 throws without `OrderBy` before `Skip`. EF Core only logs a warning, so the bug can slip into production.

</details>

**Follow-ups:**
- Does a clustered index guarantee the order of results? (No, only `ORDER BY` does.)
- What happens to paging if rows are added while the user pages?

**Avoid saying:** "SQL Server returns rows in primary key order by default." It often looks like that, but nothing guarantees it.

### Q4. How do you let users sort by any column safely?

**Say this first:** I map the sort name to a fixed list of known columns with a `switch`. Anything unknown falls back to the default sort. I never build `ORDER BY` from the user's text, because that opens SQL injection.

<details>
<summary>Deeper answer</summary>

In SQL, you cannot pass a column name as a parameter. So people are tempted to write `"ORDER BY " + sortBy`. That lets a user send `sortBy=Name; DROP TABLE Orders`.

Safe options:

- **EF Core:** a `switch` expression to typed `OrderBy` calls, as in the code above.
- **Stored procedure:** `CASE` in `ORDER BY`, one `CASE` per column, or `sp_executesql` with the column from a whitelist and `QUOTENAME()`.
- **Many columns:** a dictionary from name to an expression like `Expression<Func<Order, object>>`. Test it, because some value types do not translate well.

See [SQL injection and parameterized queries](../06-data/sql-injection-and-parameterized-queries.md).

</details>

**Follow-ups:**
- How would you sort by two columns the user picks?
- What does `QUOTENAME` do?

**Avoid saying:** "We use parameters, so sorting is safe." `ORDER BY` column names cannot be parameters.

### Q5. Why do you keep the list state in the URL?

**Say this first:** So refresh, the Back button and shared links all show the same page, sort and filter. The URL becomes the one source of truth. The component reacts to URL changes instead of keeping its own copy.

<details>
<summary>Deeper answer</summary>

Without the URL, a user on page 7 opens an order, comes back, and lands on page 1 again. With the URL, Back returns to page 7.

Use `router.navigate([], { queryParams, queryParamsHandling: 'merge' })` to change one value and keep the rest. Read with `queryParamMap`. Reset `page` to 1 when a filter or sort changes. Otherwise the user can land on page 9 of a result that has only 2 pages.

</details>

**Follow-ups:**
- How do you keep the URL clean when a filter is empty?
- Would you put the state in NgRx instead?

**Avoid saying:** "We keep it in a component field." The state is lost on refresh and on Back.

### Q6. Page 1 is fast, but page 5,000 is slow. Why, and how do you fix it?

**Say this first:** `OFFSET` makes SQL Server read and throw away all the skipped rows. Page 5,000 with 20 rows per page reads about 100,000 rows. Keyset paging fixes it: "give me 20 rows after the last one I saw".

<details>
<summary>Deeper answer</summary>

Keyset paging (also called **seek** or **cursor** paging) uses the sort key of the last row:

```sql
SELECT TOP (@PageSize) Id, CustomerName, Total, CreatedOn
FROM dbo.Orders
WHERE CreatedOn < @LastCreatedOn
   OR (CreatedOn = @LastCreatedOn AND Id < @LastId)   -- tie-breaker
ORDER BY CreatedOn DESC, Id DESC;
```

With an index on `(CreatedOn DESC, Id DESC)`, SQL Server seeks straight to the right spot. Page 5,000 is as fast as page 1.

The cost: users cannot jump to "page 37". It fits "Load more" buttons, infinite scroll and APIs that export data. Many apps keep offset paging for the first pages and limit how deep users can go.

</details>

**Follow-ups:**
- How do you return the cursor to the client?
- Can keyset paging go backwards?

**Avoid saying:** "Add more RAM to SQL Server." The query does too much work; the fix is the query shape.

### Q7. How do you get the total count, and what does it cost?

**Say this first:** I run `CountAsync()` on the filtered query before paging. That is a second query, and on big tables it can cost more than the page itself. In one stored procedure, `COUNT(*) OVER ()` returns the total with the rows.

<details>
<summary>Deeper answer</summary>

Ways to lower the cost:

- An index that covers the filter columns makes the count cheap.
- Cache the count for a short time when the data changes slowly.
- Show "more than 1,000" instead of the exact number, by counting with `Take(1001)`.
- Skip the count for keyset paging. Return only "has next page", by asking for `pageSize + 1` rows.

Edge case with `COUNT(*) OVER ()`: if the page number is past the end, no rows come back, so there is no count either.

</details>

**Follow-ups:**
- Why does `COUNT(*)` get slower as the table grows?
- How do you show "has next page" without a count?

**Avoid saying:** "Count is free." It reads every matching row or index entry.

### Q8. The user types fast in the search box, and the results show the wrong search. Why?

**Say this first:** Each key press started an API call, and an older, slower call finished last. I use `debounceTime(300)` to wait until the user stops typing. Then `switchMap` cancels the old call when a new search starts.

<details>
<summary>Deeper answer</summary>

`debounceTime` cuts the number of calls. `distinctUntilChanged` skips the call if the text did not change. `switchMap` unsubscribes from the old request, and Angular aborts it in the browser. With `mergeMap`, all calls run and the last one to finish wins, which causes the bug. See [switchMap vs mergeMap vs concatMap vs exhaustMap](../07-angular/rxjs-flattening-operators.md).

On the server, the action takes a `CancellationToken`. The aborted call then also stops its SQL query.

</details>

**Follow-ups:**
- What is the difference between `debounceTime` and `throttleTime`?
- Should the search start after 1 letter or after 3?

**Avoid saying:** "We disable the box while loading." It makes typing slow and annoying.

### Q9. Search must find "ram" anywhere in the name, on millions of rows. How do you make it fast?

**Say this first:** `LIKE 'ram%'` can use an index, but `LIKE '%ram%'` cannot, so it scans the table. For real "contains" search, I use SQL Server full-text search or Azure AI Search. For small tables, a scan with a good filter first can be fine.

<details>
<summary>Deeper answer</summary>

- **Starts with:** `StartsWith` in EF Core becomes `LIKE 'ram%'`, which can seek an index on the column.
- **Contains:** `Contains` becomes `LIKE '%ram%'`, which reads every row. It gets slower as the table grows.
- **Full-text search:** a full-text index plus `CONTAINS` or `FREETEXT` finds words fast. EF Core has `EF.Functions.Contains` and `EF.Functions.FreeText` for SQL Server.
- **Azure AI Search:** a separate search service, good for typo tolerance, filters and ranking at large scale.

Also narrow first. A required date range or status cuts the rows before the text search runs.

</details>

**Follow-ups:**
- Is `LIKE` case sensitive in SQL Server? (It depends on the column's collation.)
- How do you keep Azure AI Search in sync with SQL Server?

**Avoid saying:** "Add an index on Name and `%ram%` will be fast." A normal index cannot seek a leading wildcard.

## Mistakes in real projects

1. **No page size cap.** A client sends `pageSize=100000` and the API falls over. Fix: `[Range(1, 100)]`, or clamp it in code.
2. **Paging without a stable order.** Rows repeat or vanish between pages. Fix: `ORDER BY` the sort column plus `Id`.
3. **Sorting by user text.** `"ORDER BY " + sortBy` opens SQL injection. Fix: a whitelist `switch`.
4. **Not resetting to page 1.** The user filters while on page 9 and sees an empty page. Fix: set `page: 1` whenever a filter or sort changes.
5. **`ToList()` before `Skip` and `Take`.** EF Core loads the whole table into memory and pages there. Fix: keep the query as `IQueryable` until the end, and check the SQL in the logs.

## Compare with

| | Offset paging | Keyset (cursor) paging |
| --- | --- | --- |
| Request | `?page=37&pageSize=20` | `?after=2026-12-01T10:00:00Z_98123` |
| SQL | `OFFSET 720 ROWS FETCH NEXT 20` | `WHERE CreatedOn < @last OR (CreatedOn = @last AND Id < @lastId)` |
| Deep pages | Slow, reads all skipped rows | Fast, seeks the index |
| Jump to any page | Yes | No, only next or previous |
| Rows added while paging | Can shift rows between pages | Stable |
| Best for | Admin grids with page numbers | Infinite scroll, feeds, exports |

## Where I used this

- Which list screen in your project had the most rows? Did it page on the server or in the browser?
- Did you ever see repeated or missing rows between pages? What was the cause?
- Which index did you add to make a list fast? How did you check it in the execution plan?
- Did your search use `LIKE`, full-text search, or something else?

## Remember this

- Page, sort and filter on the server. Keep the state in the URL.
- API: cap page size, whitelist sort columns, filter, count, sort with an `Id` tie-breaker, then `Skip` and `Take`.
- SQL Server: `OFFSET FETCH` needs `ORDER BY`. Index equality columns first, then sort columns.
- Angular: `debounceTime` plus `switchMap` for search; reset to page 1 on a new filter.
- Deep pages are slow with `OFFSET`; keyset paging fixes it.
