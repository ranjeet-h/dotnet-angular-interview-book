# CORS, antiforgery and security headers

> Type: A · Level: Mid · Asked in: backend, frontend, full stack · Checked on: 2026-12-22

## Why this exists

Your Angular app runs on `http://localhost:4200`. Your API runs on `https://localhost:5001`. The first API call fails in the browser with "blocked by CORS policy". Postman works fine, so the team is confused.

Later, the app goes live with cookie login. A security tester shows that a bad website can submit a form to your API, and the browser sends your user's cookie with it. Then the tester's scan lists missing headers: no HSTS, no Content-Security-Policy, no X-Content-Type-Options.

These three topics protect the browser side of your app. Interviewers ask about them together.

## The idea in plain words

**CORS** is like a gated society. A visitor from another society (another **origin**) comes to the gate. The guard calls the flat owner. Only if the owner says "yes, let this visitor in" does the guard open the gate. The guard is the browser. The flat owner is your API, which answers with CORS headers.

**Antiforgery** is like a cheque with a signature. The bank does not pay just because the cheque has your account number. It also checks the signature, which only you can make. A forged form from another site has your cookie, but not the secret token.

**Security headers** are like instructions printed on a medicine strip. "Do not use after this date." "Keep away from children." The browser reads these lines and follows them.

- **CORS (Cross-Origin Resource Sharing):** headers from the server that tell the browser which other origins may read its responses.
- **Antiforgery:** a secret token that proves a request came from your own page. It stops **CSRF** attacks.
- **Security headers:** response headers that turn on browser protections.

## How it works

An **origin** is the scheme, host and port together. `http://localhost:4200` and `https://localhost:5001` are different origins, because the scheme and port differ.

**CORS steps:**

1. The browser's **same-origin policy** blocks JavaScript from reading responses from another origin.
2. For a "simple" request (GET, or a POST with a form content type), the browser sends it with an `Origin` header. It checks the response for `Access-Control-Allow-Origin`.
3. For other requests, the browser first sends a **preflight**. A preflight is an `OPTIONS` request that asks "may I send PUT with an Authorization header?". JSON bodies, `Authorization` headers, PUT and DELETE all trigger a preflight.
4. The API answers with allowed origins, methods and headers. If the answer matches, the browser sends the real request.
5. CORS is enforced only by browsers. Postman, curl and server-to-server calls ignore it.

```mermaid
sequenceDiagram
    participant B as Browser (Angular on :4200)
    participant API as API (:5001)
    B->>API: OPTIONS /api/orders (Origin, Access-Control-Request-Method: PUT)
    API-->>B: 204 + Access-Control-Allow-Origin: http://localhost:4200
    B->>API: PUT /api/orders/5 (Authorization, JSON)
    API-->>B: 200 + Access-Control-Allow-Origin
    Note over B: Browser lets the Angular code read the response
```

**CSRF (Cross-Site Request Forgery) steps:**

1. The user logs in to your site. The browser stores the auth cookie.
2. The user opens a bad site. It has a hidden form that posts to your `/api/transfer`.
3. The browser sends your cookie with that post, because cookies go with every request to your domain.
4. Your API sees a valid cookie and runs the transfer.

**Antiforgery** stops step 4. Your app puts a secret token in a cookie and asks for the same token in a header or form field. The bad site cannot read your cookie, so it cannot send the header. **SameSite** cookies also help. With `SameSite=Lax` or `Strict`, the browser does not send the cookie on most cross-site posts.

If your API uses JWT in the `Authorization` header and no auth cookie, CSRF is not a risk. The browser does not add that header by itself.

## Code you would write at work

CORS for an Angular app (ASP.NET Core 6 and later):

```csharp
builder.Services.AddCors(options =>
{
    options.AddPolicy("Angular", policy => policy
        .WithOrigins("http://localhost:4200", "https://app.contoso.com") // exact origins, no "*"
        .AllowAnyHeader()
        .AllowAnyMethod()
        .AllowCredentials()); // needed only if Angular sends cookies (withCredentials)
});

var app = builder.Build();
app.UseRouting();
app.UseCors("Angular");    // after routing, before auth, so preflight gets CORS headers
app.UseAuthentication();
app.UseAuthorization();
app.MapControllers();
```

Read the allowed origins from configuration, so each environment has its own list. `AllowAnyOrigin()` together with `AllowCredentials()` is not allowed, and ASP.NET Core throws an error.

Antiforgery for an Angular app that uses cookie login (ASP.NET Core 6 and later):

```csharp
builder.Services.AddAntiforgery(o => o.HeaderName = "X-XSRF-TOKEN"); // the header Angular sends

// After login, give the browser a token cookie that Angular can read.
app.MapGet("/api/antiforgery/token", (IAntiforgery antiforgery, HttpContext context) =>
{
    var tokens = antiforgery.GetAndStoreTokens(context);
    context.Response.Cookies.Append("XSRF-TOKEN", tokens.RequestToken!,
        new CookieOptions { HttpOnly = false, Secure = true, SameSite = SameSiteMode.Strict });
    return Results.NoContent();
}).RequireAuthorization();

// On controllers: check the token on every POST, PUT and DELETE.
// Use AddControllersWithViews: plain AddControllers() does not register the antiforgery filter.
builder.Services.AddControllersWithViews(o => o.Filters.Add(new AutoValidateAntiforgeryTokenAttribute()));
```

Angular's `HttpClient` reads the `XSRF-TOKEN` cookie and sends `X-XSRF-TOKEN` on POST, PUT, PATCH and DELETE. It does this only for relative URLs, so same-origin calls:

```typescript
// app.config.ts (Angular 15 and later). These are the default names, shown for clarity.
provideHttpClient(
  withXsrfConfiguration({ cookieName: 'XSRF-TOKEN', headerName: 'X-XSRF-TOKEN' })
)
```

Security headers with a small middleware (ASP.NET Core, any version):

```csharp
if (!app.Environment.IsDevelopment())
{
    app.UseHsts();           // tells browsers: use HTTPS only for this site
}
app.UseHttpsRedirection();   // sends HTTP requests to HTTPS

app.Use(async (context, next) =>
{
    var h = context.Response.Headers;
    h["X-Content-Type-Options"] = "nosniff";             // do not guess file types
    h["X-Frame-Options"] = "DENY";                       // no showing our pages in iframes
    h["Referrer-Policy"] = "strict-origin-when-cross-origin";
    h["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'"; // test before go-live
    await next();
});
```

Remove the `Server: Kestrel` header with `builder.WebHost.ConfigureKestrel(o => o.AddServerHeader = false);`.

The same ideas in .NET Framework 4.x. Web API 2 CORS uses the `Microsoft.AspNet.WebApi.Cors` package:

```csharp
// WebApiConfig.Register
config.EnableCors();

[EnableCors(origins: "https://app.contoso.com", headers: "*", methods: "*")]
public class OrdersController : ApiController { /* ... */ }

// MVC 5 Razor form: @Html.AntiForgeryToken() in the view,
// and [ValidateAntiForgeryToken] on the POST action.
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: MVC 5 | `@Html.AntiForgeryToken()` and `[ValidateAntiForgeryToken]`. Headers added in `web.config` under `<httpProtocol><customHeaders>`. | "In MVC 5 we put the token in every form and the attribute on every POST." |
| .NET Framework 4.x: Web API 2 | CORS with `Microsoft.AspNet.WebApi.Cors` and `[EnableCors]`. Some teams added CORS headers in `web.config`, which breaks preflight handling. | "We used EnableCors in Web API 2, not web.config headers." |
| ASP.NET Core 1.0 and later | `AddCors` and `UseCors` with named policies. `[EnableCors]` and `[DisableCors]`. Antiforgery built in: `[ValidateAntiForgeryToken]`, `[AutoValidateAntiforgeryToken]`, `[IgnoreAntiforgeryToken]`. Razor form tag helpers add the token. `UseHsts` from 2.1. | "Core has CORS and antiforgery built in. Razor forms add the token by themselves." |
| ASP.NET Core 6 and later | Minimal APIs use `.RequireCors("policy")`. | "For minimal APIs we attach CORS per endpoint or globally." |
| ASP.NET Core 8 and later | Antiforgery middleware, `app.UseAntiforgery()`. Minimal APIs that bind forms check the token automatically. | "Since .NET 8, form posts to minimal APIs need an antiforgery token." |
| Angular 2 and later | `HttpClient` sends the XSRF header for same-origin mutating requests. Angular 15 and later configure it with `withXsrfConfiguration`. Older apps use `HttpClientXsrfModule`. | "Angular has CSRF support built in. It works with the ASP.NET Core header name if you set it." |

On **Azure App Service**, there is also a CORS setting in the portal. Use either App Service CORS or your app's CORS, not both. When App Service CORS is on, it takes over and your code's CORS policy is not used.

## Interview questions

### Q1. What is CORS, and why do we need it?

**Say this first:** Browsers block a web page from reading responses from another origin. This is the same-origin policy. CORS lets the server say which other origins may read its responses, by sending headers like `Access-Control-Allow-Origin`. We need it when Angular and the API run on different origins.

<details>
<summary>Deeper answer</summary>

An origin is the scheme, host and port. So `https://app.contoso.com` and `https://api.contoso.com` are different origins. CORS is a browser rule. It does not protect the API from Postman or other servers. It protects users, so a bad site cannot read your API's data with the user's cookies.

</details>

**Follow-ups:**
- Why does the call work in Postman but not in the browser?
- Is CORS a security feature for the server? (No. It relaxes a browser rule.)

**Avoid saying:** "CORS protects my API from other people." It only controls what browsers allow.

### Q2. What is a preflight request?

**Say this first:** It is an `OPTIONS` request the browser sends before the real request. It asks the server whether the method and headers are allowed from this origin. The browser sends it for requests that are not "simple", like PUT, DELETE, a JSON body, or an `Authorization` header.

<details>
<summary>Deeper answer</summary>

The preflight has `Access-Control-Request-Method` and `Access-Control-Request-Headers`. The server answers with `Access-Control-Allow-Methods`, `Access-Control-Allow-Headers` and optionally `Access-Control-Max-Age`. Max-Age lets the browser cache the answer and skip preflights for a while. Preflights must not need authentication. That is why `UseCors` goes before `UseAuthentication`.

</details>

**Follow-ups:**
- Why does every API call show two requests in the Network tab?
- How do you reduce preflights? (Max-Age, or the same origin through a proxy.)

**Avoid saying:** "OPTIONS is a bug, block it." The browser needs it.

### Q3. How do you set up CORS in ASP.NET Core, and what are the common mistakes?

**Say this first:** I add a named policy with `AddCors` and exact origins from config. Then I call `UseCors` after `UseRouting` and before authentication. Common mistakes: wrong middleware order, a trailing slash in the origin, and using `AllowAnyOrigin` with credentials.

<details>
<summary>Deeper answer</summary>

- The origin must match exactly. `http://localhost:4200/` with a slash does not match.
- `AllowAnyOrigin()` plus `AllowCredentials()` is invalid. The CORS spec forbids `*` with credentials, and ASP.NET Core throws.
- If an exception happens, the error response may lack CORS headers. The browser then shows a CORS error, which hides the real 500.
- In development, the Angular CLI proxy (`proxy.conf.json`) can make the API look same-origin, so you need no CORS locally.

</details>

**Follow-ups:**
- How do you allow different origins per environment?
- What does `SetIsOriginAllowedToAllowWildcardSubdomains` do?

**Avoid saying:** "We use AllowAnyOrigin in production to avoid problems." It opens your API to every site.

### Q4. What is CSRF, and how does antiforgery stop it?

**Say this first:** CSRF is when a bad site makes the user's browser send a request to your site. The browser adds your auth cookie, so the request looks real. Antiforgery adds a secret token that the bad site cannot read. The server rejects requests without the right token.

<details>
<summary>Deeper answer</summary>

ASP.NET Core uses a pair: a cookie token and a request token in a form field or header. They are linked, and the request token is tied to the user. The bad site's form gets the cookie automatically, but it cannot read your page to get the request token.

`[AutoValidateAntiforgeryToken]` checks every unsafe method (POST, PUT, PATCH, DELETE) and skips GET. GET requests must never change data. `SameSite=Lax` cookies, the default for many browsers, block most cross-site POSTs too. Antiforgery is the second layer.

</details>

**Follow-ups:**
- Does an API with JWT in the header need antiforgery?
- What does `SameSite=Lax` block, and what does it allow?

**Avoid saying:** "HTTPS stops CSRF." HTTPS encrypts the request; it does not stop the browser sending it.

### Q5. Does an Angular app with JWT need antiforgery tokens?

**Say this first:** Not if the JWT goes in the `Authorization` header and there is no auth cookie. The browser never adds that header by itself, so a bad site cannot send it. If you keep any auth in cookies, like a refresh token or a BFF cookie, then protect those endpoints.

<details>
<summary>Deeper answer</summary>

The refresh endpoint is a common gap. It reads an HttpOnly cookie, so a cross-site POST could call it. The response goes to the bad site's request, but CORS blocks the bad site from reading it. Still, protect it with `SameSite=Strict` and an antiforgery header, or require a custom header. A custom header forces a preflight, which CORS will block.

</details>

**Follow-ups:**
- What is the BFF pattern, and how does it change this?
- How does Angular send the XSRF header?

**Avoid saying:** "SPAs never need CSRF protection." It depends on whether you use cookies.

### Q6. Which security headers do you add, and what do they do?

**Say this first:** HSTS forces HTTPS. Content-Security-Policy limits where scripts and styles can load from, which reduces XSS. X-Content-Type-Options `nosniff` stops the browser guessing file types. X-Frame-Options or CSP `frame-ancestors` stops clickjacking. Referrer-Policy controls what URL is sent to other sites.

<details>
<summary>Deeper answer</summary>

- **Strict-Transport-Security (HSTS):** `UseHsts()`. Do not use it in Development, because it sticks in the browser.
- **Content-Security-Policy (CSP):** the strongest one, and the hardest. Angular apps with inline styles need care. Start with `Content-Security-Policy-Report-Only` to see what would break.
- **X-Frame-Options:** `DENY` or `SAMEORIGIN`. **Clickjacking** means a bad site shows your page in a hidden iframe and tricks the user into clicking.
- **Permissions-Policy:** turns off features like camera or location.
- Remove `Server` and `X-Powered-By` headers, so attackers learn less.
- `X-XSS-Protection` is old. Modern browsers ignore it. Use CSP instead.

</details>

**Follow-ups:**
- How do you roll out CSP without breaking the app?
- What is clickjacking?

**Avoid saying:** "HTTPS is enough, we do not need headers." Headers turn on extra browser defences.

### Q7. What is the difference between CORS and CSRF?

**Say this first:** CORS controls whether a page from another origin can read your response. CSRF is an attack where another site makes the browser send a request with your cookie. CORS does not stop CSRF. A simple form post still reaches the server, and the action runs even if the attacker cannot read the reply.

<details>
<summary>Deeper answer</summary>

The bad site does not need the response. It only needs the action to happen, like a money transfer. So you need antiforgery tokens or SameSite cookies for CSRF. CORS only stops the bad site from reading the reply.

</details>

**Follow-ups:**
- Can a strict CORS policy stop CSRF for JSON APIs? (Partly, because JSON needs a preflight. Do not rely on it.)
- Which one is enforced by the server?

**Avoid saying:** "We set CORS, so CSRF is handled."

## Mistakes in real projects

1. **`AllowAnyOrigin` in production "to fix it fast".** Any site can read your API's responses. Fix: exact origins from configuration.
2. **`UseCors` after `UseAuthorization`.** Preflight gets 401 with no CORS headers, so every call fails. Fix: `UseCors` before authentication.
3. **CORS set in both Azure App Service and the code.** The code's policy is ignored, and the team cannot find why. Fix: pick one.
4. **GET actions that change data.** Antiforgery skips GET, so a link or image tag can delete data. Fix: use POST, PUT or DELETE for changes.
5. **Turning on a strict CSP on release day.** The Angular app shows a blank page. Fix: run `Content-Security-Policy-Report-Only` first and fix the reports.

## Compare with

| | CORS | Antiforgery (CSRF protection) |
| --- | --- | --- |
| Problem it solves | Browser blocks cross-origin reads | Another site triggers actions with your cookie |
| Who enforces it | The browser | Your server |
| Needed when | Angular and API on different origins | You use cookie authentication |
| Main tool | `AddCors`, `UseCors` | Antiforgery token, SameSite cookies |

## Where I used this

- Where did your Angular app and API run? Same origin, or did you need CORS? What origins were allowed?
- Did you use the Angular CLI proxy in development?
- Did your app use cookie login? How did you handle antiforgery for Angular calls?
- Did a security scan or pen test flag missing headers? What did you add?

## Remember this

- Origin = scheme + host + port. CORS is a browser rule; Postman ignores it.
- Preflight = `OPTIONS` before PUT, DELETE, JSON or `Authorization`. Put `UseCors` before auth.
- Never `AllowAnyOrigin` with credentials. Use exact origins from config.
- CSRF needs cookies. Antiforgery tokens and SameSite stop it. JWT in a header is safe from it.
- Key headers: HSTS, CSP, nosniff, frame protection, Referrer-Policy.
