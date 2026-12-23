# Authentication and authorization in MVC 5

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An HR portal shows salary slips. Anyone on the internet can open `/Payslip/View/101`. That is a data leak. The app must know who the user is. It must also check what that user may see.

These are two different questions. "Who are you?" is **authentication**. "What may you do?" is **authorization**. MVC 5 apps answer them with cookies, the `[Authorize]` attribute and roles or claims.

## The idea in plain words

Think of a housing society gate. The security guard checks your photo ID and writes your name in the register. Then the guard gives you a visitor pass. Inside, a lift for "Members only" lets in only people with a member pass.

- Showing the ID at the gate is **authentication**.
- The visitor pass is the **authentication cookie**. You show it again on every visit.
- The "Members only" lift is **authorization**, here `[Authorize(Roles = "Member")]`.

**Authentication** finds out who the user is. **Authorization** decides if that known user may run an action. Authentication always comes first.

## How it works

MVC 5 apps use one of three ways to sign users in.

1. **Forms authentication.** This is the older way, from ASP.NET 2.0. After you check the password, you call `FormsAuthentication.SetAuthCookie`. It writes an encrypted cookie, named `.ASPXAUTH` by default. On each request, `FormsAuthenticationModule` reads the cookie and sets `HttpContext.User`.
2. **ASP.NET Identity with OWIN cookie middleware.** This is what the MVC 5 project template in Visual Studio 2013 and later uses. OWIN is a small standard that lets middleware run inside IIS. `UseCookieAuthentication` in `Startup.Auth.cs` reads and writes the cookie. `SignInManager` checks the password from the database.
3. **Windows authentication.** IIS checks the user's Windows (Active Directory) login. This is common for office intranet apps. No login page is needed.

Then authorization runs. It uses the user that step 1, 2 or 3 created.

1. The `[Authorize]` filter runs before the action. A **filter** is code that runs before or after an action.
2. If the user is not logged in, it returns **401 Unauthorized**.
3. The cookie module sees the 401. It changes it to a **302 redirect** to the login page, with a `ReturnUrl`.
4. If the user is logged in and has the role, the action runs.

```mermaid
flowchart TD
    R[Request with cookie] --> M[Cookie module reads cookie]
    M --> U[HttpContext.User is set]
    U --> A{Authorize filter}
    A -->|not logged in| X[401]
    X --> L[302 redirect to /Account/Login]
    A -->|wrong role| Y[401 by default]
    A -->|allowed| C[Action runs]
```

A few words you will hear:

- A **claim** is one fact about the user, like name, email or role.
- A **principal** is the user object. `ClaimsPrincipal` holds one or more identities, and each identity holds claims. Since .NET 4.5, the built-in principal classes all inherit from `ClaimsPrincipal`.
- **CSRF** (cross-site request forgery) is when another site makes the user's browser post a form to your app. The browser sends the cookie, so the post looks real. `@Html.AntiForgeryToken()` and `[ValidateAntiForgeryToken]` stop it.

## Code you would write at work

Forms authentication in `web.config` (MVC 5 on .NET Framework 4.x):

```xml
<system.web>
  <!-- timeout is in minutes; slidingExpiration resets it on activity -->
  <authentication mode="Forms">
    <forms loginUrl="~/Account/Login" timeout="30" slidingExpiration="true" requireSSL="true" />
  </authentication>
  <httpCookies httpOnlyCookies="true" requireSSL="true" />
</system.web>
```

A login action with forms authentication:

```csharp
[HttpPost, AllowAnonymous, ValidateAntiForgeryToken]
public ActionResult Login(LoginViewModel model, string returnUrl)
{
    if (!ModelState.IsValid) return View(model);
    if (!_userService.IsValid(model.UserName, model.Password)) // hashed password check
    {
        ModelState.AddModelError("", "Wrong user name or password.");
        return View(model);
    }
    FormsAuthentication.SetAuthCookie(model.UserName, model.RememberMe);
    // Url.IsLocalUrl stops an open redirect to another site
    if (Url.IsLocalUrl(returnUrl)) return Redirect(returnUrl);
    return RedirectToAction("Index", "Home");
}
```

The OWIN cookie setup from the MVC 5 template with ASP.NET Identity:

```csharp
// App_Start/Startup.Auth.cs
app.UseCookieAuthentication(new CookieAuthenticationOptions
{
    AuthenticationType = DefaultAuthenticationTypes.ApplicationCookie,
    LoginPath = new PathString("/Account/Login"),
    ExpireTimeSpan = TimeSpan.FromMinutes(30),
    SlidingExpiration = true
});
```

Authorization with attributes:

```csharp
[Authorize]                         // every action needs login
public class PayrollController : Controller
{
    public ActionResult MyPayslips() { return View(); }

    [Authorize(Roles = "HR,Admin")] // HR OR Admin
    public ActionResult AllPayslips() { return View(); }

    [AllowAnonymous]                // public page inside a locked controller
    public ActionResult Holidays() { return View(); }
}
```

A fix for a known problem: a logged-in user without the role is sent to the login page again. This filter returns 403 instead:

```csharp
public class RoleAuthorizeAttribute : AuthorizeAttribute
{
    protected override void HandleUnauthorizedRequest(AuthorizationContext ctx)
    {
        if (ctx.HttpContext.User.Identity.IsAuthenticated)
            ctx.Result = new HttpStatusCodeResult(403); // known user, no permission
        else
            base.HandleUnauthorizedRequest(ctx);        // unknown user: 401, then login page
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET 2.0 to 4.x, WebForms and early MVC | Forms authentication with the **Membership** provider (`SqlMembershipProvider`) and `RoleProvider`. Rules in `<authorization>` in `web.config`. | "Older apps used forms auth with SqlMembershipProvider and roles in web.config." |
| ASP.NET MVC 4 | **SimpleMembership** in the template. `[AllowAnonymous]` was added. | "MVC 4 gave us AllowAnonymous, so we could lock everything globally." |
| ASP.NET MVC 5 (VS 2013 and later) | **ASP.NET Identity** with OWIN cookie middleware. Claims-based. Social logins and two-factor in Identity 2. MVC 5 also adds **authentication filters** (`IAuthenticationFilter`) and `[OverrideAuthorization]`. | "Our MVC 5 app used ASP.NET Identity on SQL Server with the OWIN cookie." |
| MVC 5 with Azure AD | OWIN OpenID Connect middleware (`UseOpenIdConnectAuthentication`) for single sign-on with Microsoft Entra ID (formerly Azure AD). | "For company login we used OpenID Connect with Entra ID, and the app kept its own cookie." |
| ASP.NET Core 1.0 to 10 and later | `AddAuthentication().AddCookie()` or `AddJwtBearer()`, then `UseAuthentication()` and `UseAuthorization()` middleware. **Policy-based authorization** with `AddPolicy` and `[Authorize(Policy = "...")]`. ASP.NET Core Identity replaces ASP.NET Identity 2. | "In Core, the same ideas are middleware. We use policies instead of hard-coded role strings." |

## Interview questions

### Q1. What is the difference between authentication and authorization?

**Say this first:** Authentication checks who the user is, for example with a user name and password. Authorization checks what that user may do, for example with roles. Authentication comes first, because you cannot check rights for an unknown user.

<details>
<summary>Deeper answer</summary>

In MVC 5, authentication happens early in the pipeline. A module reads the cookie or the Windows token and sets `HttpContext.User`. Authorization happens later, in the `[Authorize]` filter, just before the action. A failed authentication gives 401. A failed authorization should give 403, but MVC 5's `AuthorizeAttribute` returns 401 in both cases by default.

</details>

**Follow-ups:**
- Which HTTP status codes do you use for each?
- Where in the pipeline does each one run?

**Avoid saying:** "They are the same thing." Interviewers ask this to check you know the difference.

### Q2. How does forms authentication work?

**Say this first:** After a correct password, we call `FormsAuthentication.SetAuthCookie`. It creates an encrypted ticket in a cookie. On each request, `FormsAuthenticationModule` decrypts the cookie and sets `HttpContext.User`. If there is no valid cookie, a 401 is turned into a redirect to the login page.

<details>
<summary>Deeper answer</summary>

The ticket holds the user name, the expiry time and optional user data. ASP.NET encrypts and signs it with the **machine key**. In a web farm, every server must share the same `<machineKey>` in `web.config`. Otherwise a cookie made on one server fails on another. `timeout` sets the life in minutes. With `slidingExpiration="true"`, the ticket renews when the user is active. `FormsAuthentication.SignOut()` removes the cookie on logout.

</details>

**Follow-ups:**
- What happens in a load-balanced setup on Azure VMs or App Service with many instances?
- How do you keep the cookie safe? (`requireSSL`, `httpOnlyCookies`)

**Avoid saying:** "The password is stored in the cookie." Only a ticket with the user name is stored, and it is encrypted.

### Q3. How do `[Authorize]`, `[AllowAnonymous]` and roles work together?

**Say this first:** `[Authorize]` on a controller or globally means the user must be logged in. `[AllowAnonymous]` on one action opens just that action. `[Authorize(Roles = "HR,Admin")]` means HR or Admin. Two separate `[Authorize]` attributes with different roles mean the user needs both.

<details>
<summary>Deeper answer</summary>

Many teams add `filters.Add(new AuthorizeAttribute())` in `FilterConfig`. Then every action is locked by default. They mark the login and public pages with `[AllowAnonymous]`. This is safer than remembering to add `[Authorize]` everywhere.

Role strings in many attributes are hard to change. A cleaner way is a custom attribute with a permission name, or claims checks. Inside code, use `User.IsInRole("HR")` for small checks, like showing a button.

</details>

**Follow-ups:**
- How do you lock every action by default?
- Can you hide a menu item for users without a role? (`User.IsInRole` in the view, but always also check on the server)

**Avoid saying:** "Hiding the button is enough security." Users can call the URL directly.

### Q4. What is ASP.NET Identity, and how is it different from Membership?

**Say this first:** ASP.NET Identity is the user system in the MVC 5 template. It stores users in SQL Server through Entity Framework, and you can change the schema. It is claims-based and runs as OWIN middleware. The old Membership provider had a fixed schema and was harder to extend.

<details>
<summary>Deeper answer</summary>

Identity uses `UserManager` for users and passwords, `RoleManager` for roles and `SignInManager` for sign-in. `PasswordSignInAsync` returns a `SignInStatus` such as `Success`, `LockedOut` or `Failure`. Passwords are stored as salted hashes. Identity 2 adds lockout, two-factor login, email confirmation and external logins like Google. The template also sets `<authentication mode="None" />` and removes the `FormsAuthentication` module. So the OWIN cookie does the work, not forms auth.

</details>

**Follow-ups:**
- How do you add a custom column, like EmployeeCode, to the user table?
- How do you add a claim at login?

**Avoid saying:** "Identity is the same as forms authentication." They are separate systems.

### Q5. A logged-in user without the role is sent to the login page. Why, and how do you fix it?

**Say this first:** MVC 5's `AuthorizeAttribute` returns 401 for both "not logged in" and "no permission". The cookie module turns every 401 into a redirect to the login page. The fix is a custom attribute that returns 403 when the user is already authenticated.

<details>
<summary>Deeper answer</summary>

Override `HandleUnauthorizedRequest` and check `User.Identity.IsAuthenticated`. If true, set `HttpStatusCodeResult(403)` or show an "Access denied" view. This also helps AJAX calls. They get a clear 403 instead of the HTML of the login page with status 200. The code is in the section above.

</details>

**Follow-ups:**
- What does an AJAX call get when the session expires?
- How did ASP.NET Core fix this? (separate challenge and forbid, with an `AccessDeniedPath`)

**Avoid saying:** "It is a browser bug." It is the default MVC 5 behaviour.

### Q6. What is CSRF, and how does MVC 5 stop it?

**Say this first:** CSRF is when a bad site makes the user's browser post to our site. The browser sends our cookie, so the request looks real. In MVC 5, we add `@Html.AntiForgeryToken()` in the form and `[ValidateAntiForgeryToken]` on the POST action.

<details>
<summary>Deeper answer</summary>

The helper writes a hidden field and a matching cookie. The filter checks that both are present and match. A bad site cannot read our page, so it cannot know the token. For AJAX posts from jQuery or Angular, send the token in a header and check it in a custom filter. CSRF matters for cookie login. It does not apply in the same way to APIs that use a bearer token in the `Authorization` header.

</details>

**Follow-ups:**
- Do you need anti-forgery tokens for a JWT API?
- What does `SameSite` on a cookie do?

**Avoid saying:** "HTTPS stops CSRF." HTTPS protects data in transit, not forged requests.

### Q7. How would you add single sign-on with Microsoft Entra ID (Azure AD) to an MVC 5 app?

**Say this first:** We use the OWIN OpenID Connect middleware with the cookie middleware. The user is sent to the Microsoft login page. Entra ID sends back a token. The middleware checks it and writes our own cookie, so later requests do not go back to Microsoft.

<details>
<summary>Deeper answer</summary>

In `Startup.Auth.cs` you call `app.UseCookieAuthentication(...)` and then `app.UseOpenIdConnectAuthentication(...)` with the client ID, tenant and redirect URI. You register the app in the Entra ID portal first. Group or app role claims can come in the token. If you map the role claim type, `[Authorize(Roles = "...")]` still works. Keep the client secret in Azure Key Vault or App Service settings, not in source control.

</details>

**Follow-ups:**
- What is the difference between OpenID Connect and OAuth 2.0?
- Where do you keep the client secret?

**Avoid saying:** "We store the Azure password in web.config." Never store secrets in source control.

### Q8. How do you keep the authentication cookie safe?

**Say this first:** Use HTTPS only, with `requireSSL`. Mark the cookie `HttpOnly`, so JavaScript cannot read it. Keep the timeout short with sliding expiration. Use the same machine key on all servers, and keep it secret.

<details>
<summary>Deeper answer</summary>

`HttpOnly` reduces damage from XSS (cross-site scripting), because a script cannot steal the cookie. `requireSSL` stops the cookie from going over plain HTTP. Add `[RequireHttps]` or an HTTPS redirect at IIS or Azure App Service. On logout, sign out and also clear session data. For sensitive apps, also check `Url.IsLocalUrl(returnUrl)` to stop open redirects.

</details>

**Follow-ups:**
- What is an open redirect?
- What is XSS, and how does Razor help? (Razor HTML-encodes output with `@`)

**Avoid saying:** "We store the user ID in a plain cookie." Anyone can change a plain cookie.

### Q9. How do you write a custom authorization attribute?

**Say this first:** I derive from `AuthorizeAttribute` and override `AuthorizeCore` with my own rule. It returns true or false. If it returns false, `HandleUnauthorizedRequest` decides the answer, such as 401 or 403.

<details>
<summary>Deeper answer</summary>

```csharp
public class PermissionAttribute : AuthorizeAttribute
{
    private readonly string _permission;
    public PermissionAttribute(string permission) { _permission = permission; }

    protected override bool AuthorizeCore(HttpContextBase httpContext)
    {
        if (!base.AuthorizeCore(httpContext)) return false;   // must be logged in
        var user = (ClaimsPrincipal)httpContext.User;
        return user.HasClaim("permission", _permission);      // our own rule
    }
}
// [Permission("payroll.view")] on a controller or action
```

`AuthorizeCore` can also run for cached pages. So keep it fast, and do not depend on the action's data there. For a rule about one record, check inside the action or the service.

</details>

**Follow-ups:**
- What is the difference between a role check and a permission check?
- How do you stop a user from reading another user's payslip by changing the ID?

**Avoid saying:** "`[Authorize]` stops users from seeing each other's records." It only checks login and roles. You must also check who owns the record.

## Mistakes in real projects

1. **Checking roles only in the view.** The button is hidden, but the action has no `[Authorize]`. Fix: always protect the action on the server.
2. **Open redirect after login.** The code does `Redirect(returnUrl)` without a check. An attacker sends a link that ends on a fake site. Fix: use `Url.IsLocalUrl(returnUrl)`.
3. **Different machine keys on each server.** Users get logged out at random behind a load balancer. Fix: set one `<machineKey>` for all servers, from a secure config source.
4. **Missing anti-forgery tokens on POST forms.** Fix: add `@Html.AntiForgeryToken()` and `[ValidateAntiForgeryToken]`, or a global filter for POST actions.
5. **Both forms auth and OWIN cookie active.** Redirects loop or users stay logged in after logout. Fix: use one system. The Identity template sets `<authentication mode="None" />`.

## Compare with

| | Forms authentication | ASP.NET Identity + OWIN cookie | Windows authentication |
| --- | --- | --- | --- |
| Who checks the password | Your code | `SignInManager` with SQL Server | IIS and Active Directory |
| Where the login is kept | `.ASPXAUTH` cookie | OWIN cookie with claims | Windows token on each request |
| Good for | Older apps | Public apps, new MVC 5 apps | Office intranet apps |
| Moves to Core as | Cookie authentication | ASP.NET Core Identity | `AddNegotiate()` or IIS Windows auth |

## Where I used this

- Which login system did your MVC 5 app use: forms auth, Identity, Windows or Entra ID?
- How did you store roles or permissions in SQL Server, and how did you check them?
- Did you ever fix a login loop, a logout problem or a 401 vs 403 bug? What was the cause?
- Did you lock all actions with a global `[Authorize]` filter?

## Remember this

- Authentication = who you are. Authorization = what you may do.
- `[Authorize]` checks login, `[Authorize(Roles = "A,B")]` means A or B, `[AllowAnonymous]` opens one action.
- MVC 5 returns 401 for both cases. Override `HandleUnauthorizedRequest` to return 403.
- Forms auth uses `.ASPXAUTH`. The MVC 5 template uses ASP.NET Identity with the OWIN cookie.
- Always use anti-forgery tokens on POST forms, and check `Url.IsLocalUrl` on redirects.
