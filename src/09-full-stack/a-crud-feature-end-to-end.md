# A CRUD feature end to end

> Type: A · Level: Mid · Asked in: full stack, backend, frontend · Checked on: 2026-12-22

## Why this exists

Most of your work is CRUD: create, read, update and delete. A typical task reads like this: "Admins need a Products screen to add, edit and delete products". For it you touch SQL Server, EF Core, the API, Angular services, a list screen and a form.

Interviewers ask you to build such a feature "from the table to the screen". They check that you know the order of work, the right status codes and where validation goes. Senior interviewers also ask what happens when two users edit the same row at the same time.

This page builds one feature, Products, through every layer. For the API alone, see [Coding round: build a CRUD API](../05-aspnet-core/coding-round-build-a-crud-api.md).

## The idea in plain words

Think of a ration card office.

- The big register in the back room is the SQL Server table.
- The clerk who writes in the register is EF Core.
- The counter window, with fixed forms for "new card", "change address" and "cancel card", is the API.
- The form you fill at home is the Angular reactive form.
- Each register page has a stamp with a number. If your form carries an old stamp number, the clerk says, "Someone changed this page after you saw it." That is **optimistic concurrency** with `rowversion`.

A **CRUD feature end to end** means one feature built through every layer. The database stores it, the API exposes it, and Angular lets the user see and change it.

## How it works

Build it from the bottom up. Each layer then has something real to call.

1. **Table.** Create `dbo.Products` in SQL Server with a primary key, constraints and a `ROWVERSION` column. SQL Server changes a **rowversion** value by itself every time the row changes.
2. **Entity and DbContext.** Add a `Product` class and a `DbSet<Product>`. Configure precision, the concurrency token and a soft-delete filter. Create a migration.
3. **DTOs.** Make separate classes for what the API sends and receives. A **DTO** (data transfer object) holds only the fields one screen needs. It keeps your database shape private.
4. **Endpoints.** Add a controller with five actions. Each one returns the right status code:

| Action | HTTP | Success code |
| --- | --- | --- |
| List | `GET /api/products` | 200 OK |
| Get one | `GET /api/products/5` | 200 OK, or 404 Not Found |
| Create | `POST /api/products` | 201 Created, with a `Location` header |
| Update | `PUT /api/products/5` | 204 No Content, or 409 Conflict |
| Delete | `DELETE /api/products/5` | 204 No Content, or 404 Not Found |

5. **Validation.** Data annotations on the DTO. With `[ApiController]`, a bad body returns `400` with a **ValidationProblemDetails** body. That body is a standard JSON error shape with an `errors` list per field.
6. **Angular service.** One service wraps the five calls with `HttpClient`.
7. **List screen.** It loads the list, shows it with `@for`, and has Edit and Delete buttons.
8. **Form screen.** One reactive form serves both "new" and "edit". It validates in the browser, shows server errors, and handles 409.
9. **Concurrency.** The API sends `rowVersion` with each product. Angular keeps it and sends it back on save. If the row changed in between, the API returns 409.

```mermaid
flowchart LR
    L[Angular list screen] -->|GET| API[ProductsController]
    F[Angular form screen] -->|POST / PUT with rowVersion| API
    L -->|DELETE| API
    API -->|DTO in, DTO out| EF[EF Core DbContext]
    EF -->|INSERT / UPDATE ... WHERE RowVersion = @old| DB[(SQL Server dbo.Products)]
    API -.->|400 field errors / 409 conflict| F
```

## Code you would write at work

**The table** (SQL Server 2008 and later for the filtered index):

```sql
CREATE TABLE dbo.Products
(
    Id         INT IDENTITY(1,1) PRIMARY KEY,
    Name       NVARCHAR(100) NOT NULL,
    Price      DECIMAL(10,2) NOT NULL CONSTRAINT CK_Products_Price CHECK (Price >= 0),
    CategoryId INT           NOT NULL REFERENCES dbo.Categories(Id),
    IsDeleted  BIT           NOT NULL CONSTRAINT DF_Products_IsDeleted DEFAULT 0,
    RowVersion ROWVERSION    NOT NULL            -- changes on every update, for concurrency
);
-- Unique names only among live rows, so a deleted name can be used again
CREATE UNIQUE INDEX UX_Products_Name ON dbo.Products(Name) WHERE IsDeleted = 0;
```

**Entity, configuration and DTOs** (EF Core 6 and later):

```csharp
public class Product
{
    public int Id { get; set; }
    public string Name { get; set; } = "";
    public decimal Price { get; set; }
    public int CategoryId { get; set; }
    public bool IsDeleted { get; set; }
    [Timestamp] public byte[] RowVersion { get; set; } = Array.Empty<byte>(); // concurrency token
}

// In AppDbContext.OnModelCreating
modelBuilder.Entity<Product>().Property(p => p.Price).HasPrecision(10, 2);
modelBuilder.Entity<Product>().HasQueryFilter(p => !p.IsDeleted); // every query hides deleted rows

// What the API sends and receives. byte[] travels as a Base64 string in JSON.
public record ProductDto(int Id, string Name, decimal Price, int CategoryId, byte[] RowVersion);
public record CreateProductDto(
    [Required, StringLength(100)] string Name,
    [Range(0.0, 1_000_000.0)] decimal Price,
    int CategoryId);
public record UpdateProductDto(
    [Required, StringLength(100)] string Name,
    [Range(0.0, 1_000_000.0)] decimal Price,
    int CategoryId,
    [Required] byte[] RowVersion);   // the version the user saw
```

**Read endpoints.** Project straight to the DTO, so EF Core reads only needed columns:

```csharp
[ApiController, Route("api/products"), Authorize]
public class ProductsController(AppDbContext db) : ControllerBase   // bigger apps put a service here
{
    [HttpGet]
    public Task<List<ProductDto>> GetAll(CancellationToken ct) =>
        db.Products.AsNoTracking()                      // read-only, no change tracking cost
            .OrderBy(p => p.Name)
            .Select(p => new ProductDto(p.Id, p.Name, p.Price, p.CategoryId, p.RowVersion))
            .ToListAsync(ct);

    [HttpGet("{id:int}")]
    public async Task<ActionResult<ProductDto>> Get(int id, CancellationToken ct)
    {
        var dto = await db.Products.AsNoTracking().Where(p => p.Id == id)
            .Select(p => new ProductDto(p.Id, p.Name, p.Price, p.CategoryId, p.RowVersion))
            .SingleOrDefaultAsync(ct);
        return dto is null ? NotFound() : dto;
    }
```

**Write endpoints.** The update sends the old rowversion, so a stale save fails:

```csharp
    [HttpPost]
    public async Task<ActionResult<ProductDto>> Create(CreateProductDto dto, CancellationToken ct)
    {
        var p = new Product { Name = dto.Name, Price = dto.Price, CategoryId = dto.CategoryId };
        db.Products.Add(p);
        await db.SaveChangesAsync(ct);                 // SQL Server fills Id and RowVersion
        // A duplicate name breaks the unique index here. Map that error to 409 (see Mistakes).
        return CreatedAtAction(nameof(Get), new { id = p.Id },
            new ProductDto(p.Id, p.Name, p.Price, p.CategoryId, p.RowVersion));
    }

    [HttpPut("{id:int}")]
    public async Task<IActionResult> Update(int id, UpdateProductDto dto, CancellationToken ct)
    {
        var p = await db.Products.SingleOrDefaultAsync(x => x.Id == id, ct);
        if (p is null) return NotFound();
        (p.Name, p.Price, p.CategoryId) = (dto.Name, dto.Price, dto.CategoryId);

        // EF adds "WHERE RowVersion = @seen". If someone saved first, 0 rows change.
        db.Entry(p).Property(x => x.RowVersion).OriginalValue = dto.RowVersion;
        try { await db.SaveChangesAsync(ct); }
        catch (DbUpdateConcurrencyException)
        {
            return Problem(statusCode: 409, detail: "Someone else changed this product. Reload it.");
        }
        return NoContent();
    }

    [HttpDelete("{id:int}")]
    public async Task<IActionResult> Delete(int id, CancellationToken ct)
    {
        var p = await db.Products.SingleOrDefaultAsync(x => x.Id == id, ct);
        if (p is null) return NotFound();
        p.IsDeleted = true;                            // soft delete keeps history and foreign keys safe
        await db.SaveChangesAsync(ct);
        return NoContent();
    }
}
```

**Angular service** (Angular 17 and later):

```typescript
export interface Product {
  id: number; name: string; price: number; categoryId: number;
  rowVersion: string;                  // byte[] arrives as a Base64 string; send it back as is
}
export type ProductInput = Omit<Product, 'id' | 'rowVersion'>;

@Injectable({ providedIn: 'root' })
export class ProductService {
  private http = inject(HttpClient);
  private url = '/api/products';

  getAll() { return this.http.get<Product[]>(this.url); }
  get(id: number) { return this.http.get<Product>(`${this.url}/${id}`); }
  create(p: ProductInput) { return this.http.post<Product>(this.url, p); }
  update(id: number, p: ProductInput & { rowVersion: string }) {
    return this.http.put<void>(`${this.url}/${id}`, p);
  }
  delete(id: number) { return this.http.delete<void>(`${this.url}/${id}`); }
}
```

**List screen** (Angular 19 and later, where components are standalone by default):

```typescript
@Component({
  selector: 'app-product-list',
  imports: [RouterLink, CurrencyPipe],
  template: `
    <a routerLink="new">Add product</a>
    @for (p of products(); track p.id) {
      <div>
        {{ p.name }} - {{ p.price | currency: 'INR' }}
        <a [routerLink]="[p.id]">Edit</a>
        <button (click)="remove(p)">Delete</button>
      </div>
    } @empty { <p>No products yet.</p> }`
})
export class ProductListComponent {
  private api = inject(ProductService);
  products = signal<Product[]>([]);

  constructor() { this.api.getAll().subscribe(list => this.products.set(list)); }

  remove(p: Product) {
    if (!confirm(`Delete ${p.name}?`)) return;
    this.api.delete(p.id).subscribe(() =>                    // update the local list, no second GET
      this.products.update(list => list.filter(x => x.id !== p.id)));
  }
}
```

**Form screen.** One form for new and edit. It shows server field errors and the 409 message:

```typescript
export class ProductFormComponent {
  private api = inject(ProductService);
  private router = inject(Router);
  private id = Number(inject(ActivatedRoute).snapshot.paramMap.get('id')) || null; // null on "new"
  private rowVersion = '';
  error = signal<string | null>(null);

  form = inject(NonNullableFormBuilder).group({
    name: ['', [Validators.required, Validators.maxLength(100)]],  // same rules as the DTO
    price: [0, [Validators.required, Validators.min(0)]],
    categoryId: [0, Validators.required]
  });

  constructor() {
    if (this.id) this.api.get(this.id).subscribe(p => {
      this.rowVersion = p.rowVersion;                     // keep it to send back on save
      this.form.patchValue(p);                            // extra fields like id are ignored
    });
  }

  save() {
    if (this.form.invalid) { this.form.markAllAsTouched(); return; }
    const value = this.form.getRawValue();
    const call: Observable<unknown> = this.id
      ? this.api.update(this.id, { ...value, rowVersion: this.rowVersion })
      : this.api.create(value);
    call.subscribe({
      next: () => this.router.navigate(['/products']),
      error: (e: HttpErrorResponse) => this.showServerErrors(e)
    });
  }

  private showServerErrors(e: HttpErrorResponse) {
    if (e.status === 409) { this.error.set('Someone else changed this product. Reload it.'); return; }
    // 400 body: { errors: { "Name": ["The Name field is required."] } }
    for (const [key, msgs] of Object.entries<string[]>(e.error?.errors ?? {})) {
      const control = this.form.get(key.charAt(0).toLowerCase() + key.slice(1)); // "Name" -> "name"
      control?.setErrors({ server: msgs[0] });
    }
  }
}
```

The routes reuse one form component for both cases:

```typescript
export const routes: Routes = [
  { path: 'products', component: ProductListComponent },
  { path: 'products/new', component: ProductFormComponent },
  { path: 'products/:id', component: ProductFormComponent }
];
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS (1.x) | `$http` or `$resource` (from `ngResource`) for CRUD calls. `ng-model` forms with `ng-repeat` lists. | "In AngularJS, `$resource` gave us query, get, save and delete for one URL." |
| Angular 2 to 13 | `HttpClient` and reactive forms. Form values are `any`, so typos in field names are not caught. | "Older reactive forms were untyped, so we added our own interfaces." |
| Angular 14 to 16 | **Typed reactive forms**. `NonNullableFormBuilder` keeps fields non-null. Signals arrive in 16. | "Since Angular 14 the form value has a real type." |
| Angular 17 and later | `@for` and `@if` built-in control flow. Signals hold screen state. Standalone is the default from 19. | "We use `@for` with `track`, and a signal for the list." |
| .NET Framework 4.x: Web API 2 + EF6 | `ApiController` with `IHttpActionResult`: `Ok()`, `NotFound()`, `CreatedAtRoute()`, `Conflict()`. You check `ModelState.IsValid` yourself. EF6 supports `[Timestamp]` and throws `DbUpdateConcurrencyException`. | "In our 4.6.1 app we checked `ModelState` in a filter, and used `[Timestamp]` in EF6 for concurrency." |
| ASP.NET Core 2.2 and later | `[ApiController]` returns 400 with ValidationProblemDetails by itself. `ActionResult<T>` lets one action return a DTO or an error. | "With `[ApiController]`, invalid bodies never reach the action." |
| EF Core 7 and later | `ExecuteUpdateAsync` and `ExecuteDeleteAsync` change rows in one SQL statement without loading them. | "For bulk soft delete, `ExecuteUpdateAsync` runs one UPDATE with no tracking." |

## Interview questions

### Q1. Walk me through how you build a CRUD feature, from table to screen.

**Say this first:** I start with the table and constraints in SQL Server, then the EF Core entity and a migration. Next come the DTOs and a controller with five endpoints and correct status codes. On the Angular side I add a service, a list screen and one reactive form for create and edit.

<details>
<summary>Deeper answer</summary>

Add the details that show experience:

- **Database:** a `CHECK` constraint for price, a foreign key for category, a unique index, and `ROWVERSION` for concurrency.
- **API:** DTOs, not entities. `AsNoTracking` and projection for reads. 201 with `CreatedAtAction` for create, 204 for update and delete, 404 when missing, 409 on a conflict.
- **Validation:** in both places. Angular validators for quick feedback, data annotations on the DTO for real safety.
- **Angular:** a typed service, signals for state, field errors mapped from ValidationProblemDetails, and a clear message on 409.
- **Tests:** unit tests for the service logic, and an integration test per endpoint.

</details>

**Follow-ups:**
- Would you put the logic in the controller or a service?
- How do you test the API endpoints?

**Avoid saying:** "I generate it with scaffolding and that is it." Scaffolding is a start. Interviewers want your choices.

### Q2. Why use DTOs instead of returning EF entities?

**Say this first:** DTOs let me control exactly what goes in and out. They stop over-posting, where a user sets a field like `IsAdmin` that they should not touch. They also avoid JSON loops from navigation properties and keep the database shape private.

<details>
<summary>Deeper answer</summary>

- **Over-posting** (also called mass assignment): if the action binds straight to an entity, a client can send extra fields. A DTO has only the fields the user may change.
- **Loops and size:** `Product.Category.Products...` can loop forever or load a huge graph.
- **Stable contract:** you can rename a column without breaking the Angular app.
- **Different shapes:** create needs no `Id` or `RowVersion`. Update needs `RowVersion`. Reads may join category names.

Map by hand, with a small extension method, or with a library like AutoMapper or Mapster.

</details>

**Follow-ups:**
- Do you use AutoMapper? What are its downsides?
- What is projection with `Select`, and why is it faster?

**Avoid saying:** "DTOs are only for performance." The main reasons are safety and a stable contract.

### Q3. Which status codes do you return for each CRUD operation?

**Say this first:** GET returns 200, or 404 if the item is missing. POST returns 201 Created with a `Location` header and the new item. PUT and DELETE return 204 No Content, 404 if missing, and 409 if there is a conflict.

<details>
<summary>Deeper answer</summary>

- **400 Bad Request:** the body failed validation. Send ValidationProblemDetails.
- **401 and 403:** not signed in, or signed in but not allowed.
- **409 Conflict:** a concurrency clash, or a duplicate unique value.
- **422 Unprocessable Entity:** some teams use it for business rule errors. Pick one style and use it everywhere.

`CreatedAtAction(nameof(Get), new { id }, dto)` builds the `Location` URL for you.

</details>

**Follow-ups:**
- Should DELETE of a missing item return 404 or 204?
- When do you return 200 from a PUT?

**Avoid saying:** "We always return 200 and put a success flag in the body." It hides errors from interceptors, caches and monitoring.

### Q4. What is the difference between PUT and PATCH?

**Say this first:** PUT replaces the whole resource with what you send. PATCH changes only the fields you send. PUT is idempotent: sending it twice gives the same result.

<details>
<summary>Deeper answer</summary>

For a normal edit form, PUT is simplest, because the form sends all fields anyway. PATCH helps when many clients change different fields, or the object is large.

ASP.NET Core supports **JSON Patch** (a list of operations like `replace /price`) through `JsonPatchDocument<T>`. Many teams instead accept a DTO with nullable fields and change only non-null ones. That is simpler, but then you cannot set a field to null on purpose.

</details>

**Follow-ups:**
- Is POST idempotent?
- How would you make a POST safe to retry?

**Avoid saying:** "PUT is for update and POST is for insert, and PATCH is the same as PUT." The difference is full versus partial change.

### Q5. Two users edit the same product at the same time. What happens?

**Say this first:** Without protection, the last save wins and the first user's change is lost. I use optimistic concurrency with a `ROWVERSION` column. The API checks the version the user saw, and returns 409 if the row changed, so Angular asks the user to reload.

<details>
<summary>Deeper answer</summary>

1. The GET returns `rowVersion` as a Base64 string.
2. Angular keeps it and sends it back in the PUT.
3. The API sets it as the **original value**. EF Core runs `UPDATE ... WHERE Id = @id AND RowVersion = @seen`.
4. If another user saved first, the version changed, so 0 rows match. EF Core throws `DbUpdateConcurrencyException`.
5. The API returns 409. Angular shows "Someone else changed this product."

This is **optimistic** because it does not lock the row while the user edits. **Pessimistic** locking holds a lock, which does not fit web apps where users leave forms open. See [Concurrency: rowversion and optimistic locking](../06-data/concurrency-rowversion-and-optimistic-locking.md).

</details>

**Follow-ups:**
- What if you have no rowversion column? (a `[ConcurrencyCheck]` on chosen columns)
- How would you show the user both versions to merge?

**Avoid saying:** "SQL Server locks the row, so this cannot happen". A web save is a new short transaction, so the lock is gone long before the second save.

### Q6. Where do you validate: in Angular or in the API?

**Say this first:** In both. Angular validation gives fast feedback but anyone can skip it. The API validation is the real check. The database constraints are the last safety net.

<details>
<summary>Deeper answer</summary>

- **Angular:** `Validators.required`, `maxLength`, custom validators. Disable Save while invalid, or call `markAllAsTouched()` on submit.
- **API:** data annotations or FluentValidation on the DTO. Business rules, like "price cannot drop by more than 50%", go in the service.
- **SQL Server:** `NOT NULL`, `CHECK`, foreign keys, unique indexes. A unique index also handles a race between two users adding the same name.

Map API errors back to fields. Read `errors` from ValidationProblemDetails and call `setErrors` on the matching control.

</details>

**Follow-ups:**
- How do you share validation rules between Angular and .NET?
- How do you return a unique-name error as a nice message?

**Avoid saying:** "Angular validates, so the API does not need to." Postman and scripts skip Angular.

### Q7. After a save, how do you refresh the list?

**Say this first:** Either reload the list from the API, or update the local list from the response. Reloading is simple and always correct. Updating locally is faster, so I use it for simple cases like delete.

<details>
<summary>Deeper answer</summary>

- **Reload:** call `getAll()` again. Good when the server adds data, like computed totals or sort order.
- **Local update:** use the created item from the 201 body, or remove the deleted ID, with `signal.update()`.
- **Optimistic UI:** update the screen first, then call the API, and undo on error. It feels fast but needs care.
- **Shared state:** if several screens show products, keep the list in one service with a signal, or use NgRx or a signal store.

</details>

**Follow-ups:**
- How would other users see the change? (polling or SignalR)
- What is optimistic UI, and when is it risky?

**Avoid saying:** "I reload the whole page." It throws away the SPA's state and feels slow.

### Q8. Hard delete or soft delete?

**Say this first:** Hard delete removes the row. Soft delete sets a flag like `IsDeleted` and hides the row. I use soft delete when we need history or audit, or when other tables point to the row.

<details>
<summary>Deeper answer</summary>

Soft delete with EF Core uses a **global query filter**: `HasQueryFilter(p => !p.IsDeleted)`. Every query then skips deleted rows. Use `IgnoreQueryFilters()` for admin or audit screens.

Costs of soft delete: tables grow, unique indexes must become **filtered indexes** (`WHERE IsDeleted = 0`), and every raw SQL query must remember the flag. For legal deletion of personal data, you may still need a real delete. SQL Server **temporal tables** are another way to keep history.

</details>

**Follow-ups:**
- How do you hard delete a row that other tables reference?
- What are temporal tables?

**Avoid saying:** "Soft delete is always better." It adds cost and can break privacy rules.

### Q9. How would you build the same feature in .NET Framework 4.6.1?

**Say this first:** I would use a Web API 2 `ApiController` returning `IHttpActionResult`, and EF6 for data. The flow is the same. The main difference is that I check `ModelState.IsValid` myself, often in a global action filter.

<details>
<summary>Deeper answer</summary>

```csharp
// Web API 2 on .NET Framework 4.6.1
[RoutePrefix("api/products")]
public class ProductsController : ApiController
{
    private readonly AppDbContext _db;  // EF6, injected by Autofac or Unity
    public ProductsController(AppDbContext db) => _db = db;

    // The Get action has [Route("{id:int}", Name = "GetProduct")]
    [HttpPost, Route("")]
    public async Task<IHttpActionResult> Create(CreateProductDto dto)
    {
        if (!ModelState.IsValid) return BadRequest(ModelState);   // no automatic 400 in Web API 2
        var p = new Product { Name = dto.Name, Price = dto.Price, CategoryId = dto.CategoryId };
        _db.Products.Add(p);
        await _db.SaveChangesAsync();
        return CreatedAtRoute("GetProduct", new { id = p.Id }, p.Id);
    }
}
```

EF6 has `[Timestamp]` and `DbUpdateConcurrencyException` too. EF6 has no built-in global query filter, so soft delete needs a library or a `Where` in each query.

</details>

**Follow-ups:**
- How do you return 204 in Web API 2? (`StatusCode(HttpStatusCode.NoContent)`)
- How do you add a global validation filter in Web API 2?

**Avoid saying:** "Web API 2 cannot do async." It supports `async Task<IHttpActionResult>`.

## Mistakes in real projects

1. **Binding the request straight to the entity.** Users over-post fields like `IsDeleted`. Fix: separate create and update DTOs.
2. **Lost updates.** No concurrency check, so the last save silently wins. Fix: `ROWVERSION` with `[Timestamp]` and a 409 path in Angular.
3. **Loading whole entities for lists.** The list loads every column and related data. Fix: `AsNoTracking()` and `Select` into a DTO.
4. **Server errors shown as "Something went wrong".** Field errors from the API never reach the form. Fix: map ValidationProblemDetails `errors` to form controls.
5. **No unique index, only an "if exists" check.** Two users add the same name at the same moment, and both pass the check. Fix: a unique index in SQL Server, and turn the duplicate key error into a 409.

## Compare with

| | Optimistic concurrency (rowversion) | Pessimistic locking |
| --- | --- | --- |
| When it checks | At save time | When the user opens the record |
| Locks held while editing | None | Yes, for the whole edit |
| What the loser sees | 409, "someone changed this" | Waits, or "record is locked" |
| Fits web apps | Yes | Rarely; users leave forms open |
| How in SQL Server | `ROWVERSION` column, `WHERE RowVersion = @seen` | `UPDLOCK` hints, or a "locked by" column |

## Where I used this

- Name one CRUD screen you built. What was the hardest part: validation, concurrency or performance?
- Did you ever lose a user's change because two people saved at once? How did you fix it?
- Did your project use soft delete? How did you hide deleted rows everywhere?
- How did you show API validation errors next to the right form field?

## Remember this

- Build bottom up: table, entity and migration, DTOs, controller, Angular service, list, form.
- Status codes: 200 read, 201 create with `Location`, 204 update and delete, 400, 404, 409.
- DTOs stop over-posting and JSON loops. Separate create and update DTOs.
- `ROWVERSION` plus `[Timestamp]` gives 409 instead of a lost update.
- Validate in Angular for speed, in the API for safety, and in SQL Server as the last net.
