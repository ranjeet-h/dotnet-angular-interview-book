# Login end to end

> Type: A · Level: Mid · Asked in: full stack, backend, frontend · Checked on: 2026-12-22

## Why this exists

Login touches every layer. Angular shows the form and keeps the token. An interceptor adds the token to each call. A route guard hides pages. The .NET API checks the password, creates tokens and checks them on every request. SQL Server stores users and refresh tokens.

If one piece is wrong, you get real problems. Users get logged out every 15 minutes. Ten parallel calls fire ten refresh calls. A stolen token works for a week. So interviewers ask, "Explain your login flow end to end." They want the full chain, not only "we used JWT".

This page joins the pieces. For deeper detail on each piece, read [Authentication: JWT bearer, cookies, refresh tokens](../05-aspnet-core/authentication-jwt-bearer-cookies-refresh-tokens.md) and [Guards and resolvers](../07-angular/guards-and-resolvers.md).

## The idea in plain words

Think of a large office building in Bengaluru.

- At the gate, you show your ID card once. This is the **login** with email and password.
- The guard gives you a day badge that expires in the evening. This is the **access token** (a JWT). You show it at every door.
- The guard also writes your name in a register and gives you a slip. With the slip, you get a new badge tomorrow without showing your ID again. This is the **refresh token**. Because it is in the register, the guard can cancel it.
- A signboard in the lobby says "Floor 5: staff only". It guides people, but it does not lock any door. This is the Angular **route guard**.
- The card reader on each door is the real lock. This is `[Authorize]` on the API.

**Login end to end** means the full flow. The user signs in, gets tokens, sends the access token with each call and renews it when it expires. At the end, the user logs out and the tokens stop working.

## How it works

1. **Login form.** The user enters email and password in an Angular reactive form. Angular posts them to `POST /api/auth/login` over HTTPS.
2. **Check the password.** The API finds the user in SQL Server. It compares the password with the stored **hash** (a one-way scrambled form of the password). It never stores or compares plain passwords.
3. **Create tokens.** The API creates a short **access token**, a JWT that lives about 15 minutes. It also creates a long random **refresh token**, which lives days. It stores only a hash of the refresh token in SQL Server.
4. **Send tokens back.** The access token goes in the JSON body. The refresh token goes in an **HttpOnly cookie**, a cookie that JavaScript cannot read.
5. **Keep the access token.** Angular keeps the access token in memory, in a service signal. It does not put it in `localStorage`, because any XSS bug could read it there.
6. **Send it on each call.** A functional **interceptor** adds `Authorization: Bearer <token>` to every API request.
7. **Check it on the API.** The JWT bearer middleware checks the signature, issuer, audience and expiry. Then `[Authorize]` checks that the user is signed in and has the right role or policy.
8. **Token expires.** After 15 minutes the API returns `401 Unauthorized`. The interceptor catches the 401. It calls `POST /api/auth/refresh` once. The browser sends the refresh cookie with it.
9. **Rotate the refresh token.** The API finds the refresh token hash, checks it, marks it used, and creates a new pair. This is **rotation**. The interceptor retries the failed request with the new access token.
10. **Page reload.** Memory is lost when the page reloads. So on app start, Angular calls `/refresh` once to get a new access token.
11. **Route guard.** A `CanActivateFn` guard checks if the user is signed in. If not, it sends the user to `/login?returnUrl=...`.
12. **Logout.** Angular clears the token. The API marks the refresh token revoked and deletes the cookie.

```mermaid
sequenceDiagram
    participant NG as Angular (form, AuthService, interceptor)
    participant API as ASP.NET Core API
    participant DB as SQL Server
    NG->>API: POST /api/auth/login (email, password)
    API->>DB: find user, verify password hash
    API->>DB: save refresh token hash
    API-->>NG: accessToken in body + refresh token in HttpOnly cookie
    NG->>API: GET /api/orders + Bearer token
    API-->>NG: 200 OK
    Note over NG,API: 15 minutes later
    NG->>API: GET /api/orders + expired token
    API-->>NG: 401 Unauthorized
    NG->>API: POST /api/auth/refresh (cookie sent by browser)
    API->>DB: revoke old refresh token, save new one
    API-->>NG: new accessToken + new cookie
    NG->>API: retry GET /api/orders + new token
    API-->>NG: 200 OK
```

## Code you would write at work

**SQL Server table for refresh tokens.** Store a hash, never the raw token:

```sql
CREATE TABLE dbo.RefreshTokens
(
    Id        INT IDENTITY(1,1) PRIMARY KEY,
    UserId    INT       NOT NULL REFERENCES dbo.Users(Id),
    TokenHash CHAR(64)  NOT NULL,              -- SHA-256 as hex; a DB leak gives no usable tokens
    ExpiresAt DATETIME2 NOT NULL,
    RevokedAt DATETIME2 NULL,                  -- set when used or on logout
    CreatedAt DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
);
CREATE UNIQUE INDEX UX_RefreshTokens_TokenHash ON dbo.RefreshTokens(TokenHash);
```

**API setup.** JWT bearer validation (ASP.NET Core 6 and later):

```csharp
// Program.cs
var jwt = builder.Configuration.GetSection("Jwt");
builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddJwtBearer(o => o.TokenValidationParameters = new TokenValidationParameters
    {
        ValidateIssuer = true,   ValidIssuer = jwt["Issuer"],
        ValidateAudience = true, ValidAudience = jwt["Audience"],
        ValidateLifetime = true,
        ClockSkew = TimeSpan.FromSeconds(30),  // default is 5 minutes, too loose for 15-minute tokens
        IssuerSigningKey = new SymmetricSecurityKey(
            Encoding.UTF8.GetBytes(jwt["SigningKey"]!)) // 32+ bytes, kept in Azure Key Vault
    });
builder.Services.AddAuthorization();
builder.Services.AddScoped<IPasswordHasher<User>, PasswordHasher<User>>();
```

**Create the access token.** Keep it short-lived and small:

```csharp
public string CreateAccessToken(User user)
{
    var claims = new[]
    {
        new Claim(JwtRegisteredClaimNames.Sub, user.Id.ToString()),
        new Claim(ClaimTypes.Role, user.Role)     // read by [Authorize(Roles = "Admin")]
    };
    var key = new SymmetricSecurityKey(Encoding.UTF8.GetBytes(_options.SigningKey));
    var token = new JwtSecurityToken(
        issuer: _options.Issuer,
        audience: _options.Audience,
        claims: claims,
        expires: DateTime.UtcNow.AddMinutes(15),
        signingCredentials: new SigningCredentials(key, SecurityAlgorithms.HmacSha256));
    return new JwtSecurityTokenHandler().WriteToken(token);
}
```

**Login and refresh endpoints.** Same error for a wrong email and a wrong password:

```csharp
[HttpPost("login"), AllowAnonymous]
public async Task<IActionResult> Login(LoginDto dto, CancellationToken ct)
{
    var user = await _db.Users.SingleOrDefaultAsync(u => u.Email == dto.Email, ct);
    if (user is null || _hasher.VerifyHashedPassword(user, user.PasswordHash, dto.Password)
            == PasswordVerificationResult.Failed)
        return Unauthorized();                     // do not say which part was wrong

    SetRefreshCookie(await _tokens.CreateRefreshTokenAsync(user.Id, ct));
    return Ok(new { accessToken = _tokens.CreateAccessToken(user) });
}

[HttpPost("refresh"), AllowAnonymous]
public async Task<IActionResult> Refresh(CancellationToken ct)
{
    if (!Request.Cookies.TryGetValue("refreshToken", out var raw)) return Unauthorized();
    var hash = TokenService.Hash(raw);             // SHA-256, same as when we saved it
    var stored = await _db.RefreshTokens.Include(t => t.User)
        .SingleOrDefaultAsync(t => t.TokenHash == hash, ct);

    if (stored is null || stored.ExpiresAt < DateTime.UtcNow) return Unauthorized();
    if (stored.RevokedAt is not null)              // a used token came back: it may be stolen
    {
        await _tokens.RevokeAllForUserAsync(stored.UserId, ct);
        return Unauthorized();
    }
    stored.RevokedAt = DateTime.UtcNow;            // rotation: each refresh token works once
    SetRefreshCookie(await _tokens.CreateRefreshTokenAsync(stored.UserId, ct)); // saves both changes
    return Ok(new { accessToken = _tokens.CreateAccessToken(stored.User) });
}

private void SetRefreshCookie(string raw) =>
    Response.Cookies.Append("refreshToken", raw, new CookieOptions
    {
        HttpOnly = true,                 // JavaScript cannot read it, so XSS cannot steal it
        Secure = true,                   // HTTPS only
        SameSite = SameSiteMode.Strict,  // works when app and API share a site, e.g. app. and api.contoso.com
        Path = "/api/auth",              // sent only to auth endpoints, not to every call
        Expires = DateTimeOffset.UtcNow.AddDays(7)
    });
```

**Angular AuthService.** One shared refresh call, even if ten requests fail at once (Angular 17 and later):

```typescript
@Injectable({ providedIn: 'root' })
export class AuthService {
  private http = inject(HttpClient);
  readonly accessToken = signal<string | null>(null);          // memory only, not localStorage
  readonly isLoggedIn = computed(() => this.accessToken() !== null);
  private refresh$?: Observable<string>;

  login(email: string, password: string) {
    return this.http.post<{ accessToken: string }>('/api/auth/login',
      { email, password }, { withCredentials: true })          // lets the browser store the cookie
      .pipe(tap(r => this.accessToken.set(r.accessToken)));
  }

  refresh(): Observable<string> {
    this.refresh$ ??= this.http.post<{ accessToken: string }>('/api/auth/refresh', {},
      { withCredentials: true }).pipe(
        map(r => r.accessToken),
        tap(t => this.accessToken.set(t)),
        finalize(() => (this.refresh$ = undefined)),            // next expiry starts a new refresh
        shareReplay(1));                                         // all waiting calls share one request
    return this.refresh$;
  }

  clearSession() { this.accessToken.set(null); }
}
```

**The interceptor.** Add the token, and on 401 refresh once and retry:

```typescript
export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const auth = inject(AuthService);
  const router = inject(Router);
  if (req.url.startsWith('/api/auth/')) return next(req);       // never refresh the refresh call

  const withToken = (t: string | null) =>
    t ? req.clone({ setHeaders: { Authorization: `Bearer ${t}` } }) : req;

  return next(withToken(auth.accessToken())).pipe(
    catchError((err: HttpErrorResponse) => {
      if (err.status !== 401) return throwError(() => err);
      return auth.refresh().pipe(
        switchMap(t => next(withToken(t))),                     // retry the first request
        catchError(e => {                                       // refresh failed: session is over
          auth.clearSession();
          router.navigate(['/login']);
          return throwError(() => e);
        }));
    }));
};
```

**Restore the session on page load** (Angular 19 and later). The refresh cookie is still there, so ask for a new access token before the first page:

```typescript
// app.config.ts
provideHttpClient(withInterceptors([authInterceptor])),
provideAppInitializer(() =>
  inject(AuthService).refresh().pipe(catchError(() => of(null)))),  // no cookie: start signed out
```

**The route guard.** It improves the user experience; the API still enforces security:

```typescript
export const authGuard: CanActivateFn = (route, state) => {
  const auth = inject(AuthService);
  return auth.isLoggedIn()
    ? true
    : inject(Router).createUrlTree(['/login'], { queryParams: { returnUrl: state.url } });
};

// app.routes.ts
{ path: 'orders', component: OrdersComponent, canActivate: [authGuard] }
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS (1.x) | `$httpProvider.interceptors` add the header. Guards are events like `$routeChangeStart` or ui-router hooks. | "In AngularJS we checked login in a route change event and added the header in an `$http` interceptor." |
| Angular 2 to 14 | Class interceptors with `HTTP_INTERCEPTORS`. Class guards that implement `CanActivate`. | "Our older app had an `AuthInterceptor` class and an `AuthGuard` class." |
| Angular 15 and later | Functional interceptors with `withInterceptors`, and functional guards like `CanActivateFn`. Signals hold the auth state in newer versions. | "Now guards and interceptors are plain functions that use `inject()`." |
| .NET Framework 4.x: MVC 5 | Forms authentication or OWIN cookie authentication. `[Authorize]` on controllers. | "MVC 5 used a cookie, so the browser sent it on every request." |
| .NET Framework 4.x: Web API 2 | OWIN middleware. `OAuthAuthorizationServerProvider` issued bearer tokens from a `/token` endpoint. `Microsoft.Owin.Security.Jwt` could validate JWTs. | "In Web API 2 we used OWIN OAuth with a `/token` endpoint and `[Authorize]`." |
| ASP.NET Core 2 to 7 | `AddJwtBearer` with `TokenValidationParameters`. The default handler is `JwtSecurityTokenHandler`. | "The JWT bearer middleware checks signature, issuer, audience and expiry." |
| ASP.NET Core 8 to 10 | The JWT bearer handler uses `JsonWebTokenHandler` by default. `MapIdentityApi` can issue its own bearer and refresh tokens for SPAs. | "After moving to .NET 8, we checked claim names, because the default handler changed." |
| Microsoft Entra ID (any version) | MSAL Angular (`MsalGuard`, `MsalInterceptor`) gets tokens. The API validates them with `Microsoft.Identity.Web`. | "In Azure we used Entra ID, so we did not write our own login or store passwords." |

## Interview questions

### Q1. Walk me through your login flow, end to end.

**Say this first:** The user posts email and password to the API. The API checks the password hash in SQL Server and returns a short JWT access token plus a refresh token in an HttpOnly cookie. An Angular interceptor adds the JWT to every call, and on a 401 it refreshes once and retries.

<details>
<summary>Deeper answer</summary>

Then name the other parts:

- **Storage:** the access token lives in memory in `AuthService`. On a page reload, the app calls `/refresh` once at startup.
- **API checks:** JWT bearer middleware checks signature, issuer, audience and expiry. `[Authorize]` and policies check roles.
- **Rotation:** each refresh token works once. If a used one comes back, we revoke all tokens for that user.
- **Guards:** a `CanActivateFn` guard sends anonymous users to `/login` with a `returnUrl`.
- **Logout:** we clear memory, revoke the refresh token in SQL Server and delete the cookie.

If your project used `localStorage` or Entra ID, say so. Then say what you would change and why.

</details>

**Follow-ups:**
- How long does your access token live, and why that number?
- What happens when the refresh token expires?

**Avoid saying:** "We store the password in the token." A JWT is only encoded, not encrypted, so anyone can read it.

### Q2. Where do you store the JWT in Angular, and why?

**Say this first:** I keep the access token in memory in a service, and the refresh token in an HttpOnly, Secure cookie. `localStorage` is easy, but any XSS bug can read it. JavaScript cannot read an HttpOnly cookie.

<details>
<summary>Deeper answer</summary>

| Place | XSS can steal it? | CSRF risk? | Survives reload? |
| --- | --- | --- | --- |
| `localStorage` | Yes | No | Yes |
| Memory (a service) | Harder | No | No, so call `/refresh` on start |
| HttpOnly cookie | No | Yes, so use `SameSite` and antiforgery | Yes |

**CSRF** (cross-site request forgery) means another site makes the browser send your cookie. `SameSite=Strict` and a narrow cookie `Path` reduce this risk.

The strongest option is the **BFF pattern** (Backend for Frontend). Angular talks only to its own backend using an HttpOnly session cookie. The backend keeps all tokens. The browser never sees a token.

</details>

**Follow-ups:**
- What is XSS, and how does Angular protect against it?
- What is `SameSite=None`, and when do you need it?

**Avoid saying:** "`localStorage` is safe because it is per domain." Any script on your own domain can read it, including an injected one.

### Q3. Why use both an access token and a refresh token?

**Say this first:** The access token is short-lived, so a stolen one works only for minutes. The refresh token lives longer, so the user does not log in again every 15 minutes. The server stores refresh tokens, so it can revoke them.

<details>
<summary>Deeper answer</summary>

A JWT is **stateless**. The API checks it with the signing key only, without a database call. That makes it fast, but the API cannot "cancel" a JWT before it expires. So you keep it short.

The refresh token is a random string, stored as a hash in SQL Server. On each refresh, the API marks the old one used and issues a new one. This is **rotation**. If an attacker and the user both use the same refresh token, the second use fails. The server then revokes the whole family of tokens for that user. This is **reuse detection**.

</details>

**Follow-ups:**
- How would you log out a user from all devices?
- Why hash the refresh token in the database?

**Avoid saying:** "The refresh token needs no database." Without a server-side record, you cannot revoke it or detect reuse.

### Q4. Ten API calls get 401 at the same time. What does your interceptor do?

**Say this first:** It must call `/refresh` only once. I keep the refresh call in one shared Observable with `shareReplay(1)`. All ten failed calls wait for it and then retry with the new token.

<details>
<summary>Deeper answer</summary>

Without sharing, ten refresh calls go out. With rotation, the first one rotates the token. The other nine send an already-used token. The server sees reuse and logs the user out.

The shared version stores the Observable in a field. `finalize` clears the field when the call completes, so the next expiry starts a fresh refresh. Also skip the interceptor logic for `/api/auth/` URLs. Otherwise a 401 from `/refresh` would try to refresh again, in a loop.

Some teams also refresh a little before expiry, using the token's `exp` claim. This avoids most 401s. The 401 handler stays as a safety net.

</details>

**Follow-ups:**
- What does `shareReplay(1)` do?
- How do you avoid a circular dependency between `HttpClient` and an auth interceptor?

**Avoid saying:** "Each request refreshes its own token." That breaks rotation and floods the API.

### Q5. Is an Angular route guard enough to protect a page?

**Say this first:** No. The guard only hides screens in the browser, and anyone can change browser code. The real protection is `[Authorize]` and policies on every API endpoint. The guard just gives a better user experience.

<details>
<summary>Deeper answer</summary>

A user can open dev tools, change a signal, and see the page. But the page shows no data, because every API call still needs a valid token with the right role.

Use both:

- **Angular:** `canActivate` for pages, `canMatch` to stop loading a lazy module, and `*ngIf` or `@if` to hide buttons.
- **API:** `[Authorize(Policy = "CanApproveOrders")]` on actions. Also check data ownership in code. "Can this user see order 42?" is a question no guard can answer.

</details>

**Follow-ups:**
- What is the difference between `canActivate` and `canMatch`?
- How do you show or hide a button by role?

**Avoid saying:** "The guard blocks the API too." Guards run only in Angular routing.

### Q6. How does the API validate a JWT? What is inside one?

**Say this first:** A JWT has three Base64Url parts: header, payload and signature. The API recomputes the signature with its key and compares. Then it checks the issuer, audience and expiry.

<details>
<summary>Deeper answer</summary>

- **Header:** the algorithm, like `HS256` or `RS256`.
- **Payload:** claims such as `sub` (user ID), `exp` (expiry time), `iss` (issuer), `aud` (audience) and roles.
- **Signature:** made from the header and payload with the key.

With **HS256**, the same secret signs and checks. Keep it in Azure Key Vault. With **RS256**, a private key signs and a public key checks. Entra ID uses this, and the API downloads public keys from the issuer's metadata.

If a claim changes, the signature no longer matches, so the token fails. The payload is readable by anyone, so never put secrets in it.

</details>

**Follow-ups:**
- What is `ClockSkew`?
- HS256 or RS256: which would you choose for many APIs?

**Avoid saying:** "The JWT is encrypted." A normal JWT is signed, not encrypted.

### Q7. What is the difference between 401 and 403?

**Say this first:** 401 means "I do not know who you are": the token is missing, wrong or expired. 403 means "I know who you are, but you are not allowed". The interceptor refreshes on 401, but never on 403.

<details>
<summary>Deeper answer</summary>

ASP.NET Core returns 401 from the authentication step through a **challenge**. It returns 403 from the authorization step through a **forbid**. In Angular, a 401 should try a refresh, then send the user to login. A 403 should show an "Access denied" message. Refreshing on 403 is useless, because a new token has the same roles.

</details>

**Follow-ups:**
- What should a 404 mean when a user asks for someone else's order?
- Where does `[AllowAnonymous]` fit?

**Avoid saying:** "They mean the same thing." Mixing them sends users into refresh loops.

### Q8. How would this change with Microsoft Entra ID?

**Say this first:** We would not build our own login or store passwords. Angular uses MSAL to sign the user in with Entra ID and get tokens. The .NET API validates them with `Microsoft.Identity.Web`.

<details>
<summary>Deeper answer</summary>

- **Angular:** `@azure/msal-angular` gives `MsalGuard` for routes and `MsalInterceptor` to add tokens. It uses the **authorization code flow with PKCE**, which is the safe flow for browser apps.
- **API:** `AddMicrosoftIdentityWebApi` reads the tenant and client ID from config. It checks tokens with Entra ID's public keys.
- **Roles:** app roles or groups come as claims in the token. Policies on the API read them.

MFA, password reset and account lockout come from Entra ID. Company apps in India often use this setup.

</details>

**Follow-ups:**
- What is PKCE in plain words?
- What is the difference between an ID token and an access token?

**Avoid saying:** "Entra ID only works for .NET Core." Web API 2 on .NET Framework can validate Entra tokens through OWIN middleware.

### Q9. How do you protect the login from password guessing?

**Say this first:** I slow the attacker down and watch for attacks. I rate limit the login endpoint and lock an account for a short time after several failures. I also add MFA for important accounts, and I return the same error for a wrong email or password.

<details>
<summary>Deeper answer</summary>

- **Rate limiting** by IP address and by account. ASP.NET Core 7 and later has `AddRateLimiter` built in.
- **Lockout.** ASP.NET Core Identity counts failed sign-ins and locks the account for a few minutes. Keep the lock short, or an attacker can lock out real users on purpose.
- **Slow hashing.** Password hashing algorithms are slow on purpose, so a stolen table is hard to crack.
- **MFA** (a second proof, such as a code from a phone app) stops most stolen passwords.
- **Logging.** Record failed logins, without the password, and alert on a spike.

**Credential stuffing** means trying passwords leaked from other sites. Rate limits, MFA and a breached-password check help.

</details>

**Follow-ups:**
- Why not lock the account forever after 5 failures?
- Why must the error message be the same for both cases? (It does not tell the attacker which emails exist.)

**Avoid saying:** "HTTPS protects us from password guessing." HTTPS only protects the data while it travels.

## Mistakes in real projects

1. **Many refresh calls at once.** Each failed request starts its own refresh. With rotation, users get logged out at random. Fix: share one refresh Observable with `shareReplay(1)`.
2. **Refresh loop.** The `/refresh` call also goes through the 401 logic. Fix: skip auth URLs in the interceptor.
3. **Long-lived access tokens.** A 7-day JWT cannot be revoked, so a stolen one works for a week. Fix: 5 to 15 minutes, plus refresh tokens.
4. **Cookie not sent.** The refresh cookie never reaches the API. The causes are a missing `withCredentials: true`, CORS without `AllowCredentials()`, or the wrong `SameSite` value. Fix: set all three. Note that `AllowCredentials()` needs exact origins, not `*`.
5. **Trusting the guard.** Pages are guarded, but API actions miss `[Authorize]`. Fix: add a global authorization policy, then open public endpoints with `[AllowAnonymous]`.

## Compare with

| | JWT in memory + refresh cookie | Cookie session (MVC 5, BFF) |
| --- | --- | --- |
| What the browser holds | Access token in JS memory, refresh token in HttpOnly cookie | One HttpOnly session cookie |
| Sent how | Interceptor adds `Authorization` header | Browser sends the cookie by itself |
| Main risk | XSS can use the token while the page is open | CSRF, so use `SameSite` and antiforgery tokens |
| Revoke | Revoke refresh token; access token lasts until expiry | Delete the session on the server |
| Good for | SPA calling one or more APIs | Same-site apps, and the safest SPA setup through a BFF |

## Where I used this

- How did your project log users in: your own login, Windows authentication, or Entra ID?
- Where did you keep the token, and what would you change now?
- Did users ever get logged out at random? What was the cause?
- How did you protect admin pages in Angular and admin endpoints in the API?

## Remember this

- Short access token in memory. Refresh token in an HttpOnly, Secure cookie, stored as a hash in SQL Server.
- Interceptor adds the Bearer header. On 401, refresh once, shared, then retry. Skip auth URLs.
- Rotate refresh tokens. If a used one comes back, revoke them all.
- The route guard is for the user experience. `[Authorize]` on the API is the real lock.
- 401 means "who are you?"; 403 means "not allowed".
