# Routing and constraints

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A request comes in for `GET /api/orders/42`. Something must decide which method of which class handles it. It must also pull `42` out of the URL and pass it to your method as `id`.

Now a second URL comes in: `GET /api/orders/pending`. Should it go to the same method, with `id = "pending"`? Or to a different method? Routing answers these questions. Constraints help routing tell `42` apart from `pending`.

## The idea in plain words

Think of the sorting office at India Post. Every letter has a PIN code. The sorter reads it and puts the letter in the right bag. The first digits pick the region, and the rest pick the exact post office. A letter with a wrong PIN code does not reach any office.

**Routing** is the sorter. It reads the URL and the HTTP method and picks one **endpoint**, the code that handles the request. A **route template** is the pattern it matches, like `api/orders/{id}`. The part in braces is a **route parameter**.

A **route constraint** is a rule on a parameter, like `{id:int}`. If the value does not fit the rule, that route does not match.

## How it works

1. The app starts and collects all endpoints. These come from controller attributes, conventional routes and minimal API `MapGet` calls.
2. A request arrives. `UseRouting` compares the path and HTTP method with every route template.
3. Constraints are checked. `{id:int}` matches `42` but not `pending`.
4. If more than one route matches, the **most specific** wins. A literal segment like `pending` beats a parameter like `{id}`. A parameter with a constraint beats one without.
5. If two routes are still equally good, ASP.NET Core throws an `AmbiguousMatchException`. If none match, the response is 404.
6. The chosen endpoint runs. Route values like `id` go into your method parameters through model binding.

There are two styles of routes for controllers:

- **Conventional routing.** One pattern in `Program.cs` covers many controllers: `{controller=Home}/{action=Index}/{id?}`. Common in MVC apps with views.
- **Attribute routing.** Each controller and action has its own `[Route]` or `[HttpGet("...")]` attribute. This is the normal choice for Web APIs. `[ApiController]` requires it.

Common built-in constraints:

| Constraint | Example | Matches |
| --- | --- | --- |
| `int`, `long` | `{id:int}` | `42`, `-1` |
| `guid` | `{id:guid}` | `CD2C1638-1638-72D5-1638-DEADBEEF1638` |
| `bool` | `{active:bool}` | `true`, `FALSE` |
| `datetime`, `decimal`, `double` | `{day:datetime}` | `2026-12-22` |
| `min(n)`, `max(n)`, `range(a,b)` | `{page:range(1,100)}` | `1` to `100` |
| `minlength(n)`, `maxlength(n)`, `length(a,b)` | `{code:length(6)}` | exactly 6 characters |
| `alpha` | `{name:alpha}` | letters a to z only |
| `regex(...)` | `{pin:regex(^\\d{{6}}$)}` | 6 digits |
| `required` | `{name:required}` | any non-empty value |

Other template features:

- `{id?}` makes a parameter optional.
- `{page=1}` gives a default value.
- `{*path}` or `{**path}` is a **catch-all**. It takes the rest of the URL, slashes included.
- `[controller]` and `[action]` in an attribute are **tokens**. They are replaced with the controller or action name.

## Code you would write at work

Attribute routing on an API controller (ASP.NET Core 3.0 and later):

```csharp
[ApiController]
[Route("api/[controller]")]                 // [controller] becomes "orders"
public class OrdersController : ControllerBase
{
    [HttpGet("{id:int}")]                   // GET api/orders/42
    public ActionResult<OrderDto> GetById(int id) => Ok(/* ... */);

    [HttpGet("pending")]                    // GET api/orders/pending: literal wins over a parameter
    public ActionResult<List<OrderDto>> GetPending() => Ok(/* ... */);

    [HttpGet("by-customer/{customerId:guid}")]
    public ActionResult<List<OrderDto>> GetByCustomer(Guid customerId) => Ok(/* ... */);

    [HttpGet("~/api/reports/daily")]        // "~/" ignores the controller prefix
    public IActionResult DailyReport() => Ok();
}
```

Conventional routing for an MVC app with views:

```csharp
// Program.cs (ASP.NET Core 6 and later)
app.MapControllerRoute(
    name: "default",
    pattern: "{controller=Home}/{action=Index}/{id?}"); // /Products/Details/5
```

Minimal API with constraints and a route group (route groups need .NET 7 or later):

```csharp
var orders = app.MapGroup("/api/orders");    // shared prefix for every route below
orders.MapGet("/{id:int}", (int id) => Results.Ok(id));
orders.MapGet("/page/{page:range(1,500)}", (int page) => Results.Ok(page));
```

A custom constraint for a URL slug like `blue-cotton-shirt`:

```csharp
public class SlugConstraint : IRouteConstraint
{
    private static readonly Regex Pattern = new("^[a-z0-9]+(-[a-z0-9]+)*$", RegexOptions.Compiled);

    public bool Match(HttpContext? httpContext, IRouter? route, string routeKey,
        RouteValueDictionary values, RouteDirection routeDirection)
    {
        return values.TryGetValue(routeKey, out var value)
            && value is string s && Pattern.IsMatch(s);
    }
}

// Program.cs: register the name "slug"
builder.Services.Configure<RouteOptions>(o => o.ConstraintMap.Add("slug", typeof(SlugConstraint)));
// Use it: [HttpGet("products/{name:slug}")]
```

The same API in Web API 2 on .NET Framework 4.x:

```csharp
// WebApiConfig.Register: config.MapHttpAttributeRoutes();
[RoutePrefix("api/orders")]                 // Core uses [Route] on the class instead
public class OrdersController : ApiController
{
    [HttpGet, Route("{id:int}")]
    public IHttpActionResult GetById(int id) => Ok();
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: WebForms | URLs map to `.aspx` files. `RouteTable.Routes.MapPageRoute` can add friendly URLs. | "WebForms was file-based. Routing was an add-on." |
| .NET Framework 4.x: MVC 5, Web API 2 | Conventional routes in `RouteConfig` and `WebApiConfig`. MVC 5 and Web API 2 added **attribute routing** with `MapMvcAttributeRoutes()` and `MapHttpAttributeRoutes()`, `[Route]` and `[RoutePrefix]`. The same inline constraints like `{id:int}` exist. Routes are tried in order, and the first match wins. | "In MVC 5 the order of MapRoute calls mattered. We used attribute routes for Web API." See [Routing in MVC 5](../03-classic-dotnet-framework/routing-in-mvc-5.md). |
| ASP.NET Core 1.x and 2.x | MVC had its own router. `[Route]` on the class replaces `[RoutePrefix]`. Tokens `[controller]` and `[action]`. | "Core dropped RoutePrefix. You put Route on the class." |
| ASP.NET Core 3.0 to 5 | **Endpoint routing**: one routing system for MVC, Razor Pages, SignalR and health checks. `UseRouting` and `UseEndpoints`. Matching uses precedence, not registration order. | "From 3.0, the most specific route wins, not the first one added." |
| ASP.NET Core 6 to 10 and later | Minimal APIs use the same templates and constraints. .NET 7 added **route groups** with `MapGroup`. `WebApplication` adds `UseRouting` for you. | "Constraints and templates are the same for controllers and minimal APIs. I use MapGroup for shared prefixes." |

## Interview questions

### Q1. What is the difference between conventional routing and attribute routing?

**Say this first:** Conventional routing defines one URL pattern in `Program.cs`, like `{controller}/{action}/{id?}`, and it applies to many controllers. Attribute routing puts the route on each controller and action with `[Route]` and `[HttpGet]`. For REST APIs I use attribute routing, because each URL is clear and close to its code.

<details>
<summary>Deeper answer</summary>

Conventional routing suits MVC apps with views, where URLs follow the controller and action names. Attribute routing gives full control. For example, `api/customers/{id}/orders` is easy with attributes and awkward with conventions. Controllers with `[ApiController]` must use attribute routing. You can mix both in one app, and an action with an attribute route is not reachable by the conventional route.

</details>

**Follow-ups:**
- What does `[Route("api/[controller]")]` become for `OrdersController`?
- Can one action have two routes? (Yes, add two attributes.)

**Avoid saying:** "Attribute routing is slower." Both build the same endpoint data at start-up.

### Q2. What are route constraints? Give examples.

**Say this first:** A route constraint is a rule on a route parameter, written like `{id:int}`. If the value does not match, the route does not match. Common ones are `int`, `guid`, `bool`, `datetime`, `min`, `max`, `range`, `length`, `alpha` and `regex`.

<details>
<summary>Deeper answer</summary>

You can chain them: `{id:int:min(1)}`. They help routing choose between routes. For example, `orders/{id:int}` and `orders/{name}` can live together. `42` goes to the first and `pending` to the second. You can also write a custom constraint by implementing `IRouteConstraint` and registering it in `RouteOptions.ConstraintMap`.

</details>

**Follow-ups:**
- How do you write a custom constraint?
- Why is the regex constraint written with double braces in some places? (Braces are special in route templates, so `{` must be escaped as `{{`.)

**Avoid saying:** "Constraints validate input and return 400." They do not. See the next question.

### Q3. Should you use route constraints for input validation?

**Say this first:** No. When a constraint fails, the route does not match, so the user gets a 404 Not Found. A 404 tells the client the URL does not exist, which is misleading for bad input. Use constraints to choose between routes, and use model validation to return a 400 with a clear message.

<details>
<summary>Deeper answer</summary>

For example, `{age:range(18,60)}` with `age = 70` returns 404. A user reading that thinks the endpoint is missing. It is better to accept `{age:int}`, then check the range in validation and return a `ProblemDetails` 400. The type constraint `int` is still useful. It stops `abc` from reaching a method that needs a number, and it lets another route take non-numbers.

</details>

**Follow-ups:**
- What status code do you return for invalid input? (400, sometimes 422.)
- Where do you put validation logic? (Data annotations, FluentValidation, or the service layer.)

**Avoid saying:** "range(1,100) gives a 400 for 101." It gives a 404.

### Q4. Two routes match the same URL. Which one wins?

**Say this first:** In ASP.NET Core 3.0 and later, the most specific route wins, not the first one added. A literal segment beats a parameter. A parameter with a constraint beats one without. A catch-all comes last. If two routes are equally specific, you get an `AmbiguousMatchException`.

<details>
<summary>Deeper answer</summary>

```csharp
[HttpGet("{id}")]       // GET orders/pending → not chosen
[HttpGet("pending")]    // GET orders/pending → chosen: literal is more specific
```

You can force the order with the `Order` property, such as `[HttpGet("{id}", Order = 1)]`. A lower number runs first. In MVC 5 the old rule was different: the first route added wins. That is why the default route went last in `RouteConfig`.

</details>

**Follow-ups:**
- What causes "The request matched multiple endpoints"?
- How did route order work in MVC 5?

**Avoid saying:** "The route defined first in the file always wins." That was MVC 5 conventional routing, not Core.

### Q5. What do optional parameters, default values and catch-all parameters look like?

**Say this first:** `{id?}` makes a parameter optional. `{page=1}` gives a default. `{*path}` is a catch-all that takes the rest of the URL, including slashes. Catch-alls are useful for things like a file path or a CMS page URL.

<details>
<summary>Deeper answer</summary>

`{*path}` and `{**path}` match the same URLs. The difference is in **link generation**, when the app builds a URL from a route. With one star, a `/` in the value is encoded as `%2F`. With two stars, the slash stays as a slash. An Angular app served from ASP.NET Core often uses a fallback: `app.MapFallbackToFile("index.html")`. This sends unknown paths to Angular's router.

</details>

**Follow-ups:**
- How do you serve an Angular SPA and an API from the same app?
- What is the difference between `{id?}` and `{id=0}`? (Optional gives no value; a default gives 0.)

**Avoid saying:** "Optional parameters are made with a C# default value only." The route template needs `?` too.

### Q6. What is endpoint routing?

**Say this first:** Endpoint routing came in ASP.NET Core 3.0. It splits routing into two steps. `UseRouting` picks the endpoint early, and `UseEndpoints` runs it later. Middleware in between, like CORS and authorization, can see which endpoint was chosen and read its metadata, like `[Authorize]`.

<details>
<summary>Deeper answer</summary>

Before 3.0, MVC had its own router at the end of the pipeline. Other middleware could not know which action would run. Now MVC controllers, Razor Pages, minimal APIs, SignalR hubs and health checks all share one routing system. You can read the endpoint in your own middleware with `context.GetEndpoint()`. In .NET 6 and later, `WebApplication` adds both steps for you.

</details>

**Follow-ups:**
- Why must `UseAuthorization` come after `UseRouting`?
- What is endpoint metadata?

**Avoid saying:** "Endpoint routing is only for minimal APIs." All endpoint types use it.

### Q7. How do you generate URLs from routes instead of hard-coding them?

**Say this first:** I use route names and helpers. In a controller, `CreatedAtAction(nameof(GetById), new { id = order.Id }, order)` builds the `Location` header for a 201 response. In other code I inject `LinkGenerator`. If the route template changes, the links still work.

<details>
<summary>Deeper answer</summary>

```csharp
public class OrderLinks(LinkGenerator links) // primary constructor, C# 12
{
    public string? ForOrder(HttpContext ctx, int id) =>
        links.GetUriByAction(ctx, action: "GetById", controller: "Orders", values: new { id });
}
```

In minimal APIs, give the route a name with `.WithName("GetOrder")`. Then use `Results.CreatedAtRoute("GetOrder", new { id }, order)`. In MVC views, tag helpers like `asp-action` and `asp-route-id` build links the same way.

</details>

**Follow-ups:**
- What is the `Location` header used for?
- What does `Url.Action` return when no route matches? (Null.)

**Avoid saying:** "We build URLs with string concatenation." It breaks when a route changes.

## Mistakes in real projects

1. **Using constraints for validation.** Users get 404 for bad input and think the API is down. Fix: use type constraints for routing only, and validate ranges in the model.
2. **Two actions with the same template and verb.** The app throws `AmbiguousMatchException` on the first call. Fix: give each a unique template, or a literal segment.
3. **Leading slash confusion.** `[HttpGet("/items")]` on an action ignores the controller's route prefix. Fix: write `"items"` without the slash, unless you mean to skip the prefix.
4. **Mixing up `[Route]` placement after a migration.** `[RoutePrefix]` from Web API 2 does not exist in Core. Fix: put `[Route("api/...")]` on the class.
5. **SPA fallback catching API typos.** A wrong API URL returns `index.html` with 200. Fix: add `app.MapFallback("api/{**rest}", ...)` that returns 404. The literal `api` is more specific, so only non-API paths get `index.html`.

## Compare with

| | Conventional routing | Attribute routing |
| --- | --- | --- |
| Where it is defined | `Program.cs` (or `RouteConfig` in MVC 5) | On each controller and action |
| Good for | MVC apps with views and standard URLs | REST APIs with resource-style URLs |
| URL shape | Follows controller and action names | Anything you write |
| Required by `[ApiController]` | No | Yes |
| Easy to see an action's URL | No, you check the pattern | Yes, it sits on the method |

## Where I used this

- Does your project use conventional routes, attribute routes or both? Why?
- Have you seen an `AmbiguousMatchException` or a 404 caused by a constraint? How did you fix it?
- How did routes change when you moved from Web API 2 `[RoutePrefix]` to Core?
- How does your app serve Angular and the API: one app with a fallback, or separate apps on Azure?

## Remember this

- Attribute routing for APIs; conventional routing for MVC views.
- `{id:int}` is a constraint. A failed constraint gives 404, not 400.
- Core picks the most specific route; MVC 5 picked the first one added.
- `{id?}` optional, `{page=1}` default, `{**path}` catch-all.
- Route groups (`MapGroup`) since .NET 7; build links with `CreatedAtAction` or `LinkGenerator`.
