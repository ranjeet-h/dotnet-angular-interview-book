# Output caching

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A shop's home page shows the top 20 products. Each visit runs three SQL Server queries and renders a big Razor view. At a sale, 5,000 people open it every minute. The database CPU hits 100% and the site slows down for everyone.

The page is the same for every visitor for the next few minutes. So why build it 5,000 times? **Output caching** builds it once, keeps the finished HTML, and sends the saved copy to the next visitors.

## The idea in plain words

Think of a tea stall at a railway station. Before a train arrives, the owner makes a big pot of tea and pours 50 cups. When passengers come, the owner hands out ready cups. No one boils fresh tea for each person. After some time the tea gets cold. The owner throws it out and makes a fresh pot.

- The ready cups are the **cached output**.
- The time before the tea is thrown out is the **duration**.
- Making separate pots for "with sugar" and "without sugar" is **VaryByParam**.

**Output caching** stores the final response of an action, usually HTML, for a set time. Later requests get the stored response, and the action does not run at all.

## How it works

You add `[OutputCache]` to an action or a controller. Then:

1. **First request.** The action runs and the view renders. ASP.NET stores the HTML in the cache. The cache key is built from the URL and the "vary by" values.
2. **Next requests.** The output cache module finds the stored copy early in the pipeline. It sends that copy. The controller does not run.
3. **Expiry.** After `Duration` seconds, the copy is removed. The next request runs the action again and saves a new copy.
4. **Different copies.** `VaryByParam` keeps a separate copy for each value of a query string or form field. For example, `/Products?page=1` and `/Products?page=2` are stored apart.

```mermaid
flowchart LR
    R[Request /Products?page=2] --> C{Copy in cache for page=2?}
    C -->|yes, not expired| S[Send stored HTML]
    C -->|no| A[Run action and render view]
    A --> K[Store HTML for Duration seconds]
    K --> S2[Send HTML]
```

The main settings of `[OutputCache]`:

- **`Duration`:** how many seconds to keep the copy.
- **`VaryByParam`:** which query string or form values make a new copy. `"none"` means one copy. `"*"` means every value. `"id;page"` means only those two.
- **`Location`:** where to cache. `Any` is the default. Others are `Server`, `Client` (the browser only), `ServerAndClient`, `Downstream` and `None`.
- **`VaryByHeader`** and **`VaryByCustom`:** make copies by a request header or by your own rule.
- **`CacheProfile`:** a named group of settings kept in `web.config`.
- **`NoStore`:** tells browsers and proxies not to store the response.

**Partial caching.** You can cache only one part of a page. Put `[OutputCache]` on a child action and call it with `@Html.Action(...)`. This is called **donut hole caching**: the hole (one block) is cached, the rest of the page is fresh.

## Code you would write at work

Caching a list page for 5 minutes, one copy per page and category (MVC 5, .NET Framework 4.x):

```csharp
public class ProductsController : Controller
{
    // Same data for every visitor, so it is safe to share
    [OutputCache(Duration = 300, VaryByParam = "page;category")]
    public ActionResult Index(int page = 1, string category = null)
    {
        var model = _catalog.GetPage(page, category); // SQL Server query
        return View(model);
    }
}
```

Settings in `web.config`, so you can change them without a new build:

```xml
<system.web>
  <caching>
    <outputCacheSettings>
      <outputCacheProfiles>
        <add name="CatalogShort" duration="300" varyByParam="page;category" />
      </outputCacheProfiles>
    </outputCacheSettings>
  </caching>
</system.web>
```

```csharp
[OutputCache(CacheProfile = "CatalogShort")]
public ActionResult Index(int page = 1, string category = null) { /* ... */ }
```

Caching one block of a page with a child action:

```csharp
[ChildActionOnly]
[OutputCache(Duration = 600)] // child actions accept only Duration, VaryByParam, VaryByCustom
public ActionResult TopSellers()
{
    return PartialView(_catalog.GetTopSellers(10));
}
```

```cshtml
@* The rest of the layout, like the user's name, stays fresh *@
@Html.Action("TopSellers", "Products")
```

A separate copy per city, using your own rule in `Global.asax.cs`:

```csharp
// On the action: [OutputCache(Duration = 300, VaryByParam = "none", VaryByCustom = "city")]
public override string GetVaryByCustomString(HttpContext context, string custom)
{
    if (custom == "city")
        return context.Request.Cookies["city"]?.Value ?? "all"; // one copy per city
    return base.GetVaryByCustomString(context, custom);
}
```

Removing a cached page after an admin edits a product:

```csharp
// Removes the stored copy for this path on this server only
HttpResponse.RemoveOutputCacheItem(Url.Action("Index", "Products"));
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET WebForms, .NET Framework 2.0 to 4.x | `<%@ OutputCache Duration="60" VaryByParam="none" %>` on a page or user control. `Substitution` control for a fresh part inside a cached page. | "WebForms cached pages and user controls with the OutputCache directive." |
| ASP.NET 4.0 and later | Output cache **providers**. You can plug in a different store with `<outputCache defaultProvider="...">`, for example a Redis provider for Azure Cache for Redis. | "On a web farm we used the Redis output cache provider, so all servers shared one cache." |
| ASP.NET MVC 1 to 5 | `[OutputCache]` attribute on actions. MVC 3 and later supports it on child actions, with a separate in-memory cache. | "We cached the catalog page with OutputCache and cached the menu as a child action." |
| ASP.NET Web API 2 | No `[OutputCache]`. Teams use HTTP cache headers or a third-party library. | "Web API 2 has no built-in output cache, so we set Cache-Control headers." |
| ASP.NET Core 1.0 to 6 | `[ResponseCache]` sets cache headers. The **response caching middleware** stores responses, but only when HTTP cache rules allow it. | "ResponseCache mainly sets headers. It is not the same as old OutputCache." |
| ASP.NET Core 7 to 10 and later | **Output caching middleware**: `AddOutputCache()`, `UseOutputCache()`, `[OutputCache]` or `.CacheOutput()`. Supports **tags** to remove groups of entries. .NET 8 adds a Redis store. | "Since .NET 7, Core has real server output caching again, with tag-based eviction." |

## Interview questions

### Q1. What is output caching, and when do you use it?

**Say this first:** Output caching stores the final HTML of an action for some seconds. Later requests get the stored copy, and the action does not run. I use it for pages that are the same for many users and change rarely, like a product list or a help page.

<details>
<summary>Deeper answer</summary>

It saves CPU, database calls and view rendering time. It is the fastest kind of cache, because ASP.NET skips the whole MVC pipeline. But it is also the bluntest. The whole response is stored, so any user-specific part would be shared. For data that many pages use, data caching with `MemoryCache` or Redis is often better.

</details>

**Follow-ups:**
- What is the difference between output caching and data caching?
- How long would you cache a product list page?

**Avoid saying:** "We cache every page to make the site fast." User pages and forms must not be cached.

### Q2. What do `VaryByParam`, `VaryByHeader` and `VaryByCustom` do?

**Say this first:** They decide when to keep separate copies. `VaryByParam` makes a copy per query string or form value. `VaryByHeader` makes a copy per request header, like `Accept-Language`. `VaryByCustom` uses your own rule from `GetVaryByCustomString` in `Global.asax`.

<details>
<summary>Deeper answer</summary>

`VaryByParam = "none"` gives one copy for all. `"*"` gives one copy per different set of values. Be careful with `"*"`. A bot can send random query strings and fill memory with copies. List only the values that change the page. `VaryByCustom = "browser"` is built in and gives one copy per browser type. Set `VaryByParam` on every `[OutputCache]` you write, so the behaviour is clear.

</details>

**Follow-ups:**
- How would you cache a page in two languages?
- What can go wrong with `VaryByParam = "*"`?

**Avoid saying:** "VaryByParam is for route values only." It is for query string and form values.

### Q3. What happens if you output-cache a page that shows the user's name?

**Say this first:** The first user's page is stored. The next users get the same HTML, so they see the first user's name. This is a real data leak. Do not cache user-specific pages on the server, or cache only the shared parts with child actions.

<details>
<summary>Deeper answer</summary>

Options:

- Use `Location = OutputCacheLocation.Client`, so only that user's browser keeps the copy.
- Use `VaryByCustom` with the user id. This makes one copy per user, which uses a lot of memory.
- Cache only the shared block as a child action, and keep the user part fresh. This is donut hole caching.

MVC's `[Authorize]` still checks each request, even for cached pages. But the cached content is the same for every allowed user.

</details>

**Follow-ups:**
- What is donut caching vs donut hole caching?
- Is it safe to cache a page behind `[Authorize]`?

**Avoid saying:** "OutputCache knows each user." It does not, unless you vary by the user.

### Q4. What is donut caching and donut hole caching?

**Say this first:** Donut hole caching caches one small part of a page, like a menu, and builds the rest fresh. MVC supports it with child actions and `[OutputCache]`. Donut caching is the opposite. It caches the whole page but keeps one small part fresh, like the user's name. MVC 5 does not support donut caching out of the box.

<details>
<summary>Deeper answer</summary>

For donut hole caching, mark a child action with `[ChildActionOnly]` and `[OutputCache(Duration = 600)]`. Call it with `@Html.Action`. Child action caching accepts only `Duration`, `VaryByParam` and `VaryByCustom`. For donut caching, WebForms had the `Substitution` control. In MVC, teams used a library such as MvcDonutCaching.

</details>

**Follow-ups:**
- Which settings work on child action caching?
- How would you cache a menu that differs by role?

**Avoid saying:** "They are the same thing." They are opposites.

### Q5. How do you clear the output cache when data changes?

**Say this first:** For a whole page, `HttpResponse.RemoveOutputCacheItem(path)` removes the stored copy for that path. Often teams keep the duration short instead, like 60 to 300 seconds, so stale data does not live long.

<details>
<summary>Deeper answer</summary>

`RemoveOutputCacheItem` works only on the server that runs the code. On a web farm, each server has its own memory cache. So you must remove it on every server, or use a shared provider like Redis. Another option is a cache dependency. `AddCacheItemDependency` ties a page to a data cache key. When you remove that key, the page goes too. In ASP.NET Core 7 and later, you tag entries and call `EvictByTagAsync` on `IOutputCacheStore`.

</details>

**Follow-ups:**
- How does this work with three servers behind Azure Load Balancer?
- How does tag-based eviction work in Core?

**Avoid saying:** "We restart the app pool to clear the cache." It works, but it drops all users' sessions and warm caches.

### Q6. How does output caching work on a web farm or in Azure App Service with many instances?

**Say this first:** By default, each server keeps its own copy in memory. So users may see different versions for a short time, and each server fills its own cache. For one shared cache, use an output cache provider backed by Azure Cache for Redis.

<details>
<summary>Deeper answer</summary>

ASP.NET 4.0 added output cache providers. You set `<outputCache defaultProvider="MyRedisCache">` and add the provider in `<providers>`. Then full-page caches go to Redis. Child action caches in MVC still use local memory. For many sites, a short duration with local memory is good enough. Pick the shared cache only when stale or mixed versions are a real problem.

</details>

**Follow-ups:**
- What is the cost of a shared cache? (a network call per request, and Redis must stay up)
- What else can cache in front of the app? (a CDN like Azure Front Door for public pages)

**Avoid saying:** "The cache is shared across servers by default." It is not.

### Q7. How is caching different in ASP.NET Core?

**Say this first:** In Core 1 to 6, `[ResponseCache]` mainly sets HTTP headers, and the response caching middleware follows browser cache rules. Since .NET 7, Core has an output caching middleware like the old one. It stores responses on the server and supports tags for removal.

<details>
<summary>Deeper answer</summary>

You call `builder.Services.AddOutputCache()` and `app.UseOutputCache()`. Then add `[OutputCache(Duration = 60)]` on a controller action, or `.CacheOutput()` on a minimal API endpoint. By default it does not cache responses for authenticated requests or responses that set cookies. That is safer than MVC 5. For data caching, Core has `IMemoryCache`, `IDistributedCache` and, since .NET 9, `HybridCache`.

</details>

**Follow-ups:**
- What is the difference between `[ResponseCache]` and `[OutputCache]` in Core?
- What is `IDistributedCache`?

**Avoid saying:** "ResponseCache in Core is the same as OutputCache in MVC 5." It mostly sets headers.

## Mistakes in real projects

1. **Caching a page with user data.** Users see each other's names or carts. Fix: do not cache it on the server, or cache only shared parts.
2. **`VaryByParam = "*"` on a public page.** Random query strings fill memory. Fix: list only the values that change the page.
3. **Caching a form with an anti-forgery token.** Every user gets the same token, and posts fail. Fix: never output-cache pages with forms.
4. **Expecting `RemoveOutputCacheItem` to clear all servers.** Other servers keep old pages. Fix: short durations or a shared Redis provider.
5. **Long durations on data that changes.** Prices stay old for an hour after an update. Fix: agree the allowed staleness with the business, and set the duration from that.

## Compare with

| | Output caching | Data caching (`MemoryCache`, Redis) | Browser caching (`Cache-Control`) |
| --- | --- | --- | --- |
| What is stored | The full response, often HTML | Objects, like a product list | The response, in the user's browser |
| Where | Server memory or a provider | Server memory or Redis | The browser or a proxy |
| Action runs? | No | Yes, but it skips the database | No request reaches the server |
| Good for | Same page for everyone | Data used on many pages | Static files, public pages |

## Where I used this

- Which page or API in your project would gain most from caching, and why?
- Did you ever see stale or wrong data because of a cache? How did you find it?
- Did your app run on more than one server or App Service instance? How did that affect caching?
- What cache durations did you choose, and who agreed them?

## Remember this

- `[OutputCache(Duration = 300, VaryByParam = "id")]`: duration is in seconds.
- The action does not run when the cached copy is used.
- Never output-cache pages with user data or forms on the server.
- Child actions give donut hole caching, with only Duration, VaryByParam and VaryByCustom.
- Each server has its own cache unless you use a provider like Redis. Core 7 and later has output caching middleware with tags.
