# Web API 2 to ASP.NET Core Web API

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your Angular app calls an ASP.NET Web API 2 service on .NET Framework 4.6.1. The API runs on one Windows server with IIS. The team wants to run it in Azure containers, scale it out, and get better speed. So the API must move to ASP.NET Core.

An API is often the easiest part of a .NET Framework app to move. It has no views and no ViewState. But Web API 2 has its own names for many things, like `IHttpActionResult`, message handlers and formatters. Interviewers want to know if you can map each one to the ASP.NET Core way.

## The idea in plain words

Think of a railway ticket counter that moves to a new station building. The clerks, the ticket rules and the fares stay the same. Your controllers and business rules are like that. But the queue system, the token machine and the security check at the door are new. Old staff must learn the new machines.

- Clerks and fares: your controllers, DTOs and services.
- Old token machine: Web API 2 message handlers, `WebApiConfig`, formatters.
- New machines: middleware, `[ApiController]`, input and output formatters, built-in DI.

**Moving Web API 2 to ASP.NET Core Web API** means you keep your endpoints, routes and contracts. You rewrite the startup, the pipeline pieces and the return types in the ASP.NET Core style.

## How it works

1. **Freeze the contract.** Write down every URL, HTTP verb, request body and response shape. An Angular client depends on these. A Swagger file from the old API helps a lot.
2. **Create the ASP.NET Core project.** Use the Web API template. Code from `WebApiConfig.Register` and `Global.asax` moves to `Program.cs`.
3. **Change the base class.** `ApiController` from `System.Web.Http` becomes `ControllerBase` from `Microsoft.AspNetCore.Mvc`. Add the `[ApiController]` attribute.
4. **Fix routes.** Web API 2 could pick the HTTP verb from the method name, like `GetProducts`. Core does not do this. Add `[HttpGet]`, `[HttpPost]` and the others to every action.
5. **Fix return types.** `IHttpActionResult` and `HttpResponseMessage` become `IActionResult` or `ActionResult<T>`.
6. **Fix binding attributes.** `[FromUri]` becomes `[FromQuery]` or `[FromRoute]`. `[FromBody]` stays.
7. **Move pipeline code.** Message handlers become middleware. Exception filters and `IExceptionHandler` become the Core exception handler. CORS, auth and Swagger get their Core packages.
8. **Run the same API tests against both.** The response codes and JSON must match, or the Angular app breaks.

```mermaid
flowchart LR
    A[Request] --> M1[Middleware: exception handler]
    M1 --> M2[Middleware: CORS]
    M2 --> M3[Middleware: authentication and authorization]
    M3 --> R[Routing finds the action]
    R --> F[Filters, model binding, validation]
    F --> C[Controller action]
    C --> O[Output formatter writes JSON]
```

What each Web API 2 piece becomes:

| Web API 2 | ASP.NET Core |
| --- | --- |
| `ApiController` | `ControllerBase` with `[ApiController]` |
| `WebApiConfig.Register` | `Program.cs` |
| `config.MapHttpAttributeRoutes()` | `app.MapControllers()` |
| `[RoutePrefix("api/products")]` | `[Route("api/[controller]")]` or `[Route("api/products")]` on the class |
| `IHttpActionResult`, `HttpResponseMessage` | `IActionResult`, `ActionResult<T>` |
| `Ok()`, `NotFound()`, `BadRequest()` | Same names on `ControllerBase` |
| `CreatedAtRoute("DefaultApi", ...)` | `CreatedAtAction(nameof(Get), ...)` |
| `[FromUri]` | `[FromQuery]` or `[FromRoute]` |
| `if (!ModelState.IsValid)` in each action | Automatic 400 response from `[ApiController]` |
| `DelegatingHandler` message handler | Middleware |
| Media type formatters | Input and output formatters |
| `JsonMediaTypeFormatter` (Newtonsoft.Json) | System.Text.Json (or `AddNewtonsoftJson`) |
| `ExceptionFilterAttribute`, `IExceptionHandler` | `UseExceptionHandler`, `IExceptionHandler` (.NET 8 and later), ProblemDetails |
| `[EnableCors]` from Microsoft.AspNet.WebApi.Cors | `AddCors` and `UseCors` |
| OWIN OAuth server (`OAuthAuthorizationServerProvider`) | JWT bearer auth with an identity provider |
| Swashbuckle for Web API 2 | Swashbuckle.AspNetCore, or built-in OpenAPI in .NET 9 and later |

## Code you would write at work

**A Web API 2 controller** on .NET Framework 4.x:

```csharp
// Web API 2: System.Web.Http
[RoutePrefix("api/products")]
public class ProductsController : ApiController
{
    private readonly IProductService _products;
    public ProductsController(IProductService products) => _products = products; // via Unity or Autofac

    [Route("{id:int}")]
    public async Task<IHttpActionResult> GetProduct(int id)  // verb picked from the "Get" prefix
    {
        var product = await _products.FindAsync(id);
        if (product == null) return NotFound();
        return Ok(product);
    }

    [Route("")]
    public async Task<IHttpActionResult> PostProduct(ProductDto dto)
    {
        if (!ModelState.IsValid) return BadRequest(ModelState); // checked by hand
        var id = await _products.AddAsync(dto);
        return Created($"api/products/{id}", dto);
    }
}
```

**The same controller in ASP.NET Core** (works from .NET 6 on):

```csharp
[ApiController]                       // auto 400, binding rules, ProblemDetails
[Route("api/products")]
public class ProductsController : ControllerBase
{
    private readonly IProductService _products;
    public ProductsController(IProductService products) => _products = products; // built-in DI

    [HttpGet("{id:int}")]             // the verb attribute is required now
    public async Task<ActionResult<ProductDto>> Get(int id)
    {
        var product = await _products.FindAsync(id);
        if (product is null) return NotFound();
        return product;               // ActionResult<T> wraps it in a 200
    }

    [HttpPost]
    public async Task<IActionResult> Create(ProductDto dto) // [FromBody] is inferred
    {
        var id = await _products.AddAsync(dto);  // no ModelState check: [ApiController] did it
        return CreatedAtAction(nameof(Get), new { id }, dto);
    }
}
```

**`Program.cs`** replaces `WebApiConfig` and `Global.asax`:

```csharp
// ASP.NET Core 8 and later
var builder = WebApplication.CreateBuilder(args);

builder.Services.AddControllers()
    .AddJsonOptions(o => o.JsonSerializerOptions.PropertyNamingPolicy = null); // keep PascalCase only if old clients need it
builder.Services.AddScoped<IProductService, ProductService>();
builder.Services.AddCors(o => o.AddPolicy("Spa", p =>
    p.WithOrigins("https://shop.example.com").AllowAnyHeader().AllowAnyMethod()));
builder.Services.AddProblemDetails();
builder.Services.AddExceptionHandler<GlobalExceptionHandler>();

var app = builder.Build();
app.UseExceptionHandler();   // first, so it catches errors from everything after it
app.UseCors("Spa");
app.UseAuthentication();
app.UseAuthorization();
app.MapControllers();
app.Run();
```

**A message handler becomes middleware.** This Web API 2 handler checks an API key:

```csharp
// Web API 2: registered with config.MessageHandlers.Add(new ApiKeyHandler());
public class ApiKeyHandler : DelegatingHandler
{
    protected override async Task<HttpResponseMessage> SendAsync(
        HttpRequestMessage request, CancellationToken cancellationToken)
    {
        IEnumerable<string> values;
        if (!request.Headers.TryGetValues("X-Api-Key", out values) || values.First() != ApiKeys.Expected)
            return request.CreateResponse(HttpStatusCode.Unauthorized); // stop here
        return await base.SendAsync(request, cancellationToken);
    }
}
```

```csharp
// ASP.NET Core 6 and later: the same check as middleware in Program.cs
app.Use(async (context, next) =>
{
    if (!context.Request.Headers.TryGetValue("X-Api-Key", out var key) || key != ApiKeys.Expected)
    {
        context.Response.StatusCode = StatusCodes.Status401Unauthorized; // stop here
        return;
    }
    await next(context);
});
```

**A global exception handler** in .NET 8 and later. It replaces a Web API 2 `ExceptionFilterAttribute` or `ExceptionHandler`:

```csharp
public class GlobalExceptionHandler : IExceptionHandler
{
    private readonly ILogger<GlobalExceptionHandler> _logger;
    public GlobalExceptionHandler(ILogger<GlobalExceptionHandler> logger) => _logger = logger;

    public async ValueTask<bool> TryHandleAsync(
        HttpContext context, Exception exception, CancellationToken cancellationToken)
    {
        _logger.LogError(exception, "Unhandled error");
        context.Response.StatusCode = StatusCodes.Status500InternalServerError;
        await context.Response.WriteAsJsonAsync(new ProblemDetails
        {
            Status = 500,
            Title = "Something went wrong" // never send the stack trace to clients
        }, cancellationToken);
        return true; // true means "handled, stop here"
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| Web API 2 on .NET Framework 4.5 to 4.8 | Separate from MVC 5. `ApiController`, `IHttpActionResult`, message handlers, Newtonsoft.Json formatters. Hosted on IIS or self-hosted with OWIN. | "Our API is Web API 2 with attribute routing and Autofac." |
| ASP.NET Core 1.x and 2.x | MVC and Web API merged. `[ApiController]` arrived in 2.1, with `ActionResult<T>`. A Web API compat shim existed in 2.x. | "Core has one controller model for pages and APIs." |
| ASP.NET Core 3.0 to 5 | System.Text.Json becomes the default. Endpoint routing. The compat shim is gone, so you must rewrite `HttpResponseMessage` code. | "From 3.0, JSON is System.Text.Json and camelCase by default." |
| .NET 6 and .NET 7 | Minimal hosting in `Program.cs`. **Minimal APIs** (`app.MapGet`) arrive in 6. `AddProblemDetails` and `TypedResults` arrive in 7. | "We can choose controllers or minimal APIs." |
| .NET 8 | `IExceptionHandler` for global errors. Identity API endpoints can issue bearer tokens. | "Global errors go through IExceptionHandler and ProblemDetails." |
| .NET 9, .NET 10 and later | New templates use built-in OpenAPI (`AddOpenApi`, `MapOpenApi`) instead of Swashbuckle. Controllers work the same. | "Swagger UI is now optional. The OpenAPI document is built in." |

## Interview questions

### Q1. What are the main changes when you move a Web API 2 controller to ASP.NET Core?

**Say this first:** The base class becomes `ControllerBase` with `[ApiController]`. Return types become `IActionResult` or `ActionResult<T>`. Every action needs an HTTP verb attribute, because Core does not pick the verb from the method name.

<details>
<summary>Deeper answer</summary>

Also:

- `[FromUri]` becomes `[FromQuery]` or `[FromRoute]`.
- `[RoutePrefix]` becomes `[Route]` on the class.
- Manual `ModelState.IsValid` checks can go, because `[ApiController]` returns 400 by itself.
- `HttpResponseMessage` code must be rewritten. `Request.CreateResponse(...)` does not exist.
- JSON is System.Text.Json and camelCase by default.

</details>

**Follow-ups:**
- What does `[ApiController]` do?
- What is the difference between `IActionResult` and `ActionResult<T>`?

**Avoid saying:** "Only the namespace changes." The verb rules, return types and pipeline all change.

### Q2. What does the [ApiController] attribute do?

**Say this first:** It turns on API behaviours. Invalid models get an automatic 400 response with ProblemDetails. Complex parameters are read from the body without `[FromBody]`. And attribute routing becomes required.

<details>
<summary>Deeper answer</summary>

Four main behaviours:

1. **Automatic 400.** If model validation fails, the action does not run. The client gets a `ValidationProblemDetails` response.
2. **Binding source inference.** Complex types come from the body. Simple types come from the route or query.
3. **Attribute routing required.** Conventional routes do not reach these controllers.
4. **ProblemDetails for errors.** Results like `NotFound()` return a standard error body.

You can turn off the automatic 400 with `SuppressModelStateInvalidFilter` if you need a custom error shape.

</details>

**Follow-ups:**
- What is ProblemDetails? (A standard JSON error format from RFC 7807, now RFC 9457.)
- How do you return your own error format for validation?

**Avoid saying:** "It is needed for the controller to work." A controller works without it. It only adds API behaviours.

### Q3. How do message handlers in Web API 2 map to ASP.NET Core?

**Say this first:** Server-side message handlers become middleware. Middleware runs on every request, in the order you add it in `Program.cs`. If the logic is only for some actions, a filter can be a better fit.

<details>
<summary>Deeper answer</summary>

A Web API 2 `DelegatingHandler` worked on `HttpRequestMessage` and `HttpResponseMessage`. Middleware works on `HttpContext`. Both can stop the request early or add work before and after.

`DelegatingHandler` still exists in Core, but only for **outgoing** calls made by `HttpClient`. You add it with `AddHttpMessageHandler` on an `IHttpClientFactory` client. That is a different job.

</details>

**Follow-ups:**
- When would you use a filter instead of middleware?
- How do you write middleware as a class?

**Avoid saying:** "Register the old handler in Program.cs." The server pipeline does not run `DelegatingHandler`.

### Q4. How did global error handling change?

**Say this first:** Web API 2 used exception filters and the `IExceptionHandler` and `IExceptionLogger` services. In Core we use `UseExceptionHandler` middleware. In .NET 8 and later we add a class that implements the new `IExceptionHandler` and return ProblemDetails.

<details>
<summary>Deeper answer</summary>

- Middleware catches errors from the whole pipeline, not only from controllers.
- Exception filters still exist in Core. They only catch errors inside MVC actions.
- `AddProblemDetails()` gives a standard error body for 4xx and 5xx responses.
- Log the full error on the server. Send only a short message and a trace ID to the client.

The name `IExceptionHandler` exists in both. Web API 2's interface is in `System.Web.Http.ExceptionHandling`. Core's is in `Microsoft.AspNetCore.Diagnostics`. They are different interfaces.

</details>

**Follow-ups:**
- Where should `UseExceptionHandler` go in the pipeline? (Near the top.)
- How do you map a `NotFoundException` to a 404?

**Avoid saying:** "We use try-catch in every action." That repeats code and misses errors outside actions.

### Q5. Our Angular app broke after the API moved. The data shows as undefined. Why?

**Say this first:** Most likely JSON casing. Web API 2 with Newtonsoft.Json kept PascalCase, like `OrderId`. ASP.NET Core uses camelCase, like `orderId`. The Angular code read `order.OrderId`, which is now undefined.

<details>
<summary>Deeper answer</summary>

Two fixes:

- **Best:** Update the Angular models to camelCase. This matches the JavaScript style.
- **Quick:** Keep PascalCase on the server with `PropertyNamingPolicy = null`.

Other JSON differences between Newtonsoft.Json and System.Text.Json:

- System.Text.Json is stricter about types. For example, it does not read the number `12` into a `string` property. Newtonsoft.Json does.
- ASP.NET Core's web defaults do read `"12"` into a number, and match property names without case. A plain `JsonSerializer` call does neither.
- Enums are written as numbers unless you add `JsonStringEnumConverter`.
- Reference loops throw an error unless you set `ReferenceHandler`.

If you need full Newtonsoft behaviour, call `AddNewtonsoftJson()` from the `Microsoft.AspNetCore.Mvc.NewtonsoftJson` package.

</details>

**Follow-ups:**
- What else differs between Newtonsoft.Json and System.Text.Json?
- How would you catch this before release? (Contract tests that compare old and new responses.)

**Avoid saying:** "It is an Angular bug." The API changed its contract.

### Q6. How did you move authentication from Web API 2?

**Say this first:** Many Web API 2 apps used the OWIN OAuth server to issue tokens. ASP.NET Core has no built-in token server like that. So we moved token issuing to an identity provider, like Microsoft Entra ID, and the API only validates JWTs with `AddJwtBearer`.

<details>
<summary>Deeper answer</summary>

```csharp
// ASP.NET Core: the API only checks the token
builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddJwtBearer(o =>
    {
        o.Authority = builder.Configuration["Auth:Authority"]; // the identity provider
        o.Audience = builder.Configuration["Auth:Audience"];   // this API's ID
    });
```

Other choices for issuing tokens are Duende IdentityServer and OpenIddict. In .NET 8 and later, ASP.NET Core Identity can also issue simple bearer tokens with `MapIdentityApi`. Old tokens from the OWIN server will not work in Core. Plan a cut-over where users log in again.

</details>

**Follow-ups:**
- What is the difference between authentication and authorization?
- How do you secure an API called by an Angular SPA?

**Avoid saying:** "We copied the OWIN Startup class." OWIN middleware does not run in ASP.NET Core like that.

### Q7. Should you use controllers or minimal APIs after the move?

**Say this first:** For a migration I keep controllers. The code maps almost one to one, and the team already knows filters and attributes. Minimal APIs are good for new, small services.

<details>
<summary>Deeper answer</summary>

Minimal APIs (.NET 6 and later) map a route to a lambda, like `app.MapGet("/api/products/{id}", ...)`. They have less ceremony and start a little faster. They support filters, validation and OpenAPI in newer versions, but the features differ by version. Check the docs for your version.

Controllers give you model binding, filters, `[ApiController]` and a familiar structure for large APIs. Both run on the same routing and middleware.

</details>

**Follow-ups:**
- What are endpoint filters in minimal APIs?
- What are `TypedResults`?

**Avoid saying:** "Controllers are deprecated." They are fully supported.

### Q8. How do you make sure the new API is the same as the old one?

**Say this first:** I treat the API contract as fixed. I take the old Swagger document and run the same integration tests against old and new. I compare status codes, headers and JSON bodies. Then I release behind a proxy and move traffic step by step.

<details>
<summary>Deeper answer</summary>

- Use `WebApplicationFactory` from `Microsoft.AspNetCore.Mvc.Testing` to run integration tests in memory.
- Record real requests from the old API, then replay them on the new one.
- In Azure, put Azure Front Door, Application Gateway or YARP in front. Send a small share of traffic to the new API first.
- Watch error rates in Application Insights before sending more.

</details>

**Follow-ups:**
- How do you roll back if the new API fails?
- How do you version the API if the contract must change? (`Asp.Versioning` packages, URL or header versioning.)

**Avoid saying:** "QA will test it manually." Manual testing misses small JSON changes.

## Mistakes in real projects

1. **Missing verb attributes.** Actions named `GetAll` without `[HttpGet]` accept any verb, or Swagger fails to build. Fix: add a verb attribute to every action.
2. **JSON contract changes.** camelCase, enum numbers and date formats change quietly. Fix: decide the JSON settings once and test with the real Angular client.
3. **CORS in the wrong place.** `UseCors` after `UseAuthorization`, or `AllowAnyOrigin` with credentials. Fix: put `UseCors` before auth, and list real origins.
4. **`new HttpClient()` in every call, copied from old code.** This can run out of sockets under load. Fix: use `IHttpClientFactory`.
5. **Old Web API 2 packages left in the project.** For example, `Microsoft.AspNet.WebApi.Client` pulled in for one helper. Fix: remove `Microsoft.AspNet.*` packages and use the Core ones.

## Compare with

| | Web API 2 | ASP.NET Core Web API |
| --- | --- | --- |
| Runtime | .NET Framework 4.x | .NET Core 3.0+, .NET 5 and later |
| Base class | `ApiController` | `ControllerBase` + `[ApiController]` |
| Verb selection | Attribute or method-name prefix | Attribute only |
| Return types | `IHttpActionResult`, `HttpResponseMessage` | `IActionResult`, `ActionResult<T>`, typed results |
| Validation | Check `ModelState` by hand | Automatic 400 |
| Pipeline extension | Message handlers | Middleware |
| JSON | Newtonsoft.Json, PascalCase | System.Text.Json, camelCase |
| Hosting | IIS or OWIN self-host | Kestrel, IIS, containers, Azure App Service |
| Token server | OWIN OAuth server built in | Use an identity provider; API validates JWT |

Related pages:

- [MVC 5 to ASP.NET Core MVC](mvc-5-to-aspdotnet-core-mvc.md)
- [Migration strategies](migration-strategies-rewrite-side-by-side-strangler-fig.md)
- [Dependency injection and service lifetimes](../05-aspnet-core/dependency-injection.md)

## Where I used this

- Which Web API 2 service did you build or maintain? Which Angular app called it?
- Did it use message handlers, exception filters or the OWIN OAuth server? How would each move?
- Did you ever face a JSON casing or date format bug between the API and Angular?
- How would you test that the new API returns the same data as the old one?

## Remember this

- `ApiController` becomes `ControllerBase` + `[ApiController]`. Add a verb attribute to every action.
- `IHttpActionResult` and `HttpResponseMessage` become `IActionResult` or `ActionResult<T>`.
- Message handlers become middleware. Global errors go to `UseExceptionHandler` and ProblemDetails.
- JSON changes to System.Text.Json and camelCase. Test the Angular client.
- The OWIN OAuth server has no Core match. Issue tokens from an identity provider and validate JWTs.
