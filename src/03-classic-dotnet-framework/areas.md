# Areas

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An e-commerce app grows to 60 controllers. The customer shop, the admin panel and the seller portal all sit in one `Controllers` folder. Two teams both want a `ProductsController`, but with very different code. Views pile up in one `Views` folder too.

Finding anything becomes slow, and teams step on each other's files. **Areas** split one MVC app into named sections, each with its own controllers, views and routes.

## The idea in plain words

Think of a big hospital building. It has wings: OPD, Emergency, Pharmacy. Each wing has its own reception, rooms and staff. They share the building, the main gate and the canteen.

- The hospital is your MVC app.
- Each wing is an **area**, like `Admin` or `Seller`.
- Each wing's rooms are its own controllers and views.
- The shared gate and canteen are the shared layout, filters and services.

An **area** is a folder inside an MVC app that holds its own controllers, views and models. It also adds its name to the URL, like `/Admin/Products`. Areas are not separate apps. They run in the same process and share the same `Web.config`.

## How it works

1. **The folder.** Visual Studio's "Add Area" creates `Areas/Admin/` with `Controllers`, `Models` and `Views` folders. It also adds a `Views/Web.config` for the area and an `AdminAreaRegistration.cs` file.
2. **The registration class.** `AdminAreaRegistration` derives from `AreaRegistration`. It gives the area name and maps its routes, like `Admin/{controller}/{action}/{id}`.
3. **Startup.** `Application_Start` calls `AreaRegistration.RegisterAllAreas()`. It finds every `AreaRegistration` class by reflection and runs its `RegisterArea` method. Call it before `RouteConfig.RegisterRoutes`, so area routes come before the default route.
4. **Routing.** A URL like `/Admin/Products/Edit/5` matches the area route. The route values include `area = "Admin"`.
5. **Finding the controller.** The area route only looks in the area's namespace, like `Shop.Web.Areas.Admin.Controllers`. So two `ProductsController` classes can live in the app.
6. **Finding the view.** MVC looks in `~/Areas/Admin/Views/Products/`, then `~/Areas/Admin/Views/Shared/`. If it still finds nothing, it searches `~/Views/Products/` and then `~/Views/Shared/`. So areas can reuse the main layout and shared partials.
7. **Links.** To link into an area, pass `area = "Admin"` in the route values. To link from an area back to the main site, pass `area = ""`.

```mermaid
flowchart TD
    U[URL: /Admin/Products/Edit/5] --> RT{Route table}
    RT -->|Admin_default route| AR[area = Admin]
    AR --> NS[Look in Areas.Admin.Controllers namespace]
    NS --> C[Admin ProductsController.Edit 5]
    C --> V1[~/Areas/Admin/Views/Products/Edit.cshtml]
    V1 -.not found.-> V2[~/Areas/Admin/Views/Shared]
    V2 -.not found.-> V3[~/Views/Products, then ~/Views/Shared]
```

## Code you would write at work

The area registration class (ASP.NET MVC 5, .NET Framework 4.x):

```csharp
// Areas/Admin/AdminAreaRegistration.cs
namespace Shop.Web.Areas.Admin
{
    public class AdminAreaRegistration : AreaRegistration
    {
        public override string AreaName => "Admin";

        public override void RegisterArea(AreaRegistrationContext context)
        {
            context.MapRoute(
                "Admin_default",
                "Admin/{controller}/{action}/{id}",
                new { action = "Index", id = UrlParameter.Optional });
            // Controllers are searched in Shop.Web.Areas.Admin.* by default
        }
    }
}
```

Startup order in `Global.asax.cs`:

```csharp
protected void Application_Start()
{
    AreaRegistration.RegisterAllAreas();               // area routes first
    FilterConfig.RegisterGlobalFilters(GlobalFilters.Filters);
    RouteConfig.RegisterRoutes(RouteTable.Routes);     // default route last
    BundleConfig.RegisterBundles(BundleTable.Bundles);
}
```

The root route must name its namespace when a controller name also exists in an area:

```csharp
routes.MapRoute(
    name: "Default",
    url: "{controller}/{action}/{id}",
    defaults: new { controller = "Home", action = "Index", id = UrlParameter.Optional },
    namespaces: new[] { "Shop.Web.Controllers" }); // avoids "multiple types were found"
```

Securing the whole area with a base controller:

```csharp
namespace Shop.Web.Areas.Admin.Controllers
{
    [Authorize(Roles = "Admin")] // every admin controller inherits this
    public abstract class AdminControllerBase : Controller { }

    public class ProductsController : AdminControllerBase
    {
        public ActionResult Index() { return View(); }
    }
}
```

Links between areas in Razor:

```cshtml
@Html.ActionLink("Manage products", "Index", "Products", new { area = "Admin" }, null)
@Html.ActionLink("Back to shop", "Index", "Home", new { area = "" }, null)
```

Attribute routing with areas (MVC 5):

```csharp
[RouteArea("Admin")]          // URL starts with Admin/
[RoutePrefix("reports")]
public class ReportsController : Controller
{
    [Route("sales")]          // /Admin/reports/sales
    public ActionResult Sales() { return View(); }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET MVC 1 | No areas. Large apps used folders and custom view engines. | "Areas were not there in the first version." |
| ASP.NET MVC 2 to 5 | Areas with `AreaRegistration` classes and `AreaRegistration.RegisterAllAreas()`. MVC 5 adds `[RouteArea]` for attribute routing. | "In MVC 5 each area had a registration class, and we called RegisterAllAreas in Application_Start." |
| ASP.NET Core 1.0 to 2.x | No `AreaRegistration` class. Mark each controller with `[Area("Admin")]`. Add a route with `{area:exists}`. | "In Core, the `[Area]` attribute on the controller is required." |
| ASP.NET Core 3.0 to 10 and later | Endpoint routing: `MapControllerRoute` with `{area:exists}/...` or `MapAreaControllerRoute`. Razor Pages support areas in `Areas/Name/Pages`. | "Same idea. Area routes go before the default route." |

## Interview questions

### Q1. What are areas in MVC, and why do we use them?

**Say this first:** Areas split one large MVC app into sections, like Admin, Seller and Customer. Each area has its own controllers, views and routes, and its name is part of the URL. They keep big apps organised and let two teams use the same controller name.

<details>
<summary>Deeper answer</summary>

An area is still part of the same app. It shares the same process, `Global.asax`, global filters, bundles and DI container. That is why areas are an organisation tool, not a deployment tool. If parts of the app need separate scaling or separate releases, split them into separate apps or services. Inside one app, areas give clear folders, clear URLs, and a natural place to apply rules like admin-only access.

</details>

**Follow-ups:**
- What is the folder structure of an area?
- When would you choose a separate project instead of an area?

**Avoid saying:** "An area is a separate application." It runs in the same app.

### Q2. How do you create and register an area in MVC 5?

**Say this first:** Right-click the project and choose Add, then Area. Visual Studio creates the folders and an `AreaRegistration` class with the area route. Then `AreaRegistration.RegisterAllAreas()` in `Application_Start` registers all areas at startup.

<details>
<summary>Deeper answer</summary>

The registration class overrides `AreaName` and `RegisterArea`. Inside `RegisterArea`, `context.MapRoute` adds the area's routes. `RegisterAllAreas` scans the loaded assemblies for these classes, so you do not list them by hand. Call it before `RouteConfig.RegisterRoutes`. If the default route is added first, it can catch `/Admin/Products` as `controller = Admin`, `action = Products`.

</details>

**Follow-ups:**
- What happens if you forget `RegisterAllAreas()`? (area URLs give 404)
- What file does each area get under `Views`? (its own `Web.config`)

**Avoid saying:** "Areas work without any registration."

### Q3. How do you generate a link to a controller in another area?

**Say this first:** Pass the area name in the route values: `new { area = "Admin" }`. To go back to the root site from inside an area, pass `area = ""`. If you leave it out, MVC reuses the current area.

<details>
<summary>Deeper answer</summary>

```cshtml
@Html.ActionLink("Orders", "Index", "Orders", new { area = "Admin" }, null)
@Url.Action("Index", "Home", new { area = "" })
```

The current area value is kept from the request, like the current controller is. That is a common surprise. A shared layout's "Home" link inside an admin page may point to `/Admin/Home`. Always set `area` in links inside shared layouts and partials.

</details>

**Follow-ups:**
- How do you redirect to another area? (`RedirectToAction("Index", "Home", new { area = "" })`)
- Why does my layout link break inside an area?

**Avoid saying:** "MVC always picks the root area when you leave it out."

### Q4. Why do you get "Multiple types were found that match the controller named 'Home'"?

**Say this first:** The root site and an area both have a `HomeController`. The root default route searches all namespaces, so it finds two. The fix is to pass `namespaces` to the root `MapRoute`, so it looks in the root controllers' namespace.

<details>
<summary>Deeper answer</summary>

Area routes already limit themselves to the area's namespace. By default, `AreaRegistrationContext` uses the namespace of the registration class plus `.*`. It also turns off the fallback to other namespaces. The root route has no namespace, so it searches everywhere. With `namespaces: new[] { "Shop.Web.Controllers" }`, it looks there first. Keep controllers in the namespace that matches their folder, or this breaks.

</details>

**Follow-ups:**
- What is `UseNamespaceFallback` in route data tokens?
- What happens if you move a controller to a different namespace?

**Avoid saying:** "Two controllers with the same name are not allowed in MVC." They are allowed with namespaces.

### Q5. Where does MVC look for views in an area?

**Say this first:** First in `~/Areas/Admin/Views/{Controller}/`, then in `~/Areas/Admin/Views/Shared/`. If nothing is found, it tries `~/Views/{Controller}/` and then `~/Views/Shared/`. So an area can reuse the main layout and shared partials.

<details>
<summary>Deeper answer</summary>

If a view is missing, the error message lists every path MVC tried. That list is the quickest way to debug. An area needs its own `_ViewStart.cshtml` to set its layout. It can point to the main layout with a full path: `Layout = "~/Views/Shared/_Layout.cshtml";`. The area's own `Views/Web.config` registers the Razor setup and namespaces for its views. Without it, area views fail to compile.

</details>

**Follow-ups:**
- How do you share a layout between areas?
- Why does an area view say `ViewBag` or `Html` is not found? (missing `Views/Web.config`)

**Avoid saying:** "Area views can only use area layouts."

### Q6. How do you secure a whole area?

**Say this first:** Put `[Authorize(Roles = "Admin")]` on a base controller, and make every area controller inherit from it. Another option is a global filter that checks `area` in the route data. An area by itself gives no security.

<details>
<summary>Deeper answer</summary>

A base controller is simple, but a new developer might forget to inherit from it. A global filter is safer, because it covers every controller in the area by default:

```csharp
public class AdminAreaAuthorizeAttribute : AuthorizeAttribute
{
    public override void OnAuthorization(AuthorizationContext ctx)
    {
        var area = ctx.RouteData.DataTokens["area"] as string; // set by area routes
        if (area == "Admin") base.OnAuthorization(ctx);         // check roles only for Admin
    }
}
// FilterConfig: filters.Add(new AdminAreaAuthorizeAttribute { Roles = "Admin" });
```

A unit test that scans every controller in the area namespace for the right attribute also helps.

</details>

**Follow-ups:**
- Where is the area name stored in route data? (`DataTokens["area"]`)
- How do you test that every admin action is secured?

**Avoid saying:** "URLs under /Admin are safe because users do not know them." Hidden URLs are not security.

### Q7. How are areas different in ASP.NET Core?

**Say this first:** Core has no `AreaRegistration` class. You put `[Area("Admin")]` on each controller, and add a route with `{area:exists}`. The folder layout stays almost the same.

<details>
<summary>Deeper answer</summary>

```csharp
// Program.cs, ASP.NET Core 6 and later
app.MapControllerRoute(
    name: "areas",
    pattern: "{area:exists}/{controller=Home}/{action=Index}/{id?}"); // before default
app.MapControllerRoute(
    name: "default",
    pattern: "{controller=Home}/{action=Index}/{id?}");
```

Without `[Area]` on the controller, Core does not treat it as part of the area, even if it sits in the area folder. Tag helpers use `asp-area="Admin"` for links. Razor Pages support areas too.

</details>

**Follow-ups:**
- What does `{area:exists}` check? (that the area value matches a real area)
- What is `MapAreaControllerRoute`?

**Avoid saying:** "Core finds areas from the folder name alone."

## Mistakes in real projects

1. **`RegisterAllAreas()` after the default route.** The default route catches area URLs. Fix: register areas first.
2. **Same controller name with no namespace on the root route.** The app throws "multiple types were found". Fix: add `namespaces` to the root `MapRoute`.
3. **Shared layout links without `area`.** From inside an area, "Home" points to `/Admin/Home`. Fix: set `area = ""` in shared links.
4. **Relying on the area for security.** A new admin controller without `[Authorize]` is open to everyone. Fix: a base controller or a global area filter, plus a test.
5. **Deleting the area's `Views/Web.config`.** Area views fail to compile or lose helpers. Fix: keep it, and add namespaces there.

## Compare with

| | Area (same app) | Separate project or service |
| --- | --- | --- |
| Deploys | With the whole app | On its own |
| Shares | Process, config, filters, session | Nothing unless you build it |
| Scaling | Scales with the app | Scales by itself, for example its own Azure App Service |
| Good for | Organising a large app by section | Different teams, releases or load |
| Cost | Low | Higher: more pipelines and hosting |

## Where I used this

- Which areas did your app have? Admin, reports, a partner portal?
- How did you secure the admin area: base controller, global filter, or both?
- Did you hit the "multiple types were found" error? How did you fix it?
- If you moved to Core, how did you handle the `[Area]` attribute?

## Remember this

- An area = its own `Controllers`, `Views` and routes inside one app, with the name in the URL.
- MVC 5: `AreaRegistration` class + `AreaRegistration.RegisterAllAreas()` before `RegisterRoutes`.
- Links: `new { area = "Admin" }`; back to root: `new { area = "" }`.
- Same controller name in two places: add `namespaces` to the root route.
- Core: `[Area("Admin")]` on the controller and a route with `{area:exists}`.
