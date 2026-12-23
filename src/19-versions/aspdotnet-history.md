# ASP.NET history

> Type: Guide · Checked on: 2026-12-22

## In one line

ASP.NET moved from page-based Web Forms, to MVC and Web API, to one cross-platform ASP.NET Core.

## Release facts

| Release | Year | Main idea |
|---|---|---|
| ASP.NET 1.0 (Web Forms, ASMX) | 2002 | Server controls and events |
| ASP.NET 2.0 | 2005 | Master pages, membership |
| ASP.NET MVC 1 | 2009 | Controllers, views, testable code |
| MVC 3 | 2011 | Razor view engine |
| MVC 4 and Web API 1 | 2012 | HTTP APIs, bundling |
| MVC 5, Web API 2, Identity | 2013 | Attribute routing, OWIN |
| ASP.NET Core 1.0 | 2016 | Rewrite, cross-platform |
| ASP.NET Core 3.0 | 2019 | Runs only on modern .NET |
| ASP.NET Core 6 | 2021 | Minimal APIs |
| ASP.NET Core 8 | 2023 | Long-term support release |
| ASP.NET Core 10 | 2025 | Long-term support release |

ASP.NET Core 11 shipped in 2026. Check the official release notes for the full list.

## What changed that matters

**Web Forms era.** You drag controls onto a page. The server keeps state in ViewState, a hidden field that travels with every request. It was fast to build, but hard to test.

**MVC era.** You get controllers, models and views. You control the HTML. Web API 2 handles JSON services.

**OWIN and Katana.** OWIN is a standard that separates the app from the web server. It introduced a middleware pipeline on .NET Framework.

**ASP.NET Core.** It is a rewrite, not an upgrade:

- One framework for MVC and Web API.
- A small web server called Kestrel, which also runs on Linux.
- Dependency injection built in.
- A [middleware pipeline](../05-aspnet-core/dependency-injection.md) you set up in code.
- No `System.Web`, no `Global.asax`, no Web Forms.

**Version 2.x** could still run on .NET Framework. **Version 3.0 and later** needs modern .NET.

**Later releases** added endpoint routing, minimal APIs, rate limiting and output caching. .NET 8 added the Blazor Web App model. .NET 10 added built-in validation for minimal APIs.

### The same endpoint in three eras

```csharp
// Web API 2 (.NET Framework)
public class OrdersController : ApiController
{
    [HttpGet, Route("api/orders/{id:int}")]
    public IHttpActionResult Get(int id) => Ok(_service.Find(id));
}
```

```csharp
// ASP.NET Core controller
[ApiController, Route("api/orders")]
public class OrdersController(IOrderService service) : ControllerBase
{
    [HttpGet("{id:int}")]
    public ActionResult<Order> Get(int id) => Ok(service.Find(id));
}
```

```csharp
// ASP.NET Core 6 and later: minimal API
app.MapGet("/api/orders/{id:int}", (int id, IOrderService s) => s.Find(id));
```

### Pipeline: then and now

In ASP.NET 4.x, you wrote an HTTP module and listed it in `web.config`. In Core, you add middleware in code, and the order is visible.

```csharp
app.UseExceptionHandler("/error");
app.UseHttpsRedirection();
app.UseAuthentication();   // who are you
app.UseAuthorization();    // what may you do
app.MapControllers();
```

### Moving an old app

- Move the shared business code into libraries first.
- Put a new Core app in front, and move routes one group at a time.
- Keep Web Forms pages running until each screen is rebuilt.
- See [migration strategies](../04-moving-to-modern-dotnet/migration-strategies-rewrite-side-by-side-strangler-fig.md).

## What interviewers ask

### Q1. What is the difference between ASP.NET and ASP.NET Core?

**Say this first:** ASP.NET runs on .NET Framework and Windows with IIS. ASP.NET Core is a rewrite that runs on Windows and Linux. It has built-in dependency injection and a middleware pipeline.

<details>
<summary>Deeper answer</summary>

| Area | ASP.NET (4.x) | ASP.NET Core |
|---|---|---|
| Pipeline | HttpModules and HttpHandlers | Middleware |
| Startup | `Global.asax` | `Program.cs` |
| Config | `web.config` | `appsettings.json` and more |
| Server | IIS | Kestrel, often behind IIS or a proxy |
| Web Forms | Yes | No |

</details>

**Follow-ups:**
- How would you move an MVC 5 app to ASP.NET Core?
- What replaces HttpModules?

**Avoid saying:** "ASP.NET Core is the next version of ASP.NET 4.8." It is a new framework, and old code needs porting.

### Q2. Why did Microsoft create MVC when Web Forms existed?

**Say this first:** Web Forms hid HTTP and made testing hard. MVC gives you clear control of HTML and requests. It also separates logic from the view, so you can unit test controllers.

<details>
<summary>Deeper answer</summary>

Web Forms tries to feel like a desktop app. ViewState and server events hide how the web works. MVC accepts that each request is separate.

</details>

**Follow-ups:**
- What is ViewState?
- Can one project use both Web Forms and MVC?

**Avoid saying:** "Web Forms is no longer supported." It still runs on .NET Framework 4.8.

### Q3. When did Web API and MVC become one?

**Say this first:** In ASP.NET Core. In .NET Framework they were two separate libraries with two base classes. In Core, one controller model serves both views and JSON.

<details>
<summary>Deeper answer</summary>

In MVC 5 you inherit `Controller`. In Web API 2 you inherit `ApiController`. In ASP.NET Core you inherit `ControllerBase` for APIs, and `Controller` when you also need views.

</details>

**Follow-ups:**
- What does `[ApiController]` do?

**Avoid saying:** "ApiController is a base class in ASP.NET Core." In Core it is an attribute.

### Q4. What is OWIN, and why did it matter?

**Say this first:** It is a standard between .NET web apps and web servers. It brought a middleware pipeline to the Framework.

<details>
<summary>Deeper answer</summary>

Katana is Microsoft's implementation. OAuth token sign-in in many Web API 2 apps runs on it. Its ideas led to ASP.NET Core middleware.

</details>

**Follow-ups:**
- Where is `Startup` in an OWIN app?

### Q5. What happened to `HttpContext.Current`?

**Say this first:** ASP.NET Core has no static current context. You receive it, or you inject `IHttpContextAccessor`.

<details>
<summary>Deeper answer</summary>

Static access hid dependencies and broke with background work. Pass the values you need into your service instead of the whole context.

</details>

**Follow-ups:**
- Why is this hard during a migration?

### Q6. Where did `web.config` settings go?

**Say this first:** To `appsettings.json`, environment variables and secret stores, read through `IConfiguration`.

<details>
<summary>Deeper answer</summary>

`web.config` can still exist for IIS hosting settings. See [configuration move](../04-moving-to-modern-dotnet/web-config-to-appsettings-json-and-options.md).

</details>

**Follow-ups:**
- How do you keep secrets out of source control?

### Q7. What is Blazor, and where does it fit?

**Say this first:** It builds web screens with C# and Razor components. It can render on the server or in the browser.

<details>
<summary>Deeper answer</summary>

It is one choice for replacing Web Forms. Many teams with a .NET API still choose Angular for the front end.

</details>

**Follow-ups:**
- Why did your team choose Angular or Blazor?

### Q8. Can ASP.NET Core run on .NET Framework?

**Say this first:** Only the 2.x line could. From 3.0 it needs modern .NET.

<details>
<summary>Deeper answer</summary>

Version 2.1 kept long support for Framework users. Do not plan new work on that route.

</details>

**Follow-ups:**
- How would you share code between the two apps?

## Common mistakes

- Calling ASP.NET Core "MVC 6" and stopping there. It is a new stack.
- Saying Web Forms can be moved to Core with tools alone.
- Putting authorization middleware before authentication.
- Saying minimal APIs replace MVC. Both are supported.
- Forgetting that `System.Web` code does not compile on Core.

## Remember this

- Web Forms (2002), MVC (2009), Web API (2012), Core (2016).
- Razor arrived with MVC 3.
- ASP.NET Core is a rewrite with middleware and built-in DI.
- Web Forms has no version in ASP.NET Core.
