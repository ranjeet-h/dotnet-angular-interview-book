# Routing in MVC 5

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A user opens `/Products/Details/5` in the browser. No file with that name exists on the server. Still, the app must run the `Details` method of `ProductsController` with `id = 5`.

Something must read the URL and decide which code runs. Later the business wants nice URLs like `/shop/mobiles/iphone-15`. Old links must keep working too. **Routing** solves both problems.

## The idea in plain words

Think of the address on a courier parcel: city, area, house number. The courier office reads the parts in order. It sends the parcel to the right van and the right door.

- The URL is the address.
- The **route template** is the address format, like `{controller}/{action}/{id}`.
- The **route table** is the list of formats the office knows, checked from top to bottom.
- The controller and action are the house that gets the parcel.

**Routing** is the part of ASP.NET that matches an incoming URL to a controller and an action. It also builds URLs for links, using the same rules in reverse.

## How it works

1. **Register routes at startup.** `Application_Start` in `Global.asax` calls `RouteConfig.RegisterRoutes(RouteTable.Routes)`. `RouteTable.Routes` is the app's one route table.
2. **A request arrives.** An HTTP module called `UrlRoutingModule` runs early for every request. An HTTP module is a class that sees every request in the IIS pipeline.
3. **Match in order.** The module checks each route from top to bottom. The **first route that matches wins**. Later routes are not checked.
4. **Fill route values.** The matched route gives a dictionary of route values, like `controller = "Products"`, `action = "Details"`, `id = "5"`. Missing parts take their default values.
5. **Hand over to MVC.** The route's handler, `MvcRouteHandler`, creates `MvcHandler`. `MvcHandler` asks the controller factory to create `ProductsController`.
6. **Run the action.** MVC picks the `Details` method and passes `id = 5` through model binding.
7. **No match?** If no route matches, or the controller does not exist, the user gets a 404.

```mermaid
flowchart LR
    U[URL: /Products/Details/5] --> M[UrlRoutingModule]
    M --> T{Route table, top to bottom}
    T -->|first match| V[Route values: Products, Details, 5]
    T -->|no match| N[404 Not Found]
    V --> H[MvcRouteHandler then MvcHandler]
    H --> C[ProductsController.Details 5]
```

MVC 5 has two ways to write routes:

- **Convention-based routing.** You write route templates in one place, `RouteConfig.cs`.
- **Attribute routing.** You put a `[Route]` attribute on the action or controller. MVC 5 added this.

## Code you would write at work

Convention-based routes in `App_Start/RouteConfig.cs` (ASP.NET MVC 5, .NET Framework 4.x):

```csharp
public class RouteConfig
{
    public static void RegisterRoutes(RouteCollection routes)
    {
        // Let .axd handler files (like WebResource.axd) skip MVC
        routes.IgnoreRoute("{resource}.axd/{*pathInfo}");

        // Turn on [Route] attributes. Call this before MapRoute.
        routes.MapMvcAttributeRoutes();

        // Specific route first: /blog/2024/diwali-sale
        routes.MapRoute(
            name: "BlogPost",
            url: "blog/{year}/{slug}",
            defaults: new { controller = "Blog", action = "Post" },
            constraints: new { year = @"\d{4}" }); // only 4 digits match

        // General route last, or it would catch everything
        routes.MapRoute(
            name: "Default",
            url: "{controller}/{action}/{id}",
            defaults: new { controller = "Home", action = "Index", id = UrlParameter.Optional });
    }
}
```

Attribute routing on a controller (MVC 5):

```csharp
[RoutePrefix("orders")]
public class OrdersController : Controller
{
    [Route("")]                          // GET /orders
    public ActionResult Index() { return View(); }

    [Route("{id:int:min(1)}")]           // /orders/42, but not /orders/abc or /orders/0
    public ActionResult Details(int id) { return View(); }

    [Route("~/my-orders")]               // ~ ignores the prefix: /my-orders
    public ActionResult Mine() { return View(); }
}
```

A custom constraint, when regex is not enough:

```csharp
public class AllowedCityConstraint : IRouteConstraint
{
    private static readonly string[] Cities = { "pune", "mumbai", "bengaluru" };

    public bool Match(HttpContextBase httpContext, Route route, string parameterName,
        RouteValueDictionary values, RouteDirection routeDirection)
    {
        // Return true only for cities we serve
        return values.TryGetValue(parameterName, out var value)
            && Cities.Contains(value?.ToString().ToLowerInvariant());
    }
}
// Use: constraints: new { city = new AllowedCityConstraint() }
```

Building links from routes in a Razor view:

```cshtml
@Html.ActionLink("View order", "Details", "Orders", new { id = 42 }, null)
<a href="@Url.Action("Post", "Blog", new { year = 2024, slug = "diwali-sale" })">Read</a>
@Html.RouteLink("Blog", "BlogPost", new { year = 2024, slug = "diwali-sale" })
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET MVC 1 to 4 | Convention-based routing only, in `RouteConfig` or `Global.asax`. Attribute routing needed a third-party package. | "Older MVC apps had all routes in one route table." |
| ASP.NET MVC 5 (.NET Framework 4.5+) | Adds attribute routing: `MapMvcAttributeRoutes`, `[Route]`, `[RoutePrefix]`, `[RouteArea]`, and inline constraints like `{id:int}`. | "In MVC 5 we used both. Attribute routes for special URLs, the default route for the rest." |
| ASP.NET Web API 2 | Separate route table in `WebApiConfig`: `MapHttpRoute` and `MapHttpAttributeRoutes`. Templates start with `api/` by convention. | "Web API 2 has its own routing. MVC routes do not apply to ApiController." |
| ASP.NET Core 1.x and 2.x | `app.UseMvc(routes => routes.MapRoute(...))`. Inline defaults like `{controller=Home}` and `{id?}`. Attribute tokens `[controller]` and `[action]`. | "Core uses one routing system for MVC and API." |
| ASP.NET Core 3.0 to 5 | **Endpoint routing**: `UseRouting` and `UseEndpoints`, then `MapControllerRoute` or `MapControllers`. | "Routing now picks the endpoint early, so middleware like auth can see it." |
| ASP.NET Core 6 to 10 and later | Map routes directly on `app`. Minimal APIs use `app.MapGet`. .NET 7 adds route groups with `MapGroup`. | "In new projects we use `MapControllers` with attribute routes, or minimal APIs." |

## Interview questions

### Q1. What is routing, and how does it work in MVC 5?

**Say this first:** Routing maps a URL to a controller and an action. At startup we add routes to the route table. For each request, `UrlRoutingModule` checks the routes in order, and the first match decides the controller, action and parameters.

<details>
<summary>Deeper answer</summary>

Routes are registered in `RouteConfig.RegisterRoutes`, called from `Application_Start`. Each route has a template, defaults, constraints and optional namespaces. When a route matches, it produces route values. `MvcRouteHandler` then creates `MvcHandler`, which uses the controller factory to create the controller. The action invoker picks the action method and model binding fills its parameters. Routing also works in reverse. `Url.Action` and `Html.ActionLink` read the same route table to build URLs.

</details>

**Follow-ups:**
- Which HTTP module does the routing?
- What happens when no route matches?

**Avoid saying:** "Routing maps URLs to files on disk." That is how WebForms `.aspx` files work by default. MVC routes map to code.

### Q2. What is the difference between convention-based and attribute routing?

**Say this first:** Convention-based routes are templates in one central place, `RouteConfig`. Attribute routes sit on the controller or action as `[Route]`. Attribute routing is better for custom URLs, and conventions are good for many similar pages.

<details>
<summary>Deeper answer</summary>

- **Convention-based:** one template like `{controller}/{action}/{id}` covers most pages. It is easy to keep consistent, but special URLs need many extra routes, and order becomes hard to manage.
- **Attribute:** the URL sits next to the code that handles it. It is easy to read and supports inline constraints like `{id:int}`. You must call `routes.MapMvcAttributeRoutes()` to turn it on.
- You can mix both. Call `MapMvcAttributeRoutes()` before `MapRoute` so attribute routes are checked first.
- An action that has its own `[Route]` is reached through that attribute route. The convention route does not reach it.

</details>

**Follow-ups:**
- What does `[RoutePrefix]` do?
- How do you ignore the prefix for one action? (start the template with `~/`)

**Avoid saying:** "Attribute routing works by default." In MVC 5 you must call `MapMvcAttributeRoutes()`.

### Q3. Why does the order of routes matter?

**Say this first:** MVC checks routes from top to bottom and stops at the first match. If a general route like the default route is first, it catches URLs meant for a specific route. So we always put specific routes first and the default route last.

<details>
<summary>Deeper answer</summary>

Say the default route comes first. A URL like `/blog/2024/diwali-sale` matches it as `controller = blog`, `action = 2024`, `id = diwali-sale`. MVC then looks for an action called `2024` and returns 404. The `BlogPost` route below it never gets a chance. For attribute routes, the `Order` property on `[Route]` sets the order. A lower number is checked first.

</details>

**Follow-ups:**
- How would you debug which route matched? (a route debugger package, or check `RouteData.Values` in the action)
- What is a catch-all parameter? (`{*path}` takes the rest of the URL)

**Avoid saying:** "MVC finds the best match among all routes." In MVC 5 the first match wins.

### Q4. What are route constraints? Give examples.

**Say this first:** A constraint is a rule a URL part must pass before the route matches. In convention routes we pass a regex, like `new { id = @"\d+" }`. In attribute routes we write it inline, like `{id:int}` or `{name:alpha}`.

<details>
<summary>Deeper answer</summary>

Common inline constraints in MVC 5 attribute routing: `int`, `long`, `bool`, `guid`, `datetime`, `alpha`, `min(1)`, `max(100)`, `range(1,100)`, `length(6)`, `minlength(3)`, `maxlength(20)` and `regex(...)`. You can chain them: `{id:int:min(1)}`. Add `?` for optional, like `{id:int?}`, or set a default with `{page=1}`. For custom rules, implement `IRouteConstraint` and its `Match` method. `HttpMethodConstraint` limits a convention route to verbs like GET. Constraints help pick the right route. They are not input validation, so you still validate inside the action.

</details>

**Follow-ups:**
- How do you write a custom constraint?
- What happens to a URL that fails the constraint? (the route does not match; the next route is checked)

**Avoid saying:** "Constraints validate user input, so no other checks are needed."

### Q5. What does `IgnoreRoute("{resource}.axd/{*pathInfo}")` do?

**Say this first:** It tells routing to skip URLs for `.axd` files. Those are handled by old ASP.NET handlers, like `WebResource.axd` and `ScriptResource.axd`. Without it, MVC would try to find a controller for them.

<details>
<summary>Deeper answer</summary>

`IgnoreRoute` adds a route with a `StopRoutingHandler`. When it matches, routing stops and IIS handles the request normally. You can use the same idea for other paths, like a folder of old `.aspx` pages. Note that real static files on disk, like `.css` and `.js`, are served before routing by default. `RouteCollection.RouteExistingFiles` is `false` by default, so routing skips URLs that match an existing file.

</details>

**Follow-ups:**
- What is `RouteExistingFiles`?
- Why is it the first line in `RegisterRoutes`?

**Avoid saying:** "It blocks access to .axd files." It does not block them. It lets the normal handler serve them.

### Q6. How does MVC generate URLs, and why use helpers instead of hard-coded links?

**Say this first:** `Url.Action`, `Html.ActionLink` and `Html.RouteLink` build URLs from the route table. If we change a route template, all links change with it. Hard-coded links would break.

<details>
<summary>Deeper answer</summary>

This is called **outbound routing**. MVC takes the controller, action and other values. It finds the first route that can produce a URL from them. Extra values that the template does not use become query strings, like `?page=2`. `RouteLink` uses a route by name, which avoids surprises when many routes could match. Values from the current request are also reused. So on `/Orders/Details/5`, `Url.Action("Edit")` keeps `controller = Orders`.

</details>

**Follow-ups:**
- What is the difference between `ActionLink` and `RouteLink`?
- How do you make all URLs lowercase? (`routes.LowercaseUrls = true`)

**Avoid saying:** "Helpers are only for writing less HTML." Their main value is that links follow route changes.

### Q7. How is MVC 5 routing different from Web API 2 and ASP.NET Core routing?

**Say this first:** In .NET Framework, MVC and Web API 2 have separate route setups. MVC uses `RouteConfig` and `MapRoute`. Web API uses `WebApiConfig` and `MapHttpRoute`. ASP.NET Core has one endpoint routing system for MVC, APIs, Razor Pages and minimal APIs.

<details>
<summary>Deeper answer</summary>

Web API 2 chooses the action by HTTP verb by default, so its default template is `api/{controller}/{id}` with no `{action}`. In ASP.NET Core 3.0 and later, `UseRouting` picks the endpoint early in the middleware pipeline. So middleware like authorization and CORS can see which endpoint will run. Core attribute routes also support tokens: `[Route("api/[controller]")]` puts in the controller name.

</details>

**Follow-ups:**
- What is endpoint routing?
- What is `MapGroup` in minimal APIs?

**Avoid saying:** "Web API uses the MVC route table." It has its own in `HttpConfiguration.Routes`.

### Q8. Two controllers have the same name in different namespaces. What happens?

**Say this first:** MVC throws an error: multiple types were found that match the controller name. This often happens with areas. We fix it by passing the `namespaces` parameter to `MapRoute`, so MVC looks in one namespace first.

<details>
<summary>Deeper answer</summary>

```csharp
routes.MapRoute(
    name: "Default",
    url: "{controller}/{action}/{id}",
    defaults: new { controller = "Home", action = "Index", id = UrlParameter.Optional },
    namespaces: new[] { "Shop.Web.Controllers" }); // look here first
```

Area routes get their own namespace by default, from the area registration class. So the clash is usually on the root route.

</details>

**Follow-ups:**
- How do areas register their routes?
- What is `UseNamespaceFallback`?

**Avoid saying:** "Rename one controller, there is no other way."

## Mistakes in real projects

1. **Default route at the top.** It catches URLs meant for later routes and gives 404s. Fix: put specific routes first, the default route last.
2. **Forgot `MapMvcAttributeRoutes()`.** Every `[Route]` is silently ignored. Fix: call it in `RegisterRoutes`, before `MapRoute`.
3. **Hard-coded links like `href="/Orders/Details/5"`.** They break when routes change or the app runs in a virtual folder. Fix: use `Url.Action` or `Html.ActionLink`.
4. **Using constraints as validation.** `{id:int}` stops `/orders/abc`, but not a missing or someone else's order. Fix: check the data and permissions in the action.
5. **Putting `[Route]` on an `ApiController` with the MVC namespace.** The route does not work. Fix: use `System.Web.Http.RouteAttribute` and `config.MapHttpAttributeRoutes()` for Web API 2.

## Compare with

| | Convention-based routing | Attribute routing |
| --- | --- | --- |
| Where routes live | One file, `RouteConfig.cs` | On each controller and action |
| Turn on in MVC 5 | Works by default | `routes.MapMvcAttributeRoutes()` |
| Best for | Many pages with the same URL shape | Custom, SEO-friendly or API URLs |
| Constraints | Regex or `IRouteConstraint` in `MapRoute` | Inline, like `{id:int}` |
| Order control | Order of `MapRoute` calls | `Order` property on `[Route]` |

## Where I used this

- Which URLs in your project needed a custom route, and why? Think of SEO URLs or old links you had to keep.
- Did you ever get a 404 because of route order? How did you find the cause?
- Did your MVC 5 project mix attribute and convention routes? Why?
- If you moved an app to ASP.NET Core, what changed in routing?

## Remember this

- First matching route wins. Specific routes first, default route last.
- MVC 5 attribute routing needs `routes.MapMvcAttributeRoutes()`.
- Inline constraints: `{id:int}`, `{id:int:min(1)}`, `{name:alpha}`, optional `{id?}`.
- Use `Url.Action` and `Html.ActionLink`, never hard-coded URLs.
- Web API 2 has its own route table; ASP.NET Core has one endpoint routing system.
