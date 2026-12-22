# REST API design: naming, idempotency, PUT vs PATCH, status codes

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

One team builds `GET /getAllOrders`, `POST /deleteOrder` and `POST /UpdateOrderStatus`. Every endpoint returns `200 OK`, even when it fails. The Angular team must read each response body to know if the call worked.

Then the mobile app retries a slow "place order" call. The customer gets two orders. Nobody can tell which calls are safe to retry.

REST design rules fix this. They give every API the same shape. Any developer can guess the URL, the method and the status code without reading the code.

## The idea in plain words

Think of a railway reservation counter. The counter has a few fixed actions: enquire, book, change, cancel. Every ticket has a PNR number. You say the action and the PNR. You do not need a new counter for every train.

- The PNR is the **URL**. It names one thing.
- The action is the **HTTP method**: GET, POST, PUT, PATCH, DELETE.
- The printed status on the slip is the **status code**: confirmed, waitlisted, not found.

**REST** (Representational State Transfer) is a style for building web APIs. You expose things as **resources** with URLs. You act on them with standard HTTP methods. The server answers with standard status codes.

A **resource** is any thing your API manages, like an order, a customer or an invoice. A **representation** is the JSON (or XML) copy of it that travels over HTTP.

## How it works

1. **Name resources with nouns, not verbs.** Use plural nouns: `/api/orders`, `/api/orders/42`. The method says the action, so the URL does not.
2. **Nest only for real ownership.** `/api/orders/42/items` means "items of order 42". Stop at one or two levels.
3. **Pick the method by what it does.** GET reads. POST creates. PUT replaces. PATCH changes some fields. DELETE removes.
4. **Know which methods are safe and which are idempotent.** **Safe** means the call does not change data. **Idempotent** means calling it 5 times has the same effect on the server as calling it once.
5. **Return the right status code.** The client should know the result from the code alone.
6. **Use one error format.** In ASP.NET Core this is **ProblemDetails**, a standard JSON error shape from RFC 7807, later replaced by RFC 9457.
7. **Keep the server stateless.** Each request carries everything it needs, like the JWT token. The server keeps no session between calls, so any server behind the load balancer can answer.

| Method | Example | Safe | Idempotent | Usual success code |
| --- | --- | --- | --- | --- |
| GET | `GET /api/orders/42` | Yes | Yes | 200 OK |
| POST | `POST /api/orders` | No | No | 201 Created, with a `Location` header |
| PUT | `PUT /api/orders/42` | No | Yes | 200 OK or 204 No Content |
| PATCH | `PATCH /api/orders/42` | No | Not guaranteed | 200 OK or 204 No Content |
| DELETE | `DELETE /api/orders/42` | No | Yes | 204 No Content |

DELETE is idempotent even though the second call may return 404. The **state** on the server is the same after one call or five: the order is gone. Idempotency is about the server state, not the response.

```mermaid
flowchart TD
    A[What does the call do?] --> B{Changes data?}
    B -->|No| GET[GET]
    B -->|Yes| C{What kind of change?}
    C -->|Create, server picks the id| POST[POST]
    C -->|Replace the whole resource| PUT[PUT]
    C -->|Change only some fields| PATCH[PATCH]
    C -->|Remove it| DEL[DELETE]
```

The status codes you use most:

| Code | Meaning | Use it when |
| --- | --- | --- |
| 200 OK | Worked, body has data | GET, or PUT that returns the new copy |
| 201 Created | New resource made | POST created something. Add a `Location` header. |
| 202 Accepted | Taken, not done yet | Long job started in the background |
| 204 No Content | Worked, no body | DELETE, or PUT with nothing to return |
| 400 Bad Request | Input is wrong | Validation failed |
| 401 Unauthorized | Not logged in | Token is missing or invalid |
| 403 Forbidden | Logged in, not allowed | User lacks the role or permission |
| 404 Not Found | No such resource | The id does not exist |
| 409 Conflict | Clashes with current state | Duplicate name, or someone else changed it |
| 412 Precondition Failed | `If-Match` check failed | The ETag the client sent is old |
| 422 Unprocessable Content | Input is valid JSON but breaks a business rule | Some teams use it for rule errors |
| 429 Too Many Requests | Rate limit hit | Client must slow down |
| 500 Internal Server Error | Server bug | An unhandled exception |
| 503 Service Unavailable | Server is down or busy | Maintenance or overload |

For more on these codes in ASP.NET Core, see [Return types and status codes](return-types-and-status-codes.md).

## Code you would write at work

A controller that follows the rules. This is ASP.NET Core 8 and later (it uses a primary constructor, C# 12):

```csharp
[ApiController]
[Route("api/orders")]                        // plural noun, no verb
public class OrdersController(IOrderService orders) : ControllerBase
{
    [HttpGet("{id:int}")]
    public async Task<ActionResult<OrderDto>> GetById(int id)
    {
        var order = await orders.GetAsync(id);
        if (order is null) return NotFound();             // 404, not 200 with an empty body
        return Ok(order);
    }

    [HttpPost]
    public async Task<ActionResult<OrderDto>> Create(CreateOrderRequest request)
    {
        var order = await orders.CreateAsync(request);
        // 201 plus a Location header: /api/orders/{new id}
        return CreatedAtAction(nameof(GetById), new { id = order.Id }, order);
    }

    [HttpDelete("{id:int}")]
    public async Task<IActionResult> Delete(int id)
    {
        await orders.DeleteAsync(id);   // deleting twice leaves the same state
        return NoContent();             // 204
    }
}
```

An action that is not plain CRUD, like cancelling an order. Model it as a sub-resource with POST:

```csharp
// POST /api/orders/42/cancel
// Not "POST /api/cancelOrder?id=42". The URL still names the order.
[HttpPost("{id:int}/cancel")]
public async Task<IActionResult> Cancel(int id)
{
    var result = await orders.CancelAsync(id);
    return result switch
    {
        CancelResult.Done => NoContent(),
        CancelResult.NotFound => NotFound(),
        _ => Problem(title: "A shipped order cannot be cancelled.", statusCode: 409)
    };
}
```

PUT replaces the whole resource. PATCH sends only the changes. With **JSON Patch** (RFC 6902), the body is a list of operations:

```http
PATCH /api/orders/42
Content-Type: application/json-patch+json

[
  { "op": "replace", "path": "/status", "value": "Packed" },
  { "op": "replace", "path": "/deliveryNote", "value": "Leave at gate" }
]
```

A POST that is safe to retry, using an **idempotency key**. The client sends a unique key in a header. The server remembers it:

```csharp
// In PaymentsController, route "api/payments". IPaymentService payments is injected.
[HttpPost]
public async Task<IActionResult> Pay(PaymentRequest request,
    [FromHeader(Name = "Idempotency-Key")] string key)
{
    // Same key seen before? Return the saved result. Do not charge again.
    var previous = await payments.FindByKeyAsync(key);
    if (previous is not null) return Ok(previous);

    var payment = await payments.ChargeAsync(request, key); // unique index on the key in SQL Server
    return CreatedAtAction(nameof(GetPayment), new { id = payment.Id }, payment);
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| WCF and ASMX (.NET Framework) | SOAP services. One URL, the operation name in the XML body. Not REST. | "Our old services were WCF SOAP. New features were built as REST on Web API." |
| ASP.NET Web API 2 (.NET Framework 4.x) | REST controllers inherit `ApiController` and return `IHttpActionResult`. Helpers: `Ok()`, `NotFound()`, `CreatedAtRoute()`. JSON uses Newtonsoft.Json. Property names stay PascalCase unless you set a camelCase resolver. No automatic 400 on bad input: you check `ModelState.IsValid`. | "In Web API 2 we checked ModelState in every action, or in an action filter." |
| ASP.NET Core 2.1 to 5 | `[ApiController]` gives automatic 400 with ProblemDetails, and binds the body without `[FromBody]`. `ActionResult<T>` arrives in 2.1. JSON uses System.Text.Json with camelCase from 3.0. | "Core gives us automatic validation errors and a standard error format." |
| ASP.NET Core 6 and later | Minimal APIs arrive in 6. `TypedResults` and route groups arrive in 7. `AddProblemDetails()` arrives in 7. | "The REST rules did not change. Only the tools to follow them got better." |
| ASP.NET Core 10 | JSON Patch support with System.Text.Json is added, so you no longer need Newtonsoft.Json for PATCH. Check the docs for your version. | "Older versions needed the Newtonsoft package for JSON Patch." |

## Interview questions

### Q1. What is REST, and what makes an API RESTful?

**Say this first:** REST is an architecture style for web APIs. You expose resources with URLs and act on them with standard HTTP methods and status codes. The server is stateless, so each request carries all it needs.

<details>
<summary>Deeper answer</summary>

Roy Fielding described REST in his PhD thesis in 2000. It has six constraints:

1. **Client-server.** The UI and the data store are separate.
2. **Stateless.** The server keeps no session. Each request has its own auth token and data.
3. **Cacheable.** Responses say if they can be cached, using headers like `Cache-Control` and `ETag`.
4. **Uniform interface.** Resources have URLs. You use standard methods. Responses describe themselves.
5. **Layered system.** A load balancer, gateway or cache can sit in the middle. The client does not know.
6. **Code on demand.** Optional. The server may send code to run on the client.

Most "REST APIs" at work follow the first five well enough. Few teams use hypermedia links (HATEOAS). That is fine to say in an interview.

</details>

**Follow-ups:**
- What does "stateless" mean if we have a logged-in user? (The token travels with every request.)
- What is the Richardson maturity model?

**Avoid saying:** "REST means JSON over HTTP." REST is a style. JSON is only the common format.

### Q2. How do you name REST endpoints?

**Say this first:** I use plural nouns for resources, like `/api/orders` and `/api/orders/42`. The HTTP method says the action, so no verbs go in the URL. I keep URLs lowercase and nest only one level for owned items, like `/api/orders/42/items`.

<details>
<summary>Deeper answer</summary>

Good and bad examples:

| Bad | Good |
| --- | --- |
| `GET /api/getOrders` | `GET /api/orders` |
| `POST /api/orders/delete/42` | `DELETE /api/orders/42` |
| `GET /api/order?id=42` | `GET /api/orders/42` |
| `GET /api/customers/7/orders/42/items/3/notes` | `GET /api/order-items/3/notes` |

Use query strings for filtering, sorting and paging: `GET /api/orders?status=open&page=2`. Use hyphens for multi-word names: `/api/order-items`. Keep JSON property names camelCase, because Angular code reads them.

</details>

**Follow-ups:**
- Where do you put the version: URL, header or query string?
- How do you name a search across many fields? (`GET /api/orders?q=...`, or `POST /api/orders/search` when the filter is large)

**Avoid saying:** "Every action needs its own URL." The method is the action.

### Q3. What is idempotency? Which HTTP methods are idempotent?

**Say this first:** An idempotent call has the same effect on the server whether you send it once or ten times. GET, PUT and DELETE are idempotent. POST is not, and PATCH is not guaranteed to be.

<details>
<summary>Deeper answer</summary>

Idempotency matters because networks fail. A client sends a request, the response gets lost, and the client retries. If the call is idempotent, the retry is safe.

- `PUT /api/orders/42` with the full order sets the same values each time.
- `DELETE /api/orders/42` leaves the order deleted each time. The second call may return 404, but the server state is the same.
- `POST /api/orders` creates a new order each time. Two calls, two orders.
- `PATCH` with `{"op": "add", "path": "/tags/-", "value": "gift"}` adds a new tag each time, so it is not idempotent. A PATCH that only sets fields is idempotent in practice.

**Safe** is a different word. A safe method does not change data at all. GET, HEAD and OPTIONS are safe. Every safe method is idempotent, but DELETE is idempotent and not safe.

</details>

**Follow-ups:**
- How do you make a POST safe to retry?
- Is a GET that writes an audit log still safe? (Yes. Safe is about the resource state the client sees.)

**Avoid saying:** "Idempotent means the response is always the same." It is about the server state.

### Q4. What is the difference between PUT and PATCH? And between PUT and POST?

**Say this first:** PUT replaces the whole resource with what the client sends. PATCH changes only the fields the client sends. POST creates a new resource where the server picks the id, while PUT goes to a known URL.

<details>
<summary>Deeper answer</summary>

Take an order with `status`, `address` and `note`.

- `PUT /api/orders/42` with only `{ "status": "Packed" }` should clear `address` and `note`. PUT means "this is the full new copy".
- `PATCH /api/orders/42` with `{ "status": "Packed" }` changes only the status.

Two common PATCH formats:

1. **JSON Merge Patch** (RFC 7396), with content type `application/merge-patch+json`. You send a partial object. A field set to `null` means "remove it".
2. **JSON Patch** (RFC 6902), with content type `application/json-patch+json`. You send a list of operations like `replace`, `add` and `remove`.

In ASP.NET Core, `JsonPatchDocument<T>` from `Microsoft.AspNetCore.JsonPatch` handles JSON Patch. Before .NET 10 it needed Newtonsoft.Json. Always validate the result after you apply the patch.

PUT can also create a resource when the client knows the id, like `PUT /api/settings/theme`. Most teams use POST for creation and PUT for full updates.

</details>

**Follow-ups:**
- In practice, do you use PUT or PATCH for an edit form? (Often PUT, since the form sends all fields.)
- How do you stop a PATCH from changing a field the user must not edit, like `price`?

**Avoid saying:** "PUT is update and POST is insert, nothing more." That misses the point. The real difference is full replace versus partial change, and who picks the id.

### Q5. Which status codes do you return for create, update, delete and errors?

**Say this first:** Create returns 201 Created with a `Location` header. Update returns 200 with the new copy, or 204 with no body. Delete returns 204. Bad input is 400, a missing id is 404, and a clash is 409.

<details>
<summary>Deeper answer</summary>

The codes interviewers check most:

- **401 vs 403.** 401 means "I do not know who you are". 403 means "I know you, but you may not do this".
- **400 vs 422.** 400 is for malformed or invalid input. 422 is used by some teams for valid input that breaks a business rule. ASP.NET Core sends 400 for validation errors by default. Pick one rule and keep it.
- **404 vs 204 for an empty list.** A list endpoint with no rows returns 200 with `[]`. 404 is for a single resource that does not exist.
- **500.** Never return it on purpose. It means a bug. Global error handling turns exceptions into a 500 ProblemDetails response.

Never return 200 with `{ "success": false }`. Monitoring tools, Azure Application Insights and Angular interceptors all look at the status code.

</details>

**Follow-ups:**
- What goes in the body of a 201?
- What is ProblemDetails?

**Avoid saying:** "We return 200 for everything and put an error code in the body." That breaks caches, retries and monitoring.

### Q6. How do you make a POST safe to retry, for example a payment?

**Say this first:** I use an idempotency key. The client creates a unique key, like a GUID, and sends it in a header such as `Idempotency-Key`. The server saves the key with the result. If the same key comes again, it returns the saved result and does not charge again.

<details>
<summary>Deeper answer</summary>

Steps on the server:

1. Read the key from the header. Reject the call with 400 if it is missing.
2. Look up the key in a table, or in Redis with an expiry such as 24 hours.
3. If found, return the stored response.
4. If not found, do the work and store the key and the response together.

Two retries can arrive at the same moment. A **unique index** on the key column in SQL Server makes sure only one insert wins. The loser catches the duplicate-key error (error 2601 or 2627) and returns the stored result.

Payment providers such as Stripe work in this style. On the Angular side, `exhaustMap` on the pay button also stops double clicks. But the server must still protect itself.

</details>

**Follow-ups:**
- Where would you store the keys, and for how long?
- What if the same key comes with a different body? (Return 422 or 409. The key was reused wrongly.)

**Avoid saying:** "We disable the button on the client, so it is safe." Network retries and proxies can still send it twice.

### Q7. How do you design an action that is not CRUD, like approve, cancel or resend?

**Say this first:** I keep the resource in the URL and add the action as a sub-resource with POST, like `POST /api/orders/42/cancel`. If the action has its own data and history, I make it a real resource, like `POST /api/orders/42/refunds`.

<details>
<summary>Deeper answer</summary>

Three options, from simple to strict:

1. **Action sub-resource.** `POST /api/invoices/9/approve`. Easy to read and common at work.
2. **Change a status field.** `PATCH /api/invoices/9` with `{ "status": "Approved" }`. Pure REST, but the business rules hide inside a generic update.
3. **New resource.** `POST /api/invoices/9/approvals` creates an approval record with who and when. Best when you need an audit trail.

Return 409 when the current state does not allow the action. For example, you cannot cancel a shipped order.

</details>

**Follow-ups:**
- Is `POST /api/orders/42/cancel` still RESTful? (It is a common, accepted compromise.)
- How would the Angular service call it?

**Avoid saying:** "Use `GET /api/cancelOrder?id=42`." A GET must never change data. Browsers, crawlers and caches may call it.

### Q8. How do you design an API for a long-running job, like generating a big report?

**Say this first:** I return 202 Accepted right away, with a `Location` header that points to a status URL. The client polls that URL. When the job is done, the status response gives the link to the result.

<details>
<summary>Deeper answer</summary>

The flow:

1. `POST /api/reports` returns `202 Accepted` and `Location: /api/reports/jobs/77`.
2. A background worker, like a `BackgroundService` or an Azure Function reading from Azure Service Bus, does the work.
3. `GET /api/reports/jobs/77` returns `{ "status": "Running" }`. You can add a `Retry-After` header to say how long to wait.
4. When done: `{ "status": "Done", "resultUrl": "/api/reports/77" }`.

Azure uses this same pattern for many of its own long-running operations. Instead of polling, you can push the result with SignalR.

</details>

**Follow-ups:**
- Why not keep the HTTP request open for 5 minutes? (Timeouts at the load balancer, held threads, lost work on restart.)
- How does the Angular side poll? (`timer` with `switchMap`, stop with `takeWhile`.)

**Avoid saying:** "Increase the timeout to 10 minutes." It hides the problem and breaks behind Azure Front Door or a gateway.

### Q9. Two users edit the same record at once. How does your API stop one from losing the other's change?

**Say this first:** I use optimistic concurrency. Each record has a version, like a SQL Server `rowversion` column. The client sends back the version it read. If the version in the database changed, the update fails and the API returns 409 or 412.

<details>
<summary>Deeper answer</summary>

There are two common ways to send the version:

- **In the body.** The DTO has a `version` field. On a mismatch, return 409 Conflict.
- **In HTTP headers.** GET returns an `ETag` header. The client sends it back in `If-Match` on PUT. On a mismatch, return 412 Precondition Failed.

In EF Core, mark the column with `IsRowVersion()`. EF adds the version to the `WHERE` clause of the `UPDATE`. If zero rows change, EF throws `DbUpdateConcurrencyException`. Catch it and return the conflict code.

ETags also help reads. The client sends `If-None-Match` with the ETag it has. If nothing changed, the server returns 304 Not Modified with no body.

</details>

**Follow-ups:**
- Optimistic vs pessimistic locking: when would you lock rows?
- What should the Angular screen do on a 409? (Show the new data and ask the user to apply their change again.)

**Avoid saying:** "Last write wins, that is fine." It silently loses a user's work.

### Q10. REST vs SOAP vs gRPC: when do you use each?

**Say this first:** REST with JSON is my default for public and browser APIs, because every client can call it. gRPC is faster and fits service-to-service calls inside our system. SOAP is mostly in old WCF systems or with partners who need its strict contracts.

<details>
<summary>Deeper answer</summary>

- **REST:** text JSON over HTTP/1.1 or HTTP/2. Easy to debug in the browser. Documented with OpenAPI.
- **gRPC:** binary Protobuf over HTTP/2, with streaming and generated clients. Browsers need gRPC-Web.
- **SOAP:** XML envelopes, WSDL contracts, WS-Security. Heavy, but some banks and government systems still require it.
- **GraphQL:** one endpoint where the client asks for exactly the fields it needs. Good when many screens need different shapes of the same data.

</details>

**Follow-ups:**
- How did you move a WCF service to modern .NET? (CoreWCF, or rewrite as REST or gRPC)
- When would you pick GraphQL over REST?

**Avoid saying:** "REST is always better." Each one fits a different job.

## Mistakes in real projects

1. **Verbs in URLs and POST for everything.** `POST /api/getOrderById`. Fix: nouns in URLs, and the right method for each action.
2. **200 OK with an error inside the body.** Angular error handlers and Application Insights cannot see the failure. Fix: return 4xx or 5xx with ProblemDetails.
3. **Returning EF entities straight from the API.** You leak internal columns, and lazy loading can pull half the database into the JSON. Fix: return DTOs.
4. **No paging on list endpoints.** `GET /api/orders` returns 2 lakh rows and times out. Fix: always page, with a maximum page size.
5. **Breaking changes without a new version.** Renaming a field breaks the live Angular app and the mobile app. Fix: add fields freely, but rename or remove only in a new API version.

## Compare with

| | REST | RPC style (like `POST /api/CancelOrder`) |
| --- | --- | --- |
| URL names | Things (nouns) | Actions (verbs) |
| Methods used | GET, POST, PUT, PATCH, DELETE | Mostly POST |
| Caching | GET responses can be cached | Hard, since everything is POST |
| Retry safety | Clear from the method | Must be documented per call |
| Good for | CRUD-style business data | Commands with complex rules, internal calls |

## Where I used this

- Think of one API you built at work. Did it use nouns and the right methods? What would you change now?
- Did you ever fix a double-submit or duplicate-order bug? Was the fix on the client, the server or both?
- Did your team use 400 or 422 for business rule errors? Why?
- Did you handle two users editing the same record? Which column or header did you use?

## Remember this

- URLs are nouns (`/api/orders/42`). The HTTP method is the verb.
- GET, PUT and DELETE are idempotent. POST is not. Use an idempotency key to make POST safe to retry.
- PUT replaces the whole resource. PATCH changes only some fields.
- POST create returns 201 with `Location`. Delete returns 204. Clash returns 409. Never 200 for errors.
- Long jobs return 202 with a status URL. Concurrent edits use `rowversion` or ETag with `If-Match`.
