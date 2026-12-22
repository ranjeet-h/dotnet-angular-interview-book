# Controllers vs minimal APIs

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

You need a small API with three endpoints. With controllers, you create a class, inherit from `ControllerBase`, add attributes and write action methods. That is a lot of ceremony for three lines of logic.

Then you need a big API with 200 endpoints, shared filters and a large team. Now structure matters more than saving lines. ASP.NET Core gives you two styles for this reason. Interviewers ask which one you would pick and why.

## The idea in plain words

Think of food in an office. A **controller** is the canteen. It has a fixed menu, counters, staff and rules for everyone. It is good when many people eat every day.

A **minimal API** is a tiffin box. You pack exactly what you need, with nothing extra. It is quick and light, and you decide how to organise it.

A **controller** is a class whose public methods, called **actions**, handle HTTP requests. A **minimal API** maps a URL and HTTP verb straight to a function, usually a lambda, with `app.MapGet`, `app.MapPost` and so on.

Both run on the same ASP.NET Core pipeline, routing, DI and JSON support.

## How it works

1. **Controllers.** You call `builder.Services.AddControllers()` and `app.MapControllers()`. At start-up, ASP.NET Core finds controller classes and reads their route attributes.
2. For each request, it creates a new controller object, binds the parameters, runs **filters** around the action and turns the return value into a response. A filter is code that runs before or after an action.
3. **Minimal APIs.** You call `app.MapGet("/path", handler)`. The handler is a delegate. ASP.NET Core reads its parameters at start-up and builds fast code to bind them.
4. For each request, it binds the parameters, runs any **endpoint filters** and calls your handler. There is no controller object and no MVC filter pipeline.
5. You can mix both styles in one app.

| Feature | Controllers | Minimal APIs |
| --- | --- | --- |
| Shape | Class with action methods | Lambda or method per route |
| Introduced | ASP.NET Core 1.0 | .NET 6 |
| Filters | Action, result, exception, resource, authorization filters | Endpoint filters (.NET 7 and later) |
| Grouping | One class per resource | `MapGroup` (.NET 7 and later) or extension methods |
| Validation | Automatic 400 with `[ApiController]` | Built in from .NET 10 with `AddValidation()`; before that, your own code or a filter |
| Model binding extras | Custom model binders, `[ModelBinder]`, `ModelState` | `BindAsync`, `TryParse`, `[AsParameters]` |
| Views, Razor | Yes, with `Controller` | No, APIs only |
| Native AOT | No | Yes, from .NET 8 |

## Code you would write at work

The same "get order by id" endpoint, as a controller (ASP.NET Core 6 and later):

```csharp
[ApiController]
[Route("api/orders")]
public class OrdersController : ControllerBase
{
    private readonly IOrderService _orders;
    public OrdersController(IOrderService orders) => _orders = orders; // DI through constructor

    [HttpGet("{id:int}")]
    [ProducesResponseType(StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<ActionResult<OrderDto>> GetById(int id, CancellationToken ct)
    {
        var order = await _orders.GetAsync(id, ct);
        return order is null ? NotFound() : Ok(order);
    }
}
```

And as a minimal API with a route group and typed results (.NET 7 and later):

```csharp
// OrderEndpoints.cs: keep endpoints out of Program.cs
public static class OrderEndpoints
{
    public static RouteGroupBuilder MapOrderEndpoints(this IEndpointRouteBuilder app)
    {
        var group = app.MapGroup("/api/orders")
                       .RequireAuthorization()   // applies to every endpoint in the group
                       .WithTags("Orders");      // groups them in OpenAPI docs

        group.MapGet("/{id:int}", GetById);
        return group;
    }

    // DI services and route values are both parameters
    private static async Task<Results<Ok<OrderDto>, NotFound>> GetById(
        int id, IOrderService orders, CancellationToken ct)
    {
        var order = await orders.GetAsync(id, ct);
        return order is null ? TypedResults.NotFound() : TypedResults.Ok(order);
    }
}

// Program.cs
app.MapOrderEndpoints();
```

An endpoint filter, the minimal API version of an action filter (.NET 7 and later):

```csharp
group.MapPost("/", CreateOrder)
     .AddEndpointFilter(async (context, next) =>
     {
         var dto = context.GetArgument<CreateOrderDto>(0); // first handler parameter
         if (dto.Quantity <= 0)
             return TypedResults.ValidationProblem(new Dictionary<string, string[]>
             {
                 ["Quantity"] = new[] { "Quantity must be more than zero." }
             });
         return await next(context); // valid: run the handler
     });
```

In .NET Framework 4.x there is no minimal style. Web API 2 used `ApiController` and MVC 5 used `Controller`. These were two separate frameworks with separate base classes, filters and routing.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: MVC 5 and Web API 2 | Two frameworks. `System.Web.Mvc.Controller` for pages, `System.Web.Http.ApiController` for APIs. Different filters, routing and DI hooks. No minimal style. | "In .NET Framework, MVC and Web API were separate. Core merged them." |
| .NET Framework 4.x: OWIN | You could write raw middleware with `app.Run` to answer requests, but there was no routing or model binding for it. | "The closest thing to minimal APIs was raw OWIN middleware." |
| ASP.NET Core 1.0 to 5 | One controller model: `ControllerBase` for APIs, `Controller` for views. `[ApiController]` added in 2.1. | "Only controllers. ApiController gave us automatic 400s." |
| ASP.NET Core 6 | **Minimal APIs** arrive with `MapGet`, `MapPost` and so on. | "Minimal APIs came with .NET 6 and the new Program.cs." |
| ASP.NET Core 7 | Route groups (`MapGroup`), endpoint filters, `TypedResults`, `Results<T1, T2>` union types, `[AsParameters]`. | ".NET 7 made minimal APIs ready for bigger apps." |
| ASP.NET Core 8 | Native AOT support for minimal APIs, form binding with antiforgery, `CreateSlimBuilder`. | "For AOT and fast cold start, minimal APIs are the only choice." |
| ASP.NET Core 9 to 10 and later | Built-in OpenAPI document generation with `AddOpenApi()`, for both styles. .NET 10 adds built-in validation for minimal APIs with `AddValidation()`. Controllers stay fully supported. | "The gap is small now. I choose by team and project, not by features." |

## Interview questions

### Q1. What are minimal APIs, and how are they different from controllers?

**Say this first:** Minimal APIs, added in .NET 6, map a route straight to a function with `MapGet` or `MapPost`. There is no controller class. Controllers group actions in a class and come with the full MVC filter pipeline, automatic validation and conventions. Both share the same routing, DI and middleware.

<details>
<summary>Deeper answer</summary>

Key differences:

- Minimal APIs have less code and a little less overhead per request.
- Controllers have MVC filters, `ModelState`, custom model binders and Razor views.
- Minimal APIs have endpoint filters and route groups since .NET 7.
- Minimal APIs support Native AOT since .NET 8. Controllers do not.
- With controllers, DI is through the constructor. With minimal APIs, services are handler parameters.

</details>

**Follow-ups:**
- Can you use both in one project? (Yes.)
- How do you add Swagger or OpenAPI docs to minimal APIs?

**Avoid saying:** "Minimal APIs are only for demos." Since .NET 7 they have groups, filters and typed results for real apps.

### Q2. When would you choose controllers, and when minimal APIs?

**Say this first:** I choose minimal APIs for new microservices, small APIs and anything that needs Native AOT or fast start-up. I choose controllers for big existing apps, teams used to MVC, and code that depends on MVC filters, custom model binders or views. Consistency in one codebase matters more than the small speed gain.

<details>
<summary>Deeper answer</summary>

Questions I ask:

- Is this a new service or part of an existing controller-based app?
- Does it rely on MVC-only features, like `IActionFilter` libraries or OData?
- Will it run in Azure Functions-like cold-start conditions or as a small container, where AOT helps?
- How large is the team, and what do they already know?

For a team moving from Web API 2, controllers feel familiar and make the migration simpler. Microsoft's docs now suggest minimal APIs for new APIs, but controllers are not going away.

</details>

**Follow-ups:**
- How do you stop `Program.cs` from growing to 2,000 lines with minimal APIs?
- What did your current project choose, and why?

**Avoid saying:** "Controllers are deprecated." They are fully supported.

### Q3. How do you organise a large minimal API project?

**Say this first:** I do not keep endpoints in `Program.cs`. I make one static class per feature, with an extension method like `MapOrderEndpoints`. Inside it, `MapGroup("/api/orders")` sets the shared prefix, auth and tags once. Handlers are named static methods, not long lambdas, so they are easy to test and read.

<details>
<summary>Deeper answer</summary>

A typical folder layout:

- `Features/Orders/OrderEndpoints.cs` with the route group
- `Features/Orders/CreateOrder.cs` with the handler and its DTOs
- `Features/Orders/OrderService.cs` with business logic

This is close to **vertical slice architecture**, where each feature keeps its own code together. Some teams use the Carter library or an `IEndpoint` interface with reflection to auto-register groups.

</details>

**Follow-ups:**
- How do you apply authorization to a whole group? (`.RequireAuthorization()` on the group.)
- How do you version minimal APIs?

**Avoid saying:** "Put everything in Program.cs, it is minimal." That becomes hard to maintain fast.

### Q4. How do filters work in minimal APIs?

**Say this first:** Minimal APIs do not run MVC filters like `IActionFilter`. Since .NET 7 they have **endpoint filters**. You add them with `AddEndpointFilter`, on one endpoint or a whole group. A filter gets the arguments, can return early, or calls `next` to run the handler.

<details>
<summary>Deeper answer</summary>

An endpoint filter can be a lambda or a class that implements `IEndpointFilter`. Filters run in the order you add them, before and after the handler, like middleware. Use `context.GetArgument<T>(index)` to read handler arguments. For logic that needs no endpoint details, like a correlation ID, middleware is still the better place.

</details>

**Follow-ups:**
- What is the difference between an endpoint filter and middleware?
- Can you inject services into an `IEndpointFilter`? (Yes, through its constructor.)

**Avoid saying:** "`[ServiceFilter]` works on minimal APIs." MVC filter attributes do nothing there.

### Q5. How does validation work in each style?

**Say this first:** With `[ApiController]`, controllers validate data annotations automatically. A bad model returns a 400 `ValidationProblemDetails` before your action runs. Minimal APIs did not validate automatically before .NET 10. You wrote an endpoint filter or used FluentValidation. In .NET 10, `builder.Services.AddValidation()` turns on built-in validation for minimal APIs.

<details>
<summary>Deeper answer</summary>

On .NET 7 to 9, a common pattern is a generic endpoint filter:

```csharp
public class ValidationFilter<T>(IValidator<T> validator) : IEndpointFilter // FluentValidation
{
    public async ValueTask<object?> InvokeAsync(EndpointFilterInvocationContext ctx, EndpointFilterDelegate next)
    {
        var arg = ctx.Arguments.OfType<T>().First();
        var result = await validator.ValidateAsync(arg);
        return result.IsValid ? await next(ctx) : TypedResults.ValidationProblem(result.ToDictionary());
    }
}
```

Add it with `.AddEndpointFilter<ValidationFilter<CreateOrderDto>>()`. Either way, return `ProblemDetails`, so the Angular client gets one error shape.

</details>

**Follow-ups:**
- What does `[ApiController]` do besides validation?
- Which status code do you return for validation errors?

**Avoid saying:** "Minimal APIs validate data annotations the same as controllers in all versions." Check your version; built-in support came in .NET 10.

### Q6. Are minimal APIs faster than controllers?

**Say this first:** A little. Minimal APIs skip controller creation and the MVC filter pipeline, and they build their binding code at start-up. In real apps the database and network take most of the time. So I would not switch only for speed. Native AOT and start-up time are stronger reasons.

<details>
<summary>Deeper answer</summary>

Benchmarks from Microsoft show higher requests per second for minimal APIs. But a SQL Server call of 20 ms hides a gain of a few microseconds. If an interviewer pushes, I say I would measure with a load test, for example with Azure Load Testing or k6, before I decide. With Native AOT, the app starts faster and uses less memory, which matters for small containers that scale often.

</details>

**Follow-ups:**
- What is Native AOT, and what are its limits? (No runtime code generation, limited reflection.)
- How would you prove a performance claim?

**Avoid saying:** "Minimal APIs are 10 times faster." The real difference in a database app is small.

### Q7. How would you move a Web API 2 controller to ASP.NET Core?

**Say this first:** I change `ApiController` to `ControllerBase` with `[ApiController]`. `[RoutePrefix]` becomes `[Route]` on the class. `IHttpActionResult` becomes `IActionResult` or `ActionResult<T>`. `[FromUri]` becomes `[FromQuery]` or `[FromRoute]`. Then I move filters and DI registrations to `Program.cs`.

<details>
<summary>Deeper answer</summary>

Other changes:

- `HttpResponseMessage` returns become `IActionResult` results like `Ok()` or `StatusCode(...)`.
- `System.Web.Http` filters become ASP.NET Core filters or middleware.
- `HttpContext.Current` does not exist; inject `IHttpContextAccessor` only where you must.
- JSON moves from Newtonsoft.Json to System.Text.Json by default. Watch for property name casing and date format changes. You can keep Newtonsoft with `AddNewtonsoftJson()` during the move.

I keep controllers for the migration, so the diff stays small. New endpoints can be minimal APIs later.

</details>

**Follow-ups:**
- What JSON differences did you hit after the move?
- How do you test that the API contract did not change?

**Avoid saying:** "I would rewrite everything as minimal APIs during the migration." Changing two things at once makes bugs hard to find.

## Mistakes in real projects

1. **All minimal endpoints in `Program.cs`.** The file grows huge. Fix: one extension method and route group per feature.
2. **Assuming MVC filters run on minimal APIs.** A global `IActionFilter` for audit silently skips them. Fix: use endpoint filters or middleware for shared logic.
3. **No validation on minimal API inputs before .NET 10.** Bad data reaches the database. Fix: add a validation filter, or `AddValidation()` on .NET 10.
4. **Fat controllers.** Business logic and SQL inside action methods. Fix: keep actions thin and call a service.
5. **Mixing styles at random.** Half the team uses one, half the other, with different error shapes. Fix: agree on one style per service and one `ProblemDetails` error format.

## Compare with

| | Controllers | Minimal APIs |
| --- | --- | --- |
| Code size | More: class, attributes, base class | Less: one line per route |
| DI | Constructor injection | Handler parameters |
| Cross-cutting logic | MVC filters | Endpoint filters, middleware |
| Validation | Automatic with `[ApiController]` | Manual or filter; built in from .NET 10 |
| Native AOT | Not supported | Supported from .NET 8 |
| Best fit | Large existing apps, MVC teams, views | New services, microservices, small containers |

## Where I used this

- Which style does your current project use? Who decided, and why?
- Have you written a minimal API, even a small one for health checks or a demo?
- Which MVC filters does your app depend on? Would they be easy to replace with endpoint filters?
- If you migrated Web API 2 controllers, what was the hardest part: routing, filters or JSON?

## Remember this

- Minimal APIs came in .NET 6; groups, endpoint filters and `TypedResults` in .NET 7.
- Controllers have the full MVC pipeline; minimal APIs have endpoint filters.
- Native AOT works with minimal APIs only.
- Choose by team, existing code and needs, not by small speed gains.
- Both styles can live in one app; keep one error format for both.
