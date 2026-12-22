# State management in WebForms

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A user adds three items to a cart on page 1 and goes to the checkout page. HTTP is **stateless**, which means each request knows nothing about the one before. So the checkout page sees an empty cart, unless you saved the cart somewhere.

Then the app moves from one server to two servers behind a load balancer, or to Azure App Service with three instances. Users start getting logged out at random and carts go empty. The data was in one server's memory. **State management** is about where you keep data between requests, how long it lives, and who can see it.

## The idea in plain words

Think of a railway journey with luggage. You can keep a small bag with you (client side). You can check a big suitcase into the luggage van and keep the receipt (server side, with an ID). Or the station can put up a notice board that every passenger reads (application-wide).

- Things in your hand are **client-side state**: ViewState, hidden fields, cookies, query strings.
- The checked suitcase is **Session**. The receipt is the session ID cookie.
- The notice board is **Application state** and the **Cache**.
- If your train changes to a new van at the next station, the suitcase must travel too. That is why sessions need a shared store when you have many servers.

**State management** is the set of ways to keep data across requests. WebForms gives client-side and server-side options.

## How it works

**Client-side options** (data travels with each request):

| Option | Scope | Size | Notes |
| --- | --- | --- | --- |
| ViewState | One page, across its postbacks | Grows the page | Encoded and MAC-protected, not encrypted by default |
| ControlState | One control | Small | Cannot be turned off |
| Hidden field | One page | Grows the page | Plain text; the user can change it |
| Cookie | Whole site, until it expires | About 4 KB each | Sent on every request to the site |
| Query string | One link | URL length limits | Visible in history and logs |

**Server-side options** (data stays on the server):

| Option | Scope | Lifetime | Notes |
| --- | --- | --- | --- |
| Session | One user | Until timeout (20 minutes idle by default) or logout | Needs a shared store for many servers |
| Application | All users | Until the app restarts | Use `Lock` and `UnLock` when writing |
| Cache | All users | Until expiry or memory pressure | Can remove items by itself |
| Profile | One user, saved in a database | Permanent | ASP.NET 2.0 feature, rarely used now |

**How Session works:**

1. On first use, ASP.NET makes a random **session ID**. It sends the ID to the browser in a cookie named `ASP.NET_SessionId`.
2. The browser sends the cookie back on every request.
3. ASP.NET uses the ID to find that user's data in the **session store**.
4. If the user is idle longer than `timeout`, the session ends and its data is removed.

**Session modes** decide where the store is:

| Mode | Where data lives | Survives app restart | Works on many servers | Session_End event |
| --- | --- | --- | --- | --- |
| `InProc` (default) | Memory of the IIS worker process | No | No | Yes |
| `StateServer` | `aspnet_state` Windows service, port 42424 by default | Yes, if that service stays up | Yes | No |
| `SQLServer` | SQL Server database, set up with `aspnet_regsql.exe` | Yes | Yes | No |
| `Custom` | Your provider, like Redis | Yes | Yes | No |
| `Off` | Session is turned off | | | |

For `StateServer`, `SQLServer` and `Custom`, every object you store must be **serializable**. That means .NET can turn it into bytes, usually because the class has `[Serializable]`.

```mermaid
flowchart LR
    B[Browser with ASP.NET_SessionId cookie] --> LB[Load balancer or Azure App Service]
    LB --> S1[Server 1]
    LB --> S2[Server 2]
    S1 --> R[(Shared session store: SQL Server or Azure Cache for Redis)]
    S2 --> R
```

**Cookieless sessions.** If `cookieless="UseUri"`, ASP.NET puts the session ID in the URL instead of a cookie, like `/(S(lit3py55t21z5v55vlm25s55))/Cart.aspx`. This works when cookies are blocked. But anyone who gets the URL gets the session, so it is a security risk.

## Code you would write at work

Session settings in web.config (.NET Framework 4.x). SQL Server mode for a web farm:

```xml
<system.web>
  <!-- One shared store, so any server can read the user's session -->
  <sessionState mode="SQLServer"
                sqlConnectionString="Data Source=SQL01;Integrated Security=SSPI"
                timeout="30"
                cookieless="UseCookies" />
</system.web>
```

Create the session database once, from the command line:

```text
aspnet_regsql.exe -S SQL01 -E -ssadd -sstype p
```

`-sstype p` keeps the data in a database called `ASPState`, so it survives a SQL Server restart. `-sstype t` keeps it in `tempdb`, which is faster but is cleared on restart.

Redis on Azure, with the `Microsoft.Web.RedisSessionStateProvider` NuGet package:

```xml
<sessionState mode="Custom" customProvider="RedisSessionProvider">
  <providers>
    <!-- connectionString here names an app setting that holds the Redis connection string.
         Keep the key in App Service settings, not in source control. Check the provider docs. -->
    <add name="RedisSessionProvider"
         type="Microsoft.Web.Redis.RedisSessionStateProvider"
         connectionString="RedisConnection" />
  </providers>
</sessionState>
```

Using Session, Application and Cache in code:

```csharp
// Session: one user's cart. The class must be [Serializable] for out-of-process modes.
var cart = Session["Cart"] as Cart ?? new Cart();
cart.Add(productId, 1);
Session["Cart"] = cart;

// Application: shared counter. Lock, because many requests write at once.
Application.Lock();
Application["VisitCount"] = (int)(Application["VisitCount"] ?? 0) + 1;
Application.UnLock();

// Cache: shared list of states, refreshed every hour
var states = Cache["States"] as List<State>;
if (states == null)
{
    states = StateRepository.GetAll();
    Cache.Insert("States", states, null,
        DateTime.UtcNow.AddHours(1), System.Web.Caching.Cache.NoSlidingExpiration);
}
```

A secure cookie:

```csharp
var cookie = new HttpCookie("Lang", "mr-IN")
{
    Expires = DateTime.Now.AddDays(30), // persistent; without Expires it dies with the browser
    HttpOnly = true,                   // JavaScript cannot read it
    Secure = true                      // sent only over HTTPS
};
Response.Cookies.Add(cookie);
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET 1.x and 2.0 | Session modes InProc, StateServer, SQLServer. 2.0 added Custom providers, cookieless options and Profile. | "The three classic modes are InProc, StateServer and SQLServer." |
| ASP.NET 4.0 to 4.8.x | Same modes. 4.0 added `System.Runtime.Caching.MemoryCache` for caching outside web code. Redis session and output cache providers came as NuGet packages. | "On Azure we used the Redis session provider, because InProc breaks on scale-out." |
| ASP.NET Core 1.0 to 5 | No `Application` object and no `Session_End`. `AddSession` and `UseSession` store strings and bytes through `IDistributedCache`. `IMemoryCache` for local cache. | "Core has a session, but it is a simple key-value store over a distributed cache." |
| ASP.NET Core 6 to 10 and later | Same model in `Program.cs`. Redis with `AddStackExchangeRedisCache`. Newer versions add `HybridCache`, which mixes memory and distributed cache. | "Most modern apps keep sessions small or avoid them, and use JWTs and Redis." |

## Interview questions

### Q1. What state management options does ASP.NET WebForms give?

**Say this first:** Client side: ViewState, ControlState, hidden fields, cookies and query strings. Server side: Session, Application state, Cache and Profile. I pick based on who needs the data, how long it must live, and how sensitive it is.

<details>
<summary>Deeper answer</summary>

A simple way to choose:

- Data for one page across postbacks: ViewState.
- Data to pass to the next page: query string for small, non-secret IDs; Session for more.
- Data for one user across pages: Session, or a cookie for small preferences.
- Data for all users: Cache, with an expiry. Application state only for small fixed values.

Never put passwords, tokens or card numbers in client-side state.

</details>

**Follow-ups:**
- Which options survive closing the browser?
- What is the size limit of a cookie?

**Avoid saying:** "Session is client side because it uses a cookie." The cookie holds only the ID. The data is on the server.

### Q2. Explain the session modes. Which would you use in a web farm?

**Say this first:** InProc keeps sessions in the IIS worker process memory. It is the fastest, but data is lost on app restart and not shared across servers. StateServer uses a separate Windows service, and SQLServer uses a database. For a web farm or Azure scale-out, I use SQLServer mode or a Redis custom provider.

<details>
<summary>Deeper answer</summary>

- **InProc:** fastest, any object works. Lost on app pool recycle, deploy or crash. Breaks with many servers or a web garden.
- **StateServer:** the `aspnet_state` service on one machine. Shared, but that machine is a single point of failure.
- **SQLServer:** reliable and shared. Slower because every request reads and writes the session row.
- **Custom (Redis):** fast and shared. On Azure, use Azure Cache for Redis.

Out-of-process modes need serializable objects. They also need the same `machineKey` and app path on each server.

</details>

**Follow-ups:**
- What is a web garden, and why does it break InProc sessions?
- What is sticky session or ARR affinity in Azure App Service?

**Avoid saying:** "InProc is always best because it is fastest." It fails as soon as you add a second server.

### Q3. When does Session_End fire?

**Say this first:** Only in InProc mode, when the session times out or you call `Session.Abandon()`. It does not fire in StateServer, SQLServer or Custom modes. It also does not fire when the user closes the browser.

<details>
<summary>Deeper answer</summary>

The server cannot know when a browser closes. It only sees that no request came for `timeout` minutes. In out-of-process modes, ASP.NET does not watch each session, so no event fires.

So do not use `Session_End` for important work like "mark the user offline" or "release a seat". Use a last-seen time in the database and a background job instead.

</details>

**Follow-ups:**
- What is the difference between `Session.Abandon()` and `Session.Clear()`?
- Can you access `HttpContext.Current` in `Session_End`? (No; there is no request)

**Avoid saying:** "Session_End fires when the user closes the browser tab."

### Q4. What is the difference between Session.Abandon(), Session.Clear() and Session.Remove()?

**Say this first:** `Remove("key")` deletes one item. `Clear()` deletes all items but keeps the same session. `Abandon()` ends the whole session at the end of the request, and `Session_End` fires in InProc mode.

<details>
<summary>Deeper answer</summary>

After `Abandon()`, the browser may still send the same session ID cookie. ASP.NET can then start a new, empty session with that same ID. On logout, also expire the `ASP.NET_SessionId` cookie. That way the next login gets a fresh ID, which helps prevent **session fixation**. Session fixation is when an attacker makes you use a session ID they already know.

</details>

**Follow-ups:**
- How do you log a user out fully in WebForms with forms authentication?
- What is session fixation?

**Avoid saying:** "Clear and Abandon do the same thing."

### Q5. What is a cookieless session, and why is it risky?

**Say this first:** With `cookieless="UseUri"`, ASP.NET puts the session ID inside the URL instead of a cookie. It works for users who block cookies. But anyone who sees the URL, in a shared link, a log or the Referer header, can use that session.

<details>
<summary>Deeper answer</summary>

Other values are `UseCookies`, `AutoDetect` and `UseDeviceProfile`. If you must use cookieless sessions, set `regenerateExpiredSessionId="true"` and keep the timeout short. In modern apps, cookies are normal, so use `UseCookies` with `HttpOnly` and `Secure`.

</details>

**Follow-ups:**
- What does the Referer header leak?
- Do cookieless sessions affect search engines? (yes, the same page gets many URLs)

**Avoid saying:** "Cookieless sessions are more secure because there are no cookies."

### Q6. What is the difference between Application state and Cache?

**Say this first:** Both are shared by all users. Application state keeps data until the app restarts and never removes it by itself. Cache can expire items by time or by a dependency, and can remove them when memory is low. So I use Cache for data from the database.

<details>
<summary>Deeper answer</summary>

`Cache.Insert` takes an absolute expiry or a sliding expiry, not both. A **CacheDependency** removes the item when a file changes. A **SqlCacheDependency** removes it when a SQL Server table changes. You can also set a priority and a callback that runs when an item is removed.

Because Cache can drop items at any time, always check for `null` and reload. Application state needs `Lock()` and `UnLock()` for writes, so heavy writing makes requests wait.

</details>

**Follow-ups:**
- What is the difference between absolute and sliding expiration?
- Is Cache shared across servers? (No; each server has its own. Use Redis for a shared cache.)

**Avoid saying:** "Cache and Application state are the same, just different names."

### Q7. Why do two requests from the same user run one after the other?

**Say this first:** Session state takes a lock per session. If a page has write access to Session, other requests with the same session ID wait. Set `EnableSessionState="ReadOnly"` on pages that only read, or `False` on pages that do not need it.

<details>
<summary>Deeper answer</summary>

This shows up when a page fires many AJAX calls at once, or the user opens several tabs. Each call waits for the one before, so the page feels slow. Read-only pages take a reader lock, which many requests can share. In Web API 2, session is off by default, which is one reason APIs do not have this problem.

</details>

**Follow-ups:**
- How do you turn on session in Web API 2? (not recommended; it hurts scaling)
- Does ASP.NET Core lock sessions? (No)

**Avoid saying:** "IIS handles only one request at a time." The lock is per session, not per server.

### Q8. How do you keep users logged in when you move a WebForms app to Azure App Service with many instances?

**Say this first:** InProc sessions break because each instance has its own memory. I move session to Azure Cache for Redis with the Redis session provider, or to SQL Server mode with Azure SQL. I also set the same `machineKey` on all instances, so ViewState and forms authentication cookies work everywhere.

<details>
<summary>Deeper answer</summary>

App Service has a **session affinity** setting, also called ARR affinity. It sends a user back to the same instance with a cookie. It is a quick fix, but the session is still lost when that instance restarts or the app scales in. A shared store is the real fix. Keep the session small, because it is read and written on every request.

</details>

**Follow-ups:**
- What happens to sessions during a deployment slot swap?
- What should never go into session?

**Avoid saying:** "Turn on ARR affinity and the problem is solved." It hides the problem until an instance restarts.

## Mistakes in real projects

1. **InProc session behind a load balancer.** Users lose carts and logins. Fix: SQL Server mode or Redis, plus the same `machineKey`.
2. **Large objects, like DataSets, in Session.** Memory grows, and out-of-process modes get slow. Fix: store only IDs and small objects; read the rest from SQL Server.
3. **Non-serializable classes when moving to SQL Server mode.** The app throws errors at the end of the request. Fix: mark the classes `[Serializable]` and test with that mode in QA.
4. **Trusting cookies or hidden fields.** Users can change them, like a price in a hidden field. Fix: keep the real value on the server and look it up.
5. **Using `Session_End` for business logic.** It does not fire out of process. Fix: use timestamps in the database and a scheduled job.

## Compare with

| | Session | Cookie | Cache |
| --- | --- | --- | --- |
| Where data lives | Server, or a shared store | Browser | Server memory |
| For whom | One user | One user | All users |
| Size | Server memory | About 4 KB | Server memory |
| Can the user see or change it | No | Yes | No |
| Lifetime | Idle timeout | Until it expires | Until expiry or memory pressure |

## Where I used this

- Which session mode did your WebForms app use? Did it ever change, and why?
- Did you hit lost sessions after adding servers or moving to Azure? How did you fix it?
- What did you keep in Cache, and how did you refresh it?
- Did you ever reduce session size, or find a non-serializable object in session?

## Remember this

- Client side: ViewState, ControlState, hidden fields, cookies, query strings. Server side: Session, Application, Cache, Profile.
- Session modes: InProc (default, fast, one server), StateServer, SQLServer, Custom (Redis), Off.
- `Session_End` fires only in InProc mode.
- Many servers: shared session store plus the same `machineKey`.
- Cache can drop items any time; always check for `null`.
