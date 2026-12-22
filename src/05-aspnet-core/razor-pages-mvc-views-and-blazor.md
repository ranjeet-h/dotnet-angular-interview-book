# Razor Pages, MVC views and Blazor

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your team has an Angular front end and a Web API for the main product. Now the business wants a small internal admin tool: a few forms to edit master data. Building another Angular app for 6 screens feels heavy. Someone suggests Razor Pages. Someone else says MVC views. A third person says Blazor, "so we can write C# instead of TypeScript".

All three render UI from .NET. They solve different problems, though. Interviewers ask what each one is and how they differ from WebForms and MVC 5. They also ask when you would pick each one, or Angular instead.

## The idea in plain words

Think of three ways to run a canteen.

- **MVC views** are like a large canteen with a central counter. Every order goes to the counter (the controller). The counter decides which kitchen station (the view) prepares the plate.
- **Razor Pages** are like separate food stalls. Each stall handles its own orders and cooks its own food. The stall's menu and its cook live together.
- **Blazor** is like a live cooking counter. You stand there and the plate changes in front of you, without walking back to order again. Each part of the counter is a reusable **component**.

**MVC views** are Razor files (`.cshtml`) that a controller action picks and fills with a model. **Razor Pages** are page files where the HTML and its handler code (a `PageModel`) sit together, one file pair per page. **Blazor** is a component framework where you build interactive UI in C# and Razor, like Angular components but in .NET.

## How it works

**MVC views**

1. A request hits a route, like `/products/edit/7`.
2. Routing picks a controller and an action, like `ProductsController.Edit(7)`.
3. The action loads data and returns `View(model)`.
4. The view (`Views/Products/Edit.cshtml`) renders HTML from the model. The server sends the full HTML page.

**Razor Pages**

1. The URL maps to a file path. `/Products/Edit/7` maps to `Pages/Products/Edit.cshtml`.
2. The page's `PageModel` class runs a **handler** method. `OnGet` runs for GET and `OnPost` runs for POST.
3. The page renders HTML using the `PageModel`'s properties. There is no separate controller.

**Blazor**

1. You write **components** in `.razor` files. A component has markup and a `@code` block, and it can contain other components.
2. A **render mode** decides where the component runs:
   - **Static server rendering (static SSR):** HTML is built on the server and sent once. It is not interactive, like Razor Pages.
   - **Interactive Server:** the component runs on the server. Browser events travel over a SignalR connection, called a **circuit**. The server sends back only the changed parts of the page.
   - **Interactive WebAssembly:** the component and a .NET runtime download to the browser and run there. **WebAssembly** is a format that lets browsers run compiled code, not only JavaScript.
   - **Interactive Auto:** it starts with Server for a fast first load, then uses WebAssembly on later visits once the files are downloaded.
3. When state changes, Blazor works out what changed in the page and updates only that part of the DOM.

```mermaid
flowchart TD
    Q{What are you building?}
    Q -->|Big public app, rich client, separate team| A[Angular + Web API]
    Q -->|Many pages, shared controllers, also serves APIs| M[MVC views]
    Q -->|Page-focused forms, CRUD, admin tool| R[Razor Pages]
    Q -->|Interactive UI, C# team, no JavaScript wanted| B[Blazor]
```

## Code you would write at work

**MVC view** (ASP.NET Core). The controller picks the view and passes a model.

```csharp
public class ProductsController : Controller
{
    private readonly AppDbContext _db;
    public ProductsController(AppDbContext db) => _db = db;

    public async Task<IActionResult> Edit(int id)
    {
        var product = await _db.Products.FindAsync(id);
        return product is null ? NotFound() : View(product); // renders Views/Products/Edit.cshtml
    }
}
```

```cshtml
@model Product
<form asp-action="Edit">  @* tag helper: builds the URL and adds the antiforgery token *@
    <input asp-for="Name" />
    <span asp-validation-for="Name"></span>
    <button type="submit">Save</button>
</form>
```

**Razor Page** (ASP.NET Core 2.0 and later). The page and its code sit together in `Pages/Products/Edit.cshtml` and `Edit.cshtml.cs`.

```csharp
public class EditModel : PageModel
{
    private readonly AppDbContext _db;
    public EditModel(AppDbContext db) => _db = db;

    [BindProperty] public Product Product { get; set; } = default!; // filled from the form on POST

    public async Task<IActionResult> OnGetAsync(int id)
    {
        var found = await _db.Products.FindAsync(id);
        if (found is null) return NotFound();
        Product = found;
        return Page();
    }

    public async Task<IActionResult> OnPostAsync()
    {
        if (!ModelState.IsValid) return Page();     // show the form again with errors
        _db.Update(Product);
        await _db.SaveChangesAsync();
        return RedirectToPage("./Index");           // Post-Redirect-Get avoids double submit on refresh
    }
}
```

```cshtml
@page "{id:int}"
@model EditModel
<form method="post">  @* antiforgery token is added and checked for you *@
    <input asp-for="Product.Id" type="hidden" />
    <input asp-for="Product.Name" />
    <button type="submit">Save</button>
</form>
```

**Blazor component** (.NET 8 and later, Blazor Web App):

```razor
@page "/stock"
@rendermode InteractiveServer
@inject IStockService StockService

<input @bind="search" @bind:event="oninput" placeholder="Search product" />
<p>@results.Count items found</p>
<button @onclick="LoadAsync">Search</button>

@code {
    private string search = "";
    private List<StockItem> results = new();

    // Runs on the server; the button click travels over the SignalR circuit
    private async Task LoadAsync() => results = await StockService.FindAsync(search);
}
```

```csharp
// Program.cs for a Blazor Web App with server interactivity (.NET 8 and later)
builder.Services.AddRazorComponents().AddInteractiveServerComponents();
app.MapRazorComponents<App>().AddInteractiveServerRenderMode();
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: WebForms | `.aspx` pages with server controls, code-behind, ViewState and postbacks. Event-driven, like desktop apps. Heavy page size because of ViewState. | "WebForms used server controls and ViewState. It is not in .NET Core." |
| .NET Framework 4.x: MVC 3 to 5 | Razor views (`.cshtml`) came with MVC 3. HTML helpers (`@Html.TextBoxFor`), child actions, `System.Web`. See [Razor syntax and HTML helpers](../03-classic-dotnet-framework/razor-syntax-and-html-helpers.md). | "Our MVC 5 app uses Razor views with HTML helpers and layouts." |
| ASP.NET Core 1.0 and 1.1 | MVC views carried over. Tag helpers (`asp-for`) added. View components replaced child actions. | "Core added tag helpers and view components." |
| ASP.NET Core 2.0 | Razor Pages added. | "Razor Pages came in 2.0 for page-focused apps." |
| .NET Core 3.0 and 3.2 | Blazor Server released in 3.0. Blazor WebAssembly released in 3.2 (May 2020). | "Blazor started with two separate hosting models: Server and WebAssembly." |
| .NET 5 to 7 | Blazor improvements: CSS isolation, lazy loading, WebAssembly AOT option, and more. MVC and Razor Pages stable. | "Blazor matured; MVC and Razor Pages changed little." |
| .NET 8 to 10 and later | Blazor Web App template with render modes: static SSR, Interactive Server, Interactive WebAssembly, Interactive Auto. Streaming rendering. One project can mix modes per page or component. | "Since .NET 8, Blazor can render like Razor Pages and add interactivity only where needed." |

## Interview questions

### Q1. What is the difference between MVC views and Razor Pages?

**Say this first:** In MVC, a controller action handles the request and picks a view. In Razor Pages, each page has its own handler class, so the HTML and its code sit together. Razor Pages is simpler for page-focused screens like forms. MVC fits apps with shared controllers or with APIs in the same controllers.

<details>
<summary>Deeper answer</summary>

Both use the same Razor syntax, tag helpers, model binding, validation, filters and DI. The difference is organisation.

- MVC: `Controllers/ProductsController.cs` plus `Views/Products/Edit.cshtml`. Routes come from controller and action names.
- Razor Pages: `Pages/Products/Edit.cshtml` plus `Edit.cshtml.cs`. Routes come from the folder path.

A page can have more than one POST handler. A button with `asp-page-handler="Delete"` calls `OnPostDeleteAsync`. Razor Pages also checks antiforgery tokens on POST automatically.

</details>

**Follow-ups:**
- How does routing work in Razor Pages?
- Can you use MVC and Razor Pages in the same app? (Yes.)

**Avoid saying:** "Razor Pages is the same as WebForms." It has no ViewState, no server controls and no page life cycle events.

### Q2. What is Blazor, and what are its hosting models or render modes?

**Say this first:** Blazor is a component framework for building interactive web UI in C# instead of JavaScript. Before .NET 8 it had two hosting models: Blazor Server and Blazor WebAssembly. Since .NET 8, a Blazor Web App picks a render mode per page or component: static SSR, Interactive Server, Interactive WebAssembly or Interactive Auto.

<details>
<summary>Deeper answer</summary>

| | Interactive Server | Interactive WebAssembly |
| --- | --- | --- |
| Where code runs | On the server | In the browser |
| Connection | SignalR circuit, always open | Only normal API calls |
| First load | Fast, small download | Slower, downloads the .NET runtime |
| Server cost | Memory per connected user | Low, static files |
| Works offline | No | Can, with care |
| Database access | Direct, through services | Through a Web API only |

Interactive Auto starts on the server for speed, then moves to WebAssembly once the files are cached. There is also **Blazor Hybrid**, which runs components inside a .NET MAUI or WPF desktop or mobile app.

</details>

**Follow-ups:**
- What happens to a Blazor Server user when the network drops?
- Why can a WebAssembly component not use DbContext directly?

**Avoid saying:** "Blazor compiles C# to JavaScript." WebAssembly runs a .NET runtime in the browser; Server mode runs on the server.

### Q3. When would you choose Blazor over Angular?

**Say this first:** I would choose Blazor when the team is mostly C# developers and the app is internal or line-of-business. It also fits when sharing C# models and validation between client and server saves real effort. I would choose Angular for large public apps, for separate front-end teams, and when we need the wide JavaScript library world.

<details>
<summary>Deeper answer</summary>

Points for Angular:

- A huge set of libraries, UI kits and skilled developers in the market.
- Mature tooling for big front-end teams.
- A clear split between front end and back end, so each side can be deployed alone.

Points for Blazor:

- One language for the whole stack.
- Shared DTOs and validation rules.
- Less context switching for a .NET team.
- Server mode can access services directly with no extra API.

Risks for Blazor: smaller library ecosystem, the WebAssembly download size, and server memory per user in Server mode. In India, Angular skills are easier to hire for. That matters for a long-lived product.

</details>

**Follow-ups:**
- Can you use Blazor components inside an Angular app?
- How would you call JavaScript from Blazor? (`IJSRuntime`)

**Avoid saying:** "Blazor will replace Angular." They serve different teams and needs.

### Q4. How does Blazor Server keep the UI in sync?

**Say this first:** Blazor Server keeps the component state on the server. The browser keeps a SignalR connection, called a circuit, open to the server. When the user clicks, the event goes to the server. The server re-renders, works out what changed, and sends only those changes back.

<details>
<summary>Deeper answer</summary>

Each connected user has a circuit with their component state in server memory. So 5,000 users means 5,000 circuits. If the connection drops, Blazor shows a reconnect message and tries to rejoin. If the server restarts or the circuit has expired, the user's state is lost.

To scale on Azure, use sticky sessions (ARR affinity) or Azure SignalR Service. Because every click is a round trip, high network latency makes the UI feel slow. This matters for users far from the Azure region.

</details>

**Follow-ups:**
- What is a circuit?
- How do you scale Blazor Server in Azure?

**Avoid saying:** "Blazor Server sends full HTML pages on each click." It sends only small UI diffs.

### Q5. How is Razor Pages or Blazor different from WebForms?

**Say this first:** WebForms used server controls, ViewState and a postback life cycle to feel like a desktop app. Razor Pages has no ViewState. It is plain HTML forms with model binding. Blazor has components and events like WebForms, but no ViewState, and its HTML is clean and fully under your control.

<details>
<summary>Deeper answer</summary>

WebForms problems teams remember:

- Large hidden ViewState fields that slow pages down.
- Hard-to-control HTML and IDs.
- A complex page life cycle (`Page_Init`, `Page_Load`, `Page_PreRender`).
- Hard unit testing.

WebForms is not part of .NET Core or .NET 5 and later. Microsoft points WebForms teams to Blazor, because the component and event model feels familiar. A real migration is still a rewrite of the UI layer. Business logic in separate class libraries can often move as it is.

</details>

**Follow-ups:**
- How would you plan a WebForms to .NET 8 migration?
- What is ViewState, and why was it a problem?

**Avoid saying:** "You can upgrade WebForms to Blazor with a tool." There is no automatic upgrade; the UI is rewritten.

### Q6. What are tag helpers, and how are they different from HTML helpers?

**Say this first:** Tag helpers are ASP.NET Core attributes on normal HTML tags, like `<input asp-for="Name" />`. HTML helpers are C# method calls in Razor, like `@Html.TextBoxFor(m => m.Name)`. Both create the same HTML, but tag helpers look like plain HTML, so designers and editors handle them better.

<details>
<summary>Deeper answer</summary>

HTML helpers come from MVC 5 and still work in Core. Tag helpers are the default in Core templates. Common ones are `asp-for`, `asp-action`, `asp-controller`, `asp-page`, `asp-route-id`, `asp-validation-for` and `<partial>`. You turn them on with `@addTagHelper *, Microsoft.AspNetCore.Mvc.TagHelpers` in `_ViewImports.cshtml`. You can also write custom tag helpers by inheriting `TagHelper`. For more on HTML helpers and layouts, see [Layouts, sections, partial views and _ViewStart](../03-classic-dotnet-framework/layouts-sections-partial-views-and-viewstart.md).

</details>

**Follow-ups:**
- What replaced child actions in ASP.NET Core? (View components)
- What is `_ViewImports.cshtml` for?

**Avoid saying:** "Tag helpers run in the browser." They run on the server and output plain HTML.

### Q7. Your team needs a small internal admin tool. Which would you choose?

**Say this first:** For a few CRUD forms, I would pick Razor Pages. It needs the least code, and it has no separate front-end build. It uses our existing EF Core and auth setup. If the screens need rich interaction, like live grids or drag and drop, I would pick Blazor Server for an internal tool.

<details>
<summary>Deeper answer</summary>

Things I would ask first:

- How many users, and are they on the company network? Blazor Server suits a small, known user base.
- Does the main product team already maintain an Angular component library? Then reuse may beat a new stack.
- Who will maintain it? A C# team can own Razor Pages or Blazor without TypeScript skills.

For deployment, all three run on Azure App Service. An Azure DevOps pipeline builds and deploys them like any ASP.NET Core app.

</details>

**Follow-ups:**
- What would change if the tool had 10,000 external users?
- How would you add login with Microsoft Entra ID?

**Avoid saying:** "Always Angular, because it is modern." The best choice depends on the team and the app.

## Mistakes in real projects

1. **Business logic in controllers, PageModels or components.** The logic cannot be reused or tested. Fix: move it into services and inject them.
2. **No Post-Redirect-Get after a form POST.** A browser refresh submits the form again. Fix: return `RedirectToPage` or `RedirectToAction` after a successful POST.
3. **Using a shared DbContext in Blazor Server components.** A circuit lives long, so the context grows and hits threading errors. Fix: use `IDbContextFactory` and create a short-lived context per operation.
4. **Choosing Blazor WebAssembly for a public site with slow mobile users.** The first download is large. Fix: use static SSR or Interactive Server for first load, or use Auto mode.
5. **Over-posting with `[BindProperty]` on the entity.** A user can post fields like `IsAdmin`. Fix: bind to a view model with only the editable fields.

## Compare with

| | MVC views | Razor Pages | Blazor | Angular |
| --- | --- | --- | --- | --- |
| Organised by | Controller and view | Page | Component | Component |
| Language | C# + Razor | C# + Razor | C# + Razor | TypeScript + HTML |
| Interactivity | Full page reloads plus JavaScript | Full page reloads plus JavaScript | Built in, no JavaScript needed | Built in |
| Where UI runs | Server | Server | Server or browser | Browser |
| Best for | Larger server-rendered apps | Forms, CRUD, admin tools | C# teams, internal rich apps | Large public SPAs, front-end teams |

## Where I used this

- Does your current project have any MVC 5 views or WebForms pages? What do they do?
- Have you built an admin or internal tool? Which UI technology did you use, and why?
- If your company moved a WebForms app to .NET 8, would you pick Blazor, Razor Pages or Angular?
- What did you share between Angular and .NET, such as models or validation, and how?

## Remember this

- MVC: controller picks a view. Razor Pages: each page has its own handler. Both render HTML on the server.
- Razor Pages came in ASP.NET Core 2.0. Blazor Server in 3.0, Blazor WebAssembly in 3.2.
- .NET 8+: Blazor render modes are static SSR, Interactive Server, Interactive WebAssembly and Interactive Auto.
- Blazor Server keeps state on the server over a SignalR circuit. WebAssembly runs .NET in the browser.
- WebForms is not in modern .NET. Moving to Blazor or Razor Pages means rewriting the UI layer.
</content>
</invoke>
<invoke name="Bash">
<parameter name="command">cd /mnt/project-files/dotnet-angular-interview-book; python3 tools/check/check_pages.py src/05-aspnet-core/razor-pages-mvc-views-and-blazor.md