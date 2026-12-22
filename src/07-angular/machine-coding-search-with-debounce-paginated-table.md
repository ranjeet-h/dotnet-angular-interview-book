# Machine coding: search with debounce and a paginated table

> Type: B · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

A **machine coding round** is a live coding round where you build a small working feature in 45 to 90 minutes. In Angular rounds in India, "search box plus table with paging" is one of the most common tasks. It tests RxJS, signals, templates and how you talk to an API.

**The task:** "Build a product list. It has a search box and a table. The table shows 10 rows per page, with Previous and Next buttons. Do not call the API on every key press. Show loading, error and empty states."

This page builds it in three steps. Each step is one problem:

1. A search box with debounce.
2. A paginated table, with the paging done in the browser.
3. Search and paging together, with the paging done on a .NET API and SQL Server.

The Angular code is for Angular 17 and later: standalone components, signals and `@for`. Components are standalone by default from Angular 19. On Angular 17 or 18, add `standalone: true` to each `@Component`. The .NET code is for ASP.NET Core 8 and later with EF Core. Notes for older versions are in "Follow-up versions".

The shared types and the API service:

```typescript
// product.models.ts
export interface Product { id: number; name: string; price: number; }
export interface PagedResult<T> { items: T[]; totalCount: number; }

// product.service.ts
@Injectable({ providedIn: 'root' })
export class ProductService {
  private http = inject(HttpClient);

  search(q: string, page: number, pageSize: number) {
    // HttpClient builds ?q=...&page=...&pageSize=... and encodes the values
    return this.http.get<PagedResult<Product>>('/api/products', { params: { q, page, pageSize } });
  }
}
```

## Problem 1: Search box with debounce

Build a search box. When the user stops typing for 300 ms, call the API with the text. Show the first 10 results. Show "Loading", an error message, or "No products found" when needed.

## What the interviewer is checking

- Do you use `debounceTime` so you do not call the API on every key press?
- Do you use `switchMap`, so an old slow response cannot overwrite a new one?
- Do you catch errors inside `switchMap`, so the search box keeps working after one failure?
- Do you avoid manual `subscribe` and the memory leaks that come with it?

## Think before you code

1. Use a `FormControl` for the input. Its `valueChanges` is an observable of every new text.
2. **Debounce** means "wait until the user stops typing". `debounceTime(300)` emits only after 300 ms of silence.
3. `distinctUntilChanged()` skips the call if the text is the same as last time. For example, the user types "a", deletes it, and types "a" again.
4. `switchMap` turns the text into an HTTP call. It cancels the old call when new text arrives.
5. Keep one **view state** object: `{ loading, items, error }`. The template only reads this object.
6. `toSignal` subscribes for us and unsubscribes when the component is destroyed. So there is no leak.

## Solution

```typescript
type SearchState = { loading: boolean; items: Product[]; error: string };
const idle: SearchState = { loading: false, items: [], error: '' };

@Component({
  selector: 'app-product-search',
  imports: [ReactiveFormsModule, CurrencyPipe],
  templateUrl: './product-search.component.html',
})
export class ProductSearchComponent {
  private api = inject(ProductService);
  search = new FormControl('', { nonNullable: true });

  state = toSignal(
    this.search.valueChanges.pipe(
      startWith(''),                    // load the first page before the user types
      map(text => text.trim()),         // "  phone " and "phone" are the same search
      debounceTime(300),                // wait until typing stops
      distinctUntilChanged(),           // skip a repeat of the same text
      switchMap(q => this.api.search(q, 1, 10).pipe(
        map(r => ({ loading: false, items: r.items, error: '' })),
        catchError(() => of({ ...idle, error: 'Could not load products. Try again.' })), // inside: the box keeps working
        startWith({ ...idle, loading: true }),                                         // show "Loading" at once
      )),
    ),
    { initialValue: idle },
  );
}
```

The template:

```html
<!-- product-search.component.html -->
<input [formControl]="search" placeholder="Search products" aria-label="Search products" />

@if (state().loading) { <p>Loading...</p> }
@if (state().error) { <p class="error">{{ state().error }}</p> }

@for (p of state().items; track p.id) {
  <div>{{ p.name }} - {{ p.price | currency: 'INR' }}</div>
} @empty {
  @if (!state().loading && !state().error) { <p>No products found.</p> }
}
```

**Cost:** each key press costs O(1) work in the browser. The number of API calls drops from one per key press to one per pause in typing.

## Dry run

The user types "lap" quickly, waits, then types "t" to make "lapt".

| Time | Event | What happens |
| --- | --- | --- |
| 0 ms | page loads | `startWith('')` sends `''`. After 300 ms, the API is called with `q=''`. |
| 1000 ms | types "l" | Debounce timer starts. |
| 1100 ms | types "la" | Timer restarts. "l" is dropped. |
| 1200 ms | types "lap" | Timer restarts. "la" is dropped. |
| 1500 ms | 300 ms of silence | `lap` passes. State becomes loading. API call for "lap" starts. |
| 1600 ms | types "lapt" | Timer starts. The "lap" call is still running. |
| 1900 ms | 300 ms of silence | `switchMap` cancels the "lap" call. The "lapt" call starts. |

Only the "lapt" results reach the screen. Three key presses in a row caused one call.

## Edge cases

- **Empty text:** decide with the interviewer. Here an empty box shows all products. You could also show nothing until 2 letters are typed, with `filter(q => q.length === 0 || q.length >= 2)`.
- **Spaces only:** `trim()` turns them into an empty search.
- **API error:** the user sees a message, and the next key press tries again. This works because `catchError` is inside `switchMap`.
- **Slow network:** `switchMap` drops stale answers, so the list never jumps back to old results.
- **Special characters** like `&` or `#`: the `params` option encodes them. Do not build the URL with string joins.

## Follow-up versions

- **Angular 2 to 16:** no `toSignal` and no `@for`. Expose `state$` and use `*ngIf="state$ | async as state"` and `*ngFor="let p of state.items; trackBy: trackById"`.
- **AngularJS 1.x:** use `ng-model-options="{ debounce: 300 }"` on the input. Track a request counter to ignore stale answers.
- **Angular 19 and later:** `rxResource` or `httpResource` can load data for a signal value and drop stale requests. You still need a debounced signal for the search text. Read [resource and httpResource](resource-and-httpresource.md). Check the docs for your version, because the option names changed between 19 and 20.
- "Add a loading spinner only if the call takes more than 200 ms." Use a timer inside `switchMap`, or show it with CSS `animation-delay`.

## Remember this

- `debounceTime`, then `distinctUntilChanged`, then `switchMap`: say this chain out loud.
- Put `catchError` inside `switchMap`.
- Use `toSignal` or the `async` pipe, never a bare `subscribe` without cleanup.

## Problem 2: Paginated table in the browser

You get all rows at once, for example 95 employees. Show 10 rows per page. Add Previous and Next buttons, page numbers, and a line like "Showing 11 to 20 of 95". Let the user sort by clicking a column header.

## What the interviewer is checking

- Can you do the page maths without off-by-one mistakes?
- Do you use derived state (`computed`) instead of copying data into many variables?
- Do you handle the last page, an empty list, and a list that shrinks?
- Do you disable buttons at the edges?

## Think before you code

1. Keep only three pieces of real state: the current page, the sort column and the sort direction. Everything else is derived from them.
2. Sort first, then cut out one page. If you cut first, each page is sorted on its own, which is wrong.
3. The start index is `(page - 1) * pageSize`. `slice(start, start + pageSize)` gives one page. `slice` does not fail past the end of the array.
4. Total pages is `Math.ceil(total / pageSize)`. Use at least 1, so an empty list still has page 1.
5. If the rows change and the current page no longer exists, clamp the page to the last page.

## Solution

```typescript
export interface Employee { id: number; name: string; city: string; salary: number; }
type SortKey = keyof Employee;

@Component({ selector: 'app-employee-table', templateUrl: './employee-table.component.html' })
export class EmployeeTableComponent {
  rows = input.required<Employee[]>();
  pageSize = 10;

  private page = signal(1);
  sortKey = signal<SortKey>('name');
  sortAsc = signal(true);

  totalPages = computed(() => Math.max(1, Math.ceil(this.rows().length / this.pageSize)));
  currentPage = computed(() => Math.min(this.page(), this.totalPages())); // clamp if rows shrink

  sorted = computed(() => {
    const key = this.sortKey();
    const dir = this.sortAsc() ? 1 : -1;
    // copy first: sort() changes the array in place, and the input belongs to the parent
    return [...this.rows()].sort((a, b) => (a[key] > b[key] ? 1 : a[key] < b[key] ? -1 : 0) * dir);
  });

  pageRows = computed(() => {
    const start = (this.currentPage() - 1) * this.pageSize;
    return this.sorted().slice(start, start + this.pageSize);
  });

  from = computed(() => (this.rows().length === 0 ? 0 : (this.currentPage() - 1) * this.pageSize + 1));
  to = computed(() => Math.min(this.currentPage() * this.pageSize, this.rows().length));

  goTo(p: number) { this.page.set(Math.min(Math.max(1, p), this.totalPages())); }

  sortBy(key: SortKey) {
    if (this.sortKey() === key) this.sortAsc.update(asc => !asc); // second click flips the order
    else { this.sortKey.set(key); this.sortAsc.set(true); }
    this.page.set(1);                                              // a new order starts at page 1
  }
}
```

The template:

```html
<table>
  <thead>
    <tr>
      <th (click)="sortBy('name')">Name</th>
      <th (click)="sortBy('city')">City</th>
      <th (click)="sortBy('salary')">Salary</th>
    </tr>
  </thead>
  <tbody>
    @for (e of pageRows(); track e.id) {
      <tr><td>{{ e.name }}</td><td>{{ e.city }}</td><td>{{ e.salary }}</td></tr>
    } @empty {
      <tr><td colspan="3">No employees.</td></tr>
    }
  </tbody>
</table>

<p>Showing {{ from() }} to {{ to() }} of {{ rows().length }}</p>
<button (click)="goTo(currentPage() - 1)" [disabled]="currentPage() === 1">Previous</button>
<span>Page {{ currentPage() }} of {{ totalPages() }}</span>
<button (click)="goTo(currentPage() + 1)" [disabled]="currentPage() === totalPages()">Next</button>
```

**Cost:** sorting is O(n log n), and it runs only when the rows or the sort change. Moving to another page costs O(page size), because `computed` reuses the sorted list.

## Dry run

95 rows, page size 10.

1. `totalPages` = `Math.ceil(95 / 10)` = `Math.ceil(9.5)` = `10`.
2. Page 1: start = `0`. `slice(0, 10)` gives rows 1 to 10. `from` = 1, `to` = 10.
3. The user clicks Next twice. Page 3: start = `(3 - 1) * 10` = `20`. `slice(20, 30)` gives rows 21 to 30. The text says "Showing 21 to 30 of 95".
4. Page 10: start = `90`. `slice(90, 100)` gives only 5 rows, 91 to 95. `to` = `Math.min(100, 95)` = `95`. Next is disabled.
5. The parent now passes only 25 rows. `totalPages` becomes 3. `currentPage` = `Math.min(10, 3)` = `3`. The table shows rows 21 to 25, not an empty page.

## Edge cases

- **Empty list:** total pages is 1, "Showing 0 to 0 of 0", and both buttons are disabled.
- **Exactly 10 rows:** `Math.ceil(10 / 10)` is 1, so there is no empty second page.
- **Rows shrink:** the clamp in `currentPage` avoids a blank page.
- **Sorting text in Indian languages or mixed case:** use `a.name.localeCompare(b.name)` for text columns. The `>` operator compares character codes.
- **Equal values:** they may stay in any order. Add a second sort key, like `id`, if the order must be stable.

## Follow-up versions

- "The list has 50,000 rows." Do not send all rows to the browser. Page on the server (Problem 3). For long lists without pages, use Angular CDK virtual scroll.
- "Let the user pick 10, 25 or 50 rows per page." Make `pageSize` a signal and reset the page to 1 when it changes.
- "Keep the page in the URL, so Back works." Read and write `?page=3` with the router's query parameters.
- **Angular Material:** `MatTableDataSource` with `MatPaginator` and `MatSort` does this for you. Interviewers usually want to see that you can write it yourself first.
- **Angular 2 to 16:** use getters or RxJS `combineLatest` instead of `computed`, and `*ngFor` instead of `@for`.

## Remember this

- Sort first, then slice.
- start = `(page - 1) * pageSize`; total pages = `Math.max(1, Math.ceil(n / pageSize))`.
- Copy before `sort()`, and clamp the page when the data shrinks.

## Problem 3: Search and paging on the server

Now there are 2 lakh products in SQL Server. Join Problems 1 and 2. The API returns one page and the total count. A new search must go back to page 1.

## What the interviewer is checking

- Do you page on the server, so the browser gets only 10 rows?
- Does a new search reset the page to 1?
- Does the API protect itself from `pageSize=100000`?
- Does the SQL query have a stable `ORDER BY`, so rows do not jump between pages?

## Think before you code

1. The API takes `q`, `page` and `pageSize`, and returns `{ items, totalCount }`.
2. EF Core turns `Skip` and `Take` into `OFFSET ... FETCH NEXT` in SQL Server. Paging needs an `ORDER BY`. Add the `Id` as a tie-breaker, so the order is the same on every call.
3. On the client, each new search text starts a new stream of page numbers. That stream starts at page 1.
4. `switchMap` on the outer search text throws away the old page stream. So the page resets by design.
5. A second `switchMap` makes the HTTP call for each page and cancels stale ones.

## Solution

The ASP.NET Core endpoint:

```csharp
// ProductsController.cs (ASP.NET Core 8+, EF Core 8+)
public record ProductDto(int Id, string Name, decimal Price);
public record PagedResult<T>(IReadOnlyList<T> Items, int TotalCount);

[HttpGet]
public async Task<ActionResult<PagedResult<ProductDto>>> Search(
    string? q, int page = 1, int pageSize = 10, CancellationToken ct = default)
{
    page = Math.Max(page, 1);
    pageSize = Math.Clamp(pageSize, 1, 100);           // never let a client ask for every row

    var query = _db.Products.AsNoTracking();
    if (!string.IsNullOrWhiteSpace(q))
        query = query.Where(p => p.Name.Contains(q));  // SQL Server runs a LIKE '%text%' style search

    var total = await query.CountAsync(ct);
    var items = await query
        .OrderBy(p => p.Name).ThenBy(p => p.Id)        // stable order for paging
        .Skip((page - 1) * pageSize).Take(pageSize)    // OFFSET ... FETCH NEXT ... ROWS ONLY
        .Select(p => new ProductDto(p.Id, p.Name, p.Price))
        .ToListAsync(ct);                              // ct stops the query if the browser cancels

    return new PagedResult<ProductDto>(items, total);
}
```

The Angular component:

```typescript
@Component({ selector: 'app-product-browser', imports: [ReactiveFormsModule], templateUrl: './product-browser.component.html' })
export class ProductBrowserComponent {
  private api = inject(ProductService);
  readonly pageSize = 10;
  search = new FormControl('', { nonNullable: true });
  private pageChange$ = new Subject<number>();

  state = toSignal(
    this.search.valueChanges.pipe(
      startWith(''), map(t => t.trim()), debounceTime(300), distinctUntilChanged(),
      switchMap(q => this.pageChange$.pipe(
        startWith(1),                                  // every new search starts at page 1
        switchMap(page => this.api.search(q, page, this.pageSize).pipe(
          map(r => ({ loading: false, page, items: r.items, total: r.totalCount, error: '' })),
          catchError(() => of({ loading: false, page, items: [] as Product[], total: 0, error: 'Could not load.' })),
          startWith({ loading: true, page, items: [] as Product[], total: 0, error: '' }),
        )),
      )),
    ),
    { initialValue: { loading: true, page: 1, items: [] as Product[], total: 0, error: '' } },
  );

  totalPages = computed(() => Math.max(1, Math.ceil(this.state().total / this.pageSize)));
  goTo(page: number) { this.pageChange$.next(page); }
}
```

The template reuses the table and buttons from Problem 2. It reads `state().items`, `state().page` and `totalPages()`.

**Cost:** the browser holds only one page. On the server, `COUNT` and `OFFSET` both scan the matching rows. That is fine for early pages. For very deep pages, see "Follow-up versions".

## Dry run

1. Page load: `''` passes the debounce. The inner stream starts with page 1. The API is called with `q='', page=1`.
2. The user clicks Next. `goTo(2)` pushes `2` into `pageChange$`. The inner `switchMap` calls the API with `page=2`.
3. The user types "phone". After 300 ms, `phone` reaches the outer `switchMap`.
4. The outer `switchMap` drops the old page stream. It starts a new one with `startWith(1)`. The API is called with `q='phone', page=1`.
5. The API returns 37 products and the first 10 rows. `totalPages` = `Math.ceil(37 / 10)` = `4`.
6. In SQL Server, page 2 runs `ORDER BY Name, Id OFFSET 10 ROWS FETCH NEXT 10 ROWS ONLY`.

## Edge cases

- **A new search while on page 4:** the page resets to 1, by design of the nested `switchMap`.
- **Rows added or deleted between page clicks:** offset paging can show a row twice or skip one. Tell the interviewer, and mention keyset paging below.
- **`pageSize=0` or `page=-5`:** the API clamps both values.
- **Search text with `%` or `_`:** EF Core escapes these for `Contains` in recent versions, but check your version. With raw SQL, always use parameters.
- **Slow `LIKE '%text%'`:** a leading `%` cannot use a normal index. For large tables, mention SQL Server Full-Text Search or Azure AI Search.

## Follow-up versions

- **.NET Framework 4.x with Web API 2 and EF6:** the same LINQ works. EF6 also needs `OrderBy` before `Skip`, or it throws. Return `IHttpActionResult` with `Ok(result)`.
- **SQL Server 2008 and older:** there is no `OFFSET FETCH`. Use `ROW_NUMBER() OVER (ORDER BY ...)` in a CTE and filter by row number.
- **Keyset paging:** for deep pages, send the last seen `(Name, Id)` and query `WHERE` rows come after it. This uses the index and is fast at any depth.
- "Avoid the extra COUNT query." Return `hasMore` instead of a total, by asking for `pageSize + 1` rows.
- See [API versioning, pagination and filtering](../05-aspnet-core/api-versioning-pagination-and-filtering.md) for API design questions.

## Remember this

- Page on the server: `OrderBy`, then `Skip` and `Take`, with a stable tie-breaker.
- Clamp `pageSize` on the server.
- On the client, nest the page stream inside the search `switchMap` with `startWith(1)`, so a new search resets the page.
