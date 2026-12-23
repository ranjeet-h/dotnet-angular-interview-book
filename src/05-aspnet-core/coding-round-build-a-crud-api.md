# Coding round: build a CRUD API

> Type: B · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

Many .NET interviews in India have a live coding round or a take-home task like this one. You get 45 to 90 minutes and a shared screen or a GitHub repo. The interviewer wants a working API, but they also watch how you structure it and what you say while you code.

**The task:** "Build a Products API on SQL Server. It should list products with paging and search, get one product, create, update and delete. Handle bad input, missing records, duplicate names and two users editing at once."

**CRUD** means Create, Read, Update and Delete, the four basic data actions.

This page builds the API in four steps. Each step is one problem. The code is for ASP.NET Core 8 and later with EF Core 8 and SQL Server. It uses primary constructors (C# 12). On .NET 6 or 7, write a normal constructor instead. The [next page](coding-round-add-tests-to-the-crud-api.md) adds tests to this same code.

The project layout you will build:

```text
ProductsApi/
  Program.cs
  Data/AppDbContext.cs
  Models/Product.cs
  Contracts/ProductContracts.cs     <- DTOs: what goes in and out over HTTP
  Services/IProductService.cs
  Services/ProductService.cs
  Controllers/ProductsController.cs
```

## Problem 1: Set up the model, database and app

Create the `Product` entity, the EF Core `DbContext`, the request and response types, the service interface and `Program.cs`. The database is SQL Server.

## What the interviewer is checking

- Do you keep the database entity separate from the API contract (the DTOs)?
- Do you set column sizes, money precision and a unique index, or leave EF defaults?
- Do you plan for concurrent edits from the start, with a `rowversion` column?
- Do you register services with the right lifetime?

## Think before you code

1. The entity `Product` maps to the SQL table. It has `Id`, `Name`, `Price`, `Stock` and `RowVersion`.
2. **DTOs** (data transfer objects) are the shapes the API sends and receives. They protect the table from over-posting, which is when a client sets fields it should not, like `Id`.
3. A **rowversion** column is a number SQL Server changes on every update. We use it to detect two users editing the same row.
4. A service class holds the data logic. The controller only maps HTTP to service calls. This also makes testing easy.
5. Say this plan out loud before you type. Interviewers like to hear it.

## Solution

The entity and the `DbContext`:

```csharp
// Models/Product.cs
public class Product
{
    public int Id { get; set; }
    public string Name { get; set; } = "";
    public decimal Price { get; set; }
    public int Stock { get; set; }
    public byte[] RowVersion { get; set; } = null!;   // SQL Server fills this
}

// Data/AppDbContext.cs
public class AppDbContext(DbContextOptions<AppDbContext> options) : DbContext(options)
{
    public DbSet<Product> Products => Set<Product>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        var product = modelBuilder.Entity<Product>();
        product.Property(p => p.Name).HasMaxLength(100);   // nvarchar(100), not nvarchar(max)
        product.HasIndex(p => p.Name).IsUnique();          // the database stops duplicate names
        product.Property(p => p.Price).HasPrecision(18, 2); // decimal(18,2) for money
        product.Property(p => p.RowVersion).IsRowVersion(); // used for optimistic concurrency
    }
}
```

The contracts. Validation attributes sit on the request types, not on the entity:

```csharp
// Contracts/ProductContracts.cs
using System.ComponentModel.DataAnnotations;

public record ProductDto(int Id, string Name, decimal Price, int Stock, string Version);

public record CreateProductRequest(
    [Required, StringLength(100, MinimumLength = 2)] string Name,
    [Range(0.01, 1_000_000)] decimal Price,
    [Range(0, 100_000)] int Stock);

public record UpdateProductRequest(
    [Required, StringLength(100, MinimumLength = 2)] string Name,
    [Range(0.01, 1_000_000)] decimal Price,
    [Range(0, 100_000)] int Stock,
    [Required, Base64String] string Version);   // the version the client read (.NET 8 and later check the Base64)

public record PagedResult<T>(IReadOnlyList<T> Items, int Page, int PageSize, int TotalCount);

public enum UpdateOutcome { Updated, NotFound, Conflict, DuplicateName }
```

The service interface and `Program.cs`:

```csharp
// Services/IProductService.cs
public interface IProductService
{
    Task<PagedResult<ProductDto>> ListAsync(string? search, int page, int pageSize, CancellationToken ct);
    Task<ProductDto?> GetAsync(int id, CancellationToken ct);
    Task<ProductDto?> CreateAsync(CreateProductRequest request, CancellationToken ct); // null = duplicate name
    Task<UpdateOutcome> UpdateAsync(int id, UpdateProductRequest request, CancellationToken ct);
    Task<bool> DeleteAsync(int id, CancellationToken ct);                              // false = not found
}

// Program.cs
var builder = WebApplication.CreateBuilder(args);
builder.Services.AddDbContext<AppDbContext>(options =>
    options.UseSqlServer(builder.Configuration.GetConnectionString("Default")));
builder.Services.AddScoped<IProductService, ProductService>();   // same lifetime as the DbContext
builder.Services.AddControllers();
builder.Services.AddProblemDetails();   // one JSON error shape for every error

var app = builder.Build();
app.UseExceptionHandler();              // unhandled exceptions become a 500 ProblemDetails
app.MapControllers();
app.Run();

public partial class Program { }        // lets the test project use WebApplicationFactory<Program>
```

Then create the table with EF Core migrations:

```bash
dotnet ef migrations add InitialCreate
dotnet ef database update
```

Time and space cost: setup has no algorithm cost. The unique index on `Name` makes a lookup by name O(log n) instead of a full table scan.

## Dry run

The migration creates a table close to this in SQL Server:

```sql
CREATE TABLE [Products] (
    [Id] int NOT NULL IDENTITY,          -- SQL Server makes the id
    [Name] nvarchar(100) NOT NULL,
    [Price] decimal(18,2) NOT NULL,
    [Stock] int NOT NULL,
    [RowVersion] rowversion NOT NULL,    -- changes on every UPDATE
    CONSTRAINT [PK_Products] PRIMARY KEY ([Id])
);
CREATE UNIQUE INDEX [IX_Products_Name] ON [Products] ([Name]);
```

| Request comes in | What runs |
| --- | --- |
| Any request | ASP.NET Core creates one `AppDbContext` for this request (scoped). |
| Controller is created | The container passes it a `ProductService`, which gets that same `AppDbContext`. |
| Request ends | The container disposes the `DbContext`, and the SQL connection goes back to the pool. |

## Edge cases

- **`nvarchar(max)` by default.** Without `HasMaxLength`, EF makes `Name` an `nvarchar(max)` column. You cannot put a normal index on it. Always set a length.
- **Money as `float`.** `float` and `double` lose cents. Use `decimal` in C# and `decimal(18,2)` in SQL Server.
- **Connection string in code.** Keep it in `appsettings.json` for local work. Use user secrets on your machine, and Azure Key Vault or App Service settings in Azure.
- **Missing `public partial class Program`.** Up to .NET 9, the test project cannot see the `Program` class without it. .NET 10 makes it public for you.
- **Wrong lifetime.** A singleton service that takes `AppDbContext` shares one context across all requests. Keep the service scoped.

## Follow-up versions

- **"Do it on .NET Framework."** Use Web API 2 with EF6. `DbContext` gets its connection string from `web.config`. Use `[Timestamp]` on the `RowVersion` property. Set money precision in `OnModelCreating` with `modelBuilder.Entity<Product>().Property(p => p.Price).HasPrecision(18, 2)`.
- **"Use Dapper instead of EF Core."** Write the SQL yourself and map rows with `QueryAsync<Product>`. You must write the `WHERE RowVersion = @Version` check by hand.
- **"Add a repository layer."** EF Core's `DbContext` is already a unit of work, and `DbSet` is already a repository. Add one only if the team needs to hide EF from the service. Say this trade-off out loud.
- **"Add soft delete."** Add an `IsDeleted` column and a global query filter: `HasQueryFilter(p => !p.IsDeleted)`.

## Remember this

- Entity for the table. DTOs for HTTP. Never return the entity.
- Set `HasMaxLength`, `HasPrecision(18, 2)` and a unique index. Add `IsRowVersion()` for concurrency.
- `DbContext` and the service are scoped.
- `AddProblemDetails()` plus `UseExceptionHandler()` gives one error shape.

## Problem 2: Read endpoints with paging and search

Add `GET /api/products?search=pen&page=1&pageSize=20` and `GET /api/products/{id}`. The list must be paged and searchable by name.

## What the interviewer is checking

- Do you page in SQL, not in memory?
- Do you sort before you page, so pages are stable?
- Do you use `AsNoTracking` for reads?
- Do you return 404 for a missing id, not 200 with `null`?
- Do you limit the page size, so nobody asks for a million rows?

## Think before you code

1. Start from `db.Products.AsNoTracking()`. **AsNoTracking** tells EF not to watch the rows for changes, which is faster for reads.
2. If there is a search term, add a `Where` on `Name`.
3. Count the total rows with the same filter, so the client can show page numbers.
4. Sort by `Id`, then `Skip` and `Take`. EF turns this into `OFFSET ... FETCH` in SQL Server.
5. Project straight to `ProductDto` with `Select`, so SQL reads only the needed columns.
6. In the controller, clamp `page` and `pageSize` to safe values.

## Solution

The service methods:

```csharp
// Services/ProductService.cs
public class ProductService(AppDbContext db) : IProductService
{
    public async Task<PagedResult<ProductDto>> ListAsync(
        string? search, int page, int pageSize, CancellationToken ct)
    {
        var query = db.Products.AsNoTracking();
        if (!string.IsNullOrWhiteSpace(search))
            query = query.Where(p => p.Name.Contains(search));   // a LIKE search in SQL Server

        var total = await query.CountAsync(ct);
        var items = await query
            .OrderBy(p => p.Id)                                  // stable order before paging
            .Skip((page - 1) * pageSize).Take(pageSize)          // OFFSET ... FETCH NEXT
            .Select(p => new ProductDto(p.Id, p.Name, p.Price, p.Stock,
                Convert.ToBase64String(p.RowVersion)))
            .ToListAsync(ct);

        return new PagedResult<ProductDto>(items, page, pageSize, total);
    }

    public async Task<ProductDto?> GetAsync(int id, CancellationToken ct)
    {
        var p = await db.Products.AsNoTracking().FirstOrDefaultAsync(x => x.Id == id, ct);
        return p is null ? null : ToDto(p);
    }

    private static ProductDto ToDto(Product p) =>
        new(p.Id, p.Name, p.Price, p.Stock, Convert.ToBase64String(p.RowVersion));

    // CreateAsync, UpdateAsync and DeleteAsync come in Problems 3 and 4.
}
```

The controller actions:

```csharp
// Controllers/ProductsController.cs
[ApiController]
[Route("api/products")]
public class ProductsController(IProductService service) : ControllerBase
{
    [HttpGet]
    public async Task<ActionResult<PagedResult<ProductDto>>> List(
        string? search, int page = 1, int pageSize = 20, CancellationToken ct = default)
    {
        page = Math.Max(page, 1);
        pageSize = Math.Clamp(pageSize, 1, 100);   // never return more than 100 rows
        return Ok(await service.ListAsync(search, page, pageSize, ct));
    }

    [HttpGet("{id:int}")]                          // :int makes /api/products/abc a 404
    public async Task<ActionResult<ProductDto>> GetById(int id, CancellationToken ct)
    {
        var product = await service.GetAsync(id, ct);
        if (product is null) return NotFound();
        return Ok(product);
    }
}
```

Time cost: get by id is a clustered index seek, O(log n). The list is one `COUNT` plus one paged query. With a `LIKE '%pen%'` search, SQL Server must scan the rows, so it is O(n) in the table size. Space cost: O(page size) in the API.

## Dry run

The table has three rows:

| Id | Name | Price | Stock | RowVersion |
| --- | --- | --- | --- | --- |
| 1 | Blue Pen | 10.00 | 50 | 0x...07D1 |
| 2 | Red Pen | 12.00 | 0 | 0x...07D2 |
| 3 | Notebook | 45.00 | 20 | 0x...07D3 |

Request: `GET /api/products?search=pen&page=1&pageSize=2`

| Step | Value |
| --- | --- |
| Clamp | page 1, pageSize 2 |
| Filter | Name contains "pen". The default SQL Server collation ignores case, so "Blue Pen" and "Red Pen" match. "Notebook" does not. |
| Count | 2 |
| Page | `ORDER BY Id OFFSET 0 ROWS FETCH NEXT 2 ROWS ONLY` returns ids 1 and 2 |

Response, `200 OK`:

```json
{
  "items": [
    { "id": 1, "name": "Blue Pen", "price": 10.00, "stock": 50, "version": "AAAAAAAAB9E=" },
    { "id": 2, "name": "Red Pen", "price": 12.00, "stock": 0, "version": "AAAAAAAAB9I=" }
  ],
  "page": 1, "pageSize": 2, "totalCount": 2
}
```

`GET /api/products/99` returns `404 Not Found`. `GET /api/products/abc` also returns 404, because the `:int` route constraint does not match.

## Edge cases

- **`page=0` or `pageSize=-5`.** `Skip` with a negative number throws. The clamp fixes it.
- **`pageSize=100000`.** Without the clamp, one call can load the whole table. Cap it.
- **No `OrderBy` before `Skip`.** SQL Server gives no fixed order without `ORDER BY`. A row can show on two pages, or on none. EF Core also warns about this.
- **Search with `%` or `_`.** These are wildcards in `LIKE`. EF Core translates `Contains` safely for these, but check the SQL in the logs once for your version.
- **The client closes the tab.** The `CancellationToken` stops the SQL query, so the server does no wasted work.

## Follow-up versions

- **"Make it fast for a million rows."** Use keyset paging: `WHERE Id > @lastId ORDER BY Id`. For search, a full-text index in SQL Server is faster than `LIKE '%...%'`.
- **"Add sorting by any column."** Allow only a fixed list of column names, and map each to a LINQ `OrderBy`. Never build SQL from the raw string.
- **"Add caching."** Cache `GetById` results in Redis or `HybridCache`, and remove the entry on update and delete.
- **"Return paging info in headers."** Some teams put the total in a header like `X-Total-Count` and keep the body as a plain array.

## Remember this

- `AsNoTracking`, `OrderBy`, then `Skip` and `Take`. Page in SQL, never in memory.
- Clamp `page` and `pageSize`. Return 404 for a missing id.
- `Select` straight into the DTO, so SQL reads only what you need.
- Pass the `CancellationToken` down to EF.

## Problem 3: Create a product

Add `POST /api/products`. Bad input returns 400. A duplicate name returns 409. Success returns 201 with a `Location` header.

## What the interviewer is checking

- Do you know that `[ApiController]` returns 400 automatically when validation fails?
- Do you return 201 Created with `CreatedAtAction`, not 200?
- Do you handle duplicates, including two requests at the same moment?
- Do you trust the database's unique index, not only a check in code?

## Think before you code

1. `[ApiController]` checks the data annotations before your action runs. If they fail, it returns 400 with **ValidationProblemDetails**, a JSON body that lists each bad field.
2. Trim the name, then check if it already exists. This gives a fast, friendly 409.
3. Two requests can both pass the check at once. The unique index then makes one insert fail. Catch that error and return 409 too.
4. After `SaveChangesAsync`, SQL Server has filled `Id` and `RowVersion`. Map to a DTO and return 201.

## Solution

The service method, inside `ProductService`:

```csharp
// Needs: using Microsoft.Data.SqlClient;
public async Task<ProductDto?> CreateAsync(CreateProductRequest request, CancellationToken ct)
{
    var name = request.Name.Trim();
    if (await db.Products.AnyAsync(p => p.Name == name, ct))
        return null;                                   // friendly duplicate check

    var product = new Product { Name = name, Price = request.Price, Stock = request.Stock };
    db.Products.Add(product);
    try
    {
        await db.SaveChangesAsync(ct);                 // SQL Server sets Id and RowVersion
    }
    catch (DbUpdateException ex) when (ex.InnerException is SqlException { Number: 2601 or 2627 })
    {
        return null;                                   // another request saved the same name first
    }
    return ToDto(product);
}
```

The controller action, inside `ProductsController`:

```csharp
[HttpPost]
public async Task<ActionResult<ProductDto>> Create(CreateProductRequest request, CancellationToken ct)
{
    // No ModelState check needed: [ApiController] already returned 400 for bad input.
    var created = await service.CreateAsync(request, ct);
    if (created is null)
        return Problem(title: "A product with this name already exists.",
                       statusCode: StatusCodes.Status409Conflict);

    // 201, a Location header pointing to GET /api/products/{id}, and the new product in the body.
    return CreatedAtAction(nameof(GetById), new { id = created.Id }, created);
}
```

Time cost: the name check is an index seek, O(log n). The insert also updates the clustered index and the unique index, O(log n) each. Space cost: O(1).

## Dry run

| Request body | What happens | Response |
| --- | --- | --- |
| `{ "name": "Stapler", "price": 0, "stock": 5 }` | `[Range(0.01, ...)]` fails before the action runs | `400`, with `errors` listing `Price` |
| `{ "name": "Stapler", "price": 85.00, "stock": 5 }` | No row named "Stapler". The insert runs. SQL Server gives Id 4. | `201`, `Location: https://localhost:5001/api/products/4` |
| `{ "name": " Stapler ", "price": 90.00, "stock": 1 }` | Trimmed to "Stapler". `AnyAsync` finds row 4. | `409` ProblemDetails |
| Two requests for "Glue" at the same moment | Both pass `AnyAsync`. One insert wins. The other gets SQL error 2601. | One `201`, one `409` |

The 400 body looks like this:

```json
{
  "type": "https://tools.ietf.org/html/rfc9110#section-15.5.1",
  "title": "One or more validation errors occurred.",
  "status": 400,
  "errors": { "Price": [ "The field Price must be between 0.01 and 1000000." ] }
}
```

The exact `type` link and message text can differ a little between versions.

## Edge cases

- **`nameof(GetByIdAsync)` breaks `CreatedAtAction`.** ASP.NET Core removes the `Async` suffix from action names by default. So `CreatedAtAction(nameof(GetByIdAsync), ...)` fails with "No route matches the supplied values". Name the action `GetById`, or set `SuppressAsyncSuffixInActionNames = false`.
- **Empty body.** `[ApiController]` returns 400 or 415 for a missing body or the wrong content type. In Web API 2, the parameter was `null` and `ModelState.IsValid` was still `true`, so you had to check for `null` yourself.
- **Over-posting.** The client sends `"id": 500`. The request type has no `Id`, so it is ignored.
- **Name only in a different case.** With the default case-insensitive collation, "stapler" and "Stapler" clash in the unique index. Decide if that is what the business wants.
- **Error 2627 vs 2601.** 2627 is a unique constraint violation. 2601 is a duplicate in a unique index. Catch both.

## Follow-up versions

- **"Use minimal APIs instead."** Map the route with `MapPost` and return `TypedResults.Created($"/api/products/{dto.Id}", dto)`. Minimal APIs have no automatic validation before .NET 10, so you validate yourself or use a filter. .NET 10 adds built-in validation, so check the docs for your version.
- **"Use FluentValidation."** Write an `AbstractValidator<CreateProductRequest>` with rules, and call it in the action or in a filter. This keeps complex rules out of attributes.
- **"Make POST safe to retry."** Accept an `Idempotency-Key` header and store it with a unique index.
- **"Do it in Web API 2."** Return `IHttpActionResult`. Check `ModelState.IsValid` and return `BadRequest(ModelState)`. Use `CreatedAtRoute("GetProduct", new { id }, dto)` with a named route.

## Remember this

- `[ApiController]` gives automatic 400 with ValidationProblemDetails.
- Create returns 201 with `CreatedAtAction(nameof(GetById), ...)`. Do not name it `GetByIdAsync`.
- Check for duplicates in code for a nice message. Trust the unique index for the race.
- Catch SQL errors 2601 and 2627 inside `DbUpdateException`.

## Problem 4: Update and delete, with concurrency

Add `PUT /api/products/{id}` and `DELETE /api/products/{id}`. If two users edit the same product, the second save must fail with 409 instead of overwriting the first.

## What the interviewer is checking

- Do you know **optimistic concurrency**, where you detect a clash at save time instead of locking the row?
- Do you know how EF Core uses a `rowversion` column in the `UPDATE` statement?
- Do you return 204 for a successful update and delete, and 404 for a missing id?
- Do you know `ExecuteDeleteAsync` (EF Core 7 and later) for a delete without loading the row?

## Think before you code

1. Load the product. If it is missing, return `NotFound`.
2. Tell EF which version the client saw, by setting the original value of `RowVersion`.
3. Copy the new values onto the entity and call `SaveChangesAsync`.
4. EF runs `UPDATE ... WHERE Id = @id AND RowVersion = @originalVersion`. If another user changed the row, its version is different, so zero rows match.
5. EF then throws `DbUpdateConcurrencyException`. Catch it and return a conflict. Catch it before `DbUpdateException`, its base class.
6. For delete, run one `DELETE` statement and check how many rows it removed.

## Solution

The service methods, inside `ProductService`:

```csharp
public async Task<UpdateOutcome> UpdateAsync(int id, UpdateProductRequest request, CancellationToken ct)
{
    var product = await db.Products.FirstOrDefaultAsync(p => p.Id == id, ct);   // tracked
    if (product is null) return UpdateOutcome.NotFound;

    // EF puts this value in the WHERE clause, so the update fails if the row changed since the client read it.
    db.Entry(product).Property(p => p.RowVersion).OriginalValue =
        Convert.FromBase64String(request.Version);

    product.Name = request.Name.Trim();
    product.Price = request.Price;
    product.Stock = request.Stock;
    try
    {
        await db.SaveChangesAsync(ct);
        return UpdateOutcome.Updated;
    }
    catch (DbUpdateConcurrencyException)
    {
        return UpdateOutcome.Conflict;   // someone else saved first
    }
    catch (DbUpdateException ex) when (ex.InnerException is SqlException { Number: 2601 or 2627 })
    {
        return UpdateOutcome.DuplicateName;   // renamed to a name another product has
    }
}

public async Task<bool> DeleteAsync(int id, CancellationToken ct)
{
    // EF Core 7 and later: one DELETE statement, no need to load the row first.
    var rows = await db.Products.Where(p => p.Id == id).ExecuteDeleteAsync(ct);
    return rows > 0;
}
```

The controller actions, inside `ProductsController`:

```csharp
[HttpPut("{id:int}")]
public async Task<IActionResult> Update(int id, UpdateProductRequest request, CancellationToken ct)
{
    var outcome = await service.UpdateAsync(id, request, ct);
    return outcome switch
    {
        UpdateOutcome.Updated => NoContent(),
        UpdateOutcome.NotFound => NotFound(),
        UpdateOutcome.DuplicateName => Problem(title: "A product with this name already exists.",
                                               statusCode: StatusCodes.Status409Conflict),
        _ => Problem(title: "This product was changed by someone else. Reload it and try again.",
                     statusCode: StatusCodes.Status409Conflict)
    };
}

[HttpDelete("{id:int}")]
public async Task<IActionResult> Delete(int id, CancellationToken ct)
{
    if (!await service.DeleteAsync(id, ct)) return NotFound();
    return NoContent();
}
```

Time cost: update is one seek to load and one `UPDATE` by primary key, O(log n). Delete is one `DELETE` by primary key, O(log n). Space cost: O(1).

## Dry run

Asha and Ravi both open product 1. Both see `"version": "AAAAAAAAB9E="` (rowversion `0x...07D1`).

| Step | Who | SQL Server | Result |
| --- | --- | --- | --- |
| 1 | Asha sends PUT with price 11.00 and version `...B9E=` | `UPDATE Products SET Price = 11.00 ... WHERE Id = 1 AND RowVersion = 0x...07D1` matches 1 row. RowVersion becomes `0x...07D4`. | `204 No Content` |
| 2 | Ravi sends PUT with stock 40 and the old version `...B9E=` | Same `WHERE` clause. The version is now `0x...07D4`, so 0 rows match. | EF throws `DbUpdateConcurrencyException`, API returns `409` |
| 3 | Ravi reloads with GET | Reads price 11.00 and version `AAAAAAAAB9Q=` | `200 OK` |
| 4 | Ravi sends PUT with stock 40 and the new version | 1 row matches | `204 No Content` |

Delete:

| Request | SQL | Response |
| --- | --- | --- |
| `DELETE /api/products/3` | `DELETE FROM Products WHERE Id = 3` removes 1 row | `204 No Content` |
| `DELETE /api/products/3` again | Removes 0 rows | `404 Not Found`. The state is the same, so DELETE is still idempotent. |

## Edge cases

- **Bad Base64 in `version`.** `Convert.FromBase64String` throws `FormatException`, which becomes a 500. `[Base64String]` turns it into a 400. Before .NET 8, validate it yourself.
- **Forgetting the original value.** If you only load the row and save, EF uses the version it just read. The check always passes, and Ravi's save silently overwrites Asha's change.
- **`ExecuteDeleteAsync` skips the change tracker.** Entities already loaded in the same `DbContext` are not updated. In a request-scoped context this rarely matters.
- **Delete with child rows.** If `OrderLines` point to the product, SQL Server rejects the delete with a foreign key error. Decide: block it with 409, cascade, or soft delete.
- **Rename to a name that another product has.** The unique index throws `DbUpdateException` with SQL error 2601. Without the second `catch`, that is a 500.
- **PUT with an id in the body that differs from the URL.** Our request type has no id, so the URL wins. If yours has one, return 400 when they differ.

## Follow-up versions

- **"Use ETags instead of a version in the body."** Return `ETag: "AAAAAAAAB9E="` on GET. Read `If-Match` on PUT, and return 412 Precondition Failed on a clash.
- **"Add PATCH."** Use `JsonPatchDocument<UpdateProductRequest>` from `Microsoft.AspNetCore.JsonPatch`. Apply it, then validate the result before saving.
- **"Show the user what changed."** In the `catch`, call `ex.Entries.Single().GetDatabaseValuesAsync()` to read the current database values. Return them in the 409 body.
- **"Do it on .NET Framework with EF6."** EF6 has the same `DbUpdateConcurrencyException` and the same `OriginalValue` trick. EF6 has no `ExecuteDeleteAsync`, so load the row and call `Remove`, or run raw SQL.
- **"Add auth."** Put `[Authorize]` on the controller and `[Authorize(Policy = "CanEditProducts")]` on PUT and DELETE.

## Remember this

- `rowversion` plus `IsRowVersion()` gives optimistic concurrency.
- Set `OriginalValue` to the version the client sent. Catch `DbUpdateConcurrencyException` and return 409.
- Update and delete return 204. Missing id returns 404.
- `ExecuteDeleteAsync` deletes in one SQL statement (EF Core 7 and later).
