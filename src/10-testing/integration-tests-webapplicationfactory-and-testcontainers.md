# Integration tests: WebApplicationFactory and Testcontainers

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

All 400 unit tests are green. The team deploys the API to the Azure test environment. The first call returns 500. A new service was never registered in `Program.cs`, so DI fails at runtime.

The next week, a LINQ query passes every unit test, because the tests used a mocked list. On real SQL Server, EF Core cannot translate it. Unit tests cannot catch these bugs. **Integration tests** run the real app with a real database, so they catch them before the deploy.

## The idea in plain words

Think of a new metro line before it opens. Engineers have tested each motor and each door alone. Then they run a full **trial run**: a real train, on the real track, with real signals. Only the passengers are missing.

- The real train and track are your real app: routing, middleware, DI, EF Core.
- Running it in the depot, not on the city line, is **WebApplicationFactory**. The whole app runs in memory, inside the test.
- A temporary track built only for the trial, then removed, is **Testcontainers**. It starts a real SQL Server in Docker for the tests and deletes it after.

An **integration test** checks that the real parts of your system work together. **WebApplicationFactory** is an ASP.NET Core class that starts your whole API in memory and gives you an `HttpClient` to call it. **Testcontainers** is a library that starts Docker containers from test code.

## How it works

1. **The test asks for a client.** You call `factory.CreateClient()`.
2. **The factory builds your real app.** It runs your `Program.cs`, with all the real services and middleware.
3. **It swaps the web server.** Instead of Kestrel, it uses **TestServer**, an in-memory server. No network port is opened. Requests go straight from the `HttpClient` into the pipeline.
4. **You can change the app for tests.** Override `ConfigureWebHost` to change settings or replace services, like a fake email sender.
5. **Testcontainers starts the database.** It talks to Docker, pulls the SQL Server image, starts a container on a random free port, and waits until SQL Server is ready.
6. **The test calls the API.** The request runs through routing, model binding, validation, filters, your controller, EF Core and real SQL Server.
7. **Cleanup.** The factory stops the in-memory server. Testcontainers stops and removes the container.

```mermaid
sequenceDiagram
    participant T as Test
    participant F as WebApplicationFactory
    participant D as Docker (Testcontainers)
    participant A as Your API in memory
    participant S as SQL Server container
    T->>D: Start SQL Server container
    D-->>T: Connection string (random port)
    T->>F: CreateClient()
    F->>A: Build app from Program.cs, use TestServer
    T->>A: POST /api/products
    A->>S: INSERT via EF Core
    S-->>A: OK
    A-->>T: 201 Created
    T->>D: Dispose: remove container
```

Packages you need: `Microsoft.AspNetCore.Mvc.Testing` and, for SQL Server, `Testcontainers.MsSql`. The machine that runs the tests needs Docker.

## Code you would write at work

**Step 1. Let the test project see `Program`** (ASP.NET Core 6 and later, minimal hosting). Top-level statements create a `Program` class that is not public, so add this line at the end of `Program.cs`:

```csharp
public partial class Program { }   // lets WebApplicationFactory<Program> find the app
```

**Step 2. A factory with a real SQL Server** (xUnit v2, .NET 8 and later). It matches [Coding round: add tests to the CRUD API](../05-aspnet-core/coding-round-add-tests-to-the-crud-api.md), plus a fake email sender:

```csharp
public class ApiFactory : WebApplicationFactory<Program>, IAsyncLifetime
{
    private readonly MsSqlContainer _sql = new MsSqlBuilder("mcr.microsoft.com/mssql/server:2022-latest")
        .Build();                                    // newer versions want the image here

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        builder.UseEnvironment("Testing");              // no dev-only middleware, no secrets
        builder.ConfigureAppConfiguration((_, config) =>
            config.AddInMemoryCollection(new Dictionary<string, string?>
            {
                ["ConnectionStrings:Default"] = _sql.GetConnectionString() // wins over appsettings.json
            }));
        builder.ConfigureTestServices(services =>
        {
            services.RemoveAll<IEmailSender>();          // never send real emails from tests
            services.AddSingleton<IEmailSender, FakeEmailSender>();
        });
    }

    public async Task InitializeAsync()
    {
        await _sql.StartAsync();                         // SQL Server in Docker, random free port
        using var scope = Services.CreateScope();        // first use of Services builds the app
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        await db.Database.MigrateAsync();                // the real migrations get tested too
    }

    public new async Task DisposeAsync()
    {
        await _sql.DisposeAsync();
        await base.DisposeAsync();
    }
}
```

`ConfigureTestServices` runs **after** the app's own registrations. So your test registrations win. `RemoveAll` comes from `Microsoft.Extensions.DependencyInjection.Extensions`.

**Step 3. A test** that goes through the whole pipeline:

```csharp
public class ProductsApiTests : IClassFixture<ApiFactory>
{
    private readonly HttpClient _client;
    public ProductsApiTests(ApiFactory factory) => _client = factory.CreateClient();

    [Fact]
    public async Task Post_ThenGet_ReturnsTheSavedProduct()
    {
        var create = await _client.PostAsJsonAsync("/api/products",
            new { name = "Tiffin box", price = 450m });
        Assert.Equal(HttpStatusCode.Created, create.StatusCode);

        var get = await _client.GetAsync(create.Headers.Location);     // follows the real route
        var product = await get.Content.ReadFromJsonAsync<ProductDto>();
        Assert.Equal("Tiffin box", product!.Name);                      // came back from SQL Server
    }
}
```

**A fake login for `[Authorize]` endpoints** (.NET 8 and later constructor):

```csharp
public class TestAuthHandler : AuthenticationHandler<AuthenticationSchemeOptions>
{
    public TestAuthHandler(IOptionsMonitor<AuthenticationSchemeOptions> options,
        ILoggerFactory logger, UrlEncoder encoder) : base(options, logger, encoder) { }

    protected override Task<AuthenticateResult> HandleAuthenticateAsync()
    {
        var claims = new[] { new Claim(ClaimTypes.Name, "test-user"), new Claim(ClaimTypes.Role, "Admin") };
        var principal = new ClaimsPrincipal(new ClaimsIdentity(claims, "Test"));
        return Task.FromResult(AuthenticateResult.Success(new AuthenticationTicket(principal, "Test")));
    }
}

// In ConfigureTestServices: make "Test" the default scheme.
services.AddAuthentication(defaultScheme: "Test")
        .AddScheme<AuthenticationSchemeOptions, TestAuthHandler>("Test", _ => { });
```

**Run in Azure DevOps.** Use a Linux agent. Microsoft-hosted Ubuntu agents have Docker, so Testcontainers works there:

```yaml
- job: IntegrationTests
  pool: { vmImage: ubuntu-latest }        # Windows agents run Windows containers, not the Linux SQL image
  steps:
  - task: UseDotNet@2
    inputs: { packageType: sdk, version: 8.x }
  - script: dotnet test tests/Api.IntegrationTests --logger trx
  - task: PublishTestResults@2
    condition: always()                   # publish results even when tests fail
    inputs: { testResultsFormat: VSTest, testResultsFiles: '**/*.trx' }
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: Web API 2 | Run the API in memory with `HttpServer`: `new HttpClient(new HttpServer(config))`. OWIN apps can use `TestServer.Create<Startup>()` from `Microsoft.Owin.Testing`. | "In Web API 2 we did in-memory tests with HttpServer and our real WebApiConfig." |
| .NET Framework 4.x: MVC 5, WebForms | No in-memory host, because they depend on `System.Web` and IIS. Teams test through a browser with Selenium, or move logic into testable classes. | "MVC 5 has no in-memory test server, so we kept controllers thin." |
| ASP.NET Core 1.x to 2.0 | `TestServer` from `Microsoft.AspNetCore.TestHost`, built by hand with a `WebHostBuilder`. | "Before 2.1 we built a TestServer ourselves." |
| ASP.NET Core 2.1 to 5 | `WebApplicationFactory<Startup>` from `Microsoft.AspNetCore.Mvc.Testing`. | "We used WebApplicationFactory with our Startup class." |
| ASP.NET Core 6 to 9 | Minimal hosting. Use `WebApplicationFactory<Program>` and add `public partial class Program { }`. | "With minimal hosting we expose Program with a partial class." |
| ASP.NET Core 10 | A source generator makes `Program` public, so the partial class line is no longer needed. Keeping it does no harm. Check the release notes for details. | "In .NET 10 the extra Program line is optional." |
| Testcontainers for .NET | Version 3 and later use module packages like `Testcontainers.MsSql` and `MsSqlBuilder`. Version 4 releases from late 2025 want the image in the constructor. The empty constructor is obsolete. | "We use the MsSql module. It handles the EULA, password and wait-until-ready." |
| .NET Aspire | The `Aspire.Hosting.Testing` package can start the whole app model, with all services and containers, in a test. | "For an Aspire solution, we can test several services together." |

## Interview questions

### Q1. What is WebApplicationFactory, and how does it work?

**Say this first:** It is a class from `Microsoft.AspNetCore.Mvc.Testing` that starts your real ASP.NET Core app in memory for tests. It runs your `Program.cs` but swaps Kestrel for an in-memory TestServer. `CreateClient()` gives an `HttpClient` that sends requests straight into your pipeline.

<details>
<summary>Deeper answer</summary>

Because it runs your real `Program.cs`, every part is tested: DI registrations, middleware order, routing, model binding, validation, filters, JSON settings and exception handling. No port is opened, so tests run fast and in parallel without port clashes.

Useful options:

- `WithWebHostBuilder(...)` makes a changed copy of the factory for one test.
- `factory.Services` gives the app's service provider. Use it to seed data in a scope.
- `CreateClient(new WebApplicationFactoryClientOptions { AllowAutoRedirect = false })` lets you assert on a redirect.

The factory runs the app in the Development environment by default. Many teams set `UseEnvironment("Testing")`.

</details>

**Follow-ups:**
- What is TestServer?
- Why do we need `public partial class Program { }`?

**Avoid saying:** "WebApplicationFactory deploys the app to IIS for tests." It runs in memory inside the test process.

### Q2. How do you replace a service or a setting in an integration test?

**Say this first:** Override `ConfigureWebHost` in a custom factory. Use `ConfigureTestServices` to remove a real service and add a fake one. It runs after the app's own registrations, so the fake wins. For settings, add an in-memory configuration source, which wins over `appsettings.json`.

<details>
<summary>Deeper answer</summary>

Replace only what you must:

- **Email, SMS, payment gateway:** replace with fakes. Tests must not reach real customers or charge money.
- **External HTTP APIs:** replace the `HttpMessageHandler`, or use a stub server such as WireMock.Net.
- **Database:** keep it real, but point it to a test database.

Read the connection string inside the `AddDbContext` options lambda. That lambda runs when EF Core first needs the options, after the test settings are in place.

</details>

**Follow-ups:**
- What is the difference between `ConfigureServices` and `ConfigureTestServices` here?
- How would you change one setting for only one test? (`WithWebHostBuilder`)

**Avoid saying:** "I add `if (env.IsTesting())` checks in Program.cs." Test logic should not leak into app code.

### Q3. Why use Testcontainers instead of the EF Core in-memory provider?

**Say this first:** The in-memory provider is not a real database. It does not run SQL, so it misses translation errors, constraints, transactions and SQL Server behaviour. Testcontainers starts a real SQL Server in Docker, so tests see the same behaviour as production.

<details>
<summary>Deeper answer</summary>

Bugs the in-memory provider misses:

- A LINQ query EF Core cannot translate to SQL.
- A unique index or foreign key that rejects bad data.
- Case-insensitive string compare, which depends on SQL Server **collation**. Collation is the set of rules for comparing and sorting text.
- Raw SQL, stored procedures, `rowversion` concurrency and transactions.

The EF Core docs also advise against the in-memory provider for testing. SQLite in-memory mode is closer, but it is still a different database engine. Testcontainers gives you the real engine. Each run gets a fresh container, and nothing is left behind.

</details>

**Follow-ups:**
- How long does a SQL Server container take to start, and how do you make it start only once?
- What else can Testcontainers start? (Redis, Azurite for Azure Storage, RabbitMQ and more)

**Avoid saying:** "In-memory is fine because EF Core hides the database." Your queries still run on a real database in production.

### Q4. How do you keep integration tests independent when they share one database?

**Say this first:** Start the container once per test class or collection, because it is slow to start. Then give each test its own data, or reset the data before each test. The **Respawn** library deletes data from all tables quickly, without dropping the schema.

<details>
<summary>Deeper answer</summary>

Options, from simplest:

1. **Unique data per test.** Each test creates its own product with a unique name, and asserts only on that row.
2. **Reset before each test with Respawn.** It reads foreign keys and deletes rows in the right order:

```csharp
_respawner = await Respawner.CreateAsync(connectionString, new RespawnerOptions
{
    TablesToIgnore = new Table[] { "__EFMigrationsHistory" }   // keep migration history
});
await _respawner.ResetAsync(connectionString);                 // call before each test
```

3. **Transaction and rollback.** Open a transaction and roll it back after the test. This is hard when the API creates its own `DbContext` per request.

In xUnit, put classes that share one database in the same **collection**, using `ICollectionFixture<T>`. Tests in one collection do not run in parallel.

</details>

**Follow-ups:**
- What breaks if two tests run in parallel on the same table?
- How do you seed reference data, like a list of states?

**Avoid saying:** "We start a new container for every test." It works, but it is far too slow.

### Q5. How do you test endpoints that need [Authorize]?

**Say this first:** I register a test authentication handler that always signs in a fixed test user with known claims. I make it the default scheme in `ConfigureTestServices`. Then I can test both allowed and forbidden cases by changing the claims.

<details>
<summary>Deeper answer</summary>

The handler returns `AuthenticateResult.Success` with a `ClaimsPrincipal`. To test roles, make the claims configurable, for example from a request header the handler reads. Check three cases:

- No user: expect 401 Unauthorized.
- A user without the role: expect 403 Forbidden.
- A user with the role: expect 200.

If your app sets `DefaultAuthenticateScheme` or uses named schemes in policies, set those to "Test" too. Another option is to create real JWTs in tests with a test signing key. That also checks your token settings.

</details>

**Follow-ups:**
- What is the difference between 401 and 403?
- Would you call the real Microsoft Entra ID from tests? (no, it is slow and needs secrets)

**Avoid saying:** "I remove `[Authorize]` in the test environment." Then you never test your security rules.

### Q6. How do you run Testcontainers tests in Azure DevOps?

**Say this first:** Use a Microsoft-hosted Ubuntu agent, which has Docker installed. Testcontainers starts SQL Server there like on a laptop. On a self-hosted agent, Docker must be installed and the agent user must be allowed to use it.

<details>
<summary>Deeper answer</summary>

- Windows-hosted agents run Windows containers. The SQL Server image is a Linux image, so use `ubuntu-latest`.
- Publish results with `PublishTestResults@2` and `condition: always()`, so failures show in the run.
- Run unit tests and integration tests as separate steps or jobs. Then a pull request gets the fast unit test result first.
- Another option is an Azure DevOps **service container**. The pipeline starts SQL Server next to the job, and tests use a fixed connection string. Testcontainers is easier, because the same code runs on laptops and agents.

</details>

**Follow-ups:**
- How do you stop integration tests from running on every local build? (separate project, or a trait filter)
- How long does your integration stage take?

**Avoid saying:** "We run integration tests against the shared QA database." Tests clash with each other and with manual testers.

### Q7. Integration tests are slow. How do you speed them up?

**Say this first:** Start expensive things once: one factory and one container per test collection, not per test. Reset data with Respawn instead of recreating the database. Run test classes in parallel where they do not share data, and keep slow end-to-end checks few.

<details>
<summary>Deeper answer</summary>

More ideas:

- Run migrations once in the fixture, not in each test.
- Reuse one `HttpClient` per test class.
- Split the suite. Run a small smoke set on every pull request and the full set on merge to `main`.
- Do not test every validation rule through HTTP. Test rules in unit tests, and test one invalid case through HTTP to check the wiring.

</details>

**Follow-ups:**
- What is a test collection in xUnit?
- What would you cut if the build had to finish in five minutes?

**Avoid saying:** "We skip integration tests in CI because they are slow." Then the bugs they catch reach production.

### Q8. How do you write integration tests for a .NET Framework Web API 2 app?

**Say this first:** Web API 2 can run in memory. Build an `HttpConfiguration`, call your real `WebApiConfig.Register`, and create `new HttpClient(new HttpServer(config))`. Requests then run through routing, filters and formatters without IIS.

<details>
<summary>Deeper answer</summary>

```csharp
var config = new HttpConfiguration();
WebApiConfig.Register(config);                              // the real routes and filters
using (var server = new HttpServer(config))
using (var client = new HttpClient(server))
{
    var response = await client.GetAsync("http://localhost/api/products/1"); // host is not used
    Assert.AreEqual(HttpStatusCode.OK, response.StatusCode);
}
```

For the database, use a test database on a local SQL Server or LocalDB, or a SQL Server container. [Testing classic MVC 5 and Web API 2 code](testing-classic-mvc-5-and-web-api-2-code.md) covers this in more detail.

</details>

**Follow-ups:**
- How do you swap the DI container registrations in this setup?
- Can you do the same for MVC 5? (no, it needs `System.Web`)

**Avoid saying:** "You cannot test .NET Framework APIs without deploying them." Web API 2 has an in-memory host.

## Mistakes in real projects

1. **Testing against a shared database.** Tests fail when another person changes the data. Fix: one container per run, and reset data with Respawn.
2. **Using the EF Core in-memory provider "to be fast".** SQL bugs reach production. Fix: Testcontainers with SQL Server.
3. **Starting a container per test.** The suite takes 30 minutes. Fix: share it with a class or collection fixture.
4. **Calling real external services.** Tests send SMS or emails and fail when the partner is down. Fix: replace them in `ConfigureTestServices`.
5. **Running Testcontainers on a Windows agent.** The Linux SQL image does not start. Fix: use `ubuntu-latest` in Azure DevOps.

## Compare with

| | Unit test with mocks | Integration test (WebApplicationFactory + Testcontainers) | End-to-end test |
| --- | --- | --- | --- |
| What runs for real | one class | the whole API and SQL Server | browser, Angular, API, database |
| Speed | milliseconds | seconds | seconds to minutes |
| Catches DI, routing, SQL bugs | no | yes | yes |
| Needs Docker or a deploy | no | Docker | a deployed environment |
| Where it runs in Azure DevOps | every PR | every PR, Linux agent | after deploy to test |

## Where I used this

- Did your team test against a real database? Shared, LocalDB or Docker?
- Name a bug an integration test caught that unit tests missed.
- How did you handle `[Authorize]` endpoints in tests?
- How long did your integration tests take in the pipeline, and what did you do to speed them up?

## Remember this

- WebApplicationFactory runs your real `Program.cs` in memory with TestServer.
- `ConfigureTestServices` runs last, so test fakes win.
- Testcontainers starts real SQL Server in Docker. Avoid the EF in-memory provider.
- Share one container per collection. Reset data with Respawn.
- In Azure DevOps, run Testcontainers on an Ubuntu agent.
