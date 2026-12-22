# XSS, CSRF and CORS across the stack

> Type: A · Level: Mid · Asked in: backend, frontend, full stack · Checked on: 2026-12-22

## Why this exists

A user writes a comment that contains a script. Every person who opens the page runs it, and it sends their data away. In another case, you are logged in to your bank. A different site makes your browser send a transfer request.

Then a developer sees a "CORS error" and allows every origin to make it go away. These three topics are often mixed up.

## The idea in plain words

- **XSS** (cross-site scripting): someone slips their instructions into your page, like a fake notice on your society's board.
- **CSRF** (cross-site request forgery): someone gets your signed cheque sent without you meaning it.
- **CORS** (cross-origin resource sharing): the gate rule that says which outside addresses may read replies.

An **origin** is the scheme, host and port together, such as `https://app.example.com:443`.

## How it works

**XSS** has three types.

1. **Stored:** the bad text is saved in the database and shown to others.
2. **Reflected:** it comes in a link and is shown straight back.
3. **DOM-based:** front-end JavaScript writes it into the page unsafely.

The fix is **output encoding**, which shows input as text, not as code.

**CSRF** works because browsers attach cookies automatically. The fix is a second proof that another site cannot read, called an **antiforgery token**. `SameSite` cookies also help.

**CORS** is a browser rule. By default, a page cannot read replies from another origin. The server can allow chosen origins with response headers. For many requests, the browser first sends an `OPTIONS` request, called a **preflight**.

```mermaid
sequenceDiagram
    participant B as Browser on app.example.com
    participant API as api.example.com
    B->>API: OPTIONS (preflight)
    API-->>B: Access-Control-Allow-Origin and allowed methods
    B->>API: PUT with the real data
    API-->>B: Response
```

CORS does not protect your API from Postman or servers. It only controls browsers.

## Code you would write at work

A tight CORS policy (ASP.NET Core 6 and later):

```csharp
builder.Services.AddCors(o => o.AddPolicy("spa", p => p
    .WithOrigins("https://app.example.com") // exact origins, no trailing slash
    .WithMethods("GET", "POST", "PUT", "DELETE")
    .WithHeaders("Content-Type", "X-XSRF-TOKEN")
    .AllowCredentials()));

var app = builder.Build();
app.UseCors("spa"); // after routing, before authentication
```

Antiforgery for an Angular app that uses cookie login:

```csharp
builder.Services.AddAntiforgery(o => o.HeaderName = "X-XSRF-TOKEN");

app.MapGet("/api/antiforgery", (IAntiforgery antiforgery, HttpContext http) =>
{
    var tokens = antiforgery.GetAndStoreTokens(http);
    // Angular reads this cookie, so it must not be HttpOnly.
    http.Response.Cookies.Append("XSRF-TOKEN", tokens.RequestToken!,
        new CookieOptions { HttpOnly = false, Secure = true });
    return Results.NoContent();
});
```

The server must still validate the token on unsafe requests, for example with `IAntiforgery.ValidateRequestAsync`. Angular `HttpClient` copies the cookie into the header for same-origin, changing requests.

In Angular, the danger is turning protection off:

```typescript
// Angular cleans this binding: scripts are removed
// <div [innerHTML]="article.body"></div>

// Dangerous with user content: this skips the cleaning
this.sanitizer.bypassSecurityTrustHtml(article.body);
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: WebForms | `<%: %>` encodes, `<%= %>` does not. Request validation blocks some input. | "Request validation is a help, not the fix." |
| .NET Framework 4.x: MVC 5 | Razor encodes. `@Html.AntiForgeryToken()` plus `[ValidateAntiForgeryToken]`. | "We add both the token and the attribute." |
| .NET Framework 4.x: Web API 2 | `[EnableCors]` from the Web API CORS package. | "CORS is enabled per controller or globally." |
| ASP.NET Core | CORS policies, automatic antiforgery in Razor Pages and form tag helpers. | "APIs with cookie auth need their own antiforgery setup." |
| AngularJS to Angular | Both sanitize HTML bindings. Modern Angular escapes by default. | "I avoid bypassSecurityTrust on user content." |

## Interview questions

### Q1. What is XSS and how do you prevent it?

**Say this first:** XSS means an attacker's script runs in another user's browser. I encode output, which Razor and Angular do by default. I never mark user content as trusted HTML.

<details>
<summary>Deeper answer</summary>

If users may write rich text, clean it with a tested sanitizer. Add a **Content Security Policy (CSP)**, a header that limits where scripts may come from. Mark session cookies `HttpOnly` so scripts cannot read them.

</details>

**Follow-ups:**
- What are the three types?
- What does `@Html.Raw` do?

**Avoid saying:** "We check for the word script." There are many ways to run code without it.

### Q2. What is CSRF and how do you prevent it?

**Say this first:** CSRF tricks a logged-in user's browser into sending a request they did not intend. It works with cookies, which are sent automatically. I use antiforgery tokens and `SameSite` cookies.

<details>
<summary>Deeper answer</summary>

The attacking site can send the request but cannot read your token. Never change data on a GET request. `SameSite=Lax` blocks cookies on most cross-site POSTs.

</details>

**Follow-ups:**
- Does an API that uses a bearer token in a header need this? (Usually no, as the browser does not add it.)
- Can XSS defeat CSRF protection? (Yes.)

**Avoid saying:** "HTTPS stops CSRF." HTTPS protects the pipe, not the intent.

### Q3. What is CORS?

**Say this first:** Browsers block a page from reading responses from another origin. CORS lets the server say which origins are allowed. It is set on the API, not in Angular.

<details>
<summary>Deeper answer</summary>

`http` and `https`, or two ports, are different origins. In local Angular development, the CLI proxy avoids CORS by making calls look same-origin.

</details>

**Follow-ups:**
- What is a preflight request?
- Why does it work in Postman but not in the browser?

**Avoid saying:** "I fix CORS in Angular by adding headers." The server must send them.

### Q4. Why is "allow any origin" risky?

**Say this first:** It lets any website read your API's replies from a browser. With cookies, that is very dangerous. ASP.NET Core does not allow any origin together with credentials.

<details>
<summary>Deeper answer</summary>

Some teams get around it by echoing back whatever origin arrives. That is the same hole. List exact origins per environment in configuration.

</details>

**Follow-ups:**
- When is any origin fine? (A public, read-only API with no login.)
- Is CORS a form of authentication? (No.)

**Avoid saying:** "CORS protects the server from attackers." It only guides browsers.

### Q5. How does Angular protect you, and where does it not?

**Say this first:** Angular treats bound values as text and sanitizes HTML and URLs. It does not protect you if you bypass the sanitizer or touch the DOM directly. It also cannot fix server flaws.

<details>
<summary>Deeper answer</summary>

Risky spots: `bypassSecurityTrust...`, `ElementRef.nativeElement.innerHTML`, and building templates from user input. Use AOT builds, which are the default.

</details>

**Follow-ups:**
- When is bypass justified? (Content you fully control, after review.)
- What is Trusted Types?

**Avoid saying:** "Angular apps cannot have XSS." They can.

### Q6. What do `HttpOnly`, `Secure` and `SameSite` mean?

**Say this first:** `HttpOnly` hides the cookie from JavaScript. `Secure` sends it only over HTTPS. `SameSite` controls whether it is sent on requests from other sites.

<details>
<summary>Deeper answer</summary>

`Strict` sends it only for your own site. `Lax` also sends it when the user follows a link to you. `None` sends it everywhere and requires `Secure`. A "site" is wider than an origin: subdomains usually share a site.

</details>

**Follow-ups:**
- Which values for a login cookie?
- What breaks with `Strict`? (Users arriving from a link may look logged out.)

**Avoid saying:** "`HttpOnly` stops CSRF." It stops scripts from reading, not the browser from sending.

### Q7. An interviewer shows a CORS error. How do you debug it?

**Say this first:** I open the network tab and look at the preflight. I check the origin, method and headers against the server policy. I also check whether the server really failed with a 500.

<details>
<summary>Deeper answer</summary>

A server error can lose the CORS headers, so the browser reports CORS. On IIS, the `OPTIONS` request can be blocked before it reaches the app. A trailing slash in the allowed origin also breaks the match.

</details>

**Follow-ups:**
- Where does `UseCors` go in the pipeline?
- Why does a simple GET work but a PUT fail?

**Avoid saying:** "I install a browser extension to disable CORS." Your users will not have it.

## Mistakes in real projects

- **Showing database text with `Html.Raw`.** Stored XSS. Fix: let Razor encode.
- **State change through GET links.** Easy CSRF. Fix: use POST, PUT or DELETE.
- **CORS copied from a blog with wildcards.** Fix: exact origins from configuration.
- **Token cookie set, but the server never validates it.** Fix: add validation and test without the header.

## Compare with

| | XSS | CSRF | CORS |
| --- | --- | --- | --- |
| What it is | An attack | An attack | A browser rule |
| Abuses or controls | Your page runs their code | Your cookie sends their request | Who may read replies |
| Main fix or tool | Encode output, CSP | Token, `SameSite` | Allow list on the server |

See [CORS, antiforgery and security headers](../05-aspnet-core/cors-antiforgery-and-security-headers.md) and [Security in Angular](../07-angular/security-in-angular.md).

## Where I used this

- How did your app log in: cookie or bearer token? What did that mean for CSRF?
- Did you show user-written HTML? How did you clean it?
- Which CORS error did you fix, and what was the real cause?
- Did a security test report XSS or CSRF? What did you change?

## Remember this

- XSS: encode output, never trust user HTML.
- CSRF: matters when cookies carry the login.
- CORS: a browser rule set by the server, not a shield.
- Cookie flags: `HttpOnly`, `Secure`, `SameSite`.
