# HTTP basics from the browser's side: methods, headers, caching, CORS

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

Your Angular app calls the .NET API and the console shows a red CORS error. The same call works in Postman. A junior developer adds `AllowAnyOrigin` in production to "fix" it.

After a release, users still see the old screens until they press Ctrl+F5. Another team says "make the PUT a POST, it is easier". All three problems come from HTTP rules.

Full stack interviews test HTTP from both sides. This page is about what the **browser** does: which methods it sends, which headers it adds, what it caches, and when it blocks a response.

## The idea in plain words

Think of a courier service.

- The **method** is the kind of job: deliver (POST), fetch (GET), replace (PUT), cancel (DELETE).
- The **headers** are the labels on the parcel: what is inside, who sent it, how to handle it.
- The **status code** is the delivery receipt: delivered, not found, refused.
- **Caching** is the local office keeping a copy, so the next request does not travel to the main office.
- **CORS** is the security guard at a gated society. A visitor from another address can reach the gate. The guard lets them in only if the resident's list allows that visitor.

**HTTP** (HyperText Transfer Protocol) is the set of rules for how a browser asks a server for something and how the server answers. Each request has a method, a URL, headers and an optional body. Each response has a status code, headers and an optional body.

## How it works

**1. Methods.** A method is **safe** if it does not change data. It is **idempotent** if doing it many times has the same effect as doing it once.

| Method | Use | Safe | Idempotent | Has a body |
| --- | --- | --- | --- | --- |
| GET | Read data | Yes | Yes | No |
| HEAD | Like GET, but headers only | Yes | Yes | No |
| POST | Create, or run an action | No | No | Yes |
| PUT | Replace a whole resource | No | Yes | Yes |
| PATCH | Change part of a resource | No | Not always | Yes |
| DELETE | Remove a resource | No | Yes | Usually no |
| OPTIONS | Ask what is allowed (used by CORS preflight) | Yes | Yes | No |

**2. Status codes,** grouped by the first digit:

| Group | Meaning | Common codes |
| --- | --- | --- |
| 1xx | Information | 101 Switching Protocols (WebSockets, SignalR) |
| 2xx | Success | 200 OK, 201 Created, 204 No Content |
| 3xx | Redirect or use cache | 301 Moved Permanently, 302 Found, 304 Not Modified |
| 4xx | Client error | 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 409 Conflict, 429 Too Many Requests |
| 5xx | Server error | 500 Internal Server Error, 502 Bad Gateway, 503 Service Unavailable |

401 means "we do not know who you are", so log in. 403 means "we know you, but you are not allowed".

**3. Headers you must know:**

| Header | Sent by | What it does |
| --- | --- | --- |
| `Content-Type` | Both | Format of the body, like `application/json` |
| `Accept` | Browser | Formats the browser wants back |
| `Authorization` | Browser | Credentials, like `Bearer <token>` |
| `Cookie` / `Set-Cookie` | Browser / Server | Send cookies / create cookies |
| `Origin` | Browser | Which site started the request. Used by CORS |
| `Cache-Control` | Both | Caching rules |
| `ETag` / `If-None-Match` | Server / Browser | A version tag, used to ask "has it changed?" |
| `Location` | Server | Where the new resource is (with 201) or where to go (with 3xx) |

**4. Caching.** The browser keeps responses in its **HTTP cache** and follows `Cache-Control`:

- `max-age=3600`: the copy is fresh for 3600 seconds. The browser uses it with no request at all.
- `no-cache`: you may store it, but you must check with the server before each use.
- `no-store`: never store it. Use this for sensitive data.
- `private`: only the browser may store it, not a shared CDN or proxy.
- `public`: CDNs may store it too.
- `immutable`: it will never change, so do not check again while it is fresh.

When a copy is old, the browser sends `If-None-Match` with the saved `ETag`. If nothing changed, the server answers `304 Not Modified` with no body. The browser reuses its copy.

**5. CORS (Cross-Origin Resource Sharing).** An **origin** is scheme + host + port. `https://app.example.com` and `https://api.example.com` are different origins. By the **same-origin policy**, JavaScript cannot read a response from another origin unless that server allows it.

1. Angular at `https://app.example.com` calls `https://api.example.com/orders`.
2. For a "non-simple" request, the browser first sends a **preflight**: an `OPTIONS` request with `Origin`, `Access-Control-Request-Method` and `Access-Control-Request-Headers`.
3. The API answers with `Access-Control-Allow-Origin`, `Access-Control-Allow-Methods` and `Access-Control-Allow-Headers`.
4. If the answer allows it, the browser sends the real request. If not, the browser blocks it and shows a CORS error.

A request is **simple** (no preflight) only if it meets three rules. It uses GET, HEAD or POST. It adds no custom headers. Its `Content-Type` is form data or plain text. A JSON POST or any request with an `Authorization` header is not simple, so it gets a preflight.

```mermaid
sequenceDiagram
    participant A as Angular app (app.example.com)
    participant B as Browser
    participant S as .NET API (api.example.com)
    A->>B: POST /orders, JSON, Authorization header
    B->>S: OPTIONS /orders (preflight) + Origin
    S-->>B: 204 + Access-Control-Allow-Origin: https://app.example.com
    B->>S: POST /orders (the real request)
    S-->>B: 201 Created + Access-Control-Allow-Origin
    B-->>A: Response is readable
```

CORS is enforced by the browser only. Postman, curl and server-to-server calls ignore it. That is why "it works in Postman".

For the server side in more detail, see [CORS, antiforgery and security headers](../05-aspnet-core/cors-antiforgery-and-security-headers.md) and [HttpClient and CORS in Web API 2](../03-classic-dotnet-framework/httpclient-and-cors-in-web-api-2.md).

## Code you would write at work

**Angular: a typed call with headers, status and ETag** (HttpClient, Angular 15+ with `provideHttpClient()`):

```typescript
// Read the full response when you need the status and headers, not only the body
this.http.get<Order>(`/api/orders/${id}`, { observe: 'response' })
  .subscribe(res => {
    console.log(res.status);              // 200, or 304 handled by the browser as 200 from cache
    console.log(res.headers.get('ETag'));
  });

// POST JSON. HttpClient sets Content-Type: application/json for objects.
this.http.post<Order>('/api/orders', newOrder);
```

**Angular dev server proxy:** no CORS during local development, because the browser sees one origin.

```json
{
  "/api": { "target": "https://localhost:5001", "secure": false }
}
```

Save this as `proxy.conf.json` and run `ng serve --proxy-config proxy.conf.json`.

**ASP.NET Core CORS** for a named Angular origin:

```csharp
// Program.cs, ASP.NET Core 6+
builder.Services.AddCors(o => o.AddPolicy("Spa", p => p
    .WithOrigins("https://app.example.com")   // list real origins; never "*" with credentials
    .AllowAnyHeader()
    .AllowAnyMethod()
    .AllowCredentials()));                   // only if you send cookies

var app = builder.Build();
app.UseCors("Spa");                          // before UseAuthentication and UseAuthorization
```

**Web API 2 on .NET Framework 4.x** (NuGet package `Microsoft.AspNet.WebApi.Cors`):

```csharp
// WebApiConfig.Register
config.EnableCors(new EnableCorsAttribute(
    origins: "https://app.example.com", headers: "*", methods: "*"));
```

**Cache headers in ASP.NET Core** for a lookup list that rarely changes:

```csharp
[HttpGet("countries")]
[ResponseCache(Duration = 3600, Location = ResponseCacheLocation.Client)] // Cache-Control: private,max-age=3600
public IActionResult GetCountries() => Ok(_countries);
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| HTTP/1.1 | Text-based. Browsers open about 6 connections per host. One request at a time per connection, so files queue. | "With HTTP/1.1 we bundled files to cut the number of requests." |
| HTTP/2 | Binary, with many requests at once on one connection (multiplexing) and header compression. Browsers use it only over HTTPS. | "HTTP/2 removed most of the need for domain sharding." |
| HTTP/3 | Runs over QUIC on UDP instead of TCP. Faster on weak mobile networks. Kestrel supports it in newer .NET versions; check the docs for your version. | "HTTP/3 helps on lossy mobile networks." |
| AngularJS 1.x | `$http` service with promises. `$httpProvider.interceptors` for auth headers. | "AngularJS had interceptors too. Angular's HttpClient keeps the idea." |
| Angular 4.3 to 14 | `HttpClient` in `HttpClientModule`, with typed responses and class-based `HttpInterceptor`. | "HttpClient replaced the old `Http` service in Angular 4.3." |
| Angular 15 and later | `provideHttpClient()` and functional interceptors with `withInterceptors()`. Angular 22 uses the Fetch API by default. Before 22, `withFetch()` turned it on. | "New apps use provideHttpClient and functional interceptors." |
| Web API 2 (.NET Framework) | `EnableCors` from `Microsoft.AspNet.WebApi.Cors`, or `<customHeaders>` in `web.config`. Do not use both, or you get two `Access-Control-Allow-Origin` headers. | "In Web API 2 we used EnableCors, not web.config headers." |
| ASP.NET Core | `AddCors` and `UseCors` middleware with named policies. `[EnableCors]` and `[DisableCors]` on endpoints. | "CORS is middleware in Core, so order in the pipeline matters." |

## Interview questions

### Q1. What is CORS, and why do you get a CORS error in the browser but not in Postman?

**Say this first:** CORS is how a server tells the browser which other origins may read its responses. The browser enforces it to protect users. Postman is not a browser, so it does not check CORS at all.

<details>
<summary>Deeper answer</summary>

The same-origin policy stops a script on one site from reading data from another site with the user's cookies. CORS relaxes that rule in a controlled way. The server sends `Access-Control-Allow-Origin` with the allowed origin.

Important points:

- The request may still reach the server. The browser blocks only the **reading** of the response.
- CORS is not an API security feature. Anyone can call your API from a script on a server. Use authentication for that.
- Fix it on the server by allowing the exact Angular origin. In development, use the Angular proxy.

</details>

**Follow-ups:**
- What is an origin? (Scheme, host and port together.)
- Is `http://localhost:4200` the same origin as `http://localhost:5000`? (No. The ports differ.)

**Avoid saying:** "CORS protects my API from hackers." It protects browser users, not your API.

### Q2. What is a preflight request, and when does the browser send one?

**Say this first:** A preflight is an `OPTIONS` request the browser sends before the real one. It asks the server whether this method and these headers are allowed from this origin. The browser sends it for any non-simple request, like a JSON POST, a PUT or DELETE, or any request with an `Authorization` header.

<details>
<summary>Deeper answer</summary>

A simple request uses GET, HEAD or POST. It has no custom headers. Its `Content-Type` is `application/x-www-form-urlencoded`, `multipart/form-data` or `text/plain`. Almost every Angular API call is not simple, so it gets a preflight.

Preflights add a round trip. The server can send `Access-Control-Max-Age` so the browser caches the preflight answer for a while. In ASP.NET Core that is `.SetPreflightMaxAge(TimeSpan.FromMinutes(10))`.

A common bug: authentication middleware rejects the `OPTIONS` request with 401, because the preflight has no token. In ASP.NET Core, put `UseCors` before `UseAuthentication`. In IIS on .NET Framework, make sure the `OPTIONSVerbHandler` or WebDAV module does not block OPTIONS.

</details>

**Follow-ups:**
- Why does the preflight not carry the Authorization header? (The browser sends only CORS headers in it.)

**Avoid saying:** "Every request has a preflight." Simple requests do not.

### Q3. What is the difference between PUT, POST and PATCH?

**Say this first:** POST creates a resource or runs an action, and it is not idempotent. PUT replaces the whole resource at a known URL, and it is idempotent. PATCH changes only some fields.

<details>
<summary>Deeper answer</summary>

Idempotent means repeating the call has the same effect. Sending `PUT /orders/5` twice leaves the same order. Sending `POST /orders` twice may create two orders. This matters for retries: a retry policy can safely repeat GET, PUT and DELETE, but not a plain POST.

To make POST safe to retry, send an **idempotency key** in a header. The server stores it and ignores a second request with the same key.

</details>

**Follow-ups:**
- Which status code should a successful POST return? (201 Created, with a `Location` header.)
- Is DELETE idempotent if the second call returns 404? (Yes. The effect is the same: the resource is gone.)

**Avoid saying:** "PUT and POST are the same; use whichever." Retries and caches treat them differently.

### Q4. What is the difference between no-cache and no-store?

**Say this first:** `no-cache` means the browser may store the response but must check with the server before using it. `no-store` means do not store it anywhere. Use `no-store` for sensitive data, like bank statements.

<details>
<summary>Deeper answer</summary>

`no-cache` works with ETags. The browser sends `If-None-Match`. If the data has not changed, the server sends `304 Not Modified` with no body, which saves bandwidth.

For an Angular app:

- `index.html`: `no-cache`, so users always get the latest file list after a release.
- Hashed files like `main-AB12CD.js`: `public, max-age=31536000, immutable`, because a new release gives new file names.
- API responses with personal data: `no-store`, or at least `private`.

</details>

**Follow-ups:**
- What is an ETag? (A version tag for a response, often a hash.)
- Why do users see an old version after a release? (The browser or a CDN cached `index.html`.)

**Avoid saying:** "no-cache means never cache." That is `no-store`.

### Q5. What is the difference between 401 and 403?

**Say this first:** 401 Unauthorized means the server does not know who you are, because the token is missing, wrong or expired. 403 Forbidden means the server knows who you are, but you do not have permission.

<details>
<summary>Deeper answer</summary>

In Angular, an interceptor usually handles them differently. On 401, try to refresh the token, and if that fails, go to the login page. On 403, show an "access denied" message. Do not log the user out.

In ASP.NET Core, `[Authorize]` returns 401 when there is no valid user, and 403 when a role or policy check fails.

</details>

**Follow-ups:**
- When would you return 404 instead of 403? (To hide that a resource exists from users who must not know about it.)

**Avoid saying:** "401 means not allowed." The name is confusing; it means not authenticated.

### Q6. How do cookies and CORS work together?

**Say this first:** By default, a cross-origin call does not send cookies. In Angular you set `withCredentials: true`. The server must reply with `Access-Control-Allow-Credentials: true` and an exact origin, not `*`.

<details>
<summary>Deeper answer</summary>

The browser also checks the cookie's `SameSite` value. A cookie for a different site needs `SameSite=None; Secure`. In ASP.NET Core, `AllowAnyOrigin()` together with `AllowCredentials()` is not allowed, and the CORS service throws an error at startup or on the first request. That is a safety rule, because it would let any site use the user's cookies.

</details>

**Follow-ups:**
- What is CSRF, and why do cookies need it? (See [Browser storage and cookies](browser-storage-and-cookies.md).)

**Avoid saying:** "Set `Access-Control-Allow-Origin: *` and it works everywhere." It does not work with credentials.

### Q7. What is the difference between HTTP/1.1 and HTTP/2?

**Say this first:** HTTP/1.1 handles one request at a time per connection. So the browser opens about six connections per host, and files wait in a queue. HTTP/2 sends many requests at once over one connection, and it compresses headers. This makes pages with many files faster.

<details>
<summary>Deeper answer</summary>

Old tricks for HTTP/1.1, like bundling everything into one file and spreading files over many domains, matter less with HTTP/2. Bundling still helps compression and caching, so Angular still bundles. Browsers use HTTP/2 only over HTTPS. IIS 10 on Windows Server 2016 and later, Kestrel, Azure App Service and Azure Front Door support HTTP/2.

HTTP/3 goes further and runs over QUIC on UDP. It avoids one lost packet blocking all streams, which helps on mobile networks.

</details>

**Follow-ups:**
- What is head-of-line blocking? (One slow item at the front holds up everything behind it.)

**Avoid saying:** "HTTP/2 needs code changes in Angular." It is handled by the browser and server.

### Q8. What happens when you return a redirect to an Angular HttpClient call?

**Say this first:** The browser follows the redirect by itself, before Angular sees anything. HttpClient gets the final response. So redirecting an API call to a login page often returns HTML where Angular expected JSON.

<details>
<summary>Deeper answer</summary>

This is common with cookie authentication in MVC 5 and ASP.NET Core. When an API call is not logged in, the cookie handler redirects with 302 to `/Account/Login`. Angular then gets the login page HTML with status 200 and fails to parse it.

The fix is to return 401 for API calls instead of a redirect. In ASP.NET Core, set `options.Events.OnRedirectToLogin` to return 401 for `/api` paths. In OWIN on .NET Framework, a similar `OnApplyRedirect` setting exists in the cookie options. Then the Angular interceptor handles 401.

</details>

**Follow-ups:**
- What is the difference between 301 and 302? (301 is permanent and can be cached; 302 is temporary.)

**Avoid saying:** "My interceptor will see the 302." With the normal setup, the browser follows it first.

## Mistakes in real projects

1. **`AllowAnyOrigin` in production.** Any site can read your API responses through the user's browser. Fix: list the exact Angular origins per environment, from configuration.
2. **CORS set in two places.** `EnableCors` in Web API 2 plus `<customHeaders>` in `web.config` sends the header twice, and the browser rejects it. Fix: set CORS in one place only.
3. **`UseCors` in the wrong order.** Placed after authentication or after the endpoints, the preflight fails. Fix: put `UseCors` after `UseRouting` and before `UseAuthentication`.
4. **Caching `index.html`.** Users keep an old version for days. Fix: send `no-cache` for `index.html` and long caching for hashed files.
5. **Wrong status codes.** Returning 200 with `{ success: false }` breaks retries, monitoring and interceptors. Fix: use 4xx and 5xx codes, with a ProblemDetails body.

## Compare with

| | CORS | CSRF protection | Authentication |
| --- | --- | --- | --- |
| Protects against | Other sites reading your responses in the browser | Other sites sending requests with the user's cookies | Unknown callers |
| Enforced by | The browser | The server, with tokens and SameSite | The server |
| Works for Postman or curl | No, they ignore it | Not needed, they do not have the user's cookies | Yes |

## Where I used this

- Did you ever fix a CORS error? Was it the origin list, middleware order, or preflight?
- Did users see an old Angular version after a release? How did you fix the caching?
- How did your API handle 401 and 403 in the Angular interceptor?
- Did you use the Angular proxy in development, and how did CORS differ between dev, test and production in Azure?

## Remember this

- Safe: GET, HEAD, OPTIONS. Idempotent: also PUT and DELETE. POST is neither.
- 401 = who are you? 403 = you may not.
- `no-cache` = check before use. `no-store` = never store. Hashed files = cache for a year.
- CORS is enforced by the browser. Preflight = OPTIONS before non-simple requests.
- With cookies: `withCredentials`, `AllowCredentials`, an exact origin, never `*`.
