# Server.Transfer vs Response.Redirect, cross-page posting

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

After a user saves an order, you want to show a "Thank you" page. After login, you send them to the dashboard. When a page moves, old links must still work. All of these need you to move the user from one page to another.

WebForms gives you three ways: `Response.Redirect`, `Server.Transfer` and cross-page posting. They look the same to the user, but they work very differently. The wrong one causes lost form data, a wrong URL in the address bar, double orders on refresh, or a hidden security hole. This is one of the most asked WebForms questions in India.

## The idea in plain words

Think of a government office.

- **Response.Redirect** is the clerk saying, "Go to window 5." You walk to window 5 yourself and stand in a new line. Everyone can see you are now at window 5.
- **Server.Transfer** is the clerk taking your file to the back room and getting it done there. You never move. Your token still shows window 2, but the work came from window 5.
- **Cross-page posting** is filling a form at window 2 that is addressed to window 5. When you submit, it goes straight to window 5, and window 5 can read what you wrote.

`Response.Redirect` tells the **browser** to make a new request to a new URL. `Server.Transfer` switches to another page **on the server**, inside the same request. **Cross-page posting** means a button posts the form to a different page instead of the same page.

## How it works

**Response.Redirect:**

1. The server sends back status `302 Found` with a `Location` header holding the new URL.
2. The browser makes a new GET request to that URL. The address bar changes.
3. The new URL can be any site. Form data from the first page is not sent again.
4. By default, `Response.Redirect(url)` calls `Response.End()`, which throws a `ThreadAbortException` to stop the page. Use `Response.Redirect(url, false)` to avoid it.

**Server.Transfer:**

1. The server stops the current page and runs the target page in the same request.
2. The browser does not know. The address bar still shows the first URL.
3. The target must be a page in the same application.
4. Form values and query strings can be kept, so the target page can read them. The target can also read the first page through `PreviousPage`.
5. It saves one round trip, but it also ends the first page with `Response.End()`.

**Cross-page posting (ASP.NET 2.0 and later):**

1. Set `PostBackUrl` on a button. The form posts to that page, not to itself.
2. The target page reads the source page through the `PreviousPage` property.
3. `PreviousPage.IsCrossPagePostBack` is true in this case.
4. Add `<%@ PreviousPageType VirtualPath="~/Order.aspx" %>` to get a strongly typed `PreviousPage`, so you can read its public properties.

```mermaid
sequenceDiagram
    participant B as Browser
    participant A as Order.aspx
    participant T as ThankYou.aspx
    Note over B,T: Response.Redirect
    B->>A: POST Order.aspx
    A-->>B: 302, Location: ThankYou.aspx
    B->>T: GET ThankYou.aspx (URL changes)
    T-->>B: HTML
    Note over B,T: Server.Transfer
    B->>A: POST Order.aspx
    A->>T: Transfer on the server
    T-->>B: HTML (URL still shows Order.aspx)
```

Two more related methods:

- **Server.Execute** runs another page and then comes back to the first page. The output of both pages is sent.
- **Response.RedirectPermanent** (ASP.NET 4.0 and later) sends `301 Moved Permanently`. Search engines then update their links.

## Code you would write at work

Redirect after a save, the safe way (ASP.NET WebForms, .NET Framework 4.x):

```csharp
protected void btnSave_Click(object sender, EventArgs e)
{
    if (!Page.IsValid) return;
    int orderId = OrderService.Save(BuildOrder());

    // Post-Redirect-Get: a refresh on the next page will not save the order again
    Response.Redirect("~/ThankYou.aspx?orderId=" + orderId, false);
    Context.ApplicationInstance.CompleteRequest(); // skip the rest of the pipeline, no ThreadAbortException
}
```

A page that moved for good:

```csharp
// Old URL kept alive for bookmarks and Google; 301 tells them to update
Response.RedirectPermanent("~/products/laptops");
```

Server.Transfer, and reading the first page:

```csharp
// Search.aspx.cs
protected void btnSearch_Click(object sender, EventArgs e)
{
    Server.Transfer("~/Results.aspx"); // same request; URL stays Search.aspx
}

// Results.aspx.cs
protected void Page_Load(object sender, EventArgs e)
{
    var source = PreviousPage as SearchPage; // SearchPage is the class of Search.aspx
    if (source != null)
        lblInfo.Text = "Results for: " + Server.HtmlEncode(source.SearchText);
}
```

Cross-page posting with a strongly typed previous page:

```aspx
<%-- Order.aspx --%>
<asp:TextBox ID="txtName" runat="server" />
<asp:Button ID="btnReview" runat="server" Text="Review" PostBackUrl="~/Review.aspx" />

<%-- Review.aspx --%>
<%@ PreviousPageType VirtualPath="~/Order.aspx" %>
```

```csharp
// Order.aspx.cs: expose a property, so other pages do not depend on control IDs
public string CustomerName { get { return txtName.Text; } }

// Review.aspx.cs
protected void Page_Load(object sender, EventArgs e)
{
    if (PreviousPage != null && PreviousPage.IsCrossPagePostBack)
        lblName.Text = Server.HtmlEncode(PreviousPage.CustomerName); // typed, thanks to PreviousPageType
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET 1.x | `Response.Redirect`, `Server.Transfer`, `Server.Execute`. No cross-page posting. | "In 1.x, you passed data with Transfer and `Context.Items`, or with query strings." |
| ASP.NET 2.0 to 3.5 | Cross-page posting with `PostBackUrl`, `PreviousPage` and `@PreviousPageType`. | "Cross-page posting came in 2.0." |
| ASP.NET 4.0 to 4.8.x | `Response.RedirectPermanent` (301) and `RedirectToRoute`. `Server.TransferRequest` runs the full IIS pipeline again, in integrated mode. | "For SEO we used RedirectPermanent, which sends 301." |
| MVC 5 and Web API 2 | `RedirectToAction`, `Redirect` and `RedirectPermanent` return redirect results. No `Server.Transfer` result built in. Use `Url.IsLocalUrl` to check return URLs. | "In MVC we return `RedirectToAction` after a POST, which is the PRG pattern." |
| ASP.NET Core 1.0 to 10 and later | `Redirect`, `RedirectPermanent`, `LocalRedirect`, `RedirectToAction`. Since Core 2.0, `RedirectPreserveMethod` (307) and `RedirectPermanentPreserveMethod` (308). No `Server.Transfer`. | "Core has no Transfer. For a server-side switch we call a shared service or rewrite the URL with middleware." |

## Interview questions

### Q1. What is the difference between Server.Transfer and Response.Redirect?

**Say this first:** `Response.Redirect` tells the browser to make a new request, so there are two round trips and the URL changes. `Server.Transfer` switches to another page on the server, in the same request, so the URL does not change. Redirect can go to any site; Transfer only to a page in the same application.

<details>
<summary>Deeper answer</summary>

| | Response.Redirect | Server.Transfer |
| --- | --- | --- |
| Round trips | Two | One |
| Address bar | New URL | Old URL |
| Target | Any URL, any site | Page in the same app |
| Form data | Lost (new GET) | Can be kept |
| Bookmark and refresh | Works on the new page | Bookmarks the old URL |
| Security checks for the target | Run again (new request) | Not run again |

Use Redirect after a save, so a refresh does not post again. Use Transfer when you want to hide the real page or pass a lot of data inside one request.

</details>

**Follow-ups:**
- Which one is faster, and why?
- What does `Server.Execute` do?

**Avoid saying:** "Server.Transfer can send the user to Google." It works only inside the same application.

### Q2. Why does Response.Redirect throw a ThreadAbortException?

**Say this first:** `Response.Redirect(url)` calls `Response.End()`, which stops the page by aborting the thread. That throws `ThreadAbortException`. If your redirect is inside a `try` block, your `catch` sees it and may log a fake error. Use `Response.Redirect(url, false)` and then `Context.ApplicationInstance.CompleteRequest()`.

<details>
<summary>Deeper answer</summary>

`ThreadAbortException` is special. Even if you catch it, .NET throws it again at the end of the `catch` block. So the redirect still works, but logs fill with errors. `Server.Transfer` also calls `Response.End()`, so it has the same issue.

With `endResponse: false`, the page code after the redirect still runs. So `return` right after it. `CompleteRequest()` then skips the rest of the pipeline and sends the 302.

</details>

**Follow-ups:**
- What does `CompleteRequest()` do?
- Does `Response.End()` work the same way in ASP.NET Core? (There is no `Response.End` there.)

**Avoid saying:** "It is a bug in ASP.NET." It is how `Response.End` was designed.

### Q3. What is cross-page posting? How does the target page read the values?

**Say this first:** Cross-page posting means a button posts the form to a different page by setting `PostBackUrl`. The target page reads the source page through `PreviousPage`. With `@PreviousPageType`, `PreviousPage` is strongly typed, so you can read public properties instead of using `FindControl`.

<details>
<summary>Deeper answer</summary>

Without `@PreviousPageType`, you use `PreviousPage.FindControl("txtName")` and cast to `TextBox`. With a master page, the control sits inside a `ContentPlaceHolder`. So you must first find the placeholder, then the control inside it.

When you first read `PreviousPage`, ASP.NET creates the source page and runs its lifecycle up to just before `PreRender`. It does not render it. That costs some time, so do not use cross-page posting for heavy pages.

</details>

**Follow-ups:**
- What is `IsCrossPagePostBack`?
- How is `PreviousPage` different after `Server.Transfer`? (it is set, but `IsCrossPagePostBack` is false)

**Avoid saying:** "PreviousPage is the page in the browser history." It is the page that posted to this one, or transferred to it.

### Q4. Is Server.Transfer a security risk?

**Say this first:** It can be. `Server.Transfer` does not run URL authorization again for the target page. So if a public page transfers to an admin page, the user sees the admin page without the admin check. The target page must check permissions itself.

<details>
<summary>Deeper answer</summary>

Authorization rules in web.config, like `<location path="Admin">`, run in the pipeline for the URL the browser asked for. Transfer skips the pipeline for the new page. Safer choices:

- Use `Response.Redirect`, so the new request runs all checks.
- Use `Server.TransferRequest` in IIS integrated mode, which runs the full pipeline for the new URL.
- Check `User.IsInRole(...)` inside the target page too.

</details>

**Follow-ups:**
- What is an open redirect, and how do you prevent it?
- How does `Server.TransferRequest` differ from `Server.Transfer`?

**Avoid saying:** "Transfer is always safer because the URL is hidden." Hiding a URL is not security.

### Q5. What is the difference between a 301 and a 302 redirect?

**Say this first:** 301 means the page moved for good. Browsers and search engines remember the new URL. 302 means a temporary move, so they keep using the old URL. In WebForms, `Response.RedirectPermanent` sends 301 and `Response.Redirect` sends 302.

<details>
<summary>Deeper answer</summary>

Use 301 when you rename a page or move a site, so Google moves the page rank. Use 302 for "after login, go to the dashboard". Browsers cache 301 redirects strongly, so a wrong 301 is hard to undo.

307 and 308 are like 302 and 301, but the browser keeps the same method, like POST. A 302 in practice turns a POST into a GET.

</details>

**Follow-ups:**
- What is the Post-Redirect-Get pattern?
- Which status does `RedirectToAction` return in MVC? (302)

**Avoid saying:** "There is no difference; both move the user."

### Q6. What is the Post-Redirect-Get pattern, and why use it?

**Say this first:** After a POST that saves data, the server redirects to a GET page instead of showing the result directly. If the user presses refresh, the browser repeats only the GET, not the POST. So the order is not saved twice.

<details>
<summary>Deeper answer</summary>

If you show a "Thank you" page from the same POST, or use `Server.Transfer`, a refresh asks "Confirm form resubmission". Then a second order is placed. With `Response.Redirect` to `ThankYou.aspx?orderId=123`, refresh only reloads the thank-you page. Also make the save itself idempotent where you can, for example with a unique order number in SQL Server.

</details>

**Follow-ups:**
- How do you pass a message to the next page after a redirect? (query string, Session, or TempData in MVC)
- What does idempotent mean?

**Avoid saying:** "Disable the browser refresh button." You cannot control the browser.

### Q7. How do you pass data between pages in WebForms?

**Say this first:** Small, non-secret values go in the query string with `Response.Redirect`. Larger or private data goes in Session. With `Server.Transfer`, you can use `Context.Items` or `PreviousPage`. With cross-page posting, you use `PreviousPage`.

<details>
<summary>Deeper answer</summary>

- **Query string:** visible and easy to change, so validate it. Good for IDs.
- **Session:** private and lasts across requests. Remove the value after use.
- **Cookies:** small values that the browser keeps.
- **Context.Items:** lives for one request only, so it works with `Server.Transfer` but not with `Redirect`.
- **PreviousPage:** typed access to the source page, with `@PreviousPageType`.
- **Database:** for anything important, save it and pass the ID.

</details>

**Follow-ups:**
- Why does `Context.Items` not work with `Response.Redirect`?
- How do you stop users from changing an ID in the query string to see another user's order?

**Avoid saying:** "Use Application state to pass data to the next page." It is shared by all users.

## Mistakes in real projects

1. **`Response.Redirect` inside `try` with a broad `catch`.** Logs fill with `ThreadAbortException`. Fix: `Response.Redirect(url, false)` plus `CompleteRequest()`, then `return`.
2. **Using `Server.Transfer` after a save.** Refresh posts again and duplicates orders. Fix: Post-Redirect-Get with `Response.Redirect`.
3. **Transferring to protected pages.** Authorization rules are skipped. Fix: redirect instead, or check roles inside the target page.
4. **Redirecting to a `returnUrl` from the query string without a check.** Attackers send users to fake sites. This is an **open redirect**. Fix: allow only local URLs. Check `Uri.IsWellFormedUriString(url, UriKind.Relative)`, and that it starts with `/` but not `//` or `/\`.
5. **Using `FindControl` on a previous page with a master page.** It returns `null`. Fix: expose public properties and use `@PreviousPageType`.

## Compare with

| | Response.Redirect | Server.Transfer | Server.Execute | Cross-page posting |
| --- | --- | --- | --- | --- |
| New browser request | Yes | No | No | No (one POST) |
| URL in address bar | Target | Source | Source | Target |
| Returns to the first page | No | No | Yes | No |
| Can go to another site | Yes | No | No | No |
| Read source page values | Query string or Session | `PreviousPage`, form, `Context.Items` | Form | `PreviousPage` |

## Where I used this

- Where in your app did you redirect after a save? Did you ever fix a double-submit bug?
- Did you see `ThreadAbortException` in your logs? How did you clean it up?
- Did you use `Server.Transfer` or cross-page posting anywhere? Why that choice?
- Did you ever handle a `returnUrl` after login? How did you make it safe?

## Remember this

- Redirect: 302, two trips, URL changes, any site. Transfer: one trip, same URL, same app.
- `Response.Redirect(url, false)` plus `CompleteRequest()` avoids `ThreadAbortException`.
- `RedirectPermanent` sends 301 for moved pages.
- Cross-page posting: `PostBackUrl`, `PreviousPage`, `@PreviousPageType`.
- Transfer skips authorization for the target page; redirect after a save (PRG).
