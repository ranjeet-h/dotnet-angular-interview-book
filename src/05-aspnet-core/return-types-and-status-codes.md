# Return types and status codes

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An Angular screen calls `GET /api/orders/99`. The order does not exist. One API returns 200 with an empty body. Another returns 200 with `{ "error": "not found" }`. A third returns 404.

Only the third one lets the Angular `HttpClient` go to its error path. Only the third lets Azure Application Insights count it as a failed request. Status codes are the contract between your API and every client, monitor and proxy. The return type you choose in C# decides how easy it is to send the right one.

## The idea in plain words

Think of a courier delivery. The courier gives you a parcel and a small slip. The slip has a code: "Delivered", "Address not found", "Refused by receiver", "Come back later". You read the slip before you open the parcel.

The **status code** is that slip. It is a three-digit number that says what happened. The **body** is the parcel.

The **return type** of your action decides how you build both. You can return the data alone (`OrderDto`), any result (`IActionResult`), or data or a result (`ActionResult<OrderDto>`). In minimal APIs you return `IResult`, or typed results like `Results<Ok<OrderDto>, NotFound>`.

## How it works

1. Your action returns a value.
2. If it is a plain object, like `OrderDto`, ASP.NET Core wraps it in an `ObjectResult` with status **200**. If the object is `null`, the default response is **204 No Content**.
3. If it is an `IActionResult`, like `NotFound()`, that result decides the status code and body.
4. For an object body, **content negotiation** picks the format. It reads the `Accept` header and chooses an **output formatter**, which turns the object into text. By default that is JSON with System.Text.Json.
5. The status code, headers and body go back to the client.

The five groups of status codes:

| Range | Meaning | Common ones |
| --- | --- | --- |
| 1xx | Information | Rare in APIs |
| 2xx | Success | 200 OK, 201 Created, 202 Accepted, 204 No Content |
| 3xx | Redirect | 301 Moved Permanently, 302 Found, 304 Not Modified |
| 4xx | Client error: the caller must fix something | 400, 401, 403, 404, 405, 409, 415, 422, 429 |
| 5xx | Server error: we must fix something | 500, 502, 503, 504 |

The codes you must know by heart:

| Code | Name | When to return it | Helper in a controller |
| --- | --- | --- | --- |
| 200 | OK | Read or update worked, with a body | `Ok(data)` |
| 201 | Created | A new resource was created; add a `Location` header | `CreatedAtAction(...)` |
| 202 | Accepted | Work was queued and will finish later | `Accepted(...)` |
| 204 | No Content | Worked, nothing to return, like a delete | `NoContent()` |
| 400 | Bad Request | Invalid input | `BadRequest(...)`, `ValidationProblem(...)` |
| 401 | Unauthorized | Not logged in, or the token is missing or expired | `Unauthorized()` |
| 403 | Forbidden | Logged in, but not allowed | `Forbid()` |
| 404 | Not Found | The resource does not exist | `NotFound()` |
| 409 | Conflict | Clashes with current state, like a duplicate or an edit conflict | `Conflict(...)` |
| 422 | Unprocessable Content | Valid format, but breaks a business rule (some teams use 400) | `UnprocessableEntity(...)` |
| 429 | Too Many Requests | Rate limit reached | rate limiter middleware |
| 500 | Internal Server Error | An unhandled bug | `UseExceptionHandler` |
| 503 | Service Unavailable | The app or a dependency is down for now | health checks, gateway |

## Code you would write at work

`ActionResult<T>` in a controller, the usual choice since ASP.NET Core 2.1:

```csharp
[ApiController]
[Route("api/orders")]
public class OrdersController(IOrderService orders) : ControllerBase // primary constructor, C# 12
{
    [HttpGet("{id:int}")]
    public async Task<ActionResult<OrderDto>> GetById(int id)
    {
        var order = await orders.GetAsync(id);
        if (order is null) return NotFound(); // a result
        return order;                          // plain T converts to 200 OK
    }

    [HttpPost]
    public async Task<ActionResult<OrderDto>> Create(CreateOrderDto dto)
    {
        var created = await orders.CreateAsync(dto);
        // 201 with Location: /api/orders/{id}
        return CreatedAtAction(nameof(GetById), new { id = created.Id }, created);
    }

    [HttpDelete("{id:int}")]
    public async Task<IActionResult> Delete(int id) =>
        await orders.DeleteAsync(id) ? NoContent() : NotFound(); // no body to type, so IActionResult
}
```

`TypedResults` and a union return type in a minimal API (.NET 7 and later):

```csharp
app.MapGet("/api/orders/{id:int}",
    async Task<Results<Ok<OrderDto>, NotFound>> (int id, IOrderService orders) =>
    {
        var order = await orders.GetAsync(id);
        return order is null ? TypedResults.NotFound() : TypedResults.Ok(order);
    }); // OpenAPI learns both 200 and 404 from the return type
```

The same in Web API 2 on .NET Framework 4.x:

```csharp
// Web API 2: IHttpActionResult, the ancestor of IActionResult
public IHttpActionResult Get(int id)
{
    var order = _orders.Get(id);
    if (order == null) return NotFound();
    return Ok(order);
}

// Older Web API style: build the HttpResponseMessage yourself
public HttpResponseMessage Post(Order order)
{
    var saved = _orders.Add(order);
    var response = Request.CreateResponse(HttpStatusCode.Created, saved);
    response.Headers.Location = new Uri(Url.Link("DefaultApi", new { id = saved.Id }));
    return response;
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: MVC 5 | `ActionResult` subclasses: `ViewResult`, `JsonResult`, `RedirectResult`, `HttpStatusCodeResult`, `HttpNotFoundResult`. | "In MVC 5 we returned ActionResult, often a view or Json(...)." See [Controllers, action results, NonAction and child actions](../03-classic-dotnet-framework/controllers-action-results-nonaction-and-child-actions.md). |
| .NET Framework 4.x: Web API 2 | Return a plain type, `HttpResponseMessage`, or `IHttpActionResult` with helpers like `Ok()`, `NotFound()`, `Created(...)`. | "We used IHttpActionResult. It is the same idea as IActionResult in Core." |
| ASP.NET Core 1.0 to 2.0 | `IActionResult` and plain types. One `ControllerBase` with helpers like `Ok()` and `NotFound()`. | "IActionResult was the main type." |
| ASP.NET Core 2.1 to 6 | **`ActionResult<T>`** added: return either `T` or a result. `[ProducesResponseType]` documents other codes for Swagger. | "ActionResult of T gives the type for Swagger and still lets me return NotFound." |
| ASP.NET Core 7 to 10 and later | Minimal APIs get **`TypedResults`** and **`Results<T1, T2, ...>`** union types, which document every status code from the return type. `IAsyncEnumerable<T>` returns stream JSON. | "In minimal APIs I use TypedResults so OpenAPI and unit tests know each outcome." |

## Interview questions

### Q1. What is the difference between returning T, IActionResult and ActionResult\<T\>?

**Say this first:** Returning `T` is simple, but it can only give 200 (or 204 for null). `IActionResult` can return any status, but tools like Swagger cannot see the data type. `ActionResult<T>` gives both. I can return a `T` for 200 or a result like `NotFound()`, and the type is still visible.

<details>
<summary>Deeper answer</summary>

`ActionResult<T>` works through implicit conversions from `T` and from `ActionResult`. One limit: C# does not allow implicit conversions from interfaces. So you cannot return an `IEnumerable<T>` directly when the return type is `ActionResult<IEnumerable<T>>`. Call `.ToList()`, or return `Ok(items)`.

For actions with no body, like delete, `IActionResult` is still fine. I add `[ProducesResponseType]` for the extra codes, so the OpenAPI document is complete.

</details>

**Follow-ups:**
- Why does `return orders.Where(...)` fail to compile with `ActionResult<IEnumerable<T>>`?
- How does Swagger know about the 404? (`[ProducesResponseType(404)]`.)

**Avoid saying:** "ActionResult\<T\> is faster than IActionResult." The difference is about types and documentation, not speed.

### Q2. What is the difference between 401 and 403?

**Say this first:** 401 Unauthorized means "I do not know who you are". The token is missing, wrong or expired, so the client should log in again. 403 Forbidden means "I know who you are, but you may not do this". Logging in again will not help.

<details>
<summary>Deeper answer</summary>

In ASP.NET Core, the authorization middleware decides this for `[Authorize]`. It calls **challenge** for an anonymous user and **forbid** for a logged-in user without rights. With JWT bearer, challenge gives 401 and forbid gives 403. With cookie authentication, both become redirects to the login and access-denied pages by default. For an API with cookies, you change that so it returns 401 and 403.

In Angular, an `HttpInterceptor` usually handles 401 by trying a refresh token or going to login. It handles 403 by showing a "no access" message.

</details>

**Follow-ups:**
- What does `Forbid()` do in a controller? (It asks the auth scheme to forbid, which is 403 for JWT.)
- Why is the name "Unauthorized" confusing? (It really means unauthenticated.)

**Avoid saying:** "401 and 403 are the same, both mean no access." Clients must react to them differently.

### Q3. What should a POST that creates a resource return?

**Say this first:** 201 Created, with a `Location` header that points to the new resource, and usually the created object in the body. In a controller I use `CreatedAtAction(nameof(GetById), new { id }, dto)`. It builds the URL from the route, so I never hard-code it.

<details>
<summary>Deeper answer</summary>

If the work is not done yet, for example a report that a background job will build, return **202 Accepted**. Add a URL where the client can check the status. If the same item already exists, like a duplicate email, return **409 Conflict**.

For updates: PUT usually returns 204 No Content, or 200 with the updated object. DELETE returns 204, or 404 if the item does not exist.

</details>

**Follow-ups:**
- What is the difference between PUT and PATCH?
- Which HTTP methods are idempotent? (GET, PUT, DELETE, HEAD, OPTIONS. Not POST.)

**Avoid saying:** "POST always returns 200 with the new ID." It works, but it is not the REST convention, and the `Location` header is lost.

### Q4. What is the difference between 400 and 422, and between 400 and 500?

**Say this first:** 400 means the request is wrong: bad JSON, a missing field or a value of the wrong type. 422 means the format is fine but a business rule fails. Many teams use 400 for both, and that is fine if it is consistent. 500 means a bug on our side. Never return 500 for bad user input.

<details>
<summary>Deeper answer</summary>

`[ApiController]` returns 400 with `ValidationProblemDetails` for model errors. For business rules, some teams return `UnprocessableEntity(problem)` with 422. The key point for monitoring: 4xx means the client must change the request. 5xx means we must fix the server. If you return 500 for "email already used", your Azure alerts fire for normal user mistakes.

</details>

**Follow-ups:**
- What does 415 Unsupported Media Type mean? (Wrong `Content-Type`, like sending form data to a JSON endpoint.)
- What does 405 Method Not Allowed mean?

**Avoid saying:** "Any error is a 500." It hides client mistakes and floods alerts.

### Q5. What are TypedResults, and how are they different from Results?

**Say this first:** Both build responses in minimal APIs. `Results.Ok(x)` returns the general `IResult` interface. `TypedResults.Ok(x)` returns the concrete type `Ok<T>`. With concrete types, I can declare `Results<Ok<OrderDto>, NotFound>` as the return type. Then OpenAPI documents both codes, and unit tests can check the exact result type.

<details>
<summary>Deeper answer</summary>

```csharp
// Unit test without a web server
var result = await OrderHandlers.GetById(99, fakeService);
Assert.IsType<NotFound>(result.Result); // Results<,> exposes the actual result
```

With `Results.*`, the handler returns `IResult`. OpenAPI then knows nothing about the outcomes unless you add `.Produces<OrderDto>(200)` and `.Produces(404)` by hand. `TypedResults` and the `Results<...>` union came in .NET 7.

</details>

**Follow-ups:**
- How many types can `Results<...>` hold? (Up to six.)
- Can you use `TypedResults` in controllers? (Yes, they implement `IResult`, which controllers can return in .NET 7 and later. Most teams still use controller helpers.)

**Avoid saying:** "TypedResults return JSON and Results return text." Both can return any content.

### Q6. How does content negotiation work?

**Say this first:** The client sends an `Accept` header, like `application/json` or `application/xml`. ASP.NET Core picks an output formatter that can write that type. By default only JSON is set up, so it returns JSON even for an unknown `Accept`. I can add XML with `AddXmlSerializerFormatters()`, and return 406 for unsupported types with `ReturnHttpNotAcceptable = true`.

<details>
<summary>Deeper answer</summary>

```csharp
builder.Services.AddControllers(o => o.ReturnHttpNotAcceptable = true) // 406 if we cannot match Accept
    .AddXmlSerializerFormatters();                                     // adds XML in and out
```

Content negotiation only applies to `ObjectResult` bodies, like `Ok(data)`. `[Produces("application/json")]` on a controller forces one format. Minimal APIs do not do content negotiation; they write JSON.

</details>

**Follow-ups:**
- What is the difference between `Accept` and `Content-Type`? (Accept is what the client wants back; Content-Type describes the body being sent.)
- How did Web API 2 handle XML? (XML and JSON formatters were both on by default.)

**Avoid saying:** "The API always returns JSON, there is no negotiation." Controllers do negotiate; JSON is just the default.

### Q7. What happens when an action returns null?

**Say this first:** For an action that returns an object, like `OrderDto` or `ActionResult<OrderDto>`, a `null` value gives **204 No Content** by default. This surprises people who expect 404. So I check for null and return `NotFound()` myself.

<details>
<summary>Deeper answer</summary>

A special output formatter, `HttpNoContentOutputFormatter`, turns a null object body into 204. You can change that, but the clear fix is explicit code. A client that gets 204 for a GET may think the call worked and the item is empty. In Angular, the `HttpClient` then gives `null` to your subscriber, which can cause errors later in the template.

</details>

**Follow-ups:**
- What does an empty list return? (200 with `[]`. That is correct: the collection exists but is empty.)
- Should "no search results" be 404? (No, it is 200 with an empty list.)

**Avoid saying:** "Returning null gives a 404 automatically." It gives 204.

## Mistakes in real projects

1. **200 for everything, with an error flag in the body.** Clients, Azure monitors and retry policies cannot see failures. Fix: use real 4xx and 5xx codes with ProblemDetails.
2. **500 for validation or business errors.** Alerts fire for normal user mistakes. Fix: 400, 409 or 422.
3. **`Unauthorized()` when the user is logged in but lacks a role.** The Angular app logs the user out in a loop. Fix: return 403 with `Forbid()`.
4. **Returning `IEnumerable<T>` from `ActionResult<IEnumerable<T>>`.** It does not compile, or a team switches to `IActionResult` and loses the type. Fix: `.ToList()` or `Ok(items)`.
5. **POST returning 200 with no `Location`.** Clients cannot find the new item without another call. Fix: `CreatedAtAction`.

## Compare with

| | `IActionResult` | `ActionResult<T>` | `TypedResults` with `Results<...>` |
| --- | --- | --- | --- |
| Where | Controllers | Controllers (2.1+) | Minimal APIs (.NET 7+) |
| Can return any status | Yes | Yes | Only the types you list |
| Data type visible to OpenAPI | No, add `[ProducesResponseType]` | Yes, for 200 | Yes, for every listed code |
| Easy to unit test the outcome | Check the result type | Check `.Result` or `.Value` | Check the exact type |
| Best for | No-body actions, mixed results | Most controller actions | Minimal API handlers |

## Where I used this

- Which return type does your project use most? Is it consistent across controllers?
- Did you ever fix a 401 vs 403 bug, or a login loop in Angular?
- What does your API return for a duplicate record, or for a business rule that fails?
- In Web API 2, did your team use `IHttpActionResult` or `HttpResponseMessage`? How did that map to Core?

## Remember this

- `ActionResult<T>`: return `T` for 200 or a result like `NotFound()`.
- 201 + `Location` for create; 204 for delete; 404 for missing; 409 for conflicts.
- 401 = who are you? 403 = I know you, but no.
- 4xx = client must fix; 5xx = we must fix. Never 500 for bad input.
- Minimal APIs: `TypedResults` and `Results<...>` document every outcome. Null from an object action = 204.
