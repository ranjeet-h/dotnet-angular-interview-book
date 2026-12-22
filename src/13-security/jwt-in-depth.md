# JWT in depth

> Type: A · Level: Senior · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An API runs on four servers behind a load balancer. The user logs in on server one. The next request lands on server three, which has no session for them. The app asks them to log in again.

A signed token carries the facts with each request. Any server can check it without shared session memory.

## The idea in plain words

Think of a signed pass for an event. It says your name, your seat and the closing time. The guard checks the organiser's stamp. The guard does not phone the office.

A **JWT** (JSON Web Token) is a small signed text that carries facts about a user. It is signed, not encrypted.

## How it works

A JWT has three parts, joined by dots: `header.payload.signature`.

1. **Header:** the signing algorithm and the key id.
2. **Payload:** the claims. A claim is one fact, such as user id or expiry.
3. **Signature:** proof that nobody changed the first two parts.

The first two parts are only Base64Url encoded. Anyone who has the token can read them.

| Claim | Meaning |
| --- | --- |
| `iss` | Who issued the token |
| `aud` | Which API the token is for |
| `sub` | Which user it is about |
| `exp` | When it expires |
| `nbf` | Not valid before this time |
| `jti` | Unique id of the token |

There are two common signing styles.

| Style | Key | Use it when |
| --- | --- | --- |
| HS256 | One shared secret signs and checks | One app creates and reads its own tokens |
| RS256 or ES256 | Private key signs, public key checks | Many APIs trust one identity server |

```mermaid
sequenceDiagram
    participant A as Angular app
    participant I as Identity server
    participant API
    A->>I: Sign in
    I-->>A: Access token and refresh token
    A->>API: Request with Authorization: Bearer token
    API->>API: Check signature, issuer, audience, expiry
    API-->>A: Data
    A->>I: Token expired, send refresh token
    I-->>A: New access token
```

## Code you would write at work

Validating tokens in ASP.NET Core 6 and later:

```csharp
builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddJwtBearer(options =>
    {
        // The handler downloads the public keys from the authority.
        options.Authority = builder.Configuration["Auth:Authority"];
        options.Audience = builder.Configuration["Auth:Audience"];
        // Default is 5 minutes of extra life. Make it smaller on purpose.
        options.TokenValidationParameters.ClockSkew = TimeSpan.FromMinutes(1);
    });
```

Adding the token in Angular 15 and later:

```typescript
export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const token = inject(AuthService).accessToken();
  // Never send our token to other hosts.
  if (!token || !req.url.startsWith('/api/')) {
    return next(req);
  }
  return next(req.clone({ setHeaders: { Authorization: `Bearer ${token}` } }));
};
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: Web API 2 | OWIN middleware from `Microsoft.Owin.Security.Jwt`, or a custom message handler. | "We validated tokens in OWIN before the controller ran." |
| ASP.NET Core 2 to 7 | `AddJwtBearer`. It used `JwtSecurityTokenHandler` to read tokens. | "Built in, we only configure the checks." |
| ASP.NET Core 8 and later | Uses the faster `JsonWebTokenHandler` by default. | "Custom code that casts to the old token type may break on upgrade." |

## Interview questions

### Q1. What is a JWT and what is inside it?

**Say this first:** A JWT is a signed token with three parts: header, payload and signature. The payload holds claims such as user, issuer, audience and expiry. The signature shows that nothing was changed.

<details>
<summary>Deeper answer</summary>

JWT is defined in RFC 7519. The signed form is called JWS. There is also an encrypted form called JWE, which hides the content. Most APIs use the signed form.

</details>

**Follow-ups:**
- Can a user read the payload? (Yes.)
- Can a user change it? (The signature check then fails.)

**Avoid saying:** "JWT is encrypted, so we can put passwords in it." Normal JWTs can be read by anyone.

### Q2. How does the API validate a token?

**Say this first:** It checks the signature with the trusted key. It then checks the issuer, the audience and the expiry. If any check fails, it returns 401.

<details>
<summary>Deeper answer</summary>

With an authority configured, the handler reads the discovery document and the public keys. It caches them and refreshes them when keys change. It must also accept only expected algorithms.

</details>

**Follow-ups:**
- What happens when the signing key is rotated?
- Why check the audience? (A token for another API must not work here.)

**Avoid saying:** "We decode it and read the user id." Decoding is not validating.

### Q3. How do you log out or revoke a JWT?

**Say this first:** A signed token stays valid until it expires. So I keep access tokens short, such as 15 minutes. On logout I revoke the refresh token on the server.

<details>
<summary>Deeper answer</summary>

If you need instant blocking, keep a deny list of `jti` values in Redis until they expire. Or check a user "security stamp" or version on each request. Both bring back a server lookup, which is a trade-off.

</details>

**Follow-ups:**
- What if a user's role is removed?
- Does deleting the token in the browser end it? (Only for that browser.)

**Avoid saying:** "We delete it from localStorage, so it is dead." A stolen copy still works.

### Q4. What is a refresh token?

**Say this first:** It is a long-life token used only to get new access tokens. The server stores it, so it can be revoked. The user does not need to log in again every few minutes.

<details>
<summary>Deeper answer</summary>

Use **rotation**: each refresh returns a new refresh token and cancels the old one. If an old one is used again, someone may have copied it. Then cancel the whole chain. Store only a hash of refresh tokens in the database.

</details>

**Follow-ups:**
- What happens if two tabs refresh at the same time?
- Where does the SPA keep the refresh token?

**Avoid saying:** "Just make the access token valid for one year." A stolen token then works for a year.

### Q5. Where should an Angular app keep the token?

**Say this first:** The safest common choice is a `HttpOnly`, `Secure`, `SameSite` cookie, set by the server. JavaScript cannot read it. With cookies I must also protect against CSRF.

<details>
<summary>Deeper answer</summary>

`localStorage` is easy but any injected script can read it. Memory is safer but lost on page reload. A **backend for frontend (BFF)** keeps the tokens on the server and gives the browser only a cookie.

</details>

**Follow-ups:**
- What is the difference between XSS and CSRF here?
- What does `SameSite=Strict` do?

**Avoid saying:** "localStorage is secure because of HTTPS." HTTPS does not stop a script on the page.

### Q6. HS256 or RS256?

**Say this first:** HS256 uses one secret for signing and checking. RS256 uses a private key to sign and a public key to check. With many services I use RS256, so only the issuer can create tokens.

<details>
<summary>Deeper answer</summary>

With HS256, every API that can check a token can also create one. A short or guessable secret can be cracked offline. Keep keys in Azure Key Vault and rotate them.

</details>

**Follow-ups:**
- What is the `kid` header for?
- How long should an HS256 secret be? (At least 256 random bits.)

**Avoid saying:** "RS256 encrypts the token." It signs it.

### Q7. What attacks on JWT do you know?

**Say this first:** Token theft, weak secrets, and servers that skip checks. An old library bug accepted `alg: none`, which means no signature. A good library rejects that.

<details>
<summary>Deeper answer</summary>

Another attack is **algorithm confusion**. The attacker switches RS256 to HS256 and signs with the public key. The fix is to fix the allowed algorithms on the server. Also never turn off issuer, audience or lifetime checks to "make it work".

</details>

**Follow-ups:**
- How do you limit damage from a stolen token?
- What should never go into a payload?

**Avoid saying:** "JWT cannot be attacked because it is signed." The checks can be wrong.

### Q8. JWT or server-side session?

**Say this first:** A session is easy to revoke because the server holds it. A JWT scales well across services because no lookup is needed. For a simple web app, a cookie session is often enough.

<details>
<summary>Deeper answer</summary>

Sessions across many servers need a shared store such as Redis. JWTs make revocation harder and requests larger. Pick based on who calls the API.

</details>

**Follow-ups:**
- What if a mobile app also calls the API?
- What makes a cookie "session" cookie?

**Avoid saying:** "JWT is always better." It depends on the system.

## Mistakes in real projects

- **Personal data in the payload.** Anyone with the token reads it. Fix: keep only ids and roles.
- **Lifetime checks turned off during testing, then shipped.** Fix: keep validation on and use test tokens.
- **Token logged with request headers.** Fix: remove the `Authorization` header from logs.
- **Secret committed in `appsettings.json`.** Fix: move it to Key Vault and replace it.
- **Too many roles in one token.** Headers get too large. Fix: send less and look up the rest.

## Compare with

| | Access token | ID token | Refresh token |
| --- | --- | --- | --- |
| For | The API | The client app | The identity server |
| Says | What you may call | Who signed in | You may get new tokens |
| Life | Short | Short | Longer |

See [OAuth 2.0 and OpenID Connect flows](oauth-2-0-and-openid-connect-flows.md) and [JWT bearer, cookies and refresh tokens](../05-aspnet-core/authentication-jwt-bearer-cookies-refresh-tokens.md).

## Where I used this

- Who issued the tokens in your app? How long did they live?
- Where did the front end keep them, and why?
- How did you handle expiry while a user was filling a long form?
- Did you debug a 401? Which check was failing?

## Remember this

- A JWT is signed, not secret.
- Check signature, issuer, audience and expiry.
- Short access tokens, rotating refresh tokens.
- Never put secrets or personal data in the payload.
