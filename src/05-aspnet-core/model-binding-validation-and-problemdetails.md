# Model binding, validation and ProblemDetails

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An Angular form sends a new customer to your API. The data comes as text: some in the URL, some in the query string, most in a JSON body. Your C# method wants a `CreateCustomerDto` object and an `int`.

Someone must turn that text into C# objects. Someone must also check that the name is not empty and the email looks like an email. And when something is wrong, the Angular app needs errors in one shape it can show next to each field.

Model binding, validation and ProblemDetails are these three jobs.

## The idea in plain words

Think of a bank account opening form. A clerk reads your paper form and types each field into the bank's system. That is **model binding**. Then a checker looks at it: is the PAN number there, is the age above 18? That is **validation**. If something is wrong, you get back a standard slip that lists every problem by field. That is **ProblemDetails**.

- **Model binding** turns data from the HTTP request into the parameters of your action method.
- **Validation** checks those values against rules, like `[Required]` or `[Range]`.
- **ProblemDetails** is a standard JSON format for API errors, defined in RFC 9457 (which replaced RFC 7807).

## How it works

1. The request arrives, and routing picks an action.
2. **Model binding** looks at each action parameter. It decides where to read the value from:
   - `[FromRoute]`: route values, like `{id}`
   - `[FromQuery]`: the query string, like `?page=2`
   - `[FromBody]`: the request body, usually JSON
   - `[FromForm]`: form fields and file uploads
   - `[FromHeader]`: an HTTP header
   - `[FromServices]`: the DI container, not the request
3. With `[ApiController]`, you rarely write these, because it **infers** them. Complex types come from the body, and `IFormFile` from the form. Names in the route template come from the route. Other simple types come from the query.
4. JSON bodies are read by an **input formatter**. By default that is System.Text.Json.
5. **Validation** runs next. It checks data annotations and `IValidatableObject`. All errors go into `ModelState`, a dictionary of field names and messages.
6. With `[ApiController]`, if `ModelState` is invalid, the action does not run. ASP.NET Core returns **400 Bad Request** with a `ValidationProblemDetails` body.
7. Without `[ApiController]`, the action runs, and you must check `ModelState.IsValid` yourself.

A validation error response looks like this. The exact `type` link and `traceId` format depend on the version:

```json
{
  "type": "https://tools.ietf.org/html/rfc9110#section-15.5.1",
  "title": "One or more validation errors occurred.",
  "status": 400,
  "errors": {
    "Email": ["The Email field is not a valid e-mail address."],
    "Name": ["The Name field is required."]
  },
  "traceId": "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-00"
}
```

The standard ProblemDetails fields:

| Field | Meaning |
| --- | --- |
| `type` | A URL that names the kind of error |
| `title` | A short, human-readable summary |
| `status` | The HTTP status code |
| `detail` | An explanation of this one error |
| `instance` | The URL or ID of this one occurrence |
| extensions | Any extra fields, like `traceId` or `errors` |

The response has the content type `application/problem+json`.

## Code you would write at work

A DTO with validation rules. A **DTO** (data transfer object) is a plain class that only carries data in and out of the API:

```csharp
public class CreateCustomerDto : IValidatableObject
{
    [Required, StringLength(100)]
    public string Name { get; set; } = "";

    [Required, EmailAddress]
    public string Email { get; set; } = "";

    [Range(18, 120)]
    public int Age { get; set; }

    public DateTime? JoinedOn { get; set; }

    // Rules that need more than one field, or custom logic
    public IEnumerable<ValidationResult> Validate(ValidationContext context)
    {
        if (JoinedOn > DateTime.UtcNow)
            yield return new ValidationResult("Join date cannot be in the future.", new[] { nameof(JoinedOn) });
    }
}
```

A controller that uses binding sources and returns ProblemDetails (ASP.NET Core 6 and later):

```csharp
[ApiController]                       // automatic 400, binding source inference
[Route("api/customers")]
public class CustomersController : ControllerBase
{
    [HttpPost]
    public async Task<IActionResult> Create(CreateCustomerDto dto, [FromServices] ICustomerService service)
    {
        // dto comes from the body; [FromServices] is needed on .NET 6 and earlier
        // No ModelState check needed: [ApiController] already returned 400 if dto was invalid
        if (await service.EmailExistsAsync(dto.Email))
        {
            ModelState.AddModelError(nameof(dto.Email), "This email is already registered.");
            return ValidationProblem(ModelState); // same shape as automatic errors
        }

        var id = await service.CreateAsync(dto);
        return CreatedAtAction(nameof(GetById), new { id }, null);
    }

    [HttpGet("{id:int}")]
    public IActionResult GetById(int id, [FromQuery] bool includeOrders = false) => Ok();
}
```

Turn every error into ProblemDetails, not only validation (ASP.NET Core 7 and later):

```csharp
builder.Services.AddProblemDetails(); // registers IProblemDetailsService

var app = builder.Build();
app.UseExceptionHandler();   // unhandled exceptions become a 500 ProblemDetails
app.UseStatusCodePages();    // empty 404, 405 and so on get a ProblemDetails body
```

In the Angular app, one error handler can now read `error.errors` for field messages and `error.title` for the summary.

The same validation in Web API 2 on .NET Framework 4.x. There is no automatic 400, so teams write a global filter:

```csharp
// Web API 2: config.Filters.Add(new ValidateModelAttribute());
public class ValidateModelAttribute : ActionFilterAttribute
{
    public override void OnActionExecuting(HttpActionContext actionContext)
    {
        if (!actionContext.ModelState.IsValid)
            actionContext.Response = actionContext.Request.CreateErrorResponse(
                HttpStatusCode.BadRequest, actionContext.ModelState); // HttpError shape, not ProblemDetails
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: MVC 5 | `DefaultModelBinder` binds from form, route and query. `ModelState.IsValid` checked by hand. `[Bind(Include = "...")]` limits fields. Client validation with jQuery Unobtrusive. | "In MVC 5 we checked ModelState in every POST action." See [Model binding and validation in MVC 5](../03-classic-dotnet-framework/model-binding-and-validation-in-mvc-5.md). |
| .NET Framework 4.x: Web API 2 | Simple types from the URI, complex types from the body by default. `[FromUri]` and `[FromBody]`. No automatic 400; a custom filter returns `HttpError`. JSON by Newtonsoft.Json. | "We had a ValidateModel filter registered globally in WebApiConfig." |
| ASP.NET Core 1.0 to 2.0 | One model binding system for MVC and APIs. `ModelState` checked by hand. Newtonsoft.Json. | "Same binding for pages and APIs." |
| ASP.NET Core 2.1 and 2.2 | `[ApiController]`: automatic 400 and binding source inference. `ProblemDetails` and `ValidationProblemDetails` types added. From 2.2, results like `NotFound()` get a ProblemDetails body. | "ApiController gave us automatic validation responses." |
| ASP.NET Core 3.0 to 6 | System.Text.Json is the default formatter. | "JSON moved to System.Text.Json. Watch casing and date handling when you migrate." |
| ASP.NET Core 7 to 10 and later | `AddProblemDetails()` and `IProblemDetailsService` make all errors ProblemDetails. .NET 8 adds `IExceptionHandler`. .NET 10 adds built-in validation for minimal APIs with `AddValidation()`. | "Every error, not only validation, comes back as ProblemDetails, so the client has one error shape." |

## Interview questions

### Q1. What is model binding, and where does it read data from?

**Say this first:** Model binding turns request data into action parameters. It reads from the route, the query string, the body, form fields and headers. You can choose the source with `[FromRoute]`, `[FromQuery]`, `[FromBody]`, `[FromForm]` and `[FromHeader]`. `[FromServices]` gets a value from DI instead.

<details>
<summary>Deeper answer</summary>

Simple types, like `int`, `string`, `Guid` and `DateTime`, come from route, query or form values. Complex types are built by matching property names. Binding is not case-sensitive for names.

With `[ApiController]`, a complex type parameter is assumed to be `[FromBody]`. You can have only **one** `[FromBody]` parameter per action, because the body is a stream that can be read once. If you need two objects, wrap them in one DTO.

</details>

**Follow-ups:**
- What happens if two parameters are marked `[FromBody]`? (An `InvalidOperationException` that says more than one parameter binds from the body.)
- How do you bind a list from the query string? (`?ids=1&ids=2` binds to `int[] ids`.)

**Avoid saying:** "Model binding only reads JSON." JSON is just one source, read by an input formatter.

### Q2. What does the [ApiController] attribute do?

**Say this first:** It turns on API-friendly behaviour. Invalid models return an automatic 400 with `ValidationProblemDetails`. Binding sources are inferred, so complex types come from the body. Attribute routing is required. Error results like `NotFound()` get a ProblemDetails body.

<details>
<summary>Deeper answer</summary>

You can turn off the automatic 400 if you need your own response:

```csharp
builder.Services.AddControllers()
    .ConfigureApiBehaviorOptions(o => o.SuppressModelStateInvalidFilter = true);
```

You can also change the response shape with `InvalidModelStateResponseFactory`. You can put `[ApiController]` on a base controller class or on the whole assembly, so every controller gets it.

</details>

**Follow-ups:**
- How would you return a custom error format for validation?
- Does `[ApiController]` work with conventional routing? (No.)

**Avoid saying:** "It is only a marker for Swagger." It changes real runtime behaviour.

### Q3. How do you validate input? Data annotations, IValidatableObject or FluentValidation?

**Say this first:** For simple rules I use data annotations like `[Required]`, `[StringLength]`, `[Range]` and `[EmailAddress]`. For rules across fields I use `IValidatableObject`. For complex rules, or rules that need a service, I use FluentValidation. Rules that need the database, like "email already exists", I keep in the service layer.

<details>
<summary>Deeper answer</summary>

FluentValidation keeps rules in a separate class, which is easy to unit test:

```csharp
public class CreateCustomerValidator : AbstractValidator<CreateCustomerDto>
{
    public CreateCustomerValidator()
    {
        RuleFor(x => x.Name).NotEmpty().MaximumLength(100);
        RuleFor(x => x.Email).NotEmpty().EmailAddress();
    }
}
```

The FluentValidation team no longer recommends its automatic ASP.NET pipeline integration. Inject `IValidator<T>` and call `ValidateAsync` yourself, or use a filter. Also, client-side Angular validation is only for user experience. The server must always validate again.

</details>

**Follow-ups:**
- Why validate on the server if Angular already validates?
- How do you return a FluentValidation result as ProblemDetails?

**Avoid saying:** "Angular validates the form, so the API does not need to." Anyone can call the API directly.

### Q4. What is ProblemDetails, and why use it?

**Say this first:** ProblemDetails is a standard JSON format for HTTP API errors, from RFC 9457, the update of RFC 7807. It has `type`, `title`, `status`, `detail` and `instance`, plus extra fields like `errors` or `traceId`. Using it means every error from every endpoint has one shape, so clients handle errors in one place.

<details>
<summary>Deeper answer</summary>

In ASP.NET Core 7 and later, I set it up once:

```csharp
builder.Services.AddProblemDetails(o =>
    o.CustomizeProblemDetails = ctx =>
        ctx.ProblemDetails.Extensions["traceId"] = ctx.HttpContext.TraceIdentifier);
app.UseExceptionHandler();
app.UseStatusCodePages();
```

In a controller, `return Problem(detail: "Stock is too low", statusCode: 409);` builds one by hand. In minimal APIs it is `TypedResults.Problem(...)`. For a 500 in production, do not put the stack trace in `detail`. Log it, and return the trace ID so support can find the log in Application Insights.

</details>

**Follow-ups:**
- How is `ValidationProblemDetails` different? (It adds the `errors` dictionary.)
- How would the Angular `HttpInterceptor` use this format?

**Avoid saying:** "We return `{ success: false, message: '...' }` with status 200." Clients and monitoring then cannot use the status code.

### Q5. What is overposting, and how do you prevent it?

**Say this first:** **Overposting**, also called mass assignment, is when a client sends extra fields that you did not mean to accept, like `"isAdmin": true`. If you bind straight to an entity, those values can reach the database. I prevent it by binding to a DTO that has only the allowed fields, then mapping to the entity.

<details>
<summary>Deeper answer</summary>

Bad:

```csharp
[HttpPut("{id}")]
public async Task<IActionResult> Update(int id, User user) // client can set Role, Balance...
{
    _db.Update(user);
    await _db.SaveChangesAsync();
    return NoContent();
}
```

Good: accept `UpdateUserDto` with `Name` and `Phone` only. Load the entity, copy those two fields and save. In MVC 5 the old fix was `[Bind(Include = "Name,Phone")]`. A DTO is clearer and also keeps your API contract separate from your database tables.

</details>

**Follow-ups:**
- What is underposting? (Missing fields get default values, like 0 or null, and overwrite real data.)
- Do you use AutoMapper or manual mapping? Why?

**Avoid saying:** "We bind directly to EF entities to save time." It is a security risk.

### Q6. How do you write a custom model binder, and when would you need one?

**Say this first:** I implement `IModelBinder` and read the raw value from `bindingContext.ValueProvider`. Then I set `bindingContext.Result`. I register it with `[ModelBinder(typeof(MyBinder))]` or a binder provider. I need one rarely, for example to bind a comma-separated list like `?ids=1,2,3`.

<details>
<summary>Deeper answer</summary>

Often there is a simpler way. If a type has a static `TryParse(string, out T)` method, ASP.NET Core can bind it from route and query values without a binder. Minimal APIs also support `TryParse` and a static `BindAsync` method. Write a custom binder only when the value comes from several places or needs services.

</details>

**Follow-ups:**
- What is a value provider?
- How do minimal APIs bind complex query objects? (`[AsParameters]`.)

**Avoid saying:** "I parse `Request.Query` by hand in every action." That skips validation and `ModelState`.

### Q7. Why does a date or decimal sometimes bind wrongly?

**Say this first:** Route and query values bind with the **invariant culture**, so `2026-12-22` and `12.5` work everywhere. Form values bind with the server's current culture, so `22/12/2026` may work on one server and fail on another. JSON bodies follow the JSON formatter's rules, and System.Text.Json expects ISO 8601 dates.

<details>
<summary>Deeper answer</summary>

The safe habit is to send dates from Angular as ISO 8601 strings, like `2026-12-22T10:30:00Z`. `JSON.stringify` on a JavaScript `Date` does this for you. Store and compare in UTC on the server. If you need a date with no time, .NET 6 added `DateOnly`, which System.Text.Json supports from .NET 7. A wrong date in JSON gives a 400 with a message like "The JSON value could not be converted".

</details>

**Follow-ups:**
- How do you handle time zones between Angular, the API and SQL Server?
- `DateTime` vs `DateTimeOffset`: which do you store?

**Avoid saying:** "We set the server culture to en-IN to fix dates." It hides the problem until a server with another culture runs the app.

## Mistakes in real projects

1. **Binding straight to EF entities.** Clients can overpost fields like `IsAdmin`. Fix: use input DTOs.
2. **Checking `ModelState.IsValid` in every action of an `[ApiController]`.** Dead code, because invalid models never reach the action. Fix: remove it, or turn off the automatic filter if you truly need custom handling.
3. **Different error shapes from different endpoints.** Angular needs many error handlers. Fix: `AddProblemDetails`, `UseExceptionHandler` and `ValidationProblem` everywhere.
4. **Nullable reference types surprise.** A non-nullable `string` property counts as required in MVC, so an old client that omits it gets a 400. Fix: mark it `string?` if it is optional.
5. **Stack traces in production error responses.** This leaks internals. Fix: log the exception and return a generic `detail` with a trace ID.

## Compare with

| | ModelState errors (MVC 5, Web API 2) | ProblemDetails (ASP.NET Core 2.1+) |
| --- | --- | --- |
| Shape | `HttpError` or your own format | Standard RFC fields |
| Content type | `application/json` | `application/problem+json` |
| Automatic for validation | No, needs a filter | Yes, with `[ApiController]` |
| Unhandled errors | Your own handler | `AddProblemDetails` and `UseExceptionHandler` |
| Field errors | `ModelState` dictionary | `errors` dictionary in `ValidationProblemDetails` |

## Where I used this

- What does your API return today when a field is invalid? Is it the same shape as a server error?
- Do you use data annotations, FluentValidation or both? Where do database checks live?
- Did you ever fix an overposting bug or a date binding bug? What happened?
- How does your Angular app show server validation errors next to form fields?

## Remember this

- Sources: route, query, body, form, header; services with `[FromServices]`.
- `[ApiController]`: inferred sources and an automatic 400 `ValidationProblemDetails`.
- One `[FromBody]` per action. Bind to DTOs, never to entities.
- ProblemDetails = `type`, `title`, `status`, `detail`, `instance`; RFC 9457.
- `AddProblemDetails` + `UseExceptionHandler` gives one error shape for everything.
