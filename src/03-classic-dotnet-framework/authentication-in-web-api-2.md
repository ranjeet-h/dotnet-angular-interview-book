# Authentication in Web API 2

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An Angular app calls your Web API 2 service to load salary slips. Without a login check, anyone who knows the URL can read every slip. An MVC site can use a login cookie, but a mobile app or another server cannot log in through an HTML form.

So an API needs a way to know who is calling on every request. It also needs a way to decide what that caller may do. Web API 2 gives you several ways to do this, and interviewers ask you to compare them.

## The idea in plain words

Think of a gated housing society. At the gate, the security guard checks who you are. A resident shows a sticker on the car. A visitor shows a phone OTP. A delivery boy shows a company ID card. After the gate, each building decides who may enter which flat.

- The gate check is **authentication**: "Who are you?"
- The building rule is **authorization**: "Are you allowed here?"
- The car sticker, OTP and ID card are different **schemes**: Basic, API key, bearer token.

**Authentication** finds out who the caller is. **Authorization** decides what the caller may do. In Web API 2, authentication runs first and sets a **principal**. A principal is an object that holds the user's identity and roles. Then `[Authorize]` reads that principal.

## How it works

A request passes several layers before your action runs. Authentication can live in any of them.

1. **OWIN middleware.** OWIN is a standard way to plug small pieces of code in front of your app. Katana is Microsoft's OWIN library. Middleware like `UseOAuthBearerTokens` or `UseJwtBearerAuthentication` reads the `Authorization` header and sets the user.
2. **Message handlers.** A message handler is a class that derives from `DelegatingHandler`. It sees every request before routing. It is a good place for an API key check.
3. **Authentication filters.** Web API 2 added `IAuthenticationFilter`. It runs before authorization filters. You can attach it to one controller or one action.
4. **Authorization filters.** `[Authorize]` checks that the principal is authenticated and in the right role. If not, it returns 401 Unauthorized.
5. **Your action.** Inside the controller, `User` gives you the principal.

```mermaid
flowchart LR
    C[Client sends request with Authorization header] --> O[OWIN middleware: bearer or JWT]
    O --> H[Message handlers: API key]
    H --> F[Authentication filter]
    F --> A["[Authorize] filter"]
    A -->|no user or wrong role| X[401 Unauthorized]
    A --> Act[Controller action reads User]
```

The common schemes:

| Scheme | What the client sends | Notes |
| --- | --- | --- |
| Basic | `Authorization: Basic <base64 of user:password>` | Base64 is not encryption. Use only over HTTPS. |
| API key | A header like `X-Api-Key: abc123` | Good for server-to-server calls. The key identifies an app, not a person. |
| Bearer token (OWIN OAuth) | `Authorization: Bearer <token>` | The token comes from a `/Token` endpoint. Default in the Web API 2 template with Individual Accounts. |
| JWT | `Authorization: Bearer <JWT>` | A JWT (JSON Web Token) is a signed token that any server can check with the key. Used with Azure AD and other identity servers. |
| Windows | Kerberos or NTLM, handled by IIS | Good for intranet apps inside a company domain. |

## Code you would write at work

**An API key check in a message handler** (Web API 2, .NET Framework 4.x):

```csharp
public class ApiKeyHandler : DelegatingHandler
{
    protected override async Task<HttpResponseMessage> SendAsync(
        HttpRequestMessage request, CancellationToken cancellationToken)
    {
        IEnumerable<string> values;
        // Check the key before routing, so no controller code runs for bad callers
        if (!request.Headers.TryGetValues("X-Api-Key", out values)
            || !ApiKeyStore.IsValid(values.First()))
        {
            return request.CreateResponse(HttpStatusCode.Unauthorized);
        }
        return await base.SendAsync(request, cancellationToken);
    }
}

// WebApiConfig.Register
config.MessageHandlers.Add(new ApiKeyHandler());
```

**OWIN OAuth bearer tokens**, as in the Web API 2 template (Startup.Auth.cs):

```csharp
public void ConfigureAuth(IAppBuilder app)
{
    var options = new OAuthAuthorizationServerOptions
    {
        TokenEndpointPath = new PathString("/Token"),   // client posts user name and password here
        Provider = new MyOAuthProvider(),
        AccessTokenExpireTimeSpan = TimeSpan.FromHours(1),
        AllowInsecureHttp = false                       // tokens only over HTTPS
    };
    app.UseOAuthBearerTokens(options); // issues tokens and also reads them on later calls
}
```

The provider checks the password and builds the identity:

```csharp
public class MyOAuthProvider : OAuthAuthorizationServerProvider
{
    public override Task ValidateClientAuthentication(OAuthValidateClientAuthenticationContext context)
    {
        context.Validated(); // one trusted client (our own Angular app), so no client secret
        return Task.FromResult(0);
    }

    public override Task GrantResourceOwnerCredentials(OAuthGrantResourceOwnerCredentialsContext context)
    {
        if (!UserStore.CheckPassword(context.UserName, context.Password))
        {
            context.SetError("invalid_grant", "Wrong user name or password.");
            return Task.FromResult(0);
        }
        var identity = new ClaimsIdentity(context.Options.AuthenticationType);
        identity.AddClaim(new Claim(ClaimTypes.Name, context.UserName));
        identity.AddClaim(new Claim(ClaimTypes.Role, "HrUser")); // [Authorize(Roles = "HrUser")] reads this
        context.Validated(identity);
        return Task.FromResult(0);
    }
}
```

**Validating Azure AD tokens** (now called Microsoft Entra ID) with the Katana package `Microsoft.Owin.Security.ActiveDirectory`:

```csharp
app.UseWindowsAzureActiveDirectoryBearerAuthentication(
    new WindowsAzureActiveDirectoryBearerAuthenticationOptions
    {
        Tenant = "contoso.onmicrosoft.com",
        TokenValidationParameters = new TokenValidationParameters
        {
            ValidAudience = "api://payroll-api" // reject tokens issued for other apps
        }
    });
```

**Protecting actions.** Use the attribute from `System.Web.Http`, not `System.Web.Mvc`:

```csharp
[Authorize] // System.Web.Http.AuthorizeAttribute
public class PayslipsController : ApiController
{
    [Authorize(Roles = "HrUser")]
    public IHttpActionResult Get(int id)
    {
        var name = User.Identity.Name; // the principal set by authentication
        return Ok(PayslipService.Find(id, name));
    }

    [AllowAnonymous]
    public IHttpActionResult GetHolidays() => Ok(HolidayService.All());
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| Web API 1 (.NET 4.0, 2012) | No authentication filters. Teams used message handlers or IIS. The principal lived in `Thread.CurrentPrincipal`. | "In Web API 1 we did Basic or API key checks in a `DelegatingHandler`." |
| Web API 2 and 2.2 (.NET 4.5 and later, 4.x) | OWIN and Katana middleware for tokens. `IAuthenticationFilter`, `HostAuthenticationFilter` and `SuppressDefaultHostAuthentication`. The template uses OWIN OAuth bearer tokens. | "We used OWIN bearer tokens or JWT middleware, and `[Authorize]` from System.Web.Http." |
| Katana 3.x and 4.x packages | `UseJwtBearerAuthentication` for JWTs from any issuer. Azure AD bearer middleware for Entra ID tokens. | "For Azure AD we validated JWTs in OWIN with the tenant and the audience." |
| ASP.NET Core 2.0 to 5 | `services.AddAuthentication().AddJwtBearer(...)`, then `app.UseAuthentication()` and `app.UseAuthorization()`. Policies replace most role strings. | "Core has one authentication system with schemes, and policy-based authorization." |
| ASP.NET Core 6 to 10 and later | Same model in `Program.cs`. `Microsoft.Identity.Web` for Entra ID. .NET 8 added `MapIdentityApi` for token endpoints with ASP.NET Core Identity. | "Today I use AddJwtBearer or Microsoft.Identity.Web, with policies, in Program.cs." |

## Interview questions

### Q1. What is the difference between authentication and authorization?

**Say this first:** Authentication checks who the caller is. Authorization checks what the caller may do. In Web API 2, authentication sets the principal, and `[Authorize]` uses that principal to allow or block the call.

<details>
<summary>Deeper answer</summary>

Authentication runs first. OWIN middleware, a message handler or an authentication filter reads the credentials. It then sets `User`, which is an `IPrincipal`. Authorization runs next. `[Authorize]` checks `User.Identity.IsAuthenticated`, and also `Roles` or `Users` if you set them. If authentication fails, the user stays anonymous, and `[Authorize]` returns 401.

</details>

**Follow-ups:**
- What status code do you return for each failure? (401 for "not logged in", 403 for "logged in but not allowed")
- Where does the principal live in Web API 2?

**Avoid saying:** "Authorization means checking the password." Checking the password is authentication.

### Q2. How do you secure a Web API 2 service? Which options do you know?

**Say this first:** For browser and mobile clients, I use bearer tokens, either OWIN OAuth tokens or JWTs from Azure AD. For server-to-server calls, an API key or client credentials token. For intranet apps, Windows authentication. Always over HTTPS.

<details>
<summary>Deeper answer</summary>

- **Basic authentication:** user name and password in every request, Base64-encoded. Easy, but the password travels each time. HTTPS is a must.
- **API key:** a shared secret in a header. It identifies an app. Rotate keys and store them in Azure Key Vault, not in code.
- **OWIN OAuth bearer token:** the client posts credentials to `/Token` once. It gets a token and sends it as `Bearer` on every call.
- **JWT:** a signed token with claims. Any API that knows the signing key can check it without a database call.
- **Windows authentication:** IIS does it with Kerberos or NTLM. The user is the domain account.

Add `RequireHttps` checks or an HTTPS-only binding in IIS. Tokens and keys over plain HTTP can be stolen.

</details>

**Follow-ups:**
- Why is Basic authentication unsafe without HTTPS?
- Where do you store API keys?

**Avoid saying:** "We encrypt the password with Base64." Base64 is encoding. Anyone can decode it.

### Q3. How does token-based authentication with OWIN work in Web API 2?

**Say this first:** The client posts user name and password to the `/Token` endpoint with `grant_type=password`. The OAuth provider checks them and returns an access token. The client then sends `Authorization: Bearer <token>` on every call, and the OWIN middleware turns that token back into a user.

<details>
<summary>Deeper answer</summary>

`UseOAuthBearerTokens` adds two pieces: an authorization server that issues tokens at `TokenEndpointPath`, and bearer middleware that reads tokens. Your `OAuthAuthorizationServerProvider` checks the password in `GrantResourceOwnerCredentials` and adds claims.

The password grant is an old flow. New systems should use the authorization code flow with PKCE, often through Entra ID. Say this if the interviewer asks what you would build today.

The default token is not a JWT. It is an encrypted ticket. On IIS, the machine key protects it. So in a web farm, every server needs the **same `machineKey`** in web.config, or a token from server A fails on server B.

The Web API 2 template also calls `config.SuppressDefaultHostAuthentication()` and adds `HostAuthenticationFilter`. This makes the API ignore the login cookie and trust only the bearer token.

</details>

**Follow-ups:**
- How do you add refresh tokens? (set `RefreshTokenProvider` on the options)
- How do you log out a user with a bearer token? (you cannot take back the token; keep it short-lived or keep a block list)

**Avoid saying:** "The token is stored in the server session." Bearer tokens are stateless. The server does not keep them.

### Q4. What is a JWT, and how do you validate it in Web API 2?

**Say this first:** A JWT is a token with three Base64Url parts: header, payload and signature. The payload holds claims like the user name and roles. The API checks the signature, the issuer, the audience and the expiry time before trusting it.

<details>
<summary>Deeper answer</summary>

In Web API 2 you validate JWTs with Katana middleware: `UseJwtBearerAuthentication` from `Microsoft.Owin.Security.Jwt`, or the Azure AD bearer middleware for Entra ID. You set `TokenValidationParameters`:

- **ValidIssuer:** who made the token.
- **ValidAudience:** which API the token is for.
- **IssuerSigningKey:** the key to check the signature. For Azure AD, the middleware downloads the keys for you.
- **Lifetime:** the middleware rejects expired tokens by default.

The payload is only encoded, not encrypted. So never put a password or a PAN number in it.

</details>

**Follow-ups:**
- What is the difference between symmetric (HS256) and asymmetric (RS256) signing?
- What is clock skew, and why do tokens sometimes fail a few minutes early or late?

**Avoid saying:** "A JWT is encrypted, so it is safe to put secrets in it." A normal signed JWT can be read by anyone.

### Q5. What is IAuthenticationFilter in Web API 2? How is it different from a message handler?

**Say this first:** `IAuthenticationFilter` is a filter added in Web API 2. It runs before authorization filters and sets the principal. Unlike a message handler, you can attach it to one controller or one action. A message handler runs for every request, before routing.

<details>
<summary>Deeper answer</summary>

The filter has two methods:

- `AuthenticateAsync`: read the credentials, then set `context.Principal`, or set `context.ErrorResult` if the credentials are bad.
- `ChallengeAsync`: add a `WWW-Authenticate` header to a 401 response, so the client knows which scheme to use.

Pick a **message handler** when every route needs the same check, like an API key. Pick a **filter** when only some controllers need a scheme. Pick **OWIN middleware** for tokens, because it also works for other OWIN parts of the app.

</details>

**Follow-ups:**
- In what order do message handlers, authentication filters and authorization filters run?
- What does `HostAuthenticationFilter` do?

**Avoid saying:** "Authentication filters and authorization filters are the same thing." They answer two different questions.

### Q6. Why does [Authorize] not work on my ApiController?

**Say this first:** The most common reason is the wrong namespace. `ApiController` needs `System.Web.Http.AuthorizeAttribute`. The MVC one, `System.Web.Mvc.AuthorizeAttribute`, is ignored by Web API.

<details>
<summary>Deeper answer</summary>

MVC and Web API 2 have two separate pipelines with two sets of filters. They have the same class names in different namespaces. Other reasons `[Authorize]` seems not to work:

- No authentication middleware is set up, so `User` is always anonymous.
- `[AllowAnonymous]` sits on the controller or action.
- The role claim type does not match. `[Authorize(Roles = "...")]` reads the role claim type of the identity. A JWT may use `roles` instead.

Also note: Web API 2's `AuthorizeAttribute` returns **401 even when the user is logged in but has the wrong role**. Many teams override `HandleUnauthorizedRequest` to return 403 in that case.

</details>

**Follow-ups:**
- How do you apply `[Authorize]` to every API at once? (`config.Filters.Add(new AuthorizeAttribute())`)
- How would you write a custom authorization filter?

**Avoid saying:** "Web API and MVC share the same filters." They do not in .NET Framework. They are one framework only in ASP.NET Core.

### Q7. How do you call a secured Web API 2 from Angular?

**Say this first:** After login, Angular stores the access token. An HTTP interceptor adds `Authorization: Bearer <token>` to every API call. When the API returns 401, the app refreshes the token or sends the user to the login page.

<details>
<summary>Deeper answer</summary>

With Azure AD, teams use MSAL for Angular (`@azure/msal-angular`). Its interceptor gets the token and adds the header for you. With a plain token endpoint, you write a small `HttpInterceptor`. Storage is a trade-off. Memory is safest but is lost on refresh. `localStorage` survives a refresh but any script can read it. If the API is on another domain, you also need CORS for the `Authorization` header.

</details>

**Follow-ups:**
- What is XSS, and why does it matter for tokens in `localStorage`?
- Why does the browser send an OPTIONS request before the real call?

**Avoid saying:** "We pass the token in the query string." URLs end up in logs and browser history.

## Mistakes in real projects

1. **Using the MVC `[Authorize]` on an `ApiController`.** The API stays open. Fix: use `System.Web.Http.AuthorizeAttribute` and test with no token.
2. **Different machine keys on servers behind a load balancer.** OWIN tokens fail at random. Fix: set the same `machineKey` on every server, or move to JWTs.
3. **Long-lived tokens with no refresh.** The template default is 14 days. A stolen token works for two weeks. Fix: short access tokens (15 to 60 minutes) and refresh tokens.
4. **API keys and signing keys in web.config, checked into Git.** Fix: keep them in Azure Key Vault or App Service settings. Use Azure DevOps secret variables in pipelines.
5. **Cookie and token both accepted.** The API then needs CSRF protection too. Fix: call `SuppressDefaultHostAuthentication()` so the API trusts only bearer tokens.

## Compare with

| | Cookie (MVC 5 forms login) | Bearer token (Web API 2) |
| --- | --- | --- |
| Who sends it | Browser, on its own | Client code, in a header |
| Server memory | Ticket in the cookie, or a session | Nothing stored; token checked each time |
| Works for mobile and other servers | Poorly | Yes |
| CSRF risk | Yes, needs anti-forgery tokens | No, if only the header is accepted |
| Logout | Delete the cookie | Wait for expiry, or keep a block list |

## Where I used this

- Which scheme did your Web API 2 project use: OWIN tokens, JWT from Azure AD, API key or Windows?
- Did you write a custom handler or filter? What did it check?
- Did you ever see tokens fail on some servers only? What was the cause?
- How did your Angular app add the token to calls, and what happened on a 401?

## Remember this

- Authentication = who are you. Authorization = what may you do.
- Web API 2 order: OWIN middleware, then message handlers, then authentication filters, then `[Authorize]`.
- Use `System.Web.Http.AuthorizeAttribute` on `ApiController`, not the MVC one.
- OWIN template tokens are not JWTs; they need the same machine key on every server.
- Always HTTPS. Base64 is not encryption, and a JWT payload is readable.
