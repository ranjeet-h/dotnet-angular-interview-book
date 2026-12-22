# Controllers, action results, NonAction and child actions

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A request comes in for `/Orders/Details/5`. Some code must load the order, decide what to send back, and send it. Sometimes that is an HTML page. Sometimes it is JSON, a file, a redirect or a 404.

If every method wrote to the response by hand, the code would be messy and hard to test. Controllers and **action results** give one clean shape for all of these answers.

## The idea in plain words

Think of a bank token counter. You give your token and your request. The clerk does the work and then hands you one thing: a receipt, a cash slip, or a note that says "go to counter 4".

- The **controller** is the counter. It groups related work, like all order tasks.
- An **action** is one service at that counter, like "show order details".
- The **action result** is what the clerk hands you. The clerk does not walk you to counter 4. They give you a note, and you go there yourself. That is a redirect.

A **controller** is a class that handles requests. An **action** is a public method on it. An **action result** is an object that tells MVC what response to send.

## How it works

1. **Routing picks the names.** The route gives `controller = "Orders"` and `action = "Details"`.
2. **The controller factory creates the class.** `DefaultControllerFactory` adds "Controller" to the name and finds `OrdersController`. The class must derive from `Controller`, be public and not abstract.
3. **The action invoker picks a method.** `ControllerActionInvoker` finds a public method named `Details`. It skips methods marked `[NonAction]`. Attributes like `[HttpPost]` also filter the choice.
4. **Model binding fills parameters.** `int id` gets the value `5` from the route.
5. **Filters run around the action.** Filters are attributes that run code before and after the action, like `[Authorize]`.
6. **The action returns a result.** For example, `View(order)` returns a `ViewResult`. The action does not write HTML itself.
7. **MVC executes the result.** MVC calls `ExecuteResult` on the result object. A `ViewResult` finds and renders the Razor view. A `RedirectToRouteResult` sends a 302 status code.

```mermaid
flowchart LR
    R[Route values] --> F[Controller factory]
    F --> I[Action invoker]
    I --> B[Model binding]
    B --> A[Action method]
    A --> AR[ActionResult object]
    AR --> E[ExecuteResult writes the response]
```

Common action results in MVC 5:

| Helper method | Result class | What the user gets |
| --- | --- | --- |
| `View()` | `ViewResult` | Full HTML page, with layout |
| `PartialView()` | `PartialViewResult` | HTML part, no layout. Good for AJAX. |
| `Json(data)` | `JsonResult` | JSON |
| `Content("text")` | `ContentResult` | Plain text or any string |
| `File(bytes, "application/pdf")` | `FileContentResult` | A file download |
| `Redirect(url)` | `RedirectResult` | 302 to any URL |
| `RedirectToAction("Index")` | `RedirectToRouteResult` | 302 to an action |
| `HttpNotFound()` | `HttpNotFoundResult` | 404 |
| `new HttpStatusCodeResult(400)` | `HttpStatusCodeResult` | Any status code |
| `new EmptyResult()` | `EmptyResult` | Nothing |

## Code you would write at work

A typical controller (ASP.NET MVC 5, .NET Framework 4.x):

```csharp
public class OrdersController : Controller
{
    private readonly IOrderService _orders;
    public OrdersController(IOrderService orders) { _orders = orders; } // needs a DI resolver

    public async Task<ActionResult> Details(int id)
    {
        var order = await _orders.GetAsync(id);
        if (order == null) return HttpNotFound();   // 404, not an empty page
        return View(order);                          // Views/Orders/Details.cshtml
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<ActionResult> Cancel(int id)
    {
        await _orders.CancelAsync(id);
        TempData["Message"] = "Order cancelled";
        return RedirectToAction("Details", new { id }); // PRG: refresh will not post again
    }

    // GET calls to Json() need AllowGet in MVC 5
    public ActionResult Status(int id) =>
        Json(new { id, status = _orders.GetStatus(id) }, JsonRequestBehavior.AllowGet);

    [NonAction] // public for testing, but no URL can call it
    public decimal CalculateDiscount(decimal total) => total > 5000 ? total * 0.05m : 0;
}
```

A child action for a menu that appears on every page:

```csharp
public class NavController : Controller
{
    [ChildActionOnly] // can only be called from a view, not from a URL
    public ActionResult CartSummary()
    {
        var count = _cart.ItemCount(User.Identity.Name); // assume _cart is injected
        return PartialView("_CartSummary", count);
    }
}
```

```cshtml
@* In _Layout.cshtml *@
@Html.Action("CartSummary", "Nav")
```

A custom action result, when no built-in one fits:

```csharp
public class CsvResult : ActionResult
{
    private readonly string _csv;
    private readonly string _fileName;
    public CsvResult(string csv, string fileName) { _csv = csv; _fileName = fileName; }

    public override void ExecuteResult(ControllerContext context)
    {
        var response = context.HttpContext.Response;
        response.ContentType = "text/csv";
        response.AddHeader("Content-Disposition", "attachment; filename=" + _fileName);
        response.Write(_csv); // MVC calls this after the action returns
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET MVC 1 to 3 | `Controller` and `ActionResult` already exist. Actions are synchronous. Child actions arrive in MVC 2. | "The action result pattern is old and stable." |
| ASP.NET MVC 4 and 5 (.NET Framework 4.5+) | `async Task<ActionResult>` actions are supported. Child actions with `[ChildActionOnly]`, called by `Html.Action`. Child actions cannot be async. | "We used async actions for database and API calls. Child actions stayed sync." |
| ASP.NET Web API 2 | `ApiController` returns data or `IHttpActionResult`, with helpers like `Ok()`, `NotFound()` and `BadRequest()`. | "Web API 2 had its own base class and result types." |
| ASP.NET Core 1.0 to 2.0 | One `Controller` base for MVC and API. Actions return `IActionResult`. Child actions are gone. **View components** replace them. | "In Core we used view components instead of child actions." |
| ASP.NET Core 2.1 to 10 and later | `ActionResult<T>` lets an action return data or a result. `ControllerBase` for APIs. Minimal APIs return `Results` and, since .NET 7, `TypedResults`. | "For APIs we return `ActionResult<T>`, so Swagger knows the type." |

## Interview questions

### Q1. What is an action method? Which methods become actions?

**Say this first:** An action is a method on a controller that a URL can call. In MVC 5, every public, non-static method on a class that derives from `Controller` is an action by default. To hide one, we mark it `[NonAction]`.

<details>
<summary>Deeper answer</summary>

Rules for an action method:

- It must be public and not static.
- It cannot be a generic method.
- It cannot be marked `[NonAction]`.
- It usually returns `ActionResult`, but any type works. For other types, MVC turns the value into a `ContentResult` with `ToString()`. If it returns `null` or `void`, MVC uses an `EmptyResult`.

`[ActionName("list")]` changes the name a URL uses. `[HttpGet]` and `[HttpPost]` limit which HTTP verbs can call it.

</details>

**Follow-ups:**
- How do you have two actions with the same name? (one `[HttpGet]`, one `[HttpPost]`)
- What does `[ActionName]` do?

**Avoid saying:** "Only methods that return ActionResult are actions." Any public method can be called.

### Q2. What types of action results do you know?

**Say this first:** `ViewResult`, `PartialViewResult`, `JsonResult`, `ContentResult`, `FileResult`, `RedirectResult`, `RedirectToRouteResult`, `HttpStatusCodeResult`, `HttpNotFoundResult` and `EmptyResult`. They all derive from the abstract class `ActionResult`.

<details>
<summary>Deeper answer</summary>

Group them so they are easy to remember:

- **HTML:** `ViewResult`, `PartialViewResult`.
- **Data:** `JsonResult`, `ContentResult`, `JavaScriptResult`.
- **Files:** `FileContentResult`, `FileStreamResult`, `FilePathResult`, all from the `File()` helper.
- **Redirects:** `RedirectResult` (any URL) and `RedirectToRouteResult` (`RedirectToAction`, `RedirectToRoute`). Permanent versions like `RedirectPermanent` send 301.
- **Status only:** `HttpStatusCodeResult`, `HttpNotFoundResult`, `HttpUnauthorizedResult`, `EmptyResult`.

</details>

**Follow-ups:**
- What is the difference between 301 and 302?
- How do you return a PDF?

**Avoid saying:** "JsonResult is only in Web API." MVC 5 has `Json()` too.

### Q3. Should an action return `ActionResult` or `ViewResult`?

**Say this first:** Use `ActionResult` when the action can return different kinds of results, like a view or a 404. Use a specific type like `ViewResult` only when it always returns a view. The specific type makes unit tests a bit easier, but it limits you.

<details>
<summary>Deeper answer</summary>

`Details` above returns `HttpNotFound()` or `View(order)`. These are two different result classes, so the return type must be their common base, `ActionResult`. In a unit test, cast the result and check it: `var result = (ViewResult)controller.Details(5);` then check `result.Model`. You test what the action decided, without running the view.

</details>

**Follow-ups:**
- How do you unit test a controller action?
- What is `IActionResult` in Core?

**Avoid saying:** "ViewResult is faster." Speed is the same. Only the type is different.

### Q4. What is `[NonAction]`, and when do you use it?

**Say this first:** `[NonAction]` marks a public method so MVC does not treat it as an action. No URL can call it. We use it when a method must be public, but must not be reachable from the browser.

<details>
<summary>Deeper answer</summary>

The cleaner fix is often to make the method `private` or `protected`, or move it to a service class. `[NonAction]` is useful when a base controller or an interface needs the method to be public. It is also a safety net: a public helper that changes data could be called by anyone who guesses the URL. That is a real security hole.

</details>

**Follow-ups:**
- What happens if you call a `[NonAction]` method by URL? (404)
- Why not make it private?

**Avoid saying:** "NonAction makes the method faster" or "it hides it from IntelliSense." It only stops routing to it.

### Q5. What is a child action? How is it different from a partial view?

**Say this first:** A child action is an action that a view calls while it renders, with `Html.Action`. It runs its own controller code and returns a partial view. We mark it `[ChildActionOnly]` so no URL can call it. A partial view has no controller code; it only uses the data the parent gives it.

<details>
<summary>Deeper answer</summary>

Use a child action when a piece of the page needs its own data, like a cart count or a menu in the layout. The parent page's controller should not have to load that data. Use a partial view when the parent already has the data.

- `@Html.Action("CartSummary", "Nav")` returns the HTML as a string.
- `@{ Html.RenderAction("CartSummary", "Nav"); }` writes straight to the response. It is a little faster and uses less memory.

Limits in MVC 5:

- A child action cannot redirect. MVC throws an error.
- It cannot be `async`.
- `[OutputCache]` on a child action supports only `Duration`, `VaryByParam` and `VaryByCustom`.

</details>

**Follow-ups:**
- What replaced child actions in ASP.NET Core? (view components)
- Can a child action use `[OutputCache]`? (yes, with the limits above)

**Avoid saying:** "Child actions and partial views are the same." One runs controller logic; the other does not.

### Q6. Why does `Json()` need `JsonRequestBehavior.AllowGet` in MVC 5?

**Say this first:** By default, MVC 5 blocks JSON answers to GET requests. This protects against an old attack called **JSON hijacking**. If we call `Json()` on a GET without `AllowGet`, MVC throws an error.

<details>
<summary>Deeper answer</summary>

In JSON hijacking, an evil site loads your JSON URL with a `<script>` tag. Old browsers let it read a JSON array from the user's logged-in session. Modern browsers fixed this. But MVC 5 keeps the safe default. Use `AllowGet` only when the data is fine to read with GET and does not change anything. ASP.NET Core removed this setting.

</details>

**Follow-ups:**
- Which serializer does MVC 5 `Json()` use? (`JavaScriptSerializer`; many teams switched to Json.NET with a custom result)
- How do you return camelCase JSON in MVC 5?

**Avoid saying:** "AllowGet is needed for every JSON result." POST requests do not need it.

### Q7. What is the difference between `View()`, `Redirect()` and `RedirectToAction()`?

**Say this first:** `View()` renders a page in the same request. `Redirect()` and `RedirectToAction()` send a 302 status code, so the browser makes a new request. `RedirectToAction` builds the URL from routes; `Redirect` takes any URL.

<details>
<summary>Deeper answer</summary>

After a successful POST, we redirect instead of returning a view. This is the **Post-Redirect-Get (PRG)** pattern. If the user presses F5 after a view, the browser posts the form again, and the order could be placed twice. After a redirect, F5 only repeats the GET. Data from `ViewBag` is lost on redirect, so we use `TempData` for the success message. Also, never redirect to a URL from user input without checking it. Use `Url.IsLocalUrl(returnUrl)` to stop **open redirect** attacks.

</details>

**Follow-ups:**
- What is the PRG pattern?
- What is an open redirect?

**Avoid saying:** "Redirect is the same as Server.Transfer." `Server.Transfer` stays on the server and the URL does not change.

### Q8. How do you create a custom action result?

**Say this first:** Derive from `ActionResult` and override `ExecuteResult(ControllerContext context)`. In that method, write to `context.HttpContext.Response`. The action returns the object, and MVC calls `ExecuteResult` later.

<details>
<summary>Deeper answer</summary>

The `CsvResult` above is a typical example. Other common ones are a Json.NET result with camelCase names and an Excel file result. The benefit: the action stays small and testable. A test can check that the action returned a `CsvResult` with the right data, without running the response code.

</details>

**Follow-ups:**
- When would you use `FileStreamResult` instead? (large files, to avoid loading all bytes in memory)
- How does this work in Core? (implement `IActionResult` and `ExecuteResultAsync`)

**Avoid saying:** "You write the response inside the action." That mixes logic and output and is hard to test.

## Mistakes in real projects

1. **Public helper methods on controllers.** Anyone can call them by URL. Fix: make them private, move them to a service, or add `[NonAction]`.
2. **Returning `View()` after a successful POST.** Refresh posts the form again. Fix: use PRG with `RedirectToAction`.
3. **Child action that loads heavy data on every page.** Every page gets slower. Fix: cache it with `[OutputCache(Duration = 60)]`, or load it with AJAX.
4. **Showing a "not found" page with status 200.** Search engines and monitors think the page is fine. Fix: return `HttpNotFound()` or the real status code.
5. **Blocking async code with `.Result` in an action.** In classic ASP.NET this can deadlock. Fix: make the action `async Task<ActionResult>` and `await` all the way.

## Compare with

| | Child action (MVC 5) | Partial view | View component (Core) |
| --- | --- | --- | --- |
| Has its own logic | Yes, a controller action | No | Yes, an `Invoke` method |
| Called with | `Html.Action` | `Html.Partial` | `Component.InvokeAsync` or `<vc:name>` |
| Can be async | No | Not applicable | Yes |
| Reachable by URL | Only without `[ChildActionOnly]` | No | No |

## Where I used this

- Which action result types did you use most? Did you write a custom one, like CSV or Excel?
- Where did you use a child action? Think of a menu, cart count or notification badge.
- Did you ever find a public method on a controller that should not have been public?
- How did you return JSON in your MVC 5 app? `Json()`, Json.NET, or Web API?

## Remember this

- Every public, non-static method on a controller is an action. `[NonAction]` hides one.
- Actions return an `ActionResult`; MVC runs `ExecuteResult` after the action.
- After a POST, redirect (PRG). Use `TempData` for the message.
- Child action: `[ChildActionOnly]` + `Html.Action`. It cannot redirect or be async. Core uses view components.
- MVC 5 `Json()` on GET needs `JsonRequestBehavior.AllowGet`.
