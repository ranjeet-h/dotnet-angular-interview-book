# Web API vs MVC controller, routing and HTTP verbs

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An MVC 5 app shows pages to users. Then the team builds an Angular front end and a mobile app. They need data, not HTML pages. They need clean URLs like `GET /api/orders/5` and correct status codes like 201 and 404.

MVC controllers can return JSON, but they were made for views. So Microsoft built **ASP.NET Web API** for HTTP services. In .NET Framework, the two are separate frameworks with different base classes, routing and attributes. Mixing them up causes real bugs, and interviewers know it.

## The idea in plain words

Think of a restaurant with two counters. The dine-in counter serves a full plate with decoration, in a fixed format. The takeaway counter packs the same food in a box. It asks you, "Plastic box or steel tiffin?" and packs it the way you want.

- The dine-in counter is the **MVC controller**. It returns a full HTML page from a view.
- The takeaway counter is the **Web API controller**. It returns data, and it packs it as JSON or XML based on what the client asks for.
- The kind of order, like "new order" or "cancel order", is the **HTTP verb**.

An **MVC controller** inherits from `System.Web.Mvc.Controller` and usually returns views. A **Web API controller** inherits from `System.Web.Http.ApiController` and returns data. Web API picks the action by the **HTTP verb**, the method of the request, like GET, POST, PUT or DELETE.

## How it works

**MVC routing** picks the action from the URL.

1. The default route is `{controller}/{action}/{id}`.
2. `/Orders/Details/5` runs the `Details` action of `OrdersController`.
3. The HTTP verb only filters actions that have `[HttpGet]` or `[HttpPost]`.

**Web API routing** picks the action from the HTTP verb.

1. The default route in `WebApiConfig` is `api/{controller}/{id}`. There is no `{action}`.
2. For `GET /api/orders/5`, Web API finds `OrdersController`. Then it looks for an action that allows GET.
3. An action allows GET if it has `[HttpGet]`, or if its name starts with `Get`, like `GetOrder`.
4. If an action has no verb attribute and no verb prefix, Web API allows only POST for it.
5. Among the matching actions, it picks the one whose parameters match the route and query values.

**Attribute routing** (MVC 5 and Web API 2) puts the route on the action itself, like `[Route("api/orders/{id:int}")]`. `{id:int}` is a **route constraint**. It means "match only if id is a whole number".

**Where parameters come from in Web API:**

- Simple types, like `int`, `string`, `Guid` and `DateTime`, come from the URL and query string.
- Complex types, like an `OrderDto` class, come from the request body.
- You can change this with `[FromUri]` and `[FromBody]`. Only one parameter can come from the body.

```mermaid
flowchart TD
    R[Request] --> W{URL starts with api/ ?}
    W -->|yes| A[Web API route table]
    A --> V[Pick action by HTTP verb and parameters]
    V --> D[Return data: JSON or XML]
    W -->|no| M[MVC route table]
    M --> N[Pick action by name in URL]
    N --> H[Return a view: HTML]
```

**HTTP verbs** you must know:

| Verb | Use | Safe (no change)? | Idempotent (same result if repeated)? | Typical success code |
| --- | --- | --- | --- | --- |
| GET | Read | Yes | Yes | 200 OK |
| POST | Create | No | No | 201 Created |
| PUT | Replace all of a resource | No | Yes | 200 OK or 204 No Content |
| PATCH | Change part of a resource | No | Not always | 200 OK or 204 No Content |
| DELETE | Remove | No | Yes | 204 No Content |

## Code you would write at work

Web API 2 setup in `App_Start/WebApiConfig.cs` (.NET Framework 4.x):

```csharp
public static void Register(HttpConfiguration config)
{
    config.MapHttpAttributeRoutes(); // turns on [Route] attributes; call it first

    config.Routes.MapHttpRoute(
        name: "DefaultApi",
        routeTemplate: "api/{controller}/{id}",
        defaults: new { id = RouteParameter.Optional });
}
```

A REST controller with attribute routing and verbs:

```csharp
[RoutePrefix("api/orders")]
public class OrdersController : ApiController
{
    [HttpGet, Route("")]                 // GET api/orders?status=open
    public IHttpActionResult List(string status = null) => Ok(_orders.Find(status));

    [HttpGet, Route("{id:int}", Name = "GetOrder")]   // GET api/orders/5
    public IHttpActionResult Get(int id)
    {
        var order = _orders.Get(id);
        if (order == null) return NotFound();          // 404
        return Ok(order);                              // 200
    }

    [HttpPost, Route("")]                // POST api/orders, body = JSON
    public IHttpActionResult Create([FromBody] OrderDto dto)
    {
        if (!ModelState.IsValid) return BadRequest(ModelState);    // 400
        var id = _orders.Create(dto);
        return CreatedAtRoute("GetOrder", new { id }, dto);       // 201 + Location header
    }

    [HttpDelete, Route("{id:int}")]      // DELETE api/orders/5
    public IHttpActionResult Delete(int id)
    {
        _orders.Delete(id);
        return StatusCode(HttpStatusCode.NoContent);              // 204
    }
}
```

An MVC 5 controller that returns JSON. MVC blocks JSON on GET unless you allow it:

```csharp
public class ProductsController : Controller
{
    [HttpGet]
    public JsonResult Search(string term)
    {
        var items = _catalog.Search(term);
        // Without AllowGet, MVC throws, to prevent JSON hijacking in very old browsers
        return Json(items, JsonRequestBehavior.AllowGet);
    }
}
```

Fixing 405 errors for PUT and DELETE on IIS when the WebDAV feature is installed:

```xml
<system.webServer>
  <modules><remove name="WebDAVModule" /></modules>
  <handlers><remove name="WebDAV" /></handlers>
</system.webServer>
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASMX and WCF, .NET Framework 2.0 to 4.x | SOAP services. WCF also had REST with `webHttpBinding`. | "Before Web API, HTTP services were ASMX or WCF." |
| ASP.NET MVC 1 to 5 | `Controller` base class, convention routing `{controller}/{action}/{id}`. MVC 5 adds attribute routing with `routes.MapMvcAttributeRoutes()`. | "MVC controllers are for pages. MVC 5 added [Route] attributes." |
| ASP.NET Web API 1 (2012) | `ApiController`, verb-based routing `api/{controller}/{id}`, content negotiation. | "Web API was a separate framework for REST, built on System.Net.Http." |
| ASP.NET Web API 2 (2013) | Attribute routing with `MapHttpAttributeRoutes`, `IHttpActionResult`, OWIN self-hosting, CORS package. | "We used Web API 2 with attribute routing and IHttpActionResult." |
| ASP.NET Core 1.0 to 10 and later | MVC and Web API **merged**. `Controller` for views, `ControllerBase` for APIs. Core 2.1 adds **`[ApiController]`**: attribute routing required, automatic 400 for invalid models, and inferred `[FromBody]`. .NET 6 adds **minimal APIs** like `app.MapGet(...)`. | "In Core there is one framework. API controllers use ControllerBase with [ApiController], or minimal APIs." |

## Interview questions

### Q1. What is the difference between an MVC controller and a Web API controller?

**Say this first:** An MVC controller inherits `Controller` and returns views, so the response is HTML. A Web API controller inherits `ApiController` and returns data, as JSON or XML based on content negotiation. Web API picks the action by HTTP verb, while MVC picks it by the action name in the URL.

<details>
<summary>Deeper answer</summary>

In .NET Framework they are two separate frameworks:

- MVC lives in `System.Web.Mvc` and depends on `System.Web` and IIS.
- Web API lives in `System.Web.Http`, is built on `System.Net.Http`, and can be self-hosted with OWIN outside IIS.

They have separate routing tables, filters, model binding and DI resolvers. An MVC filter does not run on an `ApiController`. In ASP.NET Core, they are merged into one framework.

</details>

**Follow-ups:**
- Can an MVC controller return JSON? (yes, with `Json(...)`)
- Can you have both in one project? (yes, the MVC 5 template with Web API does this)

**Avoid saying:** "Web API is just MVC with JSON." It is a different framework in .NET Framework.

### Q2. How does Web API choose which action to run?

**Say this first:** First it matches the route to find the controller. Then it keeps the actions that allow the request's HTTP verb. An action allows a verb by attribute, like `[HttpGet]`, or by a name prefix, like `GetOrders`. Then it picks the action whose parameters match the route and query values.

<details>
<summary>Deeper answer</summary>

With the default route `api/{controller}/{id}`:

- `GET api/orders` runs `GetAll()`, because no `id` is given.
- `GET api/orders/5` runs `Get(int id)`.
- `POST api/orders` runs `Post(OrderDto dto)`.

If an action has neither an attribute nor a verb prefix, Web API treats it as POST only. If the URL matches a controller but no action allows the verb, you get **405 Method Not Allowed**.

</details>

**Follow-ups:**
- What gives a 405 instead of a 404?
- How do you have two GET actions in one controller? (attribute routing, or an `{action}` in the route)

**Avoid saying:** "Web API uses the method name in the URL." By default it uses the verb.

### Q3. What is attribute routing, and why use it?

**Say this first:** Attribute routing puts the route template on the action with `[Route]`, and a common prefix on the controller with `[RoutePrefix]`. It makes REST URLs like `api/customers/7/orders` easy. You turn it on with `config.MapHttpAttributeRoutes()` in Web API 2 or `routes.MapMvcAttributeRoutes()` in MVC 5.

<details>
<summary>Deeper answer</summary>

Constraints limit matches: `{id:int}`, `{id:int:min(1)}`, `{code:alpha}`, `{key:guid}`. A `?` makes a part optional, like `{id:int?}`. A `~` overrides the prefix, like `[Route("~/api/health")]`. Give a route a `Name` to use it in `CreatedAtRoute`. Attribute routes and convention routes can live together. Call `MapHttpAttributeRoutes()` before `MapHttpRoute`, so attribute routes are checked first.

</details>

**Follow-ups:**
- What happens if two attribute routes match the same URL?
- How do you build nested resource URLs?

**Avoid saying:** "Attribute routing is only in Core." Web API 2 and MVC 5 have it.

### Q4. What is the difference between PUT, PATCH and POST?

**Say this first:** POST creates a new resource and is not idempotent: two calls create two orders. PUT replaces the whole resource at a known URL and is idempotent. PATCH changes only some fields.

<details>
<summary>Deeper answer</summary>

**Idempotent** means doing it once or ten times leaves the server in the same state. That matters for retries. If the network drops after a PUT, the client can safely send it again. For POST, use an **idempotency key**, like a client-made request id, to avoid duplicate orders. After a successful POST, return **201 Created** with a `Location` header. After DELETE, return **204 No Content**.

</details>

**Follow-ups:**
- Is DELETE idempotent if the second call returns 404? (yes: the server state is the same)
- How do you stop a double payment when the user clicks twice?

**Avoid saying:** "PUT is for update and POST is for insert, nothing more." Explain idempotency, because that is what they check.

### Q5. How does parameter binding work in Web API 2?

**Say this first:** Simple types like `int` and `string` come from the URL and query string. Complex types come from the body, read by a media type formatter like the JSON formatter. Only one parameter can come from the body. `[FromUri]` and `[FromBody]` change the default.

<details>
<summary>Deeper answer</summary>

The body is a stream, and Web API reads it once. So two `[FromBody]` parameters are not allowed. Wrap them in one DTO class instead. Use `[FromUri]` on a complex type to fill it from the query string, for a search filter like `?status=open&page=2`. This differs from MVC 5, where model binding reads form fields, route values and query strings for any parameter.

</details>

**Follow-ups:**
- Why is my DTO parameter null? (wrong `Content-Type`, or JSON that does not match the class)
- How do you send a single string in the body?

**Avoid saying:** "Web API binds every parameter from the body." Simple types come from the URI.

### Q6. Why do PUT and DELETE requests give 405 on IIS?

**Say this first:** Often the IIS WebDAV module is installed. It takes PUT and DELETE requests before Web API sees them, and returns 405. The fix is to remove the WebDAV module and handler for the site in `web.config`.

<details>
<summary>Deeper answer</summary>

Other causes are possible too. The `ExtensionlessUrlHandler` may allow only some verbs. Or the action may not allow that verb, for example a `[HttpPost]` from the `System.Web.Mvc` namespace was used by mistake on an `ApiController`. Web API ignores MVC attributes. Check the response headers: an `Allow` header lists the verbs the resource supports.

</details>

**Follow-ups:**
- What is the difference between 404 and 405?
- Why does using `System.Web.Mvc.HttpPost` on an ApiController break routing?

**Avoid saying:** "Browsers do not support PUT." Browsers support it in AJAX calls; this is a server setting.

### Q7. How did this change in ASP.NET Core?

**Say this first:** In Core, MVC and Web API are one framework. API controllers inherit `ControllerBase` and use `[ApiController]` with attribute routing. Since .NET 6, minimal APIs map routes directly with `app.MapGet`, `app.MapPost` and others.

<details>
<summary>Deeper answer</summary>

`[ApiController]` adds useful defaults:

- Attribute routing is required.
- An invalid model returns 400 with ProblemDetails, without an `if (!ModelState.IsValid)` check.
- Complex types bind from the body by default.

Route tokens like `[Route("api/[controller]")]` use the controller's name. One DI container, one filter system and one routing system serve both pages and APIs.

</details>

**Follow-ups:**
- When would you pick minimal APIs over controllers?
- How do you move a Web API 2 controller to Core?

**Avoid saying:** "Core still has ApiController." `ApiController` belonged to Web API 2; Core uses `ControllerBase`.

## Mistakes in real projects

1. **Using MVC attributes on an ApiController.** `System.Web.Mvc.HttpPost` is ignored, and the action allows the wrong verb. Fix: use `System.Web.Http` attributes in Web API controllers.
2. **Verbs in URLs.** URLs like `/api/GetOrders` and `/api/DeleteOrder?id=5` ignore REST. Fix: use nouns, like `/api/orders/5`, and let the verb say the action.
3. **Always returning 200.** Errors come back as 200 with `{ "success": false }`. Fix: return 400, 404, 409 or 500 as needed.
4. **Two parameters from the body.** The second one stays null. Fix: wrap them in one DTO.
5. **Deleting with GET.** A crawler or link preview follows the link and deletes data. Fix: use DELETE or POST for changes.

## Compare with

| | MVC 5 controller | Web API 2 controller | ASP.NET Core API controller |
| --- | --- | --- | --- |
| Base class | `Controller` | `ApiController` | `ControllerBase` with `[ApiController]` |
| Namespace | `System.Web.Mvc` | `System.Web.Http` | `Microsoft.AspNetCore.Mvc` |
| Returns | Views (HTML), `ActionResult` | Data, `IHttpActionResult` | Data, `IActionResult` or `ActionResult<T>` |
| Default route | `{controller}/{action}/{id}` | `api/{controller}/{id}`, action by verb | Attribute routes |
| Output format | Fixed by the result type | Content negotiation | Content negotiation |
| Hosting | IIS only | IIS or OWIN self-host | Kestrel, IIS, containers |

## Where I used this

- Did your .NET Framework app have both MVC and Web API controllers? What did each serve?
- Which URL style did your APIs use, and did you use attribute routing?
- Did you ever fix a 405, a null DTO or a wrong action match? What was the cause?
- How did your Angular app call the API, and which status codes did it handle?

## Remember this

- MVC `Controller` returns views. Web API `ApiController` returns data with content negotiation.
- Web API picks the action by HTTP verb. No verb and no prefix means POST only.
- Simple types from the URI, complex types from the body, only one body parameter.
- GET, PUT, DELETE are idempotent. POST is not. POST returns 201 with Location.
- In Core, MVC and Web API are one framework: `ControllerBase` plus `[ApiController]`.
