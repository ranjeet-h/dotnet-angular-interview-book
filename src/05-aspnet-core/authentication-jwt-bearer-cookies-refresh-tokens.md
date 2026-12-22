# Authentication: JWT bearer, cookies, refresh tokens

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

HTTP does not remember anyone. Each request arrives alone. So after a user logs in, the server needs a way to know the next request is from the same user.

An MVC app with Razor views usually uses a **cookie**. An Angular app that calls a Web API often uses a **JWT** in the `Authorization` header. A JWT should expire fast to limit damage if it leaks. But then users must log in again every 15 minutes. **Refresh tokens** fix that.

Interviewers ask about all three, and about where to store the token in the browser.

## The idea in plain words

Think of a big office building with a security guard.

- On the first day, you show your ID at the front desk. This is the **login**.
- The desk gives you a visitor badge with your name, your floor and an end time. Guards on every floor read the badge. They do not call the front desk each time. This badge is the **access token**.
- The badge expires at 6 pm. You also have a slip that lets the front desk print a new badge tomorrow without your ID again. This slip is the **refresh token**. The desk keeps a register of slips, so it can cancel one.

**Authentication** answers "who are you?". The server checks a credential once, then gives the client a cookie or a token. The client sends it with every request, and the server checks it each time.

**Authorization** is the next step. It answers "what are you allowed to do?". That has its own page.

## How it works

ASP.NET Core uses **authentication schemes**. A scheme is a named handler that knows how to read one kind of credential, like a cookie or a JWT.

**JWT bearer flow:**

1. The Angular app posts the user name and password to `/api/auth/login`.
2. The API checks the password. It creates a **JWT**. A JWT is a signed text string with three parts: header, payload and signature, joined by dots.
3. The payload holds **claims**. A claim is a fact about the user, like `sub` (user id), `email`, `role` and `exp` (expiry time).
4. The Angular app sends the token on every call: `Authorization: Bearer <token>`.
5. The JWT bearer handler checks the signature, the issuer, the audience and the expiry. It does not call the database. If all is good, it fills `HttpContext.User`.
6. When the token expires, the app sends the refresh token to `/api/auth/refresh` and gets a new pair.

```mermaid
sequenceDiagram
    participant A as Angular
    participant API as ASP.NET Core API
    participant DB as SQL Server
    A->>API: POST /login (email, password)
    API->>DB: check password hash
    API-->>A: access token (15 min) + refresh token (cookie)
    A->>API: GET /orders, Authorization: Bearer token
    API-->>A: 200 data (token checked, no DB call)
    A->>API: GET /orders (token expired)
    API-->>A: 401
    A->>API: POST /refresh (refresh token cookie)
    API->>DB: find refresh token, revoke it, save new one
    API-->>A: new access token + new refresh token
```

**Cookie flow:** the server checks the password and calls `SignInAsync`. ASP.NET Core writes an encrypted cookie that holds the claims. The browser sends the cookie on every request by itself. The cookie handler decrypts it and fills `HttpContext.User`.

A JWT is **signed, not encrypted**. Anyone can decode the payload and read it. The signature only proves nobody changed it. So never put a password or private data in a JWT.

## Code you would write at work

Set up JWT bearer authentication (ASP.NET Core 6 and later, package `Microsoft.AspNetCore.Authentication.JwtBearer`):

```csharp
var jwt = builder.Configuration.GetSection("Jwt");
builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddJwtBearer(options =>
    {
        options.TokenValidationParameters = new TokenValidationParameters
        {
            ValidateIssuer = true, ValidIssuer = jwt["Issuer"],
            ValidateAudience = true, ValidAudience = jwt["Audience"],
            ValidateLifetime = true,
            ClockSkew = TimeSpan.FromSeconds(30), // default is 5 minutes, too loose for 15-minute tokens
            IssuerSigningKey = new SymmetricSecurityKey(
                Encoding.UTF8.GetBytes(jwt["Key"]!)) // keep the key in Azure Key Vault, not in Git
        };
    });
builder.Services.AddAuthorization();

var app = builder.Build();
app.UseAuthentication(); // reads the token and sets HttpContext.User
app.UseAuthorization();  // must come after, it needs the user
```

Create the access token at login (package `System.IdentityModel.Tokens.Jwt`):

```csharp
public string CreateAccessToken(AppUser user, IEnumerable<string> roles)
{
    var claims = new List<Claim>
    {
        new(JwtRegisteredClaimNames.Sub, user.Id.ToString()),
        new(JwtRegisteredClaimNames.Email, user.Email),
        new(JwtRegisteredClaimNames.Jti, Guid.NewGuid().ToString()) // unique id, useful to block one token
    };
    claims.AddRange(roles.Select(r => new Claim(ClaimTypes.Role, r)));

    var key = new SymmetricSecurityKey(Encoding.UTF8.GetBytes(_options.Key)); // 32+ bytes for HS256
    var token = new JwtSecurityToken(_options.Issuer, _options.Audience, claims,
        expires: DateTime.UtcNow.AddMinutes(15), // short life limits damage if stolen
        signingCredentials: new SigningCredentials(key, SecurityAlgorithms.HmacSha256));
    return new JwtSecurityTokenHandler().WriteToken(token);
}
```

Create a refresh token and store only its hash in SQL Server (.NET 6 and later):

```csharp
public async Task<string> IssueRefreshTokenAsync(int userId)
{
    var raw = Convert.ToBase64String(RandomNumberGenerator.GetBytes(64)); // random, not a JWT
    _db.RefreshTokens.Add(new RefreshToken
    {
        UserId = userId,
        TokenHash = Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(raw))), // a DB leak does not leak tokens
        ExpiresAt = DateTime.UtcNow.AddDays(7)
    });
    await _db.SaveChangesAsync();
    return raw; // sent to the browser in an HttpOnly, Secure cookie
}
```

On `/refresh`, find the hash, check it is not expired or revoked, mark it revoked, and issue a new pair. This is **rotation**. If a revoked token comes back, someone copied it. Then revoke every token for that user.

Cookie sign-in for an MVC or Razor Pages app (ASP.NET Core 3.1 and later):

```csharp
builder.Services.AddAuthentication(CookieAuthenticationDefaults.AuthenticationScheme)
    .AddCookie(o =>
    {
        o.LoginPath = "/Account/Login";
        o.ExpireTimeSpan = TimeSpan.FromHours(8);
        o.SlidingExpiration = true;              // active users stay logged in
        o.Cookie.HttpOnly = true;                // JavaScript cannot read it
        o.Cookie.SecurePolicy = CookieSecurePolicy.Always;
    });

// In the login action, after the password check:
var identity = new ClaimsIdentity(claims, CookieAuthenticationDefaults.AuthenticationScheme);
await HttpContext.SignInAsync(CookieAuthenticationDefaults.AuthenticationScheme,
    new ClaimsPrincipal(identity));
```

The Angular side adds the token with a functional interceptor (Angular 15 and later):

```typescript
export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const token = inject(AuthService).accessToken(); // kept in memory, not localStorage
  return next(token ? req.clone({ setHeaders: { Authorization: `Bearer ${token}` } }) : req);
};
// app.config.ts: provideHttpClient(withInterceptors([authInterceptor]))
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: MVC 5, WebForms | Forms authentication (`<authentication mode="Forms">`, `FormsAuthentication.SetAuthCookie`), Windows authentication, or OWIN cookie middleware with ASP.NET Identity 2. | "Our MVC 5 app used OWIN cookie authentication with ASP.NET Identity." |
| .NET Framework 4.x: Web API 2 | OWIN middleware: `UseOAuthBearerTokens` with an `OAuthAuthorizationServerProvider`, or `UseJwtBearerAuthentication` from `Microsoft.Owin.Security.Jwt`. | "Web API 2 used OWIN to issue and check bearer tokens." |
| ASP.NET Core 2.0 and later | Schemes added with `AddAuthentication().AddCookie()` and `.AddJwtBearer()`. Middleware is `UseAuthentication()`. | "In Core, everything is a scheme. One app can have both cookies and JWT." |
| ASP.NET Core 7 | If only one scheme is registered, it becomes the default. The `dotnet user-jwts` tool creates test tokens for development. | "Since .NET 7, we can create dev tokens with dotnet user-jwts." |
| ASP.NET Core 8 | JWT bearer uses `JsonWebTokenHandler` by default instead of `JwtSecurityTokenHandler`. Identity API endpoints (`MapIdentityApi`) can issue bearer and refresh tokens. | "After upgrading to .NET 8, check claim names in your tokens, because the default handler changed." |
| ASP.NET Core 10 | Cookie authentication returns 401 or 403 for API endpoints, instead of redirecting to the login page. Check the docs for your version. | "Newer versions stop the login redirect for API calls." |

For Azure, many companies use **Microsoft Entra ID** (the new name of Azure Active Directory). The API validates Entra tokens with `AddMicrosoftIdentityWebApi` from the `Microsoft.Identity.Web` package. The Angular app signs in with MSAL Angular.

## Interview questions

### Q1. What is a JWT, and what are its parts?

**Say this first:** A JWT, or JSON Web Token, is a signed string the server gives after login. It has three Base64Url parts joined by dots: the header, the payload with claims, and the signature. The server checks the signature on every request, so it does not need a session store.

<details>
<summary>Deeper answer</summary>

- **Header:** the algorithm, like `HS256` or `RS256`, and the type.
- **Payload:** claims such as `sub`, `email`, `role`, `iss` (issuer), `aud` (audience), `exp` (expiry) and `iat` (issued at).
- **Signature:** made from the header, the payload and a key.

**HS256** uses one shared secret key to sign and check. **RS256** uses a private key to sign and a public key to check. RS256 is better when many APIs check tokens from one login server, because they only need the public key. The payload is only encoded, not encrypted. Anyone can read it.

</details>

**Follow-ups:**
- Is the payload encrypted? (No. Never put secrets in it.)
- What is the difference between HS256 and RS256?

**Avoid saying:** "A JWT is encrypted, so it is safe to put data in it."

### Q2. What does the server check when it validates a JWT?

**Say this first:** It checks the signature with the key, so nobody changed the token. Then it checks the issuer, the audience and the expiry time. In ASP.NET Core you set these in `TokenValidationParameters`.

<details>
<summary>Deeper answer</summary>

`ValidateIssuerSigningKey`, `ValidateIssuer`, `ValidateAudience` and `ValidateLifetime` should all be on. `ClockSkew` adds extra time to allow for clock differences between servers. The default is 5 minutes. For a 15-minute token that is a lot, so many teams set 30 seconds to 1 minute.

The handler does not call the database. So a token stays valid until it expires, even after the user logs out or changes the password.

</details>

**Follow-ups:**
- What is `ClockSkew`?
- What happens if you turn off `ValidateAudience`?

**Avoid saying:** "It checks the database to see if the token is valid." The normal JWT handler does not.

### Q3. Cookies or JWT: which do you use and when?

**Say this first:** For a server-rendered MVC or Razor Pages app, I use cookie authentication. For an API called by Angular, mobile apps or other services, I use JWT bearer tokens. If the Angular app and API are on the same site, cookies can work well too.

<details>
<summary>Deeper answer</summary>

Cookies are sent by the browser automatically. That is easy, but it brings **CSRF** risk. CSRF means another site tricks the browser into sending your cookie. You defend it with SameSite cookies and antiforgery tokens.

JWTs in the `Authorization` header are not sent automatically, so CSRF is not a risk. But if JavaScript can read the token, an **XSS** bug can steal it. XSS means an attacker runs their script on your page.

Many teams now use the **BFF pattern** (Backend for Frontend). The Angular app talks only to its own backend with an HttpOnly cookie. The backend holds the tokens and calls the APIs.

</details>

**Follow-ups:**
- What is CSRF, and why does it affect cookies only?
- What is the BFF pattern?

**Avoid saying:** "JWT is always more secure than cookies." Each has a different risk.

### Q4. Where should an Angular app store the token?

**Say this first:** A safe common choice is this. Keep the access token in memory, in a service. Keep the refresh token in an HttpOnly, Secure cookie. `localStorage` is easy, but any XSS bug can read it. An HttpOnly cookie cannot be read by JavaScript.

<details>
<summary>Deeper answer</summary>

| Place | XSS can steal it? | CSRF risk? | Survives a page refresh? |
| --- | --- | --- | --- |
| localStorage | Yes | No | Yes |
| Memory (a service) | Harder | No | No, so call /refresh on load |
| HttpOnly cookie | No | Yes, use SameSite and antiforgery | Yes |

Say what your project used, and what you would change. Many real projects use `localStorage`. That is fine to admit if you know the risk.

</details>

**Follow-ups:**
- How does the app stay logged in after a page refresh if the token is in memory?
- What does `SameSite=Strict` do?

**Avoid saying:** "localStorage is safe because it is per domain." XSS runs on your domain.

### Q5. What is a refresh token, and how do you make it safe?

**Say this first:** A refresh token is a long-lived, random string used only to get a new access token. The access token lives about 15 minutes, the refresh token days or weeks. I store only a hash of it in SQL Server, rotate it on every use, and revoke it on logout.

<details>
<summary>Deeper answer</summary>

Steps on `/refresh`:

1. Read the refresh token from the HttpOnly cookie.
2. Hash it and find the row in the `RefreshTokens` table.
3. Check it is not expired and not revoked.
4. Mark it revoked and save a new one. This is **rotation**.
5. Return a new access token and set the new refresh cookie.

If a revoked token is used again, someone stole it. **Reuse detection** then revokes all tokens for that user, so the user must log in again. The refresh token is sent only to the refresh endpoint, never to every API.

</details>

**Follow-ups:**
- Why store a hash and not the raw token?
- How many refresh tokens can one user have? (One per device is common.)

**Avoid saying:** "The refresh token is a JWT with a long expiry". It is usually a random value stored in the database, so you can revoke it.

### Q6. How do you log a user out when you use JWT?

**Say this first:** You cannot cancel a JWT on the server, because it is self-contained. So I keep access tokens short, revoke the refresh token in the database, and delete the tokens on the client. If we must block a token at once, we keep a deny list of token ids (`jti`) in Redis until they expire.

<details>
<summary>Deeper answer</summary>

Short expiry is the main tool. After logout, a stolen access token works only until it expires. For high-risk apps, a **deny list** checks each request's `jti` against Redis. That adds a lookup on every request, which removes part of the JWT benefit. Another option is a **security stamp** claim. You compare it with the user's current stamp, and change the stamp on password change.

</details>

**Follow-ups:**
- How do you log the user out from all devices?
- What happens to existing tokens when the user changes the password?

**Avoid saying:** "We delete the token from localStorage, so it is logged out." The token still works if someone copied it.

### Q7. What is the difference between 401 and 403?

**Say this first:** 401 Unauthorized means the server does not know who you are. The token is missing, expired or invalid. 403 Forbidden means the server knows who you are, but you are not allowed to do this.

<details>
<summary>Deeper answer</summary>

In ASP.NET Core, a failed authentication causes a **challenge**, which gives 401 for JWT. A failed authorization for a known user causes a **forbid**, which gives 403. The cookie handler redirects to the login page or the access-denied page instead. For APIs that use cookies, override `Events.OnRedirectToLogin` to return 401 in older versions.

The Angular interceptor uses this. On 401 it tries `/refresh` once. On 403 it shows "You do not have access".

</details>

**Follow-ups:**
- Why does a cookie-protected API return 302 instead of 401?
- What should the Angular interceptor do on each code?

**Avoid saying:** "401 and 403 mean the same thing."

### Q8. How do you protect an API with Microsoft Entra ID?

**Say this first:** We register the API and the Angular app in Entra ID. The Angular app signs in with MSAL and gets an access token for the API's scope. The API validates the token with `Microsoft.Identity.Web`, using `AddMicrosoftIdentityWebApi`.

<details>
<summary>Deeper answer</summary>

Entra ID is the token issuer, so the API does not store passwords. The API config holds the tenant id, the client id and the audience, under an `AzureAd` section in `appsettings.json`. Entra signs tokens with RS256, and the API downloads the public keys from Entra's metadata endpoint. Roles come from **app roles** defined in the app registration. They appear in the `roles` claim.

</details>

**Follow-ups:**
- What is the difference between a scope and an app role?
- How does one service call another with a token? (Client credentials flow.)

**Avoid saying:** "Entra ID is only for Azure portal login." It is a full identity provider for your apps.

## Mistakes in real projects

1. **Signing key in `appsettings.json` and in Git.** Anyone with repo access can create tokens. Fix: keep it in Azure Key Vault or user secrets, and rotate it.
2. **Access tokens that live for days.** A stolen token works for days. Fix: 5 to 60 minutes, plus refresh tokens.
3. **`UseAuthorization` before `UseAuthentication`.** Every user looks anonymous, so `[Authorize]` always fails. Fix: authentication first.
4. **Turning off validation to "make it work".** `ValidateIssuer = false` or `ValidateAudience = false` lets tokens from other apps in. Fix: set the right issuer and audience values.
5. **Private data in the JWT payload.** Anyone can decode it. Fix: keep only ids and roles in the token.

## Compare with

| | Cookie authentication | JWT bearer |
| --- | --- | --- |
| How the client sends it | Browser adds the cookie by itself | App adds the `Authorization` header |
| Best for | Server-rendered MVC, Razor Pages, BFF | APIs for SPAs, mobile, service-to-service |
| Main risk | CSRF | Token theft through XSS |
| Logout | Delete the cookie on the server side | Wait for expiry, revoke the refresh token |
| Works across domains | Hard | Easy |

## Where I used this

- Which login did your .NET Framework app use? Forms authentication, Windows authentication, OWIN cookies or OWIN bearer tokens?
- Where did your Angular app store the token, and would you change it now?
- How long did your access tokens live? Did you have refresh tokens?
- Did your company use Entra ID (Azure AD)? How did the API check the token?

## Remember this

- Authentication = who you are. Authorization = what you can do.
- A JWT is signed, not encrypted. Validate signature, issuer, audience and expiry.
- Short access token, long refresh token. Hash refresh tokens, rotate them, revoke on logout.
- Cookies bring CSRF risk. Tokens in JavaScript bring XSS risk.
- `UseAuthentication()` before `UseAuthorization()`. 401 = not known. 403 = not allowed.
