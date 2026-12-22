# Razor syntax and HTML helpers

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A page must show an order list from the database. You need HTML for the layout and C# for the loop and the values. In old WebForms views, you wrote `<% foreach ... %>` blocks everywhere. The page was hard to read.

Forms are worse. Every input needs the right `name`, the current value, and the error message. Typing these by hand leads to typos, and then model binding fails silently. **Razor** and **HTML helpers** solve both problems.

## The idea in plain words

Think of a printed bank form with blank boxes. The text and lines are fixed. A clerk fills only the boxes with your name and account number.

- The fixed printed part is the HTML.
- The boxes are the `@` expressions where C# values go.
- The **HTML helpers** are rubber stamps. Each stamp prints a whole box with its label, in the right format, every time.

**Razor** is the view engine that mixes C# into HTML using the `@` sign. A view engine is the part of MVC that turns a view file into HTML. **HTML helpers** are methods like `Html.TextBoxFor` that write correct HTML for you.

## How it works

1. **The view file.** A Razor view is a `.cshtml` file, for example `Views/Orders/Index.cshtml`.
2. **Compile.** The first time the view is used, ASP.NET turns it into a C# class and compiles it. Later requests reuse the compiled class.
3. **Run.** The class writes HTML text and C# values, in order, to the response.
4. **Encode.** Every value written with `@` is **HTML-encoded**. So `<script>` becomes `&lt;script&gt;` and cannot run. This protects against XSS. XSS (cross-site scripting) is an attack where a user's text runs as code in another user's browser.
5. **Helpers.** `@Html.TextBoxFor(m => m.Email)` reads the property name from the lambda. It writes `<input name="Email" id="Email" value="...">` with validation attributes.

Razor syntax at a glance:

| You write | Meaning |
| --- | --- |
| `@Model.Name` | Write a value (encoded) |
| `@(Model.Price * 2)` | Explicit expression, for anything with spaces or operators |
| `@{ var total = 0; }` | Code block, runs C# and writes nothing |
| `@if (...) { }`, `@foreach (...) { }` | C# control flow with HTML inside |
| `@: text` or `<text>...</text>` | Plain text inside a code block |
| `@* comment *@` | Razor comment, never sent to the browser |
| `@@` | A literal `@` sign |
| `@Html.Raw(html)` | Write without encoding. Only for trusted HTML. |
| `@model`, `@using` | Set the model type, add a namespace |

## Code you would write at work

A list page (ASP.NET MVC 5, Razor 3, .NET Framework 4.x):

```cshtml
@model IEnumerable<Shop.Web.Models.OrderRowViewModel>
@{
    ViewBag.Title = "My orders";
    var total = Model.Sum(o => o.Amount); // plain C#, nothing is printed
}
<h2>@ViewBag.Title (@Model.Count())</h2>

@if (!Model.Any())
{
    <p>No orders yet.</p>
}
else
{
    foreach (var order in Model)   @* no @ needed: we are already in code *@
    {
        <div class="order">
            @order.Number: @order.Amount.ToString("C")
            @if (order.IsLate) { <text>(late)</text> }
        </div>
    }
}
<p>Total: @(total * 1.18m) incl. GST</p>
<p>Mail us at support@shop.com</p>  @* Razor knows this is an email, not code *@
```

A form with strongly typed helpers:

```cshtml
@model Shop.Web.Models.RegisterViewModel

@using (Html.BeginForm("Register", "Account", FormMethod.Post))
{
    @Html.AntiForgeryToken()               @* stops CSRF; pair with [ValidateAntiForgeryToken] *@
    @Html.ValidationSummary(true)          @* true: show only model-level errors here *@

    @Html.LabelFor(m => m.Email)
    @Html.TextBoxFor(m => m.Email, new { @class = "form-control" }) @* @class: class is a C# keyword *@
    @Html.ValidationMessageFor(m => m.Email)

    @Html.DropDownListFor(m => m.CityId, new SelectList(Model.Cities, "Id", "Name"), "-- Select --")
    @Html.CheckBoxFor(m => m.AcceptTerms)
    <button type="submit">Register</button>
}
```

A custom HTML helper as an extension method:

```csharp
public static class StatusBadgeExtensions
{
    public static MvcHtmlString StatusBadge(this HtmlHelper html, string status)
    {
        var tag = new TagBuilder("span");
        tag.AddCssClass("badge badge-" + status.ToLowerInvariant());
        tag.SetInnerText(status); // SetInnerText encodes, so it is safe
        return MvcHtmlString.Create(tag.ToString()); // MvcHtmlString is not encoded again
    }
}
// In the view: @Html.StatusBadge(order.Status)
// Add the namespace in Views/Web.config so every view can see it.
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET MVC 1 and 2 | WebForms view engine only: `.aspx` views with `<% %>` and `<%: %>` tags. | "Before Razor, MVC views used aspx syntax." |
| ASP.NET MVC 3 | Razor arrives, with `.cshtml` and `@`. `@helper` for inline helpers. | "Razor came with MVC 3 and became the default." |
| ASP.NET MVC 4 and 5 (Razor 2 and 3) | `~/` in `src` and `href` is resolved for you. Attributes with a `null` value are left out. `@helper` still works. | "Our MVC 5 views used Razor 3 and strongly typed helpers like TextBoxFor." |
| ASP.NET Core 1.0 to 2.x | **Tag helpers** like `<input asp-for="Email" />`. `@helper` is removed. `_ViewImports.cshtml` replaces the namespaces in `Views/Web.config`. Razor Pages arrive in Core 2.0. | "In Core we moved from HTML helpers to tag helpers. HTML helpers still work." |
| ASP.NET Core 3.0 to 10 and later | Local functions in `@{ }` can hold markup, which replaces `@helper`. Blazor uses Razor components (`.razor` files). Runtime compilation is optional, from a NuGet package. | "Same Razor syntax. New apps use tag helpers, Razor Pages or Blazor." |

## Interview questions

### Q1. What is Razor? How is it different from the WebForms (ASPX) view engine?

**Say this first:** Razor is the view engine for MVC views. It mixes C# into HTML with the `@` sign. It is shorter and cleaner than ASPX syntax, and it HTML-encodes values by default.

<details>
<summary>Deeper answer</summary>

In ASPX views you wrote `<%: Model.Name %>`. In Razor you write `@Model.Name`. Razor works out where the C# ends by itself, so you do not need closing tags. It has no server controls, no ViewState and no page life cycle events. Razor views are `.cshtml` for C# and `.vbhtml` for VB. Both view engines can run in one MVC 5 app. Many teams remove the WebForms engine so MVC does not look for `.aspx` files:

```csharp
ViewEngines.Engines.Clear();
ViewEngines.Engines.Add(new RazorViewEngine()); // in Application_Start
```

</details>

**Follow-ups:**
- Is Razor compiled? (yes, into a class, on first use)
- What is the difference between `<%= %>` and `<%: %>`? (the second encodes)

**Avoid saying:** "Razor is a language." It is a syntax and a view engine. The language is still C#.

### Q2. How does Razor protect against XSS? When do you use `Html.Raw`?

**Say this first:** Everything written with `@` is HTML-encoded. So user text like `<script>` shows as text and does not run. `Html.Raw` turns encoding off, so we use it only for HTML we trust, like content from our own editor that we cleaned.

<details>
<summary>Deeper answer</summary>

Values of type `IHtmlString`, such as `MvcHtmlString`, are not encoded again. That is why HTML helpers return `MvcHtmlString`: their output is already safe HTML. Encoding for HTML is not enough inside JavaScript. To put a value into a script block, serialize it to JSON first, for example with `Json.Encode` in MVC 5. When you must show user HTML, clean it first with an HTML sanitizer library. Never pass raw user input to `Html.Raw`.

</details>

**Follow-ups:**
- What is `[AllowHtml]`?
- What is request validation in ASP.NET?

**Avoid saying:** "Razor does not need any XSS care." `Html.Raw` and JavaScript blocks still need care.

### Q3. What is the difference between `@{ }`, `@( )`, `@:` and `<text>`?

**Say this first:** `@{ }` is a code block that runs C# and prints nothing. `@( )` prints the result of an expression. `@:` and `<text>` print plain text when you are inside a code block.

<details>
<summary>Deeper answer</summary>

Inside a code block, Razor treats a line as C# unless it starts with an HTML tag. So `@if (late) { @:Late order }` prints "Late order". `<text>` does the same for many lines, and the `<text>` tag itself is not sent to the browser. `@( )` is needed when the expression has spaces or operators. `@order.Price * 2` prints the price followed by the text " * 2". `@(order.Price * 2)` prints the doubled price.

</details>

**Follow-ups:**
- How do you print an `@` sign? (`@@`)
- What is the difference between `@* *@` and `<!-- -->`? (the first never reaches the browser)

**Avoid saying:** "`@{ }` prints the values inside it." It only runs code.

### Q4. What is the difference between `Html.TextBox` and `Html.TextBoxFor`?

**Say this first:** `TextBox("Email")` takes the field name as a string. `TextBoxFor(m => m.Email)` takes a lambda, so it is **strongly typed**. The compiler checks the property name, and renaming the property updates the view too.

<details>
<summary>Deeper answer</summary>

Both write the same HTML. With the string version, a typo like `"Emial"` compiles fine. Then model binding gets no value and nobody notices. The `For` helpers also read data annotations on the property. `LabelFor` uses `[Display(Name = "...")]`. `TextBoxFor` adds `data-val-*` attributes for client-side validation. Nested properties get the right name too: `m => m.Address.City` gives `name="Address.City"`.

</details>

**Follow-ups:**
- What does `@model` do? (sets the view's model type, so `m` is typed)
- How do you add a CSS class? (`new { @class = "x" }`, because `class` is a C# keyword)

**Avoid saying:** "TextBoxFor is faster." The point is type safety, not speed.

### Q5. What is the difference between `EditorFor`, `DisplayFor` and `TextBoxFor`?

**Say this first:** `TextBoxFor` always writes a text box. `EditorFor` picks an input that fits the type, like a checkbox for `bool`. `DisplayFor` writes the value for reading only. Both use templates that we can override.

<details>
<summary>Deeper answer</summary>

`EditorFor` looks for a template named after the type in `Views/Shared/EditorTemplates`. For example, `DateTime.cshtml` could show a date picker for every date in the app. `DisplayFor` uses `Views/Shared/DisplayTemplates`. You can pick a template by name with `[UIHint("Money")]` on the property. `[DataType(DataType.Password)]` makes `EditorFor` write a password input. Use `EditorFor` when you want one look for a type across the whole app.

</details>

**Follow-ups:**
- Where do editor templates live?
- How do you pass HTML attributes to `EditorFor` in MVC 5.1 and later? (`new { htmlAttributes = new { @class = "x" } }`)

**Avoid saying:** "EditorFor and TextBoxFor are the same."

### Q6. Why does `CheckBoxFor` write a hidden input too?

**Say this first:** Browsers do not send unchecked checkboxes at all. So MVC adds a hidden input with value `false` and the same name. When the box is checked, the form sends `true,false`, and the model binder reads it as `true`.

<details>
<summary>Deeper answer</summary>

Without the hidden input, an unchecked box sends nothing. Then the property would keep its old value, and the user could never set it to `false`. The hidden field makes sure a value always arrives. If you write a checkbox by hand with plain HTML, you must handle this yourself.

</details>

**Follow-ups:**
- How do you bind a list of checkboxes?
- What does a `bool?` property do with a checkbox?

**Avoid saying:** "It is a bug in MVC." It is on purpose.

### Q7. How do you create a custom HTML helper?

**Say this first:** Write a static extension method on `HtmlHelper` that returns `MvcHtmlString`. Build the tag with `TagBuilder` so values are encoded. Then add its namespace in `Views/Web.config` so all views can use it.

<details>
<summary>Deeper answer</summary>

There are three ways in MVC 5:

1. **Extension method** on `HtmlHelper` or `HtmlHelper<TModel>`, like `StatusBadge` above. Best for reuse and unit tests.
2. **`@helper` block** inside a view, or in a `.cshtml` file in `App_Code` to share it. Quick, but only MVC 5 and older have it.
3. **Strongly typed helper** with `Expression<Func<TModel, TValue>>`, like the built-in `For` helpers. Use `ModelMetadata.FromLambdaExpression` to read the name and value.

Return `MvcHtmlString`, not `string`. A plain string would be encoded again, and the user would see the tags as text.

</details>

**Follow-ups:**
- What replaced `@helper` in ASP.NET Core? (local functions with markup, tag helpers, view components)
- What is `TagBuilder`?

**Avoid saying:** "Return a string with the HTML." Razor would encode it.

### Q8. What is the difference between HTML helpers and tag helpers?

**Say this first:** HTML helpers are C# method calls in the view, like `@Html.TextBoxFor(m => m.Email)`. Tag helpers, from ASP.NET Core, look like normal HTML attributes, like `<input asp-for="Email" />`. Tag helpers are easier for front-end developers to read. Both write the same kind of HTML.

<details>
<summary>Deeper answer</summary>

MVC 5 has only HTML helpers. ASP.NET Core supports both, but new code usually uses tag helpers. You turn them on in `_ViewImports.cshtml` with `@addTagHelper *, Microsoft.AspNetCore.Mvc.TagHelpers`. Examples: `asp-action`, `asp-controller`, `asp-route-id`, `asp-validation-for`, `asp-append-version`. Tag helpers also work well with editor tools, since the markup stays valid HTML.

</details>

**Follow-ups:**
- How do you write a custom tag helper? (derive from `TagHelper`, override `Process`)
- Can you use both in one view? (yes)

**Avoid saying:** "Tag helpers run in the browser." Both run on the server.

## Mistakes in real projects

1. **`Html.Raw` on user input.** This opens an XSS hole. Fix: encode by default, and clean any HTML with a sanitizer first.
2. **String-based helpers like `TextBox("Emial")`.** Typos compile, and binding fails silently. Fix: use `TextBoxFor` and other `For` helpers.
3. **Business logic in views.** Big `@{ }` blocks with database calls or rules. Fix: do the work in the controller or a service, and give the view a ready view model.
4. **Custom helper that returns `string`.** The user sees `<span>` as text on the page. Fix: return `MvcHtmlString`.
5. **Writing a C# value into a script block with `@`.** HTML encoding can break the JavaScript or still allow injection. Fix: use `@Html.Raw(Json.Encode(value))` for trusted data, or a `data-` attribute.

## Compare with

| | HTML helper (MVC 5 and Core) | Tag helper (Core only) |
| --- | --- | --- |
| Looks like | `@Html.TextBoxFor(m => m.Email)` | `<input asp-for="Email" />` |
| Written in | C# method call | HTML attribute |
| Type checking | Lambda, checked by compiler | `asp-for` is checked too |
| Custom one | Extension method on `HtmlHelper` | Class that derives from `TagHelper` |

## Where I used this

- Which HTML helpers did you use most in your MVC 5 forms?
- Did you build a custom helper or an editor template? What did it do?
- Did you ever find an XSS bug from `Html.Raw`? How did you fix it?
- If you moved views to Core, did you change helpers to tag helpers?

## Remember this

- `@` writes an encoded value. `@{ }` runs code. `@( )` for expressions. `@:` or `<text>` for plain text in code.
- `Html.Raw` turns off encoding. Never use it on user input.
- Use the `For` helpers (`TextBoxFor`, `LabelFor`) for type safety and validation attributes.
- Custom helper: extension method on `HtmlHelper`, returns `MvcHtmlString`, built with `TagBuilder`.
- Razor came in MVC 3. Core adds tag helpers and drops `@helper`.
