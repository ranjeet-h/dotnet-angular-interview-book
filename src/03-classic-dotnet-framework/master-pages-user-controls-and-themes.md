# Master pages, user controls and themes

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An HR portal has 80 pages. Every page needs the same header, menu, footer and logo. If each page has its own copy, a menu change means editing 80 files, and someone always misses one.

The same address block (line 1, city, state, PIN code) appears on the employee form, the vendor form and the branch form. And the client wants a blue look for one company and a green look for another. WebForms solves these three needs with **master pages**, **user controls** and **themes**.

## The idea in plain words

Think of a printed wedding card. The printer keeps one design with the border, the family names and the blank space for the event details. For each event, only the middle part changes.

- The fixed card design is the **master page**. The blank space is a **ContentPlaceHolder**.
- The event details for one function are the **content page**.
- A small block you stick on many cards, like the RSVP block, is a **user control**.
- Printing the same cards in red or golden ink is a **theme**.

A **master page** (`.master`) is a template for the shared layout of many pages. A **user control** (`.ascx`) is a reusable piece of a page, with its own markup and code. A **theme** is a folder of skins, CSS and images that sets the look of controls across the site.

## How it works

**Master pages:**

1. The `.master` file starts with `<%@ Master %>` and holds the shared HTML.
2. It has one or more `<asp:ContentPlaceHolder ID="...">` controls where pages put their own content.
3. A content page sets `MasterPageFile="~/Site.master"` in its `@Page` directive.
4. The content page holds only `<asp:Content ContentPlaceHolderID="...">` blocks at the top level.
5. At run time, ASP.NET merges them. The master page becomes a child control of the page, and the content goes into the placeholders.
6. If a page gives no content for a placeholder, the placeholder's own default content shows.

Master pages can be **nested**. A child master page sets `MasterPageFile` on its own `@Master` directive. For example, `Admin.master` uses `Site.master` and adds an admin side menu.

**User controls:**

1. The `.ascx` file starts with `<%@ Control %>`. Its class derives from `UserControl`.
2. A page registers it with `<%@ Register %>`, or the site registers it once in web.config.
3. You place it like any control, for example `<uc:Address ID="addrHome" runat="server" />`.
4. You can also load it from code with `LoadControl("~/Controls/Address.ascx")`.
5. It exposes public properties and events, so pages can use it like a black box.

**Themes:**

1. Create `App_Themes/Blue/` with `.skin` files, CSS files and images.
2. A **skin** sets default properties for a control type, like the colors of every `GridView`.
3. A skin without `SkinID` is the **default skin**. It applies to every control of that type. A skin with `SkinID` applies only to controls that ask for it.
4. Apply the theme with `Theme="Blue"` on the page, in web.config, or from code in `PreInit`.
5. ASP.NET adds the theme's CSS files to the page head for you. This needs `<head runat="server">`.

```mermaid
flowchart TD
    M[Site.master: header, menu, footer] --> P1[ContentPlaceHolder MainContent]
    C[Employee.aspx: asp:Content for MainContent] --> P1
    C --> U[Address.ascx user control]
    T[App_Themes/Blue: skins and CSS] -.styles.-> C
    P1 --> H[One merged HTML page sent to the browser]
```

## Code you would write at work

A master page (ASP.NET WebForms, .NET Framework 4.x):

```aspx
<%@ Master Language="C#" AutoEventWireup="true" CodeBehind="Site.master.cs" Inherits="Hr.SiteMaster" %>
<!DOCTYPE html>
<html>
<head runat="server">
    <title>HR Portal</title>
</head>
<body>
    <form runat="server">
        <header><asp:Label ID="lblUser" runat="server" /></header>
        <asp:ContentPlaceHolder ID="MainContent" runat="server">
            <p>Default content, shown when a page fills nothing here.</p>
        </asp:ContentPlaceHolder>
        <footer>&copy; Contoso</footer>
    </form>
</body>
</html>
```

A content page with a strongly typed master:

```aspx
<%@ Page Title="Employee" Language="C#" MasterPageFile="~/Site.master"
    CodeBehind="Employee.aspx.cs" Inherits="Hr.EmployeePage" %>
<%@ MasterType VirtualPath="~/Site.master" %>
<%@ Register Src="~/Controls/Address.ascx" TagPrefix="uc" TagName="Address" %>

<asp:Content ContentPlaceHolderID="MainContent" runat="server">
    <asp:TextBox ID="txtName" runat="server" />
    <uc:Address ID="addrHome" runat="server" Heading="Home address" />
</asp:Content>
```

```csharp
// Employee.aspx.cs
protected void Page_Load(object sender, EventArgs e)
{
    // @MasterType makes Master typed as SiteMaster, so no cast or FindControl
    Master.SetPageHeading("Edit employee");
}

// Site.master.cs: a public method instead of letting pages poke at its controls
public void SetPageHeading(string text) { Page.Title = text; }
```

A user control with a property and an event:

```csharp
// Controls/Address.ascx.cs
public partial class Address : UserControl
{
    public string Heading { get; set; }                        // set from page markup
    public string PinCode { get { return txtPin.Text.Trim(); } }

    public event EventHandler PinCodeChanged;                  // page decides what to do

    protected void txtPin_TextChanged(object sender, EventArgs e)
    {
        PinCodeChanged?.Invoke(this, EventArgs.Empty);
    }
}
```

A skin file, `App_Themes/Blue/Controls.skin`:

```aspx
<%-- Default skin: every GridView on themed pages gets these --%>
<asp:GridView runat="server" CssClass="grid" HeaderStyle-BackColor="#1F4E79" />

<%-- Named skin: only buttons with SkinID="Danger" --%>
<asp:Button runat="server" SkinID="Danger" CssClass="btn btn-danger" />
```

Turn the theme on for the whole site in web.config:

```xml
<system.web>
  <pages theme="Blue" masterPageFile="~/Site.master" />
</system.web>
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET 1.x | No master pages or themes. User controls existed. Teams used header and footer user controls on every page. | "Before 2.0, the shared layout was copy-pasted user controls." |
| ASP.NET 2.0 to 3.5 | Master pages, nested masters (designer support came in Visual Studio 2008), themes and skins. | "Master pages and themes came in ASP.NET 2.0." |
| ASP.NET 4.0 to 4.8.x | Same features. `ClientIDMode="Static"` stops long IDs like `ctl00_MainContent_txtName`. Visual Studio 2013 and later templates use Bootstrap CSS. | "In 4.x, most teams used CSS and Bootstrap instead of skins." |
| MVC 5 | `_Layout.cshtml` with `@RenderBody()` and `@RenderSection()`; partial views and child actions instead of user controls. See [layouts, sections and partial views](layouts-sections-partial-views-and-viewstart.md). | "In MVC, the layout is the master page and partial views are the user controls." |
| ASP.NET Core 1.0 to 10 and later | Layouts, partial views, **view components** and **tag helpers**. Blazor and Angular use components. No themes; CSS handles the look. | "Today, components in Angular or Blazor replace user controls, and CSS variables replace themes." |

## Interview questions

### Q1. What is a master page, and how does it work with a content page?

**Say this first:** A master page is a template that holds the shared layout, like the header and menu. It has `ContentPlaceHolder` controls. A content page points to it with `MasterPageFile` and fills the placeholders with `asp:Content` blocks. At run time, ASP.NET merges them into one page.

<details>
<summary>Deeper answer</summary>

The master page is not a page by itself. A user cannot browse to a `.master` file. The class `MasterPage` derives from `UserControl`, and at run time it becomes a child control of the content page. So the content page is in charge. The URL in the browser is always the content page.

You can set the master page in three places: the `@Page` directive, the `<pages masterPageFile>` setting in web.config, or in code in `PreInit`.

</details>

**Follow-ups:**
- Can a user open a `.master` file in the browser? (No, IIS blocks it)
- What happens if a content page has HTML outside `asp:Content`? (a parse error)

**Avoid saying:** "The master page loads first and then calls the content page." The content page owns the request, and the master is its child.

### Q2. How do you access a master page's controls or properties from a content page?

**Say this first:** The best way is `<%@ MasterType VirtualPath="~/Site.master" %>`. Then the `Master` property is strongly typed, and you call public properties or methods on it. The other way is `Master.FindControl("lblUser")` with a cast, which breaks when someone renames the control.

<details>
<summary>Deeper answer</summary>

`FindControl` searches only one naming container. So it finds controls placed directly in the master. To find a control inside a content page from the master, you must first find the `ContentPlaceHolder`, then call `FindControl` on it.

Public methods on the master, like `SetPageHeading`, keep pages decoupled from the master's HTML.

</details>

**Follow-ups:**
- What is a naming container?
- How do you access the content page from the master page? (`Page` property, with a cast)

**Avoid saying:** "Use a static variable on the master page." All users would share it.

### Q3. What is the event order between a master page and a content page?

**Say this first:** For `Init`, the master page runs before the content page. For `Load`, the content page runs first, then the master page. That is because the master page is a child control, and `Init` goes from children up while `Load` goes from the page down.

<details>
<summary>Deeper answer</summary>

The common order is: content `PreInit`, master's controls `Init`, content controls `Init`, master `Init`, content `Init`, content `Load`, master `Load`, then the controls' `Load`. The master page has no `PreInit`. That is why only the content page can change the master page, in its `PreInit`.

</details>

**Follow-ups:**
- Where do you change the master page from code?
- What are nested master pages?

**Avoid saying:** "The master page runs all its events first."

### Q4. What is the difference between a user control and a custom control?

**Say this first:** A user control is an `.ascx` file with markup and code-behind, made for one application. It is easy to build. A custom control is a class compiled into a DLL, with no markup file. It is harder to build, but you can share it across many applications and put it in the Visual Studio toolbox.

<details>
<summary>Deeper answer</summary>

| | User control (`.ascx`) | Custom control (DLL) |
| --- | --- | --- |
| How you build it | Drag controls in a designer, plus code-behind | Write a class that derives from `WebControl` or `CompositeControl` |
| Reuse | One web project (copy the files to share) | Any project, through the DLL |
| Toolbox | No | Yes |
| HTML control | Through the markup | Through `Render` or child controls |
| Register | `<%@ Register Src="..." %>` | `<%@ Register Assembly="..." Namespace="..." %>` |

Use a user control for an address block in your app. Use a custom control for a date picker that five teams share.

</details>

**Follow-ups:**
- What is a composite control?
- How do you load a user control from code?

**Avoid saying:** "A user control is a control the user creates at run time."

### Q5. How does a user control talk to its parent page?

**Say this first:** The control exposes public properties for data and raises events for actions. The page sets the properties and handles the events. The control should not reach into the page with `Page.FindControl`, because that ties it to one page.

<details>
<summary>Deeper answer</summary>

In the page markup: `<uc:Address ID="addrHome" runat="server" OnPinCodeChanged="addrHome_PinCodeChanged" />`. ASP.NET wires `On` plus the event name to your handler. For more data, define a custom `EventArgs` class, like `PinCodeChangedEventArgs` with a `PinCode` property.

This is the same idea as `@Input()` and `@Output()` in Angular components.

</details>

**Follow-ups:**
- How do you register a user control for the whole site? (`<pages><controls>` in web.config)
- How do you keep values of a dynamically loaded user control across postbacks? (load it in `Init`, every request, with the same ID)

**Avoid saying:** "The user control reads the page's text boxes directly."

### Q6. What are themes and skins? What is the difference between Theme and StyleSheetTheme?

**Say this first:** A theme is a folder under `App_Themes` with skin files, CSS and images. A skin sets default property values for a control type. With `Theme`, the skin wins over properties set on the page. With `StyleSheetTheme`, the page's own properties win, like normal CSS.

<details>
<summary>Deeper answer</summary>

- **Theme:** applied after the control's own properties. So a skin's `BackColor` replaces the `BackColor` in the page markup.
- **StyleSheetTheme:** applied before the control's properties. So the page markup can override it.
- **Default skin:** no `SkinID`, applies to every control of that type.
- **Named skin:** has a `SkinID`, applies only to controls with that `SkinID`.
- `EnableTheming="false"` on a control or page turns themes off for it.

You set `Theme` in code only in `PreInit`. For `StyleSheetTheme`, you override the page's `StyleSheetTheme` property.

</details>

**Follow-ups:**
- Can a skin set the `Text` property of a TextBox? (No, only theme-able properties)
- Why do many teams use only CSS instead of skins?

**Avoid saying:** "Themes are just CSS files." Skins set server control properties, which CSS cannot.

### Q7. How would you move master pages and user controls to MVC or Angular?

**Say this first:** The master page becomes `_Layout.cshtml` in MVC, or the shell component with a `router-outlet` in Angular. User controls become partial views or view components in MVC, and components in Angular. Themes become CSS, often with CSS variables for each client's colors.

<details>
<summary>Deeper answer</summary>

Map each piece:

- `ContentPlaceHolder` maps to `@RenderBody()` and `@RenderSection()`.
- A user control's public properties map to a view model in MVC, or `@Input()` in Angular.
- Its events map to a form post in MVC, or `@Output()` with `EventEmitter` in Angular.
- Code in the master's `Page_Load`, like loading the menu, maps to a child action or view component in MVC, or a service in Angular.

Move one page at a time. The old and new apps can share the look with the same CSS file.

</details>

**Follow-ups:**
- What is a view component in ASP.NET Core?
- How do you show a different look per client in Angular?

**Avoid saying:** "MVC has no way to share a layout."

## Mistakes in real projects

1. **Content pages using `FindControl` on the master.** Renaming a label breaks pages at run time. Fix: `@MasterType` and public members on the master.
2. **JavaScript using `getElementById("txtName")`.** The real HTML ID is `MainContent_txtName` or `ctl00_...`. Fix: use `<%= txtName.ClientID %>`, or `ClientIDMode="Static"` in .NET 4.0 and later.
3. **Heavy database calls in the master page `Page_Load`.** Every page pays for them, on every postback. Fix: cache the menu, and wrap one-time work in `if (!IsPostBack)`.
4. **User controls that know their parent page.** The control cannot be reused. Fix: public properties in, events out.
5. **Setting `Theme` or `MasterPageFile` in `Page_Load`.** It throws an exception. Fix: set them in `PreInit`.

## Compare with

| | WebForms | MVC 5 and ASP.NET Core | Angular |
| --- | --- | --- | --- |
| Shared layout | Master page | `_Layout.cshtml` | App shell component with `router-outlet` |
| Slot for page content | `ContentPlaceHolder` | `@RenderBody()`, sections | `router-outlet`, `ng-content` |
| Reusable piece | User control (`.ascx`) | Partial view, view component | Component |
| Shared library piece | Custom control (DLL) | Tag helper, Razor class library | Angular library |
| Look and feel | Themes and skins | CSS | CSS, Angular Material themes |

## Where I used this

- How many master pages did your WebForms app have? Were they nested?
- Which user control did you build that was used on many pages? What properties and events did it expose?
- Did your app use themes or only CSS? Did any client need its own look?
- If you moved pages to MVC or Angular, how did you rebuild the layout and the user controls?

## Remember this

- Master page = shared template with `ContentPlaceHolder`; content pages fill it with `asp:Content`.
- `@MasterType` gives a typed `Master`. Change master or theme only in `PreInit`.
- `Init`: master before content. `Load`: content before master.
- User control (`.ascx`, one app) vs custom control (DLL, many apps, toolbox).
- `Theme` overrides page properties; `StyleSheetTheme` lets the page win.
