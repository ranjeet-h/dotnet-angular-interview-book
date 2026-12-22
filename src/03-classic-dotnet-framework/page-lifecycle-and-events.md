# Page lifecycle and events

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A developer fills a dropdown in `Page_Load`. When the user picks a city and clicks Save, the code reads the selected value. But it always gets the first city. The dropdown was filled again on the postback, and that wiped out the user's choice.

Another developer adds a TextBox from code in `Page_Load` on some requests only. On the next postback, the typed text is lost and the click event never fires. Both bugs come from not knowing the **page lifecycle**: the fixed order of steps a WebForms page runs on every request. Interviewers ask about it in almost every WebForms round.

## The idea in plain words

Think of a dabbawala's day. Every day the steps are the same, in the same order. Collect the tiffins. Sort them at the station. Load them on the train. Deliver them. Collect the empty boxes. If you try to deliver before sorting, the tiffin goes to the wrong office.

A WebForms page is the same. On every request, ASP.NET creates the page object and builds its controls. It loads old values, runs your events and makes the HTML. Then it throws the page object away. Your code must run at the right step.

The **page lifecycle** is the ordered list of stages and events that an `.aspx` page goes through for each request. A **postback** is when the page's form posts back to the same page, for example when the user clicks a button.

## How it works

The big stages, in order. Many Indian interviewers use the memory word **SILVER**: Start, Init, Load, Validate, Event handling, Render.

1. **Start.** ASP.NET sets `Request`, `Response` and `IsPostBack`. `IsPostBack` is true when the form posted back to the same page.
2. **Initialization.** Each control gets its `UniqueID` and the theme is applied. ViewState is not loaded yet.
3. **Load.** On a postback, ASP.NET loads ViewState and posted form values into controls. Then `Page_Load` runs.
4. **Validation.** If the clicked button has `CausesValidation="true"`, ASP.NET calls `Page.Validate()`. Then `Page.IsValid` is set.
5. **Postback event handling.** Change events like `TextChanged` and `SelectedIndexChanged` run first. Then the event of the control that caused the postback, like `Button_Click`, runs.
6. **Rendering.** ASP.NET saves ViewState into a hidden field. Then each control writes its HTML to the response.
7. **Unload.** The HTML is already sent. ASP.NET cleans up, and the page object is thrown away.

The page events you can handle, in order:

| Event | What is ready | Use it to |
| --- | --- | --- |
| `PreInit` | `IsPostBack` is set. Markup controls exist, but their values are not loaded. No theme or master page yet. | Set `MasterPageFile` or `Theme` from code. Create dynamic controls. |
| `Init` | Every control is created and its `Init` has run. ViewState is not loaded. | Create dynamic controls. Wire up event handlers. |
| `InitComplete` | ViewState tracking is on. | Rarely used. Changes made after this are saved in ViewState. |
| `PreLoad` | ViewState and post data are loaded. | Work that must run before `Page_Load`. |
| `Load` | Controls hold the user's values. | Main page code. Fill lists only when `!IsPostBack`. |
| Control events | `Page.IsValid` is set, if validation ran. | Button clicks, `TextChanged`, `SelectedIndexChanged`. |
| `LoadComplete` | All control events have run. | Work that needs the results of control events. |
| `PreRender` | All controls are created. | Last changes to controls before HTML is made. |
| `PreRenderComplete` | Every `PreRender` has run. Controls with `DataSourceID` have bound their data. Async page tasks have finished. | Work that needs bound data. |
| `SaveStateComplete` | ViewState is saved. | Changes here are not saved in ViewState. |
| `Render` | This is a method, not an event. | Override it to write custom HTML. |
| `Unload` | Response is sent. | Close files and connections. Do not touch `Response` here. |

**Parent and child order.** For `Init` and `Unload`, child controls run first, then the page. For `Load` and `PreRender`, the page runs first, then its child controls.

```mermaid
flowchart TD
    A[PreInit] --> B[Init]
    B --> C[InitComplete]
    C --> D[Load ViewState and post data, on postback only]
    D --> E[PreLoad]
    E --> F[Load: Page_Load]
    F --> G[Validation, if the button causes it]
    G --> H[Change events, then Click event]
    H --> I[LoadComplete]
    I --> J[PreRender]
    J --> K[Save ViewState: SaveStateComplete]
    K --> L[Render HTML]
    L --> M[Unload]
```

**AutoEventWireup.** With `AutoEventWireup="true"` in the `@Page` directive, ASP.NET finds methods by name, like `Page_Load` and `Page_Init`, and wires them up. This is the default for C# pages.

## Code you would write at work

Fill lists on the first load only (ASP.NET WebForms, .NET Framework 4.x):

```csharp
public partial class EditEmployee : System.Web.UI.Page
{
    protected void Page_Load(object sender, EventArgs e)
    {
        if (!IsPostBack)
        {
            // First visit only. On postback, ViewState keeps the list and the user's choice.
            ddlCity.DataSource = CityRepository.GetAll();
            ddlCity.DataTextField = "Name";
            ddlCity.DataValueField = "Id";
            ddlCity.DataBind();
        }
    }

    protected void btnSave_Click(object sender, EventArgs e)
    {
        if (!Page.IsValid) return; // server check; never trust only client-side validation
        EmployeeService.UpdateCity(EmployeeId, int.Parse(ddlCity.SelectedValue));
    }
}
```

Create dynamic controls early, on every request:

```csharp
protected void Page_Init(object sender, EventArgs e)
{
    // Must be re-created on every request, with the same ID, before ViewState loads.
    // Then the typed text and its events survive the postback.
    var txtRemarks = new TextBox { ID = "txtRemarks" };
    phExtraFields.Controls.Add(txtRemarks); // phExtraFields is a PlaceHolder control
}
```

Change the master page or theme from code. This works only in `PreInit`:

```csharp
protected void Page_PreInit(object sender, EventArgs e)
{
    if (Request.QueryString["print"] == "1")
        MasterPageFile = "~/Print.master"; // too late after PreInit: throws an exception

    Theme = UserSettings.ThemeName; // themes are applied during Init
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET 1.x | Basic lifecycle: Init, Load, events, PreRender, Render, Unload. | "The core order has not changed since the start." |
| ASP.NET 2.0 to 3.5 | Added `PreInit`, `InitComplete`, `PreLoad`, `LoadComplete`, `PreRenderComplete`, `SaveStateComplete`. Master pages and themes. | "PreInit came with master pages and themes, so you can set them from code." |
| ASP.NET 4.0 to 4.8.x (.NET Framework 4.x) | Same lifecycle. 4.0 added `ViewStateMode` and `ClientIDMode`. 4.5 added model binding and strongly typed data controls. Async pages with `Async="true"` and `RegisterAsyncTask`. | "On 4.5 and later we used RegisterAsyncTask for async work in pages." |
| ASP.NET Core 1.0 to 10 and later | No WebForms. Razor Pages has handlers like `OnGet` and `OnPost`. Blazor components have `OnInitialized` and `OnParametersSet`. | "WebForms runs only on .NET Framework. For new work, Razor Pages or Blazor are the closest." |

WebForms runs on .NET Framework 4.8.x, which stays supported as part of Windows. It will not come to .NET Core or .NET 5 and later.

## Interview questions

### Q1. Explain the ASP.NET page lifecycle.

**Say this first:** On every request, the page goes through fixed stages: Start, Init, Load, Validation, Event handling, Render and Unload. On a postback, ViewState and form values are loaded before `Page_Load`, and the button click runs after `Page_Load`. HTML is made in Render, and Unload runs after the response is sent.

<details>
<summary>Deeper answer</summary>

The page events in order are `PreInit`, `Init`, `InitComplete`, `PreLoad`, `Load`, control events, `LoadComplete`, `PreRender`, `PreRenderComplete`, `SaveStateComplete`, then `Render`, then `Unload`.

Key points to add:

- ViewState loads after `InitComplete` and before `PreLoad`.
- ViewState is saved after `PreRender`, so `PreRender` is the last place to change saved values.
- The page object is new on every request. Fields do not survive between requests.

</details>

**Follow-ups:**
- Where is ViewState loaded and saved?
- What is the difference between `Init` and `Load`?

**Avoid saying:** "The page object stays in memory between postbacks." It is created and destroyed on each request.

### Q2. Which event would you use to set the master page or theme from code?

**Say this first:** `PreInit`. The master page and theme are applied during initialization, so after `PreInit` it is too late. Setting `MasterPageFile` later throws an exception.

<details>
<summary>Deeper answer</summary>

`PreInit` exists only on the page, not on user controls or master pages. So the content page decides its master page and theme. A `StyleSheetTheme` must be set by overriding the `StyleSheetTheme` property instead, because it is applied even earlier.

</details>

**Follow-ups:**
- Can a master page change its own master page? (No, only the content page can, in `PreInit`)
- What is the difference between `Theme` and `StyleSheetTheme`?

**Avoid saying:** "In Page_Load." It throws an error for the master page.

### Q3. Where should you create dynamic controls, and why?

**Say this first:** In `Init` or `PreInit`, and on every request, with the same IDs. Then they exist before ViewState and post data load. If you add them in `Page_Load` or only on the first request, their values and events are lost on postback.

<details>
<summary>Deeper answer</summary>

ASP.NET matches ViewState and posted values to controls by their ID and position in the control tree. If the control is missing when loading happens, the data has nowhere to go.

ASP.NET does a second pass of post data after `Load`. So a control added in `Load` may still get its posted text. But its ViewState and some events can still break. That is why `Init` is the safe answer.

</details>

**Follow-ups:**
- What happens if you give a dynamic control a different ID each time?
- How would you remember how many dynamic controls to create? (store the count in ViewState or a hidden field)

**Avoid saying:** "Create them once on the first load; ViewState will recreate them." ViewState stores values, not the controls themselves.

### Q4. What is IsPostBack, and why do we check it?

**Say this first:** `IsPostBack` is true when the page is loading because its own form was posted back, like after a button click. We check `!IsPostBack` so one-time work, like filling dropdowns from the database, runs only on the first visit.

<details>
<summary>Deeper answer</summary>

If you bind a dropdown on every postback, you wipe the user's selection before the click event reads it. You also hit the database for no reason. On a postback, ViewState already keeps the list items.

There are related flags:

- `IsCallback`: true for client callbacks.
- `IsCrossPagePostBack`: true on `PreviousPage` when another page posted to this one.

</details>

**Follow-ups:**
- If ViewState is turned off on the dropdown, what changes?
- What is the difference between a postback and a callback?

**Avoid saying:** "IsPostBack is true when the user presses the browser refresh button." A refresh of a GET is not a postback. A refresh after a POST re-sends the POST.

### Q5. In what order do the master page and the content page events run?

**Say this first:** For `Init`, the master page runs before the content page, because the master acts like a child control of the page. For `Load`, the content page runs first, then the master page. Controls inside follow the same rule.

<details>
<summary>Deeper answer</summary>

The usual order is:

1. Content page `PreInit`.
2. Controls `Init` (master's controls, then content controls).
3. Master page `Init`.
4. Content page `Init`.
5. Content page `Load`.
6. Master page `Load`.
7. Controls `Load`.
8. Content page `PreRender`, then master page `PreRender`.

The rule behind it: `Init` goes from children up to the page. `Load` and `PreRender` go from the page down to children.

</details>

**Follow-ups:**
- Does a master page have a `PreInit` event? (No)
- How does the content page call a method on the master page?

**Avoid saying:** "The master page always runs first in every event." That is true for `Init` only.

### Q6. What is the difference between Render and Unload? Can you write to Response in Unload?

**Say this first:** `Render` is where each control writes its HTML to the response. `Unload` runs after the HTML is sent, for cleanup. You cannot use `Response` in `Unload`, because the response is already done, so it throws an exception.

<details>
<summary>Deeper answer</summary>

`Render` is a method you can override, with an `HtmlTextWriter`. You override it in a custom control to write your own HTML. `Unload` is for closing files or connections that the page opened. Even better, open them in a `using` block, so they close right after use.

</details>

**Follow-ups:**
- What is `RenderControl`, and when do you call it? (to get a control's HTML as a string)
- Why is `Render` not called an event?

**Avoid saying:** "Unload is called when the user closes the browser." It runs on the server after every request.

### Q7. How do you run async work in a WebForms page?

**Say this first:** Set `Async="true"` in the `@Page` directive and call `RegisterAsyncTask` with a `PageAsyncTask`. ASP.NET runs the task and waits for it before `PreRenderComplete`. The request thread is free while the task waits, for example on a database or HTTP call.

<details>
<summary>Deeper answer</summary>

```csharp
protected void Page_Load(object sender, EventArgs e)
{
    // Needs <%@ Page Async="true" %> and .NET Framework 4.5 or later
    RegisterAsyncTask(new PageAsyncTask(LoadOrdersAsync));
}

private async Task LoadOrdersAsync()
{
    gvOrders.DataSource = await OrderService.GetRecentAsync();
    gvOrders.DataBind();
}
```

Do not use `async void Page_Load`. It can break the lifecycle order and hide errors.

</details>

**Follow-ups:**
- Why is `.Result` dangerous in a WebForms page?
- What is the benefit of async pages for the server?

**Avoid saying:** "WebForms cannot do async." It can, since .NET 4.5, with `RegisterAsyncTask`.

## Mistakes in real projects

1. **Binding dropdowns or grids on every request.** The user's choice is lost. Fix: wrap one-time binding in `if (!IsPostBack)`.
2. **Adding dynamic controls in `Page_Load` or only on the first visit.** Values and click events vanish. Fix: re-create them in `Init` on every request, with fixed IDs.
3. **Setting `MasterPageFile` after `PreInit`.** The page throws an exception. Fix: move the code to `Page_PreInit`.
4. **Heavy code in `Page_Load` that only one button needs.** Every postback becomes slow. Fix: move it to that button's click handler.
5. **Changing control values after `SaveStateComplete`.** The changes are not saved for the next postback. Fix: make last changes in `PreRender`.

## Compare with

| | WebForms page | MVC 5 controller | Razor Pages (ASP.NET Core) |
| --- | --- | --- | --- |
| Entry point | Page object with many events | Action method | `OnGet` or `OnPost` handler |
| Keeps state between posts | ViewState, automatically | No; you send data back | No; you send data back |
| HTML | Server controls render it | Razor view | Razor page |
| Number of steps you must know | About 12 events | Filters and the action | Handlers and filters |

## Where I used this

- Which WebForms pages did you maintain? What did `Page_Load` do in them?
- Did you ever fix a bug where a dropdown or grid lost its value on postback? What was the cause?
- Did you build pages with dynamic controls? Where did you create them?
- Did you move any WebForms pages to MVC or Angular? Which lifecycle logic did you have to rewrite?

## Remember this

- SILVER: Start, Init, Load, Validate, Event, Render. Then Unload.
- ViewState loads before `PreLoad` and is saved after `PreRender`.
- Master page and theme: set them in `PreInit`. Dynamic controls: `Init`, every request.
- `Init` runs children first; `Load` runs the page first.
- Use `if (!IsPostBack)` for one-time data binding.
