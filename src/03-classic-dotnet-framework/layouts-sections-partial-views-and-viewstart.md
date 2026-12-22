# Layouts, sections, partial views and _ViewStart

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An app has 80 pages. Every page has the same header, menu and footer. If each view copies that HTML, one menu change means editing 80 files. Someone always misses one.

Some pages also need one extra script, like a chart library. And some small pieces, like a product card, repeat on many pages. **Layouts**, **sections** and **partial views** let you write each piece once and reuse it.

## The idea in plain words

Think of a wedding card printed on a fixed template. The border, the family name and the venue map are the same on every card. Only the guest's name is filled in. Some cards also get an extra slip, like a return-gift note.

- The fixed template is the **layout**.
- The guest's part is the view body, placed with `RenderBody()`.
- The optional extra slip is a **section**.
- A small reusable block, like the venue map, is a **partial view**.
- The printer's default rule, "use the family template unless told otherwise", is `_ViewStart`.

A **layout** is a shared page frame that wraps many views. A **section** is a named slot in the layout that a view can fill. A **partial view** is a small piece of view you can reuse. `_ViewStart.cshtml` is code that runs before every full view, usually to set the layout.

## How it works

1. **The controller returns `View()`.** MVC finds the view, for example `Views/Orders/Index.cshtml`.
2. **`_ViewStart` runs first.** MVC runs every `_ViewStart.cshtml` from `Views/` down to the view's folder. The outer one runs first, so a folder's own `_ViewStart` can change what the outer one set.
3. **The view runs.** It renders its body. It can change `Layout`, set `ViewBag.Title`, and define sections.
4. **The layout runs.** The layout puts the body where it calls `@RenderBody()`. It puts each section where it calls `@RenderSection("name", required: false)`.
5. **Partials render in place.** When a view calls `@Html.Partial("_ProductCard", item)`, MVC renders that small view and puts its HTML right there.
6. **Checks.** A layout must call `RenderBody()` once. If a view defines a section that the layout never renders, MVC throws an error. If a required section is missing, MVC throws an error too.

```mermaid
flowchart TD
    C[Controller returns View] --> VS[_ViewStart sets Layout]
    VS --> V[View renders body and defines sections]
    V --> P[Partial views render inside the view]
    V --> L[Layout: RenderBody and RenderSection]
    L --> H[Final HTML page]
```

Partial views returned with `PartialView()`, and partials rendered with `Html.Partial`, do not run `_ViewStart`. So they get no layout.

## Code you would write at work

The layout, `Views/Shared/_Layout.cshtml` (ASP.NET MVC 5, .NET Framework 4.x):

```cshtml
<!DOCTYPE html>
<html>
<head>
    <title>@ViewBag.Title - Shop</title>
    @Styles.Render("~/Content/css")
    @RenderSection("styles", required: false)
</head>
<body>
    @Html.Partial("_NavBar")          @* same menu on every page *@
    <main>@RenderBody()</main>        @* each view's content goes here *@

    @Scripts.Render("~/bundles/jquery")
    @RenderSection("scripts", required: false) @* page scripts load after jQuery *@
</body>
</html>
```

`Views/_ViewStart.cshtml`, which runs before every full view:

```cshtml
@{
    Layout = "~/Views/Shared/_Layout.cshtml";
}
```

A view that fills a section and reuses a partial:

```cshtml
@model IEnumerable<Shop.Web.Models.ProductViewModel>
@{ ViewBag.Title = "Mobiles"; }

<div class="grid">
    @foreach (var p in Model)
    {
        @Html.Partial("_ProductCard", p)   @* one card per product *@
    }
</div>

@section scripts {
    <script src="~/Scripts/product-filter.js"></script>
}
```

A partial view for AJAX, returned from the controller:

```csharp
public ActionResult Search(string term)
{
    var items = _products.Search(term);
    // No layout: the browser puts this HTML into a div
    return PartialView("_ProductList", items);
}
```

A nested layout must pass sections through, or the outer layout never sees them:

```cshtml
@* Views/Shared/_AdminLayout.cshtml *@
@{ Layout = "~/Views/Shared/_Layout.cshtml"; }
<div class="admin-menu">...</div>
@RenderBody()
@section scripts {
    @RenderSection("scripts", required: false)
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| WebForms and MVC 1 and 2 | **Master pages** (`.master`) with `ContentPlaceHolder` controls do this job. | "Master pages were the WebForms version of layouts." |
| ASP.NET MVC 3 to 5 | Razor layouts with `RenderBody`, `RenderSection`, `IsSectionDefined`, `_ViewStart`. Partials with `Html.Partial` and `Html.RenderPartial`. Namespaces for views live in `Views/Web.config`. | "In MVC 5, `_ViewStart` set the layout and we used sections for page scripts." |
| ASP.NET Core 1.0 to 2.0 | Same layouts, sections and `_ViewStart`. `_ViewImports.cshtml` replaces `Views/Web.config` for namespaces and tag helpers. Async `Html.PartialAsync`. | "Core kept layouts. `_ViewImports` replaced the web.config in Views." |
| ASP.NET Core 2.1 to 10 and later | `<partial name="_ProductCard" model="p" />` tag helper. Sync `Html.Partial` gives an analyzer warning, because it can cause deadlocks. Razor Pages use the same layouts. | "In Core we use the partial tag helper or `PartialAsync`, never sync `Html.Partial`." |

## Interview questions

### Q1. What is a layout page? What does `RenderBody` do?

**Say this first:** A layout is the shared frame for many views: header, menu, footer, CSS and scripts. `RenderBody()` marks where each view's own content goes. A layout must call `RenderBody()` exactly once.

<details>
<summary>Deeper answer</summary>

A view picks its layout with `Layout = "~/Views/Shared/_Layout.cshtml";`, usually set for all views in `_ViewStart`. `Layout = null;` turns the layout off for one view, like a print page. A layout can have its own layout. This is called a **nested layout**, for example an admin layout inside the main layout. Layouts are the Razor version of WebForms master pages.

</details>

**Follow-ups:**
- How do you turn off the layout for one view?
- How do you pass the page title from a view to the layout? (`ViewBag.Title`)

**Avoid saying:** "A layout is a partial view." A layout wraps the view; a partial sits inside it.

### Q2. What is `_ViewStart.cshtml`?

**Say this first:** `_ViewStart.cshtml` holds code that runs before every full view in its folder and the folders below it. We use it mainly to set the default layout, so we do not repeat it in every view.

<details>
<summary>Deeper answer</summary>

MVC runs every `_ViewStart` from the `Views` folder down to the view's own folder, the outer one first. So `Views/Admin/_ViewStart.cshtml` can set a different layout for admin pages. A view can still change `Layout` itself, because the view runs after `_ViewStart`. Partial views do not run `_ViewStart`. In an area, the area's `Views` folder needs its own `_ViewStart`.

</details>

**Follow-ups:**
- Does `_ViewStart` run for partial views? (no)
- What is `_ViewImports` in Core?

**Avoid saying:** "`_ViewStart` is the first page users see." It is not a page. It is setup code for views.

### Q3. What are sections? What happens if a section is missing?

**Say this first:** A section is a named slot in the layout. The layout calls `@RenderSection("scripts", required: false)`, and a view fills it with `@section scripts { ... }`. If a section is required and a view does not define it, MVC throws an error.

<details>
<summary>Deeper answer</summary>

The most common use is page scripts. They must load after jQuery, which sits at the bottom of the layout. You can also check a section first:

```cshtml
@if (IsSectionDefined("sidebar")) {
    @RenderSection("sidebar")
} else {
    <p>Default sidebar</p>
}
```

The opposite error also exists. If a view defines a section that the layout never renders, MVC throws an error that says the section was defined but not rendered. Sections do not work inside partial views.

</details>

**Follow-ups:**
- How do you give a section default content? (`IsSectionDefined`)
- How do sections work with nested layouts? (the middle layout must render and pass them on)

**Avoid saying:** "You can define a section in a partial view." It will not be rendered.

### Q4. What is the difference between `Html.Partial` and `Html.RenderPartial`?

**Say this first:** `Html.Partial` returns the HTML as an `MvcHtmlString`, so you write `@Html.Partial(...)`. `Html.RenderPartial` writes straight to the response and returns nothing, so you call it inside `@{ }`. `RenderPartial` is slightly faster for big outputs.

<details>
<summary>Deeper answer</summary>

```cshtml
@Html.Partial("_ProductCard", p)
@{ Html.RenderPartial("_ProductCard", p); }
```

`Partial` builds the whole HTML string in memory first. `RenderPartial` streams it, so it uses less memory for large lists. The difference is small for most pages. A partial gets a copy of the parent's `ViewData`, and the model you pass becomes its model. If you pass no model, it gets the parent's model. `Html.Action` and `Html.RenderAction` follow the same pattern, but they run a child action.

</details>

**Follow-ups:**
- What happens if you pass `null` as the model? (the partial gets the parent's model, which can cause a type error)
- What are the Core versions? (`PartialAsync`, `RenderPartialAsync`, `<partial>`)

**Avoid saying:** "They are exactly the same." The return type and output path differ.

### Q5. When do you use a partial view, a child action or a layout?

**Say this first:** A layout is for the frame around every page. A partial view is for a reusable block when the parent already has the data. A child action is for a block that needs its own data, like a cart count in the header.

<details>
<summary>Deeper answer</summary>

- **Layout:** the same structure on many pages.
- **Partial view:** a product card, an address block, a table row. No controller code runs. Also good for AJAX answers with `return PartialView(...)`.
- **Child action:** `@Html.Action("CartSummary", "Nav")`. It runs its own controller code, so the parent controller does not load unrelated data.
- **Editor or display template:** a reusable look for a type, used by `EditorFor` and `DisplayFor`.

In ASP.NET Core, view components replace child actions.

</details>

**Follow-ups:**
- What is a view component?
- How do you load a partial view with AJAX?

**Avoid saying:** "Partial views can call the database themselves." They should get data from the caller.

### Q6. How do sections work with nested layouts?

**Say this first:** Sections only go one level up. If a view fills `scripts`, the middle layout must render it. To pass it to the main layout, the middle layout defines its own `scripts` section that calls `RenderSection("scripts", false)`.

<details>
<summary>Deeper answer</summary>

Without this, the page script never reaches the main layout. Or MVC throws an error, because the middle layout did not render a section the view defined. The `_AdminLayout` code above shows the pattern. Use `required: false` in the middle layout, so admin views without scripts still work.

</details>

**Follow-ups:**
- Why might page scripts run before jQuery? (the script is outside the section)
- Can a layout have many sections? (yes)

**Avoid saying:** "Sections go up through all layouts on their own."

### Q7. How do you return a partial view for an AJAX call?

**Say this first:** The action returns `PartialView("_ProductList", items)`. That gives HTML with no layout. The JavaScript puts it into a `div` on the page.

<details>
<summary>Deeper answer</summary>

```javascript
// jQuery, common in MVC 5 apps
$.get('/Products/Search', { term: $('#term').val() })
  .done(function (html) { $('#results').html(html); });
```

`Request.IsAjaxRequest()` tells you if the request came from jQuery AJAX. It checks the `X-Requested-With` header. So one action can return a full view or a partial. For larger single-page apps, teams moved to JSON APIs and Angular instead of HTML partials.

</details>

**Follow-ups:**
- What does `IsAjaxRequest` check?
- When would you return JSON instead of HTML?

**Avoid saying:** "Use `View()` for AJAX." That sends the full layout again.

## Mistakes in real projects

1. **Page scripts outside the `scripts` section.** They run before jQuery loads and fail. Fix: put them in `@section scripts { }`.
2. **Nested layout that drops sections.** Page scripts on admin pages vanish. Fix: re-define the section in the middle layout and call `RenderSection` inside it.
3. **Returning `View()` for AJAX.** The layout is added again inside the page. Fix: return `PartialView()`.
4. **Partial views that call services or the database.** They are hard to test and hide slow queries. Fix: pass the data as the model, or use a child action.
5. **Passing a `null` model to a partial.** The partial gets the parent's model and throws a type error. Fix: pass an empty object or check for `null` first.

## Compare with

| | Layout | Partial view | Child action |
| --- | --- | --- | --- |
| Purpose | Frame around a page | Reusable piece inside a page | Piece that needs its own data |
| Runs controller code | No | No | Yes |
| Used with | `Layout`, `RenderBody` | `Html.Partial` | `Html.Action` |
| Gets `_ViewStart` | It is set by it | No | No |
| ASP.NET Core version | Same | Same, plus `<partial>` | View component |

## Where I used this

- How many layouts did your MVC 5 app have? Was there a separate admin or print layout?
- Which sections did your layout define? Think of scripts and styles.
- Name a partial view you reused on many pages.
- Did you load partial views with AJAX? What did the page do with the HTML?

## Remember this

- Layout = shared frame. `RenderBody()` once. `RenderSection("x", required: false)` for slots.
- `_ViewStart` runs before every full view, outer folder first. Partials skip it.
- `Html.Partial` returns HTML; `Html.RenderPartial` writes directly and is a bit faster.
- Partial view = no logic. Child action = own logic. Core uses view components.
- Nested layouts must pass sections up by calling `RenderSection` inside a section.
