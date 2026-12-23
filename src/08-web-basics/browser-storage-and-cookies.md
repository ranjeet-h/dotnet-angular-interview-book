# Browser storage and cookies

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A user picks "dark theme" in your Angular app. They reload the page and the theme is gone. You need to keep a small value in the browser.

Another user logs in. The app saves the JWT in `localStorage`. Months later a security review says, "Any script on the page can read this token." Now you must choose between storage and a cookie.

The browser gives you several places to keep data. Each place has a different size, lifetime and security. Interviewers ask about them because the wrong choice causes real bugs and real security holes.

## The idea in plain words

Think of a hotel stay.

- **Cookie:** the room key card. You show it at every door, every time. The hotel (the server) gave it to you and can read it.
- **localStorage:** a locker you rent for months. Only you open it. Nobody checks it at the door.
- **sessionStorage:** a tray at the security check. It is yours only for this visit. When you leave (close the tab), it is cleared.
- **IndexedDB:** a big storeroom. It holds many boxes with labels, and you can search them.

A **cookie** is a small piece of text that the browser sends to the server with every matching request. **Web storage** (`localStorage` and `sessionStorage`) is a key-value store that only your JavaScript can read. The browser never sends it to the server by itself.

## How it works

All browser storage belongs to an **origin**. An origin is the scheme, host and port together, like `https://app.example.com:443`. A page from another origin cannot read your storage.

1. **localStorage** keeps string key-value pairs per origin. The data stays after the browser closes. Most browsers allow about 5 MB per origin. The API is synchronous, so large reads can block the page.
2. **sessionStorage** has the same API. But it is per tab as well as per origin. It survives a reload. It is cleared when the tab closes.
3. **Cookies** are set by the server with a `Set-Cookie` header, or by JavaScript with `document.cookie`. The browser stores them and adds a `Cookie` header to every request that matches the cookie's domain and path. Each cookie can hold about 4 KB.
4. **IndexedDB** is a database in the browser. It stores objects, not only strings. It has indexes and transactions, and its API is asynchronous. It can hold far more data than localStorage.
5. **Cache Storage** (the Cache API) stores full HTTP responses. Service workers use it for offline apps and PWAs (progressive web apps).

A cookie's **attributes** decide who sees it and when it dies.

| Attribute | What it does |
| --- | --- |
| `Expires` or `Max-Age` | When the cookie dies. Without them, it is a session cookie that dies when the browser closes. |
| `Domain` and `Path` | Which URLs get the cookie. |
| `Secure` | Send only over HTTPS. |
| `HttpOnly` | JavaScript cannot read it. This protects it from XSS. |
| `SameSite` | `Strict`, `Lax` or `None`. Controls whether the cookie goes with requests started by other sites. This protects against CSRF. |

**XSS** (cross-site scripting) means an attacker gets their script to run on your page. That script can read `localStorage` and any cookie without `HttpOnly`. **CSRF** (cross-site request forgery) means another site makes the user's browser send a request to your site, and the browser adds your cookies automatically.

```mermaid
sequenceDiagram
    participant B as Browser
    participant S as .NET API
    B->>S: POST /login (user name, password)
    S-->>B: 200 OK + Set-Cookie auth=abc (HttpOnly, Secure, SameSite=Lax)
    B->>S: GET /orders + Cookie: auth=abc
    S-->>B: 200 OK (orders)
    Note over B: JavaScript cannot read auth, but the browser sends it
```

## Code you would write at work

**Web storage in Angular, safe for server-side rendering (SSR).** On the server there is no `localStorage`, so check the platform first:

```typescript
// theme.service.ts (Angular 14+ for inject())
@Injectable({ providedIn: 'root' })
export class ThemeService {
  private platformId = inject(PLATFORM_ID);

  save(theme: string): void {
    if (isPlatformBrowser(this.platformId)) {   // SSR has no window or localStorage
      localStorage.setItem('theme', theme);     // values are always strings
    }
  }

  load(): string {
    if (!isPlatformBrowser(this.platformId)) return 'light';
    return localStorage.getItem('theme') ?? 'light'; // getItem returns null if missing
  }
}
```

**Storing an object.** Web storage holds only strings, so use JSON:

```typescript
localStorage.setItem('filters', JSON.stringify({ city: 'Pune', page: 2 }));
const filters = JSON.parse(localStorage.getItem('filters') ?? '{}'); // parse can throw on bad data
```

**A secure auth cookie in ASP.NET Core:**

```csharp
// ASP.NET Core, inside a controller action
Response.Cookies.Append("refresh_token", token, new CookieOptions
{
    HttpOnly = true,                   // JavaScript cannot read it, so XSS cannot steal it
    Secure = true,                     // HTTPS only
    SameSite = SameSiteMode.Strict,    // not sent on requests started by other sites
    Expires = DateTimeOffset.UtcNow.AddDays(7)
});
```

**The same in ASP.NET MVC 5 or Web API 2 (.NET Framework 4.x):**

```csharp
// .NET Framework 4.6.1: HttpCookie has no SameSite property here (added in 4.7.2)
var cookie = new HttpCookie("refresh_token", token)
{
    HttpOnly = true,
    Secure = true,
    Expires = DateTime.UtcNow.AddDays(7)
};
Response.Cookies.Add(cookie);
```

In `web.config` you can force these flags for all cookies: `<httpCookies httpOnlyCookies="true" requireSSL="true" />`.

**Sending cookies to an API on another origin.** By default, `HttpClient` in Angular does not send cookies cross-origin:

```typescript
// Angular: send and receive cookies with a cross-origin API
this.http.get('https://api.example.com/profile', { withCredentials: true });
```

The API must then allow credentials in CORS. In ASP.NET Core that is `.AllowCredentials()` with a named origin. You cannot use `AllowAnyOrigin()` with credentials.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | `$window.localStorage` for storage. The `ngCookies` module gives a `$cookies` service. `$http` reads an `XSRF-TOKEN` cookie for CSRF. | "AngularJS already had built-in XSRF cookie support. Angular kept the same idea." |
| .NET Framework 4.x (MVC 5, Web API 2) | `HttpCookie` and `Response.Cookies`. Forms authentication and OWIN cookie auth store the login in a cookie. `HttpCookie.SameSite` exists only from 4.7.2. | "On 4.6.1 we set HttpOnly and Secure in code and in web.config. For SameSite we needed 4.7.2 or later, or an IIS rewrite rule." |
| ASP.NET Core (all versions) | `Response.Cookies.Append` with `CookieOptions`. Cookie authentication and Identity use encrypted cookies. Data Protection encrypts them. | "Core gives HttpOnly, Secure and SameSite on CookieOptions directly." |
| Browsers, about 2020 onwards | Chrome treats a cookie with no `SameSite` as `Lax`. A `SameSite=None` cookie must also be `Secure`. | "Cross-site cookies now need SameSite=None and Secure, or the browser drops them." |
| Browsers, current | Safari and Firefox block many third-party cookies by default. Chrome also limits them. Rules keep changing, so check current browser docs. | "Do not build a feature that depends on third-party cookies." |
| Angular 4.3 to 14 | `HttpClientXsrfModule.withOptions(...)` sets the XSRF cookie and header names. | "Angular sends the XSRF token for us on POST, PUT and DELETE to same-origin URLs." |
| Angular 15 and later | `provideHttpClient(withXsrfConfiguration({ ... }))` for standalone apps. With SSR, guard storage access with `isPlatformBrowser` or `afterNextRender`. | "With SSR, `localStorage` does not exist on the server, so we guard it." |

## Interview questions

### Q1. What is the difference between localStorage, sessionStorage and cookies?

**Say this first:** localStorage keeps data per origin until you delete it. sessionStorage keeps data per tab and clears it when the tab closes. Cookies are small, and the browser sends them to the server with every matching request.

<details>
<summary>Deeper answer</summary>

| | localStorage | sessionStorage | Cookie |
| --- | --- | --- | --- |
| Size | About 5 MB per origin | About 5 MB per origin | About 4 KB per cookie |
| Lifetime | Until deleted | Until the tab closes | Until `Expires` or `Max-Age`, or browser close |
| Sent to server | No | No | Yes, on every matching request |
| Readable by JavaScript | Yes | Yes | Yes, unless `HttpOnly` |
| Shared across tabs | Yes | No | Yes |

Use localStorage for user preferences. Use sessionStorage for data that belongs to one tab, like a half-filled wizard. Use cookies when the server must see the value, like a session id.

</details>

**Follow-ups:**
- Does sessionStorage survive a page reload? (Yes. It clears only when the tab closes.)
- Can two tabs share sessionStorage? (No. A tab opened by "Duplicate" starts with a copy, then they are separate.)

**Avoid saying:** "localStorage is sent to the server." It never is, unless your code sends it.

### Q2. Where should you store a JWT access token in an Angular app?

**Say this first:** The safest common choice is to keep the short-lived access token in memory. Keep the refresh token in an HttpOnly, Secure, SameSite cookie. localStorage is easy, but any XSS script can read it.

<details>
<summary>Deeper answer</summary>

There is no perfect place. Each option has a risk:

- **localStorage:** survives reloads and is easy to use. But an XSS attack can read and steal the token.
- **Memory (a service field):** XSS cannot read it later from storage. But it is lost on reload, so you need a refresh call.
- **HttpOnly cookie:** JavaScript cannot read it, so XSS cannot steal it. But the browser sends it automatically, so you need CSRF protection. SameSite and an anti-forgery token give that.

A common setup: the API sets the refresh token in an HttpOnly cookie. Angular keeps the access token in memory. On reload, Angular calls `/refresh`, and the cookie goes with it. In any case, prevent XSS first. Angular escapes template values by default, and a Content Security Policy helps too.

</details>

**Follow-ups:**
- If the token is in a cookie, how does the API read it? (From the `Cookie` header, or a custom JWT bearer event that reads the cookie.)
- What is the BFF (backend for frontend) pattern? (The server keeps tokens and the browser only has a session cookie.)

**Avoid saying:** "A cookie is always safe." A cookie without HttpOnly is as readable as localStorage.

### Q3. What do HttpOnly, Secure and SameSite do?

**Say this first:** HttpOnly stops JavaScript from reading the cookie, which protects it from XSS. Secure sends it only over HTTPS. SameSite controls whether other sites can make the browser send it, which protects against CSRF.

<details>
<summary>Deeper answer</summary>

SameSite has three values:

- **Strict:** never sent on a request started by another site. Even a link from Gmail to your site arrives without the cookie.
- **Lax:** sent when the user clicks a link to your site (a top-level GET). Not sent on cross-site POSTs, images or iframes. Chrome and Edge use this when you set no SameSite. Other browsers differ, so always set it yourself.
- **None:** always sent, even cross-site. The cookie must also be `Secure`.

Use Lax for most login cookies, so links from email still work. Use Strict for very sensitive cookies.

</details>

**Follow-ups:**
- Why might SameSite=Strict log users out when they click a link from email? (The first request has no cookie.)
- What are the `__Host-` and `__Secure-` cookie name prefixes? (The browser accepts them only with Secure, and `__Host-` also needs no Domain and Path `/`.)

**Avoid saying:** "HttpOnly encrypts the cookie." It only hides it from JavaScript. Use HTTPS for transport.

### Q4. What is the difference between a session cookie and a persistent cookie?

**Say this first:** A session cookie has no Expires or Max-Age. The browser deletes it when the browser closes. A persistent cookie has an expiry date and survives restarts until that date.

<details>
<summary>Deeper answer</summary>

"Remember me" on a login page usually means a persistent cookie. Without it, ASP.NET sets a session cookie. Note that some browsers restore session cookies when they restore tabs, so do not rely on "browser close" for security. Always expire the session on the server as well.

Do not mix this up with **server session state** (`Session["cart"]` in ASP.NET). That data lives on the server. The browser only holds a cookie with the session id, like `ASP.NET_SessionId`.

</details>

**Follow-ups:**
- Where does `Session` data live in ASP.NET? (On the server: in memory, SQL Server or a state server. The cookie only has the id.)

**Avoid saying:** "Session cookies store the session data." They store only an id.

### Q5. How does Angular protect against CSRF when you use cookies?

**Say this first:** The server sets a cookie called `XSRF-TOKEN` that JavaScript can read. Angular's HttpClient reads it and sends it back in an `X-XSRF-TOKEN` header on POST, PUT, PATCH and DELETE. The server checks that the header matches.

<details>
<summary>Deeper answer</summary>

This works because another site cannot read your cookies. So it cannot copy the token into a header. Angular adds the header only for same-origin calls, so the token does not leak to other sites. Older versions skip every absolute URL, so use relative URLs. It skips GET and HEAD, because those requests should not change data.

On the .NET side, ASP.NET Core antiforgery can be set up to accept the token from this header with `options.HeaderName = "X-XSRF-TOKEN"`. In MVC 5, `[ValidateAntiForgeryToken]` checks a form field by default. For an Angular client you need a small custom filter that reads the header.

</details>

**Follow-ups:**
- Do you need CSRF protection if you send the JWT in an Authorization header? (No. The browser does not add that header by itself.)
- How do you change the cookie and header names in Angular? (`withXsrfConfiguration`, or `HttpClientXsrfModule.withOptions` in older versions.)

**Avoid saying:** "CORS stops CSRF." CORS stops reading the response. A simple cross-site form POST can still reach your server.

### Q6. When would you use IndexedDB instead of localStorage?

**Say this first:** When the data is large, structured, or needs searching. IndexedDB stores objects, supports indexes and transactions, and its API is asynchronous, so it does not block the page.

<details>
<summary>Deeper answer</summary>

Good uses: an offline order form, a cached product catalogue, or files the user works on offline. localStorage is fine for a few small values like a theme or a last-used filter. Because localStorage is synchronous, reading a large value on start-up can slow the first screen.

The raw IndexedDB API is verbose. Teams often use a small wrapper library such as `idb` or Dexie.

</details>

**Follow-ups:**
- What does a service worker use to cache responses? (The Cache API.)
- How much can IndexedDB store? (Much more than localStorage. The limit depends on the browser and free disk space.)

**Avoid saying:** "IndexedDB is a server database." It runs fully inside the browser.

### Q7. How do you sync a value across open tabs?

**Say this first:** Listen to the `storage` event on `window`. When one tab changes localStorage, the browser fires this event in the other tabs of the same origin. The tab that made the change does not get it.

<details>
<summary>Deeper answer</summary>

```typescript
// Log out every tab when one tab logs out
window.addEventListener('storage', event => {
  if (event.key === 'logout') {
    this.authService.clearLocalState(); // this tab did not make the change, so react here
  }
});
```

For richer messages between tabs, use `BroadcastChannel`. It sends any message to all tabs of the same origin.

</details>

**Follow-ups:**
- Does the `storage` event fire for sessionStorage? (Only within the same tab's frames, since sessionStorage is not shared across tabs.)

**Avoid saying:** "Each tab must poll localStorage on a timer." The browser gives you an event.

### Q8. What can go wrong if you put too much in cookies?

**Say this first:** Every cookie goes with every matching request, including images and API calls. Big cookies make every request slower. Servers also reject requests whose headers are too large.

<details>
<summary>Deeper answer</summary>

A classic bug: a team stores user roles and settings in the auth cookie. It grows past the header size limit. IIS or Kestrel then returns an error like 400 "Request Header Too Long". The fix is to keep only an id or a small token in the cookie and load the rest on the server. ASP.NET Core cookie auth can split a large cookie into chunks, but that still sends all the bytes.

Serving static files from a separate cookie-less domain, like a CDN, also avoids sending cookies with each image.

</details>

**Follow-ups:**
- What is the size limit of one cookie? (About 4 KB, including name and value.)

**Avoid saying:** "Cookies are free because they are small." They cost bytes on every request.

## Mistakes in real projects

1. **Reading localStorage during SSR.** The server throws "localStorage is not defined". Fix: check `isPlatformBrowser`, or read it in `afterNextRender`.
2. **Storing secrets or personal data in localStorage.** Any XSS can read it, and it stays on shared computers. Fix: keep tokens in memory or HttpOnly cookies, and clear storage on logout.
3. **Cross-site cookies silently dropped.** The Angular app on one domain calls an API on another, and the login cookie never arrives. Fix: set `SameSite=None; Secure`, use `withCredentials: true`, and allow credentials in CORS with a named origin.
4. **`JSON.parse` on missing or old data.** `getItem` returns `null`, or the saved shape changed after a release. Fix: use a default, wrap the parse in try/catch, and add a version key to stored objects.
5. **Forgetting logout clean-up.** The next user on the same machine sees old filters or cached data. Fix: clear your app's keys and expire the cookie on the server.

## Compare with

| | Browser storage | Server session (ASP.NET Session) | Cookie |
| --- | --- | --- | --- |
| Where data lives | In the browser | On the server | In the browser, sent to server |
| Who can read it | Your JavaScript | Only the server | Server, and JavaScript unless HttpOnly |
| Size | About 5 MB, or more with IndexedDB | Limited by server memory or database | About 4 KB per cookie |
| Good for | UI state, preferences, offline data | Cart or wizard state in classic MVC apps | Session id, auth token, CSRF token |

## Where I used this

- Where did your Angular app store the login token? Did a security review ever ask you to move it?
- Did you keep user preferences like theme, page size or filters in localStorage?
- Did a cross-domain cookie ever fail after a browser update? How did you fix SameSite?
- In your MVC 5 app, did you use `Session` or cookies for user state?

## Remember this

- localStorage = until deleted. sessionStorage = until the tab closes. Cookie = sent with every request.
- Any script on the page can read web storage and non-HttpOnly cookies.
- Auth cookies: HttpOnly, Secure, SameSite. Add CSRF protection when you use cookies for auth.
- Cross-site cookies need `SameSite=None; Secure` and `withCredentials: true`.
- Guard `localStorage` with `isPlatformBrowser` when the app uses SSR.
