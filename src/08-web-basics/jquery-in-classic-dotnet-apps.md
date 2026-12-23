# jQuery in classic .NET apps

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

Many Indian companies still run large ASP.NET MVC 5 and WebForms apps on .NET Framework 4.x. Almost all of them use jQuery. It powers AJAX calls, client-side validation, popups and grids.

When you join such a team, your first tickets are often jQuery bugs like these:

- The Save button works only once.
- Validation does not fire on the popup form.
- After the UpdatePanel refreshes, the dropdown stops working.
- The AJAX post fails with an anti-forgery token error.

Interviewers for these roles ask about jQuery because you will touch it on day one. They also ask how you would move away from it to Angular.

## The idea in plain words

Think of a universal TV remote from the local electronics shop.

- Every TV brand has its own remote with different buttons. Old browsers were like that: Internet Explorer, Firefox and Chrome each had their own way to find elements and handle events.
- The universal remote gives you one set of buttons that works with every TV. That is **jQuery**.
- Now every TV understands the same standard signals. Modern browsers all support `querySelector`, `addEventListener` and `fetch`. So you need the universal remote less.
- But the old TVs in the house still use it. That is your legacy MVC 5 app.

**jQuery** is a small JavaScript library. It makes it easy to find elements, handle events, change the page and make AJAX calls. The same code works in every browser.

## How it works

1. **The `$` function.** `$('.order-row')` takes a CSS selector and returns a **jQuery object**: a wrapped list of matching elements.
2. **Chaining.** Most methods return the same jQuery object, so you can chain: `$('#msg').text('Saved').fadeIn()`.
3. **Implicit loop.** Methods work on every matched element. `$('.price').addClass('bold')` changes all of them. You do not write a loop.
4. **Ready.** `$(function () { ... })` runs your code when the DOM is ready. It is the same as `$(document).ready(...)`.
5. **Events.** `.on('click', handler)` adds a listener. `.on('click', '.child', handler)` adds a **delegated** listener on the parent.
6. **AJAX.** `$.ajax({ ... })` sends an HTTP request. It returns a **jqXHR** object, which works like a promise with `.done`, `.fail`, `.always` and `.then`.

### Where jQuery shows up in an MVC 5 app

```mermaid
flowchart LR
    V[Razor view .cshtml] --> B[BundleConfig: ~/bundles/jquery and ~/bundles/jqueryval]
    B --> J[jQuery]
    J --> VAL[jquery.validate + unobtrusive: client-side validation from data-val attributes]
    J --> AJ[$.ajax calls to MVC actions or Web API 2]
    J --> UI[Plugins: DataTables, Select2, jQuery UI datepicker]
```

**Unobtrusive validation** is how MVC 5 makes client-side checks from your C# model. You put `[Required]` on a property. `Html.TextBoxFor` writes attributes like `data-val="true"` and `data-val-required="..."` on the input. The `jquery.validate.unobtrusive.js` file reads those attributes and sets up jQuery Validation rules. You write no JavaScript for it.

## Code you would write at work

Load jQuery through bundling in MVC 5. `{version}` picks whichever version is in the Scripts folder:

```csharp
// App_Start/BundleConfig.cs (ASP.NET MVC 5, .NET Framework 4.x)
public static void RegisterBundles(BundleCollection bundles)
{
    bundles.Add(new ScriptBundle("~/bundles/jquery")
        .Include("~/Scripts/jquery-{version}.js"));

    bundles.Add(new ScriptBundle("~/bundles/jqueryval")
        .Include("~/Scripts/jquery.validate*"));   // includes jquery.validate.unobtrusive.js
}
```

Post a form with AJAX to an MVC 5 action, with the anti-forgery token. MVC 5's `[ValidateAntiForgeryToken]` reads the token from the **form data**, so `serialize()` must include it:

```cshtml
@using (Html.BeginForm("Save", "Orders", FormMethod.Post, new { id = "orderForm" }))
{
    @Html.AntiForgeryToken()          @* hidden __RequestVerificationToken field *@
    @Html.TextBoxFor(m => m.Quantity)
    @Html.ValidationMessageFor(m => m.Quantity)
    <button type="submit" id="saveBtn">Save</button>
}

<script>
  $(function () {
    $('#orderForm').on('submit', function (e) {
      e.preventDefault();                       // no full page post
      var $form = $(this);
      if (!$form.valid()) return;               // run jQuery Validation first

      $('#saveBtn').prop('disabled', true);     // stop double submits
      $.ajax({
        url: $form.attr('action'),
        method: 'POST',
        data: $form.serialize()                 // form-encoded, includes the token
      })
      .done(function (result) { $('#message').text(result.message); })
      .fail(function (xhr) { $('#message').text('Save failed: ' + xhr.status); })
      .always(function () { $('#saveBtn').prop('disabled', false); });
    });
  });
</script>
```

The matching action. It returns JSON for the AJAX call:

```csharp
// OrdersController.cs (ASP.NET MVC 5)
[HttpPost]
[ValidateAntiForgeryToken]                     // checks the form token against the cookie
public ActionResult Save(OrderViewModel model)
{
    if (!ModelState.IsValid)
        return new HttpStatusCodeResult(400);  // never trust client-side checks alone

    _orderService.Save(model);
    return Json(new { message = "Saved" });    // POST needs no JsonRequestBehavior
}
```

Send JSON to a Web API 2 controller. Set the content type and turn the object into a string:

```javascript
$.ajax({
  url: '/api/orders',
  method: 'POST',
  contentType: 'application/json; charset=utf-8', // tell the server this is JSON
  data: JSON.stringify({ productId: 42, quantity: 3 }),
  dataType: 'json'                                // we expect JSON back
}).done(function (order) {
  $('#orders tbody').append(
    $('<tr>').append($('<td>').text(order.id))     // .text() is safe against XSS
  );
});
```

Re-attach validation after loading a form with AJAX, like a form in a popup:

```javascript
$('#editModal .modal-body').load('/Orders/EditPartial/' + id, function () {
  var $form = $('#editModal form');
  $form.removeData('validator').removeData('unobtrusiveValidation'); // clear old rules
  $.validator.unobtrusive.parse($form);   // read data-val attributes of the new form
});
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| jQuery 1.x | Supports very old IE (6, 7, 8). `.live()` was removed in 1.9. Many old WebForms pages still load a 1.x file. | "Old pages used `.live()`. When we upgraded, we changed it to delegated `.on()`." |
| jQuery 2.x | Same API as 1.x, but drops IE 6, 7 and 8. | "2.x was for teams that no longer needed old IE." |
| jQuery 3.x (from 2016) | Deferreds follow the Promises/A+ rules. `.bind()` and `.delegate()` are deprecated. The `.success()` and `.error()` methods on jqXHR are removed; use `.done()` and `.fail()`. Version 3.4.0 fixed a prototype pollution bug in `$.extend`. Version 3.5.0 fixed XSS bugs in HTML handling. | "Old versions have known security issues. We upgraded to at least 3.5 and used jQuery Migrate to find broken calls." |
| jQuery 4 (2026) | Released in January 2026. Drops support for IE 10 and older, and removes long-deprecated methods. Check the upgrade guide. | "First get clean on 3.x with jQuery Migrate. Then test 4 with your plugins." |
| ASP.NET MVC 5 and WebForms | Project templates add jQuery, jQuery Validation and unobtrusive validation from NuGet. `Ajax.BeginForm` needs `jquery.unobtrusive-ajax.js`. WebForms `UpdatePanel` uses its own Microsoft AJAX library. | "Our MVC 5 app used unobtrusive validation and AJAX partial views with jQuery." |
| ASP.NET Core MVC and Razor Pages | Templates still ship jQuery with jQuery Validation and the unobtrusive library for client-side validation. The anti-forgery service also accepts the token in a `RequestVerificationToken` header by default. | "In ASP.NET Core, AJAX posts can send the token in a header. In MVC 5, it had to be in the form data, or we wrote a custom filter." |
| Angular | Angular does not need jQuery. Bootstrap 5 does not need it either. | "When we moved screens to Angular, we removed jQuery from them, and kept it only on the old MVC pages." |

## Interview questions

### Q1. Why was jQuery so popular, and do we still need it?

**Say this first:** jQuery gave one simple API that worked the same in every browser, at a time when browsers differed a lot. It made DOM work, events and AJAX easy. Modern browsers now have the same features built in, so new projects do not need it. But many MVC 5 and WebForms apps still depend on it.

<details>
<summary>Deeper answer</summary>

Most jQuery methods now have a native match:

| jQuery | Modern JavaScript |
| --- | --- |
| `$('.item')` | `document.querySelectorAll('.item')` |
| `$(el).on('click', fn)` | `el.addEventListener('click', fn)` |
| `$(el).addClass('x')` | `el.classList.add('x')` |
| `$.ajax(...)` | `fetch(...)` |
| `$(el).closest('tr')` | `el.closest('tr')` |

I keep jQuery in old apps where plugins like DataTables, Select2 or unobtrusive validation need it. Removing it there costs more than it saves. In new code and in Angular, I do not add it.

</details>

**Follow-ups:**
- How would you remove jQuery from a page safely?
- What does `$` mean? (A short name for the `jQuery` function.)

**Avoid saying:** "jQuery is dead, so nobody uses it." Many live systems run on it.

### Q2. How does unobtrusive validation work in MVC 5?

**Say this first:** You add data annotations like `[Required]` and `[StringLength]` to the model. HTML helpers like `TextBoxFor` turn them into `data-val-*` attributes on the input. The `jquery.validate.unobtrusive.js` library reads those attributes and sets up jQuery Validation rules, so the browser checks the form before posting.

<details>
<summary>Deeper answer</summary>

What you need:

1. `ClientValidationEnabled` and `UnobtrusiveJavaScriptEnabled` set to `true` in `web.config` app settings. The template sets this.
2. jQuery, `jquery.validate.js` and `jquery.validate.unobtrusive.js` on the page, usually from `~/bundles/jqueryval`.
3. `Html.ValidationMessageFor` to show the message.

The same checks run again on the server through model binding and `ModelState.IsValid`. Client checks are for speed and comfort. Server checks are for safety, because anyone can skip JavaScript.

For a custom rule, you write a C# attribute that implements `IClientValidatable`. Then you add a matching jQuery Validation method and an unobtrusive adapter in JavaScript.

</details>

**Follow-ups:**
- Why does validation not work on a form loaded by AJAX? (The library parsed the page before the form existed. Call `$.validator.unobtrusive.parse`.)
- Is client-side validation enough? (No. Always check `ModelState.IsValid` on the server.)

**Avoid saying:** "Validation happens only in JavaScript." The server must check again.

### Q3. How do you send an anti-forgery token with an AJAX post?

**Say this first:** In MVC 5, `[ValidateAntiForgeryToken]` reads the token from the posted form data. So I include the hidden `__RequestVerificationToken` field, usually with `$form.serialize()`. For JSON posts, I send the token in a header and write a small custom filter that validates it. In ASP.NET Core, a `RequestVerificationToken` header works out of the box.

<details>
<summary>Deeper answer</summary>

The anti-forgery check stops **CSRF** (cross-site request forgery). That is when another site tricks the user's browser into posting to your site with their login cookie. The server compares a token in a cookie with a token in the request. Another site cannot read your token, so it cannot send a valid one.

In MVC 5, a custom filter for a header can call `AntiForgery.Validate(cookieToken, headerToken)` from `System.Web.Helpers`.

Web API 2 controllers do not run MVC filters. If a Web API uses cookie login, you need your own CSRF check there too. APIs that send a bearer token (JWT) in a header are safer from CSRF. The browser does not add that header by itself.

</details>

**Follow-ups:**
- What is CSRF, and how is it different from XSS?
- Why do JWT-based APIs usually not need anti-forgery tokens?

**Avoid saying:** "We turned off `[ValidateAntiForgeryToken]` because AJAX failed." That removes the protection.

### Q4. What is the difference between `.on()`, `.click()`, `.bind()` and `.live()`?

**Say this first:** `.on()` is the one method to use. `.click(fn)` is a short form of `.on('click', fn)`. `.bind()` is old and deprecated, and `.live()` was removed in jQuery 1.9. For elements added later, use delegation: `$(parent).on('click', '.child', fn)`.

<details>
<summary>Deeper answer</summary>

```javascript
// Direct: only rows that exist right now get the handler
$('#orders .delete').on('click', onDelete);

// Delegated: one handler on the table, works for rows added later by AJAX
$('#orders').on('click', '.delete', onDelete);
```

Inside a jQuery handler, `this` is the DOM element that matched. Wrap it as `$(this)` to use jQuery methods. `return false` in a jQuery handler calls both `preventDefault()` and `stopPropagation()`.

Use `.off()` to remove handlers. Use namespaces like `'click.orders'` to remove only your own: `.off('click.orders')`.

</details>

**Follow-ups:**
- Why does my click handler run twice after an AJAX refresh? (The code that binds it ran twice. Bind once with delegation, or call `.off()` first.)

**Avoid saying:** "`.live()` is the way to handle new elements." It was removed long ago.

### Q5. Why do jQuery handlers stop working after an UpdatePanel refresh in WebForms?

**Say this first:** An UpdatePanel partial postback replaces the HTML inside the panel. The old elements, and the handlers attached to them, are gone. The new elements have no handlers. Fix it with delegated events on an element outside the panel, or rerun the setup after each partial postback.

<details>
<summary>Deeper answer</summary>

Two common fixes:

```javascript
// 1. Delegate from a parent that the UpdatePanel does not replace
$(document).on('change', '.state-dropdown', onStateChange);

// 2. Rerun setup after every partial postback (Microsoft AJAX library)
Sys.WebForms.PageRequestManager.getInstance().add_endRequest(function () {
  $('.date').datepicker();   // plugins must be set up again on new elements
});
```

A global function named `pageLoad()` also runs after the first load and after each partial postback.

Another WebForms gotcha is control IDs. A `TextBox` with `ID="txtName"` may render as `ctl00_MainContent_txtName`. Use `<%= txtName.ClientID %>` in the script, or set `ClientIDMode="Static"` (ASP.NET 4.0 and later) to keep the ID as written.

</details>

**Follow-ups:**
- What does `ClientIDMode="Static"` do?
- What is the difference between `$(document).ready` and `pageLoad` in WebForms?

**Avoid saying:** "UpdatePanel does a full postback." It posts the whole form, but replaces only the panel's HTML.

### Q6. What is the difference between `.attr()` and `.prop()`?

**Say this first:** `.attr()` reads the HTML attribute as written in the markup. `.prop()` reads the live DOM property, which is the current state. For `checked`, `selected` and `disabled`, use `.prop()`, because the attribute does not change when the user clicks.

<details>
<summary>Deeper answer</summary>

If the HTML says `<input type="checkbox" checked>` and the user unticks it:

- `.attr('checked')` still returns `'checked'`.
- `.prop('checked')` returns `false`.

So `$('#terms').prop('checked')` is the right check. To disable a button, use `.prop('disabled', true)`.

Use `.attr()` for real attributes like `href`, `title` or `aria-*`. Use `.data('orderId')` to read `data-order-id`, but note that jQuery caches `.data()` values. If you change the attribute later, `.data()` may still return the old value.

</details>

**Follow-ups:**
- What is the difference between `.text()` and `.html()`? (`.text()` sets plain text and is safe. `.html()` parses HTML and can run injected script.)

**Avoid saying:** "They are the same." They differ for state like `checked`.

### Q7. What are common jQuery AJAX mistakes with MVC 5 and Web API 2?

**Say this first:** I see four often. Objects are sent without `JSON.stringify` and the JSON content type. GET actions return `Json()` without `JsonRequestBehavior.AllowGet`. URLs are hard-coded in `.js` files. Old IE caches GET results. Missing error handlers and double submits are common too.

<details>
<summary>Deeper answer</summary>

1. **JSON body.** Without `contentType: 'application/json'` and `JSON.stringify`, jQuery sends form-encoded data. A server that expects JSON may bind `null` or reject the request.
2. **MVC 5 `Json()` on GET.** MVC 5 blocks it by default to prevent JSON hijacking. Use `Json(data, JsonRequestBehavior.AllowGet)` only for safe, non-sensitive data.
3. **Hard-coded URLs.** `'/Orders/Save'` breaks when the app runs under a virtual directory in IIS. Put `@Url.Action("Save", "Orders")` in a `data-url` attribute and read it in the script.
4. **Cached GET calls.** Old IE cached AJAX GET responses. `cache: false` adds a timestamp parameter to the URL.
5. **No `.fail()` handler.** The user clicks Save, the server fails, and nothing happens on screen.
6. **Double submit.** Disable the button until `.always()` runs.

</details>

**Follow-ups:**
- How do you show a global loading spinner? (`$(document).ajaxStart` and `ajaxStop`.)
- How do you handle a 401 for all AJAX calls? (`$(document).ajaxError`, or `$.ajaxSetup`.)

**Avoid saying:** "We put `async: false` so the code waits." It freezes the browser and is deprecated.

### Q8. Should you use jQuery inside Angular?

**Say this first:** Normally no. Angular controls the DOM through its templates and change detection. If jQuery changes the DOM directly, Angular does not know, and the two can overwrite each other. I use Angular bindings, Angular-native libraries, or `ElementRef` and `Renderer2` for rare cases.

<details>
<summary>Deeper answer</summary>

Sometimes a team must wrap an old jQuery plugin during a migration. Then:

1. Run the plugin in `ngAfterViewInit`, when the element exists. Use `viewChild()` or `@ViewChild` to get the element.
2. Run it inside `NgZone.runOutsideAngular` if it fires many events.
3. Call the plugin's destroy method in `ngOnDestroy`, or it leaks memory.
4. Pass data in through `input()` and out through `output()`, so the rest of the app stays clean.

Better: replace it. DataTables becomes Angular Material table or AG Grid. Select2 becomes `mat-select` or ng-select. jQuery UI datepicker becomes a Material datepicker.

</details>

**Follow-ups:**
- How did you migrate a jQuery page to Angular step by step?
- What breaks if jQuery hides an element that Angular controls with `@if`?

**Avoid saying:** "We import jQuery in every component for convenience." It creates hard-to-find bugs.

### Q9. How would you secure and upgrade an old jQuery version?

**Say this first:** First I check which version the app uses and which plugins depend on it. Then I upgrade to the latest 3.x, with the jQuery Migrate plugin to log deprecated calls. I fix those warnings, test the plugins, then remove Migrate. Old versions have known XSS and prototype pollution issues.

<details>
<summary>Deeper answer</summary>

Steps I follow:

1. Search the codebase for every jQuery file, including copies inside plugin folders.
2. Update through NuGet (or npm), and update plugins like jQuery Validation and DataTables to versions that support the new jQuery.
3. Add jQuery Migrate in development. It prints a console warning for each removed or changed API.
4. Fix common breaks: `.live()`, `.size()`, `.bind()`, jqXHR `.success()` and `.error()`.
5. Test validation, popups and AJAX screens. Then remove Migrate.
6. Add a security scan to the Azure DevOps pipeline, so an old library is flagged in the future.

Also stop passing user data to `.html()`, `.append(string)` or `$(string)`. Build elements and set `.text()` instead.

</details>

**Follow-ups:**
- Which jQuery fix addressed XSS? (3.5.0.)
- How would you find vulnerable libraries automatically? (Dependency scanning in the pipeline, like the tools in GitHub Advanced Security for Azure DevOps, or `npm audit` for npm packages.)

**Avoid saying:** "It works, so we never upgrade it." Known security bugs stay open.

## Mistakes in real projects

1. **Handlers bound inside code that runs many times.** One click fires the AJAX call two or three times. Fix: bind once with delegation, or call `.off()` before `.on()`.
2. **Forms loaded by AJAX are not validated.** Fix: clear the old validator data and call `$.validator.unobtrusive.parse(form)`.
3. **User data passed to `.html()`.** It opens an XSS hole. Fix: use `.text()`, or build elements with `$('<td>').text(value)`.
4. **Hard-coded URLs in script files.** They break under an IIS virtual directory. Fix: render `Url.Action` into `data-*` attributes.
5. **Several jQuery versions on one page.** A plugin attaches to one copy, and your code uses the other. Fix: load one jQuery, from one bundle, once.

## Compare with

| Task | jQuery | Plain modern JavaScript | Angular |
| --- | --- | --- | --- |
| Find elements | `$('.row')` | `document.querySelectorAll('.row')` | Template bindings, `viewChild()` |
| Handle a click | `.on('click', fn)` | `addEventListener('click', fn)` | `(click)="fn()"` |
| Show or hide | `.show()`, `.hide()` | `el.hidden = true` | `@if` or `[hidden]` |
| HTTP call | `$.ajax`, `$.getJSON` | `fetch` | `HttpClient` |
| Form validation | jQuery Validation + unobtrusive | HTML5 `required`, `pattern` | Reactive forms and validators |

## Where I used this

- Which jQuery version did your MVC 5 or WebForms app use? Did you ever upgrade it, and what broke?
- Think of an AJAX screen you built with `$.ajax`. How did you send the anti-forgery token and handle errors?
- Did you fix a bug where a handler ran twice or stopped working after a partial refresh? What was the cause?
- Did you replace a jQuery plugin, like DataTables or Select2, when moving a screen to Angular? What did you choose?

## Remember this

- jQuery gives one API for DOM, events and AJAX. Modern browsers now have the same features built in.
- Use `.on()`; for elements added later, delegate: `$(parent).on('click', '.child', fn)`.
- MVC 5 unobtrusive validation reads `data-val-*` attributes. Re-parse forms loaded by AJAX.
- MVC 5 anti-forgery reads the token from form data; ASP.NET Core also accepts the `RequestVerificationToken` header.
- Use `.text()` not `.html()` for user data, and keep jQuery at 3.5 or later.
