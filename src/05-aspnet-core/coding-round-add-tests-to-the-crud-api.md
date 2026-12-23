# Coding round: add tests to the CRUD API

> Type: B · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

After you build the API, many interviewers say, "Now show me how you would test it." Some give this as a separate round. They want to see the difference between unit tests and integration tests, and how you test against a real database.

This page tests the Products API from [Coding round: build a CRUD API](coding-round-build-a-crud-api.md). Use the same names: `ProductsController`, `IProductService`, `ProductDto`, `AppDbContext`. The code uses xUnit v2, Moq, `Microsoft.AspNetCore.Mvc.Testing` and Testcontainers, on .NET 8 and later.

Two words first:

- A **unit test** checks one class alone. Its helpers are replaced with fakes. It runs in milliseconds.
- An **integration test** runs the real app in memory, with real routing, validation, JSON and database. It is slower but finds bugs that unit tests miss.

Set up the test project once:

```bash
dotnet new xunit -n ProductsApi.Tests
dotnet add ProductsApi.Tests reference ProductsApi
cd ProductsApi.Tests
dotnet add package Moq
dotnet add package Microsoft.AspNetCore.Mvc.Testing
dotnet add package Testcontainers.MsSql
```

The Microsoft docs also ask you to set the test project's SDK to `Microsoft.NET.Sdk.Web` for `WebApplicationFactory`.

## Problem 1: Unit test the controller with Moq

Write unit tests for `ProductsController`. Check that it returns 404 for a missing product and 200 for a found one. Also check 201 for a create, and the right code for each update outcome.

## What the interviewer is checking

- Do you follow **Arrange, Act, Assert**? Set up the data, call the method, then check the result.
- Do you mock the interface (`IProductService`), not the `DbContext`?
- Do you test behaviour, like "missing means 404", and not private details?
- Do you know `[Fact]` for one case and `[Theory]` with `[InlineData]` for many cases?
- Do you give tests names that read like a sentence?

## Think before you code

1. The controller has one dependency, `IProductService`. Create a `Mock<IProductService>` and pass `mock.Object` to the controller.
2. For each test, tell the mock what to return with `Setup(...).ReturnsAsync(...)`.
3. Call the action and look at the result type. `ActionResult<T>` keeps the real result in its `.Result` property.
4. For update, four outcomes map to three codes. One `[Theory]` covers all four.
5. Do not start a web server or a database. That is the integration tests' job.

## Solution

```csharp
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Infrastructure;
using Moq;

public class ProductsControllerTests
{
    private readonly Mock<IProductService> _service = new();
    private readonly ProductsController _controller;

    public ProductsControllerTests() => _controller = new ProductsController(_service.Object);

    [Fact]
    public async Task GetById_returns_404_when_the_product_does_not_exist()
    {
        // Arrange
        _service.Setup(s => s.GetAsync(99, It.IsAny<CancellationToken>()))
                .ReturnsAsync((ProductDto?)null);
        // Act
        var result = await _controller.GetById(99, CancellationToken.None);
        // Assert
        Assert.IsType<NotFoundResult>(result.Result);
    }

    [Fact]
    public async Task GetById_returns_200_with_the_product()
    {
        var pen = new ProductDto(1, "Blue Pen", 10m, 50, "AAAAAAAAB9E=");
        _service.Setup(s => s.GetAsync(1, It.IsAny<CancellationToken>())).ReturnsAsync(pen);

        var result = await _controller.GetById(1, CancellationToken.None);

        var ok = Assert.IsType<OkObjectResult>(result.Result);
        Assert.Equal(pen, ok.Value);   // records compare by value
    }
```

The same class goes on with create and update:

```csharp
    [Fact]
    public async Task Create_returns_201_with_a_link_to_GetById()
    {
        var request = new CreateProductRequest("Stapler", 85m, 5);
        var created = new ProductDto(4, "Stapler", 85m, 5, "AAAAAAAAB9Q=");
        _service.Setup(s => s.CreateAsync(request, It.IsAny<CancellationToken>())).ReturnsAsync(created);

        var result = await _controller.Create(request, CancellationToken.None);

        var createdAt = Assert.IsType<CreatedAtActionResult>(result.Result);
        Assert.Equal(nameof(ProductsController.GetById), createdAt.ActionName);
        Assert.Equal(4, createdAt.RouteValues!["id"]);
    }

    [Theory]
    [InlineData(UpdateOutcome.Updated, 204)]
    [InlineData(UpdateOutcome.NotFound, 404)]
    [InlineData(UpdateOutcome.Conflict, 409)]
    [InlineData(UpdateOutcome.DuplicateName, 409)]
    public async Task Update_maps_each_outcome_to_a_status_code(UpdateOutcome outcome, int expected)
    {
        _service.Setup(s => s.UpdateAsync(1, It.IsAny<UpdateProductRequest>(), It.IsAny<CancellationToken>()))
                .ReturnsAsync(outcome);
        var request = new UpdateProductRequest("Blue Pen", 11m, 50, "AAAAAAAAB9E=");

        var result = await _controller.Update(1, request, CancellationToken.None);

        // NoContentResult, NotFoundResult and ObjectResult all expose StatusCode through this interface.
        var withStatus = Assert.IsAssignableFrom<IStatusCodeActionResult>(result);
        Assert.Equal(expected, withStatus.StatusCode);
    }
}
```

Run them with `dotnet test`. Time cost: each test runs in a few milliseconds, because nothing leaves memory. Space cost: O(1) per test.

## Dry run

Take `Update_maps_each_outcome_to_a_status_code` with the row `(UpdateOutcome.Conflict, 409)`:

| Step | What happens |
| --- | --- |
| xUnit | Creates a new `ProductsControllerTests` for this case. The constructor makes a fresh mock and controller. |
| Arrange | The mock will return `Conflict` for any update of id 1. |
| Act | `Update` calls the mock, gets `Conflict`, and the switch picks the `_` arm. It returns `Problem(..., statusCode: 409)`, an `ObjectResult`. |
| Assert | `ObjectResult` implements `IStatusCodeActionResult`. Its `StatusCode` is 409, so the test passes. |

xUnit creates a new instance of the test class for every test. So one test's mock setup never leaks into another test.

## Edge cases

- **Forgetting `It.IsAny<CancellationToken>()`.** If you set up `GetAsync(1, default)` and the code passes another token, Moq returns the default value, `null`. The test fails for the wrong reason.
- **`ReturnsAsync(null)` does not compile.** The compiler cannot pick the type. Cast it: `ReturnsAsync((ProductDto?)null)`.
- **Checking `result` instead of `result.Result`.** For `ActionResult<T>`, the `NotFoundResult` sits in `.Result`. When you return a plain object, it sits in `.Value` instead.
- **Testing validation in a unit test.** `[ApiController]` runs validation before the action, in the pipeline. Calling the action directly skips it. Test validation in integration tests.
- **Mocking `DbContext` or `DbSet`.** It is painful and does not prove the SQL works. Mock your own interface, and test data code against a real database.

## Follow-up versions

- **"Use NSubstitute instead of Moq."** `var service = Substitute.For<IProductService>();` then `service.GetAsync(1, Arg.Any<CancellationToken>()).Returns(pen);`. Same idea, shorter syntax.
- **"Use NUnit or MSTest."** `[Test]` or `[TestMethod]` for one case. `[TestCase]` or `[DataRow]` for many cases. The Arrange, Act, Assert shape is the same.
- **"Use FluentAssertions."** `result.Result.Should().BeOfType<NotFoundResult>()` reads like English. Check its licence for commercial use, since newer versions changed it.
- **"Unit test a Web API 2 controller on .NET Framework."** Actions return `IHttpActionResult`. Assert with `Assert.IsType<NotFoundResult>(result)` from `System.Web.Http.Results`, or `OkNegotiatedContentResult<ProductDto>` for a found product.
- **"Verify the service was called once."** `_service.Verify(s => s.CreateAsync(request, It.IsAny<CancellationToken>()), Times.Once);`. Use this only when the call itself is the behaviour you care about.

## Remember this

- Mock the interface the class depends on. Arrange, Act, Assert.
- `[Fact]` for one case. `[Theory]` with `[InlineData]` for many.
- With `ActionResult<T>`, check `result.Result` for the status result.
- Unit tests do not run validation, routing or SQL. Integration tests do.

## Problem 2: Set up integration tests with a real SQL Server

Run the real API in memory, against a real SQL Server in Docker. Every test class should share one database container, and the schema should come from our EF Core migrations.

## What the interviewer is checking

- Do you know `WebApplicationFactory<Program>`, which starts the whole app in memory with a test server?
- Do you test against real SQL Server, not the EF Core in-memory provider?
- Do you know **Testcontainers**, a library that starts Docker containers from test code?
- Do you know how to swap the connection string for tests without touching `Program.cs`?
- Do you know how xUnit shares an expensive setup with `IClassFixture` and `IAsyncLifetime`?

## Think before you code

1. Make a class `ApiFactory` that inherits `WebApplicationFactory<Program>`. `Program` is the API's entry class, made visible by `public partial class Program { }`.
2. Give it an `MsSqlContainer` field. Testcontainers pulls the SQL Server image and starts it on a free port.
3. Override `ConfigureWebHost`. Add an in-memory config value for `ConnectionStrings:Default` that points to the container. Config added here wins over `appsettings.json`.
4. Implement `IAsyncLifetime`. In `InitializeAsync`, start the container and run the migrations. In `DisposeAsync`, stop it.
5. Test classes take `ApiFactory` through `IClassFixture<ApiFactory>`, so the container starts once per test class.

## Solution

```csharp
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Testcontainers.MsSql;

// xUnit v2. In xUnit v3, IAsyncLifetime uses ValueTask instead of Task.
public class ApiFactory : WebApplicationFactory<Program>, IAsyncLifetime
{
    private readonly MsSqlContainer _sql = new MsSqlBuilder("mcr.microsoft.com/mssql/server:2022-latest")
        .Build();   // older Testcontainers versions use .WithImage(...) instead

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        // Runs when the app is first built, after the container has started.
        builder.ConfigureAppConfiguration((_, config) =>
            config.AddInMemoryCollection(new Dictionary<string, string?>
            {
                ["ConnectionStrings:Default"] = _sql.GetConnectionString()   // wins over appsettings.json
            }));
    }

    public async Task InitializeAsync()
    {
        await _sql.StartAsync();                     // SQL Server in Docker, on a random free port
        using var scope = Services.CreateScope();    // first use of Services builds the app
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        await db.Database.MigrateAsync();            // our real migrations, so they get tested too
    }

    public new async Task DisposeAsync()
    {
        await _sql.DisposeAsync();                   // stop and remove the container
        await base.DisposeAsync();                   // stop the in-memory server
    }
}
```

Time cost: the first run pulls the SQL Server image, which can take a minute. After that, the container starts in a few seconds. Space cost: one SQL Server container per test class that uses the fixture.

## Dry run

What happens when you run `dotnet test`:

| Step | What happens |
| --- | --- |
| 1 | xUnit sees a test class with `IClassFixture<ApiFactory>`. It creates one `ApiFactory`. |
| 2 | xUnit calls `InitializeAsync`. Docker starts SQL Server 2022. |
| 3 | `Services` is used for the first time, so the factory builds the app. `ConfigureWebHost` adds the container's connection string. |
| 4 | `MigrateAsync` creates the `Products` table and the unique index in the container. |
| 5 | Each test calls `factory.CreateClient()` and sends real HTTP requests to the in-memory server. |
| 6 | After the last test in the class, xUnit calls `DisposeAsync`. The container is removed. |

## Edge cases

- **Docker is not running.** Testcontainers fails at `StartAsync` with a clear error. On a developer laptop, start Docker Desktop first.
- **A Windows build agent.** Microsoft-hosted Windows agents cannot run the Linux SQL Server image. Use an `ubuntu-latest` agent in Azure DevOps.
- **`Program.cs` reads the connection string too early.** If it does `var cs = builder.Configuration.GetConnectionString("Default");` near the top, the test value may arrive too late. Then replace the `DbContext` registration in `ConfigureTestServices` instead.
- **Using the EF Core in-memory provider.** It has no SQL, no unique index and no `rowversion`. The duplicate-name and concurrency tests would pass or fail for the wrong reasons. SQLite in-memory is closer, but it still has no `rowversion`.
- **Certificate errors on connect.** Newer SQL Server drivers encrypt by default. If the test connection fails on the certificate, add `TrustServerCertificate=True` to the test connection string only.

## Follow-up versions

- **"Share one container across all test classes."** Use an xUnit collection: `[CollectionDefinition("api")] public class ApiCollection : ICollectionFixture<ApiFactory> { }` and put `[Collection("api")]` on each test class.
- **"Reset data between tests."** Use the Respawn library to clear tables quickly, or give every test unique data, like names with a GUID.
- **"No Docker allowed."** Use SQL Server LocalDB on Windows, or an Azure SQL test database for the pipeline. Keep the same factory and change only the connection string.
- **"Run the tests in Azure DevOps."** A Microsoft-hosted Ubuntu agent has Docker, so Testcontainers works with no extra setup:

```yaml
# azure-pipelines.yml
trigger:
  branches:
    include: [ main ]

pool:
  vmImage: ubuntu-latest            # has Docker, so Testcontainers can start SQL Server

steps:
  - task: UseDotNet@2
    inputs:
      packageType: sdk
      version: 8.0.x

  - task: DotNetCoreCLI@2           # also publishes the test results to the pipeline run
    displayName: Run unit and integration tests
    inputs:
      command: test
      projects: '**/*.Tests.csproj'
      arguments: '--configuration Release --collect:"XPlat Code Coverage"'

  - task: PublishCodeCoverageResults@2
    inputs:
      summaryFileLocation: '$(Agent.TempDirectory)/**/coverage.cobertura.xml'
```

## Remember this

- `WebApplicationFactory<Program>` runs the real app in memory. It needs `public partial class Program { }` on older SDKs.
- Testcontainers starts a real SQL Server in Docker. Do not use the EF in-memory provider for these tests.
- Override config in `ConfigureWebHost`. Run migrations in `InitializeAsync`.
- `IClassFixture` shares the setup per class. `ICollectionFixture` shares it across classes.
- In Azure DevOps, use an `ubuntu-latest` agent so Docker works.

## Problem 3: Integration tests for create, read and validation

Write tests that send real HTTP requests. Check that a POST then GET round trip works, that bad input returns 400 with ProblemDetails, and that a duplicate name returns 409.

## What the interviewer is checking

- Do you test the full path: routing, model binding, validation, JSON, EF Core and SQL?
- Do you check status codes, headers and the body, not only "it did not crash"?
- Do you keep tests independent, so they pass in any order?
- Do you use `PostAsJsonAsync` and `ReadFromJsonAsync` from `System.Net.Http.Json`?

## Think before you code

1. Take `ApiFactory` in the constructor and create an `HttpClient` from it.
2. Give each test its own product name with a GUID. Tests share one database, so fixed names would clash.
3. Round trip: POST, check 201 and the `Location` header, then GET that location and compare the fields.
4. Validation: POST a price of 0. Check 400, the `application/problem+json` content type and that `Price` is in the errors.
5. Duplicate: POST the same body twice. Check that the second call returns 409.

## Solution

```csharp
using System.Net;
using System.Net.Http.Json;
using Microsoft.AspNetCore.Mvc;

public class ProductsApiTests(ApiFactory factory) : IClassFixture<ApiFactory>
{
    private readonly HttpClient _client = factory.CreateClient();

    [Fact]
    public async Task Post_then_get_returns_the_new_product()
    {
        var name = $"Stapler-{Guid.NewGuid():N}";   // unique, so tests never clash
        var post = await _client.PostAsJsonAsync("/api/products", new { name, price = 85.00m, stock = 5 });

        Assert.Equal(HttpStatusCode.Created, post.StatusCode);
        Assert.NotNull(post.Headers.Location);

        var get = await _client.GetAsync(post.Headers.Location);
        var product = await get.Content.ReadFromJsonAsync<ProductDto>();
        Assert.Equal(HttpStatusCode.OK, get.StatusCode);
        Assert.Equal(name, product!.Name);
        Assert.Equal(85.00m, product.Price);
    }

    [Fact]
    public async Task Post_with_zero_price_returns_400_that_names_the_field()
    {
        var response = await _client.PostAsJsonAsync("/api/products", new { name = "Bad item", price = 0m, stock = 1 });

        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
        Assert.Equal("application/problem+json", response.Content.Headers.ContentType?.MediaType);
        var problem = await response.Content.ReadFromJsonAsync<ValidationProblemDetails>();
        Assert.Contains(problem!.Errors.Keys, key => key.Equals("Price", StringComparison.OrdinalIgnoreCase));
    }
```

The duplicate test, in the same class:

```csharp
    [Fact]
    public async Task Post_with_a_duplicate_name_returns_409()
    {
        var body = new { name = $"Glue-{Guid.NewGuid():N}", price = 20m, stock = 1 };

        var first = await _client.PostAsJsonAsync("/api/products", body);
        var second = await _client.PostAsJsonAsync("/api/products", body);

        Assert.Equal(HttpStatusCode.Created, first.StatusCode);
        Assert.Equal(HttpStatusCode.Conflict, second.StatusCode);
    }
}
```

Time cost: each test sends one to three HTTP calls to the in-memory server and SQL Server. That is tens of milliseconds per test after the container is up. Space cost: a few rows per test in the shared database.

## Dry run

`Post_then_get_returns_the_new_product` with the name `Stapler-3f2a...`:

| Step | Request | What the app does | Response |
| --- | --- | --- | --- |
| 1 | `POST /api/products` with JSON | Routing finds `Create`. Validation passes. The service inserts the row. SQL Server sets Id 7. | `201`, `Location: http://localhost/api/products/7` |
| 2 | `GET http://localhost/api/products/7` | Routing finds `GetById`. EF reads row 7. | `200` with the product JSON |
| 3 | Assert | Name and price match what we sent. | Pass |

The test server's base address is `http://localhost`, so the `Location` header uses it. The id depends on what other tests inserted first, which is why the test reads the location instead of guessing the id.

## Edge cases

- **The order of tests.** xUnit does not promise an order. Never let one test depend on data that another test created.
- **Comparing money.** `85.00m` and `85m` are equal as `decimal` values, so `Assert.Equal` passes. Comparing their strings would fail.
- **The error key name.** By default the key is the C# name, `Price`. Some apps change it to camelCase, so the test compares without case.
- **Redirects.** The test client follows redirects by default, for example from `UseHttpsRedirection`. To check the real first response, create the client with `new WebApplicationFactoryClientOptions { AllowAutoRedirect = false }`.
- **Auth.** If the controller has `[Authorize]`, every call returns 401. Add a fake authentication handler for tests in `ConfigureTestServices`.

## Follow-up versions

- **"Test with an authenticated user."** Register a test `AuthenticationHandler` that always signs in a user with chosen claims. Then test that a user without the right role gets 403.
- **"Snapshot the JSON."** Use a library like Verify to compare the whole response body with a saved file. It catches accidental contract changes.
- **"Test the Angular side too."** Use `HttpTestingController` in Angular unit tests, and Playwright for end-to-end tests against a running API.
- **"Do it on .NET Framework Web API 2."** If the API is hosted with OWIN, `Microsoft.Owin.Testing` gives an in-memory `TestServer`. Otherwise teams ran tests against IIS Express or a test site.

## Remember this

- Integration tests check status, headers and body through real HTTP.
- Use unique data per test, like a GUID in the name.
- Validation errors come as `application/problem+json` with an `errors` object.
- Read the `Location` header. Do not guess ids.

## Problem 4: Integration tests for concurrency and delete

Prove two things with real SQL Server. First, a second PUT with an old version returns 409. Second, deleting twice returns 204 and then 404.

## What the interviewer is checking

- Do you understand that the `rowversion` check happens in SQL Server, so only a real database can prove it?
- Can you write a small helper to keep tests short?
- Do you know the C# `with` expression for making a changed copy of a record?
- Do you know why the first update must really change a value?

## Think before you code

1. Write a helper `CreateProductAsync` that POSTs a unique product and returns the `ProductDto`, with its `Version`.
2. Build an update request with the version we read. Change the price.
3. Send PUT once. It should return 204, and SQL Server gives the row a new version.
4. Send PUT again with the **old** version and a different stock. It should return 409.
5. For delete, call DELETE twice and check 204, then 404.

## Solution

```csharp
public class ProductsConcurrencyTests(ApiFactory factory) : IClassFixture<ApiFactory>
{
    private readonly HttpClient _client = factory.CreateClient();

    [Fact]
    public async Task Second_update_with_an_old_version_returns_409()
    {
        var product = await CreateProductAsync();
        var update = new UpdateProductRequest(product.Name, 11.00m, product.Stock, product.Version);

        var first = await _client.PutAsJsonAsync($"/api/products/{product.Id}", update);
        var second = await _client.PutAsJsonAsync($"/api/products/{product.Id}", update with { Stock = 40 });

        Assert.Equal(HttpStatusCode.NoContent, first.StatusCode);
        Assert.Equal(HttpStatusCode.Conflict, second.StatusCode);   // it still carries the old version
    }

    [Fact]
    public async Task Delete_returns_204_then_404()
    {
        var product = await CreateProductAsync();

        var first = await _client.DeleteAsync($"/api/products/{product.Id}");
        var second = await _client.DeleteAsync($"/api/products/{product.Id}");

        Assert.Equal(HttpStatusCode.NoContent, first.StatusCode);
        Assert.Equal(HttpStatusCode.NotFound, second.StatusCode);
    }

    private async Task<ProductDto> CreateProductAsync()
    {
        var response = await _client.PostAsJsonAsync("/api/products",
            new { name = $"Item-{Guid.NewGuid():N}", price = 10m, stock = 5 });
        response.EnsureSuccessStatusCode();   // fail early if setup breaks
        return (await response.Content.ReadFromJsonAsync<ProductDto>())!;
    }
}
```

Time cost: a few HTTP calls and SQL statements per test. Space cost: one row per test.

## Dry run

`Second_update_with_an_old_version_returns_409`, with the new product at id 8 and version `V1`:

| Step | Request | SQL Server | Response |
| --- | --- | --- | --- |
| 1 | POST (helper) | Inserts row 8 with version `V1` | `201`, body has `"version": "V1"` |
| 2 | PUT, price 11.00, version `V1` | `UPDATE ... WHERE Id = 8 AND RowVersion = V1` changes 1 row. Version becomes `V2`. | `204` |
| 3 | PUT, stock 40, version `V1` | Same `WHERE` with `V1`. The row now has `V2`, so 0 rows change. EF throws `DbUpdateConcurrencyException`. | `409` |
| 4 | Assert | 204, then 409 | Pass |

Here `V1` and `V2` stand for the Base64 rowversion values, like `AAAAAAAAB9E=`.

## Edge cases

- **The first PUT changes nothing.** If the first update sends the same values, EF sees no changes and sends no `UPDATE`. The version stays `V1`, and the second PUT succeeds. That is why the test changes the price.
- **Running the concurrency test on SQLite or the in-memory provider.** Neither makes a `rowversion`, so the test proves nothing. Keep it on SQL Server.
- **A truly parallel test.** This test sends the two PUTs one after the other. That is enough to prove the version check. A parallel version with `Task.WhenAll` is less predictable, so keep it out of the normal suite.
- **Delete of a product that has order lines.** In a real schema, a foreign key may block the delete. Add a test for the 409 your API returns in that case.

## Follow-up versions

- **"Test ETags instead."** GET the product, read the `ETag` header, and send it in `If-Match` with `request.Headers.IfMatch.Add(...)`. Expect 412 for an old ETag.
- **"Add a unit test for the service."** Test `ProductService` against the same container, without HTTP. Create an `AppDbContext` with the container's connection string and call `UpdateAsync` directly.
- **"How many tests is enough?"** Write many fast unit tests for logic. Add fewer integration tests for each endpoint's main paths. Keep a few end-to-end tests for key user journeys. This is the testing pyramid.
- **"Measure coverage."** Use the `XPlat Code Coverage` collector (coverlet) and publish it in Azure DevOps. Treat coverage as a guide, not a target.

## Remember this

- Only a real SQL Server proves the `rowversion` check. Testcontainers gives you one in tests.
- The first PUT must change a value, or EF sends no `UPDATE`.
- `update with { Stock = 40 }` makes a changed copy of a record.
- Delete twice: 204, then 404. The state stays the same, so DELETE is still idempotent.
