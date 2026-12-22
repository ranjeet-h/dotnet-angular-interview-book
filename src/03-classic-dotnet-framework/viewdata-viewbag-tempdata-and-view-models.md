# ViewData, ViewBag, TempData and view models

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A controller has data, and the view must show it. A page title, a list of cities for a dropdown, a success message after saving. There must be a way to hand this data over.

Then a common bug appears. The user saves a form, the action redirects, and the "Saved!" message is gone. The value was in `ViewBag`, which does not survive a redirect. Knowing which data bag lives how long fixes this bug. It is also one of the most asked MVC questions in India.

## The idea in plain words

Think of handing things to someone at a railway station.

- **ViewData** and **ViewBag** are like passing a note by hand to the person next to you. It works only while you stand together, in one request.
- **TempData** is like the station cloakroom. You leave a bag, you get a token, and someone collects it on the next visit. Once collected, the bag is gone.
- A **view model** is a proper labelled tiffin box made for one person. Each box has a fixed place for each item, so nothing gets mixed up.

**ViewData** is a dictionary that passes data from a controller to its view in one request. **ViewBag** is the same dictionary, used with dynamic properties. **TempData** keeps data until it is read, usually across one redirect. A **view model** is a class made for one view, holding exactly the data that view needs.

## How it works

1. **ViewData** is a `ViewDataDictionary`. You write `ViewData["Title"] = "Orders"`. Keys are strings and values are `object`, so you must cast when you read: `(List<City>)ViewData["Cities"]`.
2. **ViewBag** is a `dynamic` wrapper over the same ViewData. `ViewBag.Title` and `ViewData["Title"]` are the same value. There is no cast, but also no compile-time check.
3. **Both die at the end of the request.** A redirect starts a new request, so they are empty there.
4. **TempData** is a `TempDataDictionary`. In MVC 5 it is stored in **session state** by default. Session state is per-user data that the server keeps across requests.
5. **TempData is cleared after it is read.** When you read a value, MVC marks it for deletion. MVC deletes it at the end of that request. If nobody reads it, it stays for the next request.
6. **Keep and Peek.** `TempData.Keep("Message")` keeps a value that was read, for one more request. `TempData.Peek("Message")` reads a value without marking it.
7. **The model.** `return View(model)` sets `ViewData.Model`. In the view, `@model OrderViewModel` makes `Model` strongly typed. This is the main, preferred way to pass data.

```mermaid
sequenceDiagram
    participant B as Browser
    participant A as Save action (POST)
    participant D as Details action (GET)
    B->>A: POST /Orders/Save
    Note over A: ViewBag.Msg set here is lost
    A->>A: TempData["Msg"] = "Saved"
    A-->>B: 302 redirect to /Orders/Details/5
    B->>D: GET /Orders/Details/5
    D->>D: View reads TempData["Msg"], then it is marked
    Note over D: Deleted at end of this request
    D-->>B: Page with "Saved"
```

| | Lives for | Type | Needs cast | Survives redirect |
| --- | --- | --- | --- | --- |
| ViewData | Current request | Dictionary, string keys | Yes | No |
| ViewBag | Current request | `dynamic` over ViewData | No | No |
| TempData | Until read (then end of that request) | Dictionary, in session | Yes | Yes |
| Model / view model | Current request | Your class | No | No |

## Code you would write at work

The view model and controller (ASP.NET MVC 5, .NET Framework 4.x):

```csharp
public class EditProfileViewModel
{
    public int Id { get; set; }
    [Required, StringLength(100)] public string FullName { get; set; }
    public int CityId { get; set; }
    public IEnumerable<SelectListItem> Cities { get; set; } // dropdown data lives here too
}

public class ProfileController : Controller
{
    public ActionResult Edit(int id)
    {
        var user = _users.Get(id);
        var vm = new EditProfileViewModel
        {
            Id = user.Id, FullName = user.FullName, CityId = user.CityId,
            Cities = _cities.All().Select(c => new SelectListItem { Value = c.Id.ToString(), Text = c.Name })
        };
        ViewBag.Title = "Edit profile"; // small extra value for the layout
        return View(vm);
    }

    [HttpPost, ValidateAntiForgeryToken]
    public ActionResult Edit(EditProfileViewModel vm)
    {
        if (!ModelState.IsValid)
        {
            vm.Cities = LoadCities(); // lists are not posted back, so reload them
            return View(vm);
        }
        _users.Update(vm.Id, vm.FullName, vm.CityId);
        TempData["Success"] = "Profile saved";  // survives the redirect
        return RedirectToAction("Edit", new { id = vm.Id });
    }
}
```

Showing the message in the layout:

```cshtml
@if (TempData["Success"] != null)
{
    <div class="alert alert-success">@TempData["Success"]</div>
}
```

Peek and Keep, when a value must last longer:

```csharp
// Read the wizard step without deleting it
var step = TempData.Peek("WizardStep");

// Or read it normally, then ask MVC to keep it for one more request
var cartId = TempData["CartId"];
TempData.Keep("CartId");
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET MVC 1 and 2 | `ViewData` and `TempData` exist. No `ViewBag`. | "ViewBag came later. ViewData is the original." |
| ASP.NET MVC 3 to 5 | `ViewBag` arrives with C# `dynamic`. TempData uses session by default (`SessionStateTempDataProvider`). `Keep` and `Peek` are available. | "In MVC 5, TempData sits in session. If session is off, TempData fails." |
| ASP.NET Core 1.x | Same ViewData, ViewBag and TempData. Session needs to be added as middleware. | "Core has the same three bags." |
| ASP.NET Core 2.0 to 10 and later | TempData is stored in a **cookie** by default (`CookieTempDataProvider`), and session is optional. Core 2.x also adds `[ViewData]` and `[TempData]` attributes on properties. TempData values must be serializable simple types. | "In Core, TempData lives in an encrypted cookie by default, so keep it small and simple." |

## Interview questions

### Q1. What is the difference between ViewData, ViewBag and TempData?

**Say this first:** ViewData and ViewBag pass data from the controller to the view in the same request. ViewBag is a dynamic wrapper over ViewData, so they share one store. TempData keeps data until it is read, so it survives a redirect.

<details>
<summary>Deeper answer</summary>

- **ViewData:** `ViewDataDictionary`, string keys, needs a cast, null-safe checks needed.
- **ViewBag:** `dynamic`, no cast, but no IntelliSense or compile-time check. A typo gives `null`, not an error.
- **TempData:** `TempDataDictionary`, stored in session in MVC 5. A value is removed at the end of the request that reads it.

All three are weakly typed. For the main data of a page, a strongly typed view model is better.

</details>

**Follow-ups:**
- Can you set `ViewData["X"]` and read `ViewBag.X`? (yes, same store)
- Which one would you use for a success message after redirect?

**Avoid saying:** "ViewBag is faster than ViewData." They use the same dictionary. The dynamic call adds a tiny cost, if anything.

### Q2. Why is the ViewBag value empty after `RedirectToAction`?

**Say this first:** `RedirectToAction` sends a 302 to the browser, and the browser makes a new request. ViewBag lives only for one request, so the new request starts empty. To carry a value across a redirect, use TempData or a route value.

<details>
<summary>Deeper answer</summary>

Use TempData for messages, like "Order placed". Use route or query values for IDs: `RedirectToAction("Details", new { id = 5 })`. Do not put big objects in TempData. In MVC 5 that grows session memory. In Core it grows the cookie, and browsers limit cookie size.

</details>

**Follow-ups:**
- What is the PRG pattern?
- How does `Server.Transfer` differ from a redirect?

**Avoid saying:** "ViewBag is cleared by the view." The request ends; nothing clears it on purpose.

### Q3. How exactly does TempData decide when to delete a value? What are `Keep` and `Peek`?

**Say this first:** Reading a TempData value marks it for deletion, and MVC deletes it at the end of that request. A value that is never read stays. `Keep` cancels the deletion mark. `Peek` reads a value without marking it.

<details>
<summary>Deeper answer</summary>

Walk through it:

1. Request 1 sets `TempData["Msg"]` and redirects. Nobody read it, so it is saved.
2. Request 2 reads `TempData["Msg"]`. It is marked.
3. At the end of request 2, MVC removes it. Request 3 gets `null`.

If request 2 calls `TempData.Keep("Msg")` after reading, the value lasts into request 3. `Keep()` with no key keeps all values. `Peek("Msg")` reads it and leaves it unmarked. A quirk: if the action returns a redirect result, values read in that request are kept. This lets a value pass through a chain of redirects.

</details>

**Follow-ups:**
- Does checking `TempData["Msg"] != null` count as a read? (yes, the indexer read marks it)
- What does `TempData.ContainsKey` do? (checks without marking)

**Avoid saying:** "TempData lasts for exactly one request." It lasts until it is read, plus the rest of that request.

### Q4. Where is TempData stored?

**Say this first:** In MVC 5 it is stored in session state by default. In ASP.NET Core 2.0 and later it is stored in a cookie by default. You can change the store by plugging in a different TempData provider.

<details>
<summary>Deeper answer</summary>

In MVC 5, if session state is disabled, TempData does not work. If session is out of process, like SQL Server or Redis session, TempData values must be serializable. In a web farm with in-process session, a user on another server will not see the value. In Core, the cookie is protected by data protection, so it is encrypted. Keep values small, like strings and numbers. Complex objects must be serialized to JSON first.

</details>

**Follow-ups:**
- How do you write a custom TempData provider? (implement `ITempDataProvider`)
- What happens to TempData behind a load balancer with in-proc session?

**Avoid saying:** "TempData is stored in the view." It is stored in session or a cookie.

### Q5. Why do we use view models instead of ViewBag or EF entities?

**Say this first:** A view model holds exactly the data one view needs, with types. We get IntelliSense and compile-time checks. It also protects the database entity from overposting and from showing fields the user must not see.

<details>
<summary>Deeper answer</summary>

Problems with passing EF entities to views:

- **Overposting.** A form could post `IsAdmin=true`, and model binding sets it on the entity.
- **Lazy loading in the view.** Navigation properties run extra queries while the page renders.
- **Fit.** Validation rules for the form and for the database are different.

A view model can also hold dropdown lists, so ViewBag is not needed. Mapping between entity and view model is done by hand or with a tool like AutoMapper. Keep ViewBag for small extras, like the page title.

</details>

**Follow-ups:**
- What is the difference between a model, a view model and a DTO?
- Do you use AutoMapper? What are its downsides? (hidden mapping bugs, slower startup if misused)

**Avoid saying:** "View models are only for big projects." Even small forms benefit from overposting safety.

### Q6. How do you pass data from a view to the layout?

**Say this first:** Use ViewBag or ViewData, because the view runs before the layout. A common example is `ViewBag.Title = "Orders";` in the view, and `<title>@ViewBag.Title</title>` in the layout. For bigger content, use a section.

<details>
<summary>Deeper answer</summary>

The layout shares the view's ViewData. So any value the view sets is visible to the layout. Sections are better for HTML blocks, like page scripts or a sidebar. For data every page needs, like the user's name in the header, use a child action or a base view model instead.

</details>

**Follow-ups:**
- What runs first: the view or the layout? (the view)
- How would you show the logged-in user's name in the layout?

**Avoid saying:** "The layout cannot see the view's data."

### Q7. What is the difference between Session and TempData?

**Say this first:** Session keeps a value for the whole user session, until we remove it or the session ends. TempData keeps a value only until it is read. In MVC 5, TempData uses session under the hood, but it cleans itself up.

<details>
<summary>Deeper answer</summary>

Use TempData for one-time messages and data passed across a redirect. Use session for data that must last, like a cart in an old app. Both put load on server memory, or on the session store. Both cause trouble in web farms if not set up for it. Modern apps keep most state in the database or a cache like Azure Cache for Redis, and keep session small.

</details>

**Follow-ups:**
- Where can you store session in a web farm? (SQL Server, Redis, State Server)
- What is the default session timeout in ASP.NET? (20 minutes)

**Avoid saying:** "TempData is a different store from session." In MVC 5 it uses session by default.

## Mistakes in real projects

1. **ViewBag message before a redirect.** The message never shows. Fix: use TempData.
2. **Dropdown lists missing after a failed POST.** Lists are not posted back, so `View(vm)` crashes on `null`. Fix: reload the lists before returning the view.
3. **Big objects in TempData or session.** Memory grows, or the Core cookie gets too large. Fix: store an ID and load the data again.
4. **EF entities as models in forms.** Users can post extra fields and change them. Fix: use a view model with only the editable fields.
5. **Typos in ViewBag names.** `ViewBag.Titel` gives `null` and no error. Fix: use a view model property, or a constant for the key.

## Compare with

| | TempData | Session |
| --- | --- | --- |
| Lives for | Until read, then end of that request | Whole user session |
| Cleans itself | Yes | No, you remove values |
| MVC 5 storage | Session (default) | In-proc, State Server or SQL Server |
| Core storage | Cookie (default) or session | Session middleware with a cache |
| Good for | Flash messages after redirect | Data that must last across many pages |

## Where I used this

- Where did you use TempData in your app? A success message, a wizard step, or something else?
- Did you ever lose a message after a redirect? How did you fix it?
- Did your project use view models or EF entities in views? What problems did you see?
- Did your app run on more than one server? How did that affect session and TempData?

## Remember this

- ViewData = dictionary. ViewBag = dynamic wrapper over the same data. Both last one request.
- TempData survives a redirect. Read marks it; it is deleted at the end of that request.
- `Keep` saves a read value for one more request. `Peek` reads without marking.
- MVC 5 TempData uses session. Core 2.0 and later uses a cookie.
- Use a view model for the main data; ViewBag only for small extras like the title.
