# ViewState, postback, server controls and validators

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

HTTP forgets everything after each request. A page shows a grid on page 3, the user clicks Edit, and the server has no memory of "page 3". In classic ASP and PHP, developers wrote hidden fields and query strings by hand to carry this data.

WebForms wanted web pages to feel like Windows forms. You drag a button, double-click it, and write the click code. To make this work, WebForms added four things: **server controls**, **postback**, **ViewState** and **validators**. They save time, but they also cause slow pages, big hidden fields and "Validation of viewstate MAC failed" errors.

## The idea in plain words

Think of a bank token slip. You fill in a form at the counter. The clerk stamps it and gives it back to you. Next time, you bring the same slip back, so the clerk knows what was done before. The bank does not keep your slip; you carry it.

- The page form is the slip.
- **ViewState** is the stamped data on the slip. The browser carries it back and forth in a hidden field.
- **Postback** is you going back to the same counter with the slip.
- The **stamp** is the MAC (a tamper check). If you change the slip, the clerk sees the stamp does not match.

A **server control** is a tag with `runat="server"` that becomes a .NET object on the server. A **validator** is a server control that checks another control's value, in the browser and again on the server.

## How it works

**Postback:**

1. The page has one `<form runat="server">`. It always posts to the same page.
2. A normal `asp:Button` is a submit button, so it posts the form directly.
3. Controls like `LinkButton`, or a `DropDownList` with `AutoPostBack="true"`, call a JavaScript function, `__doPostBack`.
4. `__doPostBack` fills two hidden fields: `__EVENTTARGET` (which control) and `__EVENTARGUMENT` (extra data). Then it submits the form.
5. On the server, `IsPostBack` is true. ASP.NET reads these fields and raises the right event, like `SelectedIndexChanged`.

**ViewState:**

1. During the request, controls remember values that you set from code, like a Label's text or a grid's rows.
2. Before rendering, ASP.NET turns these values into a string. It encodes the string in Base64 and adds a MAC. A **MAC** (message authentication code) is a hash made with a secret key from the `machineKey` setting.
3. The string goes into a hidden field called `__VIEWSTATE`.
4. On postback, ASP.NET checks the MAC, decodes the string and puts the values back into the controls. This happens before `Page_Load`.

```mermaid
sequenceDiagram
    participant B as Browser
    participant S as Server (page object)
    S->>B: HTML with hidden __VIEWSTATE field
    B->>S: POST same page: form values plus __VIEWSTATE
    S->>S: Check MAC, load ViewState, load posted values
    S->>S: Page_Load, then Click event
    S->>B: New HTML with updated __VIEWSTATE
```

Two facts interviewers love:

- ViewState is **encoded, not encrypted** by default. Anyone can decode it with a Base64 tool. Set `ViewStateEncryptionMode="Always"` to encrypt it.
- A TextBox keeps its text on postback even with ViewState off. The text comes back in the posted form data. But a Label set from code loses its text, because labels are not posted.

**Kinds of server controls:**

| Kind | Example | Notes |
| --- | --- | --- |
| HTML server controls | `<input type="text" runat="server" id="txtName" />` | Plain HTML tags made into objects (`HtmlInputText`). Light. |
| Web server controls | `<asp:TextBox>`, `<asp:Button>`, `<asp:DropDownList>` | Richer events and properties. Most used. |
| Data controls | `GridView`, `Repeater`, `ListView`, `DataList`, `FormView`, `DetailsView` | Show lists and single records from data. |
| Validation controls | `RequiredFieldValidator` and others | Check input in the browser and on the server. |
| User controls and custom controls | `.ascx` files, compiled control classes | Reusable parts of a page. |

**The validators:**

| Validator | What it checks |
| --- | --- |
| `RequiredFieldValidator` | The field is not empty, or not equal to `InitialValue` (like "-- Select --"). |
| `CompareValidator` | Compares with another control or a value, or checks the data type (`Operator="DataTypeCheck"`). |
| `RangeValidator` | The value is between `MinimumValue` and `MaximumValue`, for a given `Type`. |
| `RegularExpressionValidator` | The value matches `ValidationExpression`. |
| `CustomValidator` | Your own code, on the server (`OnServerValidate`) and in the browser (`ClientValidationFunction`). |
| `ValidationSummary` | Shows all error messages in one place, or in a message box. |

Only `RequiredFieldValidator` fails on an empty field. All the others pass when the field is empty. So for a required email, you need a `RequiredFieldValidator` and a `RegularExpressionValidator` together.

## Code you would write at work

Validators on a form (ASP.NET WebForms, .NET Framework 4.x):

```aspx
<asp:TextBox ID="txtEmail" runat="server" />
<asp:RequiredFieldValidator runat="server" ControlToValidate="txtEmail"
    ErrorMessage="Email is required." Display="Dynamic" ValidationGroup="Profile" />
<asp:RegularExpressionValidator runat="server" ControlToValidate="txtEmail"
    ValidationExpression="^[^@\s]+@[^@\s]+\.[^@\s]+$"
    ErrorMessage="Enter a valid email." Display="Dynamic" ValidationGroup="Profile" />

<asp:TextBox ID="txtPan" runat="server" />
<asp:CustomValidator runat="server" ControlToValidate="txtPan"
    OnServerValidate="PanValidator_ServerValidate"
    ErrorMessage="This PAN is already registered." ValidationGroup="Profile" />

<asp:ValidationSummary runat="server" ValidationGroup="Profile" />
<asp:Button ID="btnSave" runat="server" Text="Save" OnClick="btnSave_Click" ValidationGroup="Profile" />
<asp:Button ID="btnCancel" runat="server" Text="Cancel" CausesValidation="false" />
```

The server side. Always check `Page.IsValid`, because JavaScript can be turned off:

```csharp
protected void PanValidator_ServerValidate(object source, ServerValidateEventArgs args)
{
    // Needs the database, so it can only run on the server
    args.IsValid = !CustomerRepository.PanExists(args.Value);
}

protected void btnSave_Click(object sender, EventArgs e)
{
    if (!Page.IsValid) return; // validators already ran before this click event
    CustomerService.Save(txtEmail.Text, txtPan.Text);
}
```

Keeping your own value in ViewState:

```csharp
// Survives postbacks of this page only; gone when the user leaves the page
private int CurrentPage
{
    get { return ViewState["CurrentPage"] as int? ?? 1; }
    set { ViewState["CurrentPage"] = value; }
}
```

Turning ViewState off for a large grid that you rebind every time:

```aspx
<asp:GridView ID="gvOrders" runat="server" EnableViewState="false" />
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET 1.x to 3.5 | ViewState, postback, validators. `EnableViewState` is the only switch. Validators use their own scripts. | "Older pages often had huge ViewState because every control kept its data." |
| ASP.NET 4.0 | `ViewStateMode` (`Enabled`, `Disabled`, `Inherit`). You can turn ViewState off for the page and on for one control. `ClientIDMode` gives clean HTML IDs. | "From 4.0 we disabled ViewState at the page and enabled it only where needed." |
| ASP.NET 4.5 and later | Unobtrusive validation with jQuery and `data-val` attributes, on by default for new 4.5 sites. Model binding for data controls. | "In 4.5 the validators use unobtrusive JavaScript, so we need the jQuery script mapping." |
| .NET Framework 4.5.2 and later | The ViewState MAC check is always on. You cannot set `EnableViewStateMac="false"` any more. | "Microsoft forced the MAC check on for security, after a remote code risk." |
| ASP.NET Core 1.0 to 10 and later | No ViewState, no postback events, no server controls. MVC and Razor Pages use model binding and data annotations. Blazor keeps component state in memory or the browser. | "In Core, state lives in the model, in the database, or in Angular. Validation uses data annotations." |

## Interview questions

### Q1. What is ViewState? Where is it stored, and is it secure?

**Say this first:** ViewState keeps control values between postbacks of the same page. It is stored in the page itself, in a hidden field called `__VIEWSTATE`, as a Base64 string. It has a MAC, so it cannot be changed, but by default it is not encrypted, so anyone can read it.

<details>
<summary>Deeper answer</summary>

The MAC uses the keys in `machineKey`. If a user changes the hidden field, the MAC check fails and the page throws "Validation of viewstate MAC failed".

To hide the data, set `ViewStateEncryptionMode="Always"` on the page or in web.config. Even then, never put passwords or card numbers in ViewState. It grows the page and goes to the browser.

The cost is size. A big grid in ViewState can add hundreds of KB to every request, both ways. On mobile networks that is slow.

</details>

**Follow-ups:**
- Why do you get "Validation of viewstate MAC failed" on a web farm? (different `machineKey` on each server)
- What is the difference between ViewState and ControlState?

**Avoid saying:** "ViewState is stored on the server in session." It is stored in the page, in the browser.

### Q2. What is the difference between ViewState and ControlState?

**Say this first:** Both live in the same hidden field. ViewState can be turned off with `EnableViewState="false"`. ControlState cannot be turned off. Control authors use it for the small data a control must have to work, like a grid's current page index.

<details>
<summary>Deeper answer</summary>

A custom control calls `Page.RegisterRequiresControlState(this)` and overrides `SaveControlState` and `LoadControlState`. Keep ControlState small, because the page developer cannot remove it. Use ViewState for data that is nice to have, which the page can rebuild if ViewState is off.

</details>

**Follow-ups:**
- When would you write a custom control that uses ControlState?
- What is `ViewStateMode` in .NET 4.0?

**Avoid saying:** "ControlState is stored on the server." It is in the same hidden field as ViewState.

### Q3. If I turn ViewState off, does a TextBox keep its value after postback?

**Say this first:** Yes. A TextBox's text comes back in the posted form data, not from ViewState. But a Label that you set from code loses its text. The `TextChanged` event may also misfire, because it needs the old value from ViewState.

<details>
<summary>Deeper answer</summary>

Controls that post a value, like TextBox, CheckBox and DropDownList's selected value, get it from `Request.Form`. Properties you set only in code, like `Label.Text`, a TextBox's `BackColor`, or a DropDownList's item list, come from ViewState. With ViewState off, you must set them again on every request.

`TextChanged` compares the posted text with the old text. The old text is in ViewState. Without it, the event can fire on postbacks where the user changed nothing.

</details>

**Follow-ups:**
- What happens to a DropDownList's items with ViewState off?
- How does a CheckBox post its value? (only when checked)

**Avoid saying:** "Everything on the page is lost without ViewState." Posted values survive.

### Q4. What is a postback? How does a LinkButton cause one?

**Say this first:** A postback is when the page's form posts back to the same page. Then the server can run an event like a button click. A submit button posts the form directly. A LinkButton calls the JavaScript function `__doPostBack`, which fills `__EVENTTARGET` and `__EVENTARGUMENT` and then submits the form.

<details>
<summary>Deeper answer</summary>

`AutoPostBack="true"` on a DropDownList or CheckBox adds an `onchange` handler that calls `__doPostBack`. On the server, ASP.NET reads `__EVENTTARGET` to find the control and raises its event.

ASP.NET also adds `__EVENTVALIDATION`. It lists the values each control may post. If a user posts a dropdown value that was not in the list, ASP.NET throws an "Invalid postback or callback argument" error. This stops people from posting fake values.

</details>

**Follow-ups:**
- What is the difference between a postback and a callback?
- Why do you get "Invalid postback or callback argument" when you add dropdown items with JavaScript?

**Avoid saying:** "A postback is an AJAX call." A full postback reloads the whole page. Only `UpdatePanel` makes it partial.

### Q5. Name the validation controls. Which one fails on an empty field?

**Say this first:** RequiredFieldValidator, CompareValidator, RangeValidator, RegularExpressionValidator, CustomValidator and ValidationSummary. Only RequiredFieldValidator fails when the field is empty. The others pass on an empty field, so you combine them with RequiredFieldValidator.

<details>
<summary>Deeper answer</summary>

- For a "-- Select --" dropdown, set `InitialValue` on the RequiredFieldValidator.
- For a date or number type check, use `CompareValidator` with `Operator="DataTypeCheck"` and `Type="Date"`.
- `CustomValidator` has `ValidateEmptyText="true"` if you want your own code to check empty values too.
- `ValidationSummary` collects all `ErrorMessage` values. Then each validator can show only a short `Text`, like a star.

</details>

**Follow-ups:**
- What is `Display="Dynamic"` versus `Display="Static"`?
- How do you show errors in a popup? (`ShowMessageBox="true"` on ValidationSummary)

**Avoid saying:** "RangeValidator also checks that the field is filled." It passes when empty.

### Q6. Do validators run on the client or the server? Why check Page.IsValid?

**Say this first:** Both. They run in the browser with JavaScript for a quick answer, and again on the server before your click event. You must check `Page.IsValid` in the event, because a user can turn off JavaScript or post the form with a tool.

<details>
<summary>Deeper answer</summary>

`EnableClientScript="false"` turns off the browser check for one validator. On the server, ASP.NET calls `Page.Validate()` when a button with `CausesValidation="true"` posts. The click event still runs even if validation fails. Only your `if (!Page.IsValid) return;` stops the save.

`CustomValidator` with a database check, like "PAN already registered", can only run on the server.

</details>

**Follow-ups:**
- What does `CausesValidation="false"` do on a Cancel button?
- How do you call validation by hand? (`Page.Validate("GroupName")`)

**Avoid saying:** "If validation fails, the click event does not run." It does run. You must check `IsValid`.

### Q7. What is ValidationGroup?

**Say this first:** `ValidationGroup` puts validators and buttons into groups. A button validates only the validators with the same group name. So a page with a Login box and a Register box can validate each one alone.

<details>
<summary>Deeper answer</summary>

Set the same `ValidationGroup` on the validators, the button and the `ValidationSummary`. In code, `Page.Validate("Register")` runs one group, and `Page.IsValid` then reflects that group. Without groups, clicking Login would also complain about empty Register fields.

</details>

**Follow-ups:**
- Which group does a button use when it has no `ValidationGroup`? (the default, empty group)
- How do you skip validation for one button?

**Avoid saying:** "You need two separate forms." WebForms allows only one server form per page. Groups solve this.

### Q8. What error do you get with validators in a new .NET 4.5 site, and how do you fix it?

**Say this first:** "WebForms UnobtrusiveValidationMode requires a ScriptResourceMapping for 'jquery'." From 4.5, validators use unobtrusive JavaScript, which needs jQuery mapped in the ScriptManager. Fix it by adding the jQuery script mapping, or by setting the mode to `None` in web.config.

<details>
<summary>Deeper answer</summary>

Unobtrusive validation writes `data-val-*` attributes instead of large inline scripts, so the HTML is smaller. It turns on when `targetFramework` in `httpRuntime` is 4.5 or more. Two fixes:

```xml
<appSettings>
  <!-- Old-style validator scripts; quick fix -->
  <add key="ValidationSettings:UnobtrusiveValidationMode" value="None" />
</appSettings>
```

The better fix is to install the `AspNet.ScriptManager.jQuery` NuGet package. It registers the `jquery` mapping, so unobtrusive mode works.

</details>

**Follow-ups:**
- What is unobtrusive JavaScript?
- What does `targetFramework` in `httpRuntime` change?

**Avoid saying:** "Downgrade the project to .NET 4.0." That is not a fix.

### Q9. GridView, Repeater, DataList and ListView: when do you use which?

**Say this first:** GridView for an admin table with paging, sorting and editing built in. Repeater for full control of the HTML with the least overhead. DataList when you need items in columns, like a photo grid. ListView when you want templates plus paging, editing and inserting.

<details>
<summary>Deeper answer</summary>

| Control | HTML control | Paging | Editing | Weight |
| --- | --- | --- | --- | --- |
| GridView | Table only | Built in | Built in | Heavy |
| Repeater | Full, templates | No | No | Lightest |
| DataList | Templates, in columns | No | Yes | Medium |
| ListView | Full, templates | With `DataPager` | Yes, plus insert | Medium |

`FormView` and `DetailsView` show one record. `FormView` uses your templates. `DetailsView` makes a table for you.

</details>

**Follow-ups:**
- How do you do custom paging in a GridView for a large SQL Server table? (read one page at a time in SQL with `OFFSET` and `FETCH`, for example through `ObjectDataSource` paging)
- What is `ItemDataBound` or `RowDataBound` used for?

**Avoid saying:** "Repeater supports paging." It does not, out of the box.

## Mistakes in real projects

1. **Huge ViewState from big grids and dropdowns.** Pages become slow, mostly on mobile. Fix: `EnableViewState="false"` on controls you rebind each time, or `ViewStateMode="Disabled"` on the page.
2. **"Validation of viewstate MAC failed" after deploying to two servers or Azure scale-out.** Each server has its own auto key. Fix: set the same `machineKey` in web.config on every instance.
3. **Saving without `Page.IsValid`.** Bad data goes to SQL Server when JavaScript is off. Fix: check `Page.IsValid` in every save event.
4. **Secrets in ViewState.** It is readable by default. Fix: keep secrets on the server, or encrypt ViewState.
5. **Adding dropdown items with JavaScript.** The postback fails with "Invalid postback or callback argument". Fix: add items on the server, or register them with `ClientScript.RegisterForEventValidation`.

## Compare with

| | ViewState | Session | Hidden field |
| --- | --- | --- | --- |
| Where data lives | Page, in the browser | Server memory, or a store | Page, in the browser |
| Lifetime | Postbacks of one page | Until timeout or logout | Postbacks of one page |
| Tamper check | Yes, MAC | Not needed | No |
| Cost | Page size | Server memory | Page size |
| Good for | Control values, page state | User data across pages | Small values for JavaScript |

## Where I used this

- How big was the ViewState on your heaviest page? Did you ever reduce it, and how?
- Which validators did you use most? Did you write a CustomValidator with a database check?
- Did you ever see the ViewState MAC error in production? What fixed it?
- Which data control did you prefer, and why?

## Remember this

- ViewState: hidden `__VIEWSTATE` field, Base64, MAC-protected, not encrypted by default.
- TextBox text survives without ViewState; a Label set from code does not.
- Postback: `__doPostBack` fills `__EVENTTARGET` and `__EVENTARGUMENT`.
- Only `RequiredFieldValidator` fails on empty input. Always check `Page.IsValid` on the server.
- Same `machineKey` on every server, or ViewState fails.
