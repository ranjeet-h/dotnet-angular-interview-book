# HttpResponseMessage vs IHttpActionResult

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A Web API action must say more than "here is the data". It must say "201 Created, and the new order is at this URL". Or "404, no such order". Or "here is a PDF file, download it as `invoice.pdf`".

In Web API 1, you built the whole response by hand with `HttpResponseMessage`. The code was long and hard to unit test. Web API 2 added **`IHttpActionResult`**, with short helpers like `Ok()`, `NotFound()` and `Created()`. Both are in old projects, so you must know when to use each.

## The idea in plain words

Think of sending a parcel by courier. With `HttpResponseMessage`, you buy the box, pack it, tape it and write every label yourself. With `IHttpActionResult`, you go to a counter that has ready-made envelope types: "Normal", "Return to sender", "Signature needed". You pick one, and the counter packs it.

- The full parcel is the **HTTP response**: status code, headers and body.
- Packing by hand is **`HttpResponseMessage`**.
- The ready envelopes are the **`IHttpActionResult`** helpers, like `Ok()` and `NotFound()`.

**`HttpResponseMessage`** is a class from `System.Net.Http` that holds a full HTTP response. **`IHttpActionResult`** is a Web API 2 interface with one method, `ExecuteAsync`. That method creates the `HttpResponseMessage` later, when Web API needs it.

## How it works

A Web API 2 action can return four kinds of things:

1. **`void`.** Web API sends **204 No Content**.
2. **`HttpResponseMessage`.** Web API sends it as it is.
3. **`IHttpActionResult`.** Web API calls `ExecuteAsync` to get an `HttpResponseMessage`, then sends it.
4. **Any other type, like `Order` or `List<Order>`.** Web API serializes it with content negotiation and sends **200 OK**.

So `IHttpActionResult` is a recipe for a response. The action returns the recipe. Web API runs it after the action ends.

```mermaid
flowchart LR
    A[Action returns] --> V{What type?}
    V -->|void| N[204 No Content]
    V -->|HttpResponseMessage| S[Send as it is]
    V -->|IHttpActionResult| E[ExecuteAsync builds HttpResponseMessage]
    E --> S
    V -->|Order, List of Order| C[Serialize with content negotiation, 200 OK]
```

`ApiController` has helper methods. Each returns a ready `IHttpActionResult`:

| Helper | Status code |
| --- | --- |
| `Ok()`, `Ok(value)` | 200 |
| `Created(location, value)`, `CreatedAtRoute(name, values, value)` | 201 |
| `StatusCode(HttpStatusCode.NoContent)` | 204, or any code you pass |
| `BadRequest()`, `BadRequest(message)`, `BadRequest(ModelState)` | 400 |
| `Unauthorized()` | 401 |
| `NotFound()` | 404 |
| `Conflict()` | 409 |
| `InternalServerError()`, `InternalServerError(exception)` | 500 |
| `Content(statusCode, value)` | any code, with a body |
| `ResponseMessage(httpResponseMessage)` | wraps an `HttpResponseMessage` you built |

## Code you would write at work

The Web API 1 style, still common in old code (.NET Framework 4.x):

```csharp
public HttpResponseMessage Get(int id)
{
    var order = _orders.Get(id);
    if (order == null)
        return Request.CreateErrorResponse(HttpStatusCode.NotFound, "Order not found.");

    // CreateResponse uses content negotiation for the body
    return Request.CreateResponse(HttpStatusCode.OK, order);
}
```

The same action in the Web API 2 style:

```csharp
public IHttpActionResult Get(int id)
{
    var order = _orders.Get(id);
    if (order == null) return NotFound();   // 404, no body
    return Ok(order);                        // 200 with JSON or XML
}
```

`HttpResponseMessage` is still handy when you need full control, like a file download:

```csharp
[HttpGet, Route("api/invoices/{id:int}/pdf")]
public IHttpActionResult Download(int id)
{
    byte[] pdf = _invoices.RenderPdf(id);
    var response = new HttpResponseMessage(HttpStatusCode.OK)
    {
        Content = new ByteArrayContent(pdf)
    };
    response.Content.Headers.ContentType = new MediaTypeHeaderValue("application/pdf");
    response.Content.Headers.ContentDisposition =
        new ContentDispositionHeaderValue("attachment") { FileName = "invoice-" + id + ".pdf" };
    return ResponseMessage(response); // keeps the action return type the same
}
```

A custom result you can reuse in many actions:

```csharp
public class JobAcceptedResult : IHttpActionResult
{
    private readonly HttpRequestMessage _request;
    private readonly Uri _statusUrl;

    public JobAcceptedResult(HttpRequestMessage request, Uri statusUrl)
    {
        _request = request;
        _statusUrl = statusUrl;
    }

    // Web API calls this after the action, so the action code stays short
    public Task<HttpResponseMessage> ExecuteAsync(CancellationToken cancellationToken)
    {
        var response = _request.CreateResponse(HttpStatusCode.Accepted); // 202
        response.Headers.Location = _statusUrl; // where the client can check progress
        return Task.FromResult(response);
    }
}
// In an action: return new JobAcceptedResult(Request, new Uri(Request.RequestUri, "/api/jobs/42"));
```

A unit test is easy with `IHttpActionResult`. You check the result type, not the HTTP bytes:

```csharp
[TestMethod]
public void Get_returns_NotFound_for_missing_order()
{
    var controller = new OrdersController(new FakeOrderRepository()); // empty fake
    IHttpActionResult result = controller.Get(99);
    Assert.IsInstanceOfType(result, typeof(NotFoundResult));
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET Web API 1 (2012) | Return `HttpResponseMessage`, a plain type, or `void`. Build responses with `Request.CreateResponse`. Throw `HttpResponseException` for errors. | "In Web API 1 we built HttpResponseMessage by hand." |
| ASP.NET Web API 2 (2013) and 2.x | Adds **`IHttpActionResult`** and helpers like `Ok`, `NotFound`, `CreatedAtRoute`, `BadRequest`. `HttpResponseMessage` still works. | "In Web API 2 we returned IHttpActionResult. It is shorter and easy to unit test." |
| ASP.NET MVC 5 (not Web API) | Uses its own `ActionResult` types, like `ViewResult`, `JsonResult` and `HttpStatusCodeResult`. | "MVC 5 has ActionResult; Web API 2 has IHttpActionResult. They are different types." |
| ASP.NET Core 1.0 to 10 and later | `IActionResult` with helpers like `Ok()` and `NotFound()`. Core 2.1 adds **`ActionResult<T>`**, which gives a typed return and helpers together. Minimal APIs use `Results` and, since .NET 7, `TypedResults`. Returning `HttpResponseMessage` is not supported the same way: Core serializes it like a normal object. | "In Core, IHttpActionResult became IActionResult, and we use `ActionResult<T>` so Swagger knows the type." |

## Interview questions

### Q1. What is the difference between `HttpResponseMessage` and `IHttpActionResult`?

**Say this first:** `HttpResponseMessage` is the full HTTP response that you build yourself: status, headers and body. `IHttpActionResult`, added in Web API 2, is an interface whose `ExecuteAsync` method builds that response later. The helpers like `Ok()` and `NotFound()` make actions shorter and easier to test.

<details>
<summary>Deeper answer</summary>

With `IHttpActionResult`, the action says what it wants, like "not found". The details of building the response sit in a reusable class. Unit tests check the result type, like `OkNegotiatedContentResult<Order>`, and the `Content` property. With `HttpResponseMessage`, a test must set up `Request` and `Configuration` on the controller, because `Request.CreateResponse` needs them. Both end up as the same `HttpResponseMessage` on the wire.

</details>

**Follow-ups:**
- When would you still use `HttpResponseMessage`?
- What does `ExecuteAsync` return? (`Task<HttpResponseMessage>`)

**Avoid saying:** "IHttpActionResult is faster." Speed is the same. The gain is clean code and testing.

### Q2. What can a Web API 2 action return, and what status code does each give?

**Say this first:** Four kinds. `void` gives 204. `HttpResponseMessage` is sent as it is. `IHttpActionResult` is executed to build the response. Any other type is serialized with content negotiation and returns 200.

<details>
<summary>Deeper answer</summary>

Returning a plain type like `Order` is short. But it cannot say 404 or 201 without throwing an exception. So most actions return `IHttpActionResult`, which can return any status. For "not found" with a plain return type, you would throw `HttpResponseException(HttpStatusCode.NotFound)`. That works, but exceptions are slower and less clear than returning `NotFound()`.

</details>

**Follow-ups:**
- What does a `void` action return? (204 No Content)
- What happens if a plain-type action returns null? (Web API 2 sends 200 with a `null` body; ASP.NET Core sends 204 by default)

**Avoid saying:** "void returns 200." It returns 204.

### Q3. How do you unit test an action that returns `IHttpActionResult`?

**Say this first:** Call the action with fake dependencies and check the result type. `Ok(order)` returns `OkNegotiatedContentResult<Order>`, so I check its `Content`. `NotFound()` returns `NotFoundResult`. No HTTP server is needed.

<details>
<summary>Deeper answer</summary>

```csharp
var result = controller.Get(5) as OkNegotiatedContentResult<Order>;
Assert.IsNotNull(result);
Assert.AreEqual(5, result.Content.Id);
```

For `CreatedAtRoute`, the type is `CreatedAtRouteNegotiatedContentResult<T>`. You can check `RouteName` and `RouteValues`. For `HttpResponseMessage` actions, set `controller.Request = new HttpRequestMessage()` and `controller.Configuration = new HttpConfiguration()` first. Otherwise `CreateResponse` throws.

</details>

**Follow-ups:**
- How would you test the full HTTP response, including headers? (call `ExecuteAsync`, or an in-memory OWIN test server)
- Which mocking library did you use? (Moq, NSubstitute)

**Avoid saying:** "We test APIs only with Postman." Manual tests do not replace unit tests.

### Q4. When would you still use `HttpResponseMessage` in Web API 2?

**Say this first:** When I need full control of headers and content, like a file download with `Content-Disposition`, a stream, or custom caching headers. I build the `HttpResponseMessage` and return it through `ResponseMessage(...)`, so the action still returns `IHttpActionResult`.

<details>
<summary>Deeper answer</summary>

Examples:

- File downloads with `StreamContent` or `ByteArrayContent`.
- Setting `CacheControl`, `ETag` or custom headers on the response.
- Proxying a response from another service.

If the same pattern repeats, wrap it in a custom `IHttpActionResult` class, like `FileResult`. Then every action stays one line.

</details>

**Follow-ups:**
- How do you stream a large file without loading it all into memory? (`StreamContent` over a `FileStream`)
- How do you set the file name for the download?

**Avoid saying:** "HttpResponseMessage is deprecated." It is not. It is lower level.

### Q5. How do you return 201 Created correctly?

**Say this first:** Return `CreatedAtRoute("GetOrder", new { id = newId }, dto)` or `Created(uri, dto)`. This sets status 201, puts the new resource's URL in the `Location` header and sends the created object in the body.

<details>
<summary>Deeper answer</summary>

`CreatedAtRoute` needs a named route, like `[Route("{id:int}", Name = "GetOrder")]`. Web API builds the URL from the route, so it stays right if the route changes. The client, like an Angular app, can read the `Location` header or the returned id. Returning 200 for a create works, but 201 is the correct REST answer.

</details>

**Follow-ups:**
- What does the `Location` header contain?
- What status would you return for a duplicate? (409 Conflict)

**Avoid saying:** "Return Ok with the new id." It works, but it is not the REST convention.

### Q6. What is the equivalent in ASP.NET Core?

**Say this first:** `IActionResult` replaces `IHttpActionResult`, with the same style of helpers: `Ok`, `NotFound`, `CreatedAtAction`, `BadRequest`. Since Core 2.1, `ActionResult<T>` lets you return either an `Order` or a helper result, and tools like Swagger know the type.

<details>
<summary>Deeper answer</summary>

```csharp
[HttpGet("{id:int}")]
public async Task<ActionResult<Order>> Get(int id)
{
    var order = await _orders.GetAsync(id);
    if (order == null) return NotFound();
    return order; // converted to Ok(order)
}
```

Minimal APIs return `IResult`, from `Results.Ok(...)` or `TypedResults.Ok(...)`. Core does not treat `HttpResponseMessage` as a response the way Web API 2 did. It serializes it like a normal object. When moving code, change these actions to `FileContentResult`, `FileStreamResult` or similar.

</details>

**Follow-ups:**
- Why is `ActionResult<T>` better than `IActionResult` for Swagger?
- How do you return a file in Core? (`File(bytes, "application/pdf", "invoice.pdf")`)

**Avoid saying:** "Core uses IHttpActionResult." That interface is Web API 2 only.

## Mistakes in real projects

1. **Throwing exceptions for normal cases.** `throw new HttpResponseException(HttpStatusCode.NotFound)` for every missing record. Fix: return `NotFound()`.
2. **Returning 200 with an error flag.** The client must read the body to know it failed. Fix: use the right status code with a small error body.
3. **Building `HttpResponseMessage` with `new` and no request.** Content negotiation and some headers are missing. Fix: use `Request.CreateResponse`, or the helpers.
4. **Loading a big file into a byte array.** Memory spikes on large downloads. Fix: use `StreamContent` over a stream.
5. **Returning EF entities directly.** `Ok(orderEntity)` serializes navigation properties. You get reference loops, huge responses or leaked columns. Fix: map to a DTO and return that.

## Compare with

| | `HttpResponseMessage` | `IHttpActionResult` | Core `IActionResult` / `ActionResult<T>` |
| --- | --- | --- | --- |
| What it is | The full response object | A recipe that builds the response | A recipe, in ASP.NET Core |
| Added in | Web API 1 (from `System.Net.Http`) | Web API 2 | ASP.NET Core 1.0, `ActionResult<T>` in 2.1 |
| Code length | Long | Short helpers | Short helpers |
| Unit testing | Needs `Request` and `Configuration` | Check the result type | Check the result type |
| Best for | Files, streams, custom headers | Most actions | All Core actions |

## Where I used this

- Did your Web API project return `HttpResponseMessage`, `IHttpActionResult` or plain types? Why?
- Did you build a file download or export endpoint? How did you set the headers?
- How did you unit test your API controllers?
- If you moved APIs to Core, what did you change in the return types?

## Remember this

- `HttpResponseMessage` = build the full response yourself. `IHttpActionResult` = a recipe, added in Web API 2.
- `void` = 204. Plain type = 200. `IHttpActionResult` = any code you choose.
- `Ok(x)` gives `OkNegotiatedContentResult<T>`, and `NotFound()` gives `NotFoundResult`. Test by type.
- Use `HttpResponseMessage` with `ResponseMessage(...)` for files and custom headers.
- In Core: `IActionResult`, `ActionResult<T>`, and `Results` or `TypedResults` in minimal APIs.
