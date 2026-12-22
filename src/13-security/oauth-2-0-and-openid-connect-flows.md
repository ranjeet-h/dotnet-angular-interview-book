# OAuth 2.0 and OpenID Connect flows

> Type: A · Level: Senior · Asked in: backend, frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A printing app wants your photos from another service. In the old way, you gave it your password. Then it could read everything, change anything and keep the password forever.

OAuth gives the app limited access without your password.

## The idea in plain words

Think of a hotel key card. The front desk checks your ID once. It gives you a card that opens only your room, only until check-out. The card is not your ID.

- **OAuth 2.0** is a standard for giving an app limited access to an API.
- **OpenID Connect (OIDC)** is a layer on top of OAuth that tells the app who signed in.

## How it works

There are four roles.

| Role | Meaning | Example |
| --- | --- | --- |
| Resource owner | The user | You |
| Client | The app that wants access | Angular app |
| Authorization server | Signs users in and issues tokens | Microsoft Entra ID |
| Resource server | The API that holds the data | ASP.NET Core API |

A **scope** is a named permission, such as `orders.read`.

The main flow is **authorization code with PKCE**. PKCE (said "pixie") stops a stolen code from being used.

```mermaid
sequenceDiagram
    participant U as User
    participant A as Angular app
    participant S as Authorization server
    participant API
    A->>A: Create random code_verifier and its hash
    A->>S: Redirect with the hash, scopes and state
    U->>S: Sign in and agree
    S-->>A: Redirect back with a one-time code
    A->>S: Send code and code_verifier
    S-->>A: Access token, ID token, refresh token
    A->>API: Call with the access token
```

The server hashes the verifier and compares it with the first hash. A thief with only the code cannot pass this check.

| Flow | Use it for |
| --- | --- |
| Authorization code with PKCE | Web apps, SPAs, mobile apps |
| Client credentials | Service to service, no user |
| Device code | TVs and command line tools |
| Refresh token | Getting a new access token |
| Implicit, password grant | Old flows. Do not use in new work. |

## Code you would write at work

A server web app signing in with OIDC (ASP.NET Core 6 and later):

```csharp
builder.Services.AddAuthentication(o =>
    {
        o.DefaultScheme = CookieAuthenticationDefaults.AuthenticationScheme;
        o.DefaultChallengeScheme = OpenIdConnectDefaults.AuthenticationScheme;
    })
    .AddCookie()
    .AddOpenIdConnect(o =>
    {
        o.Authority = builder.Configuration["Oidc:Authority"];
        o.ClientId = builder.Configuration["Oidc:ClientId"];
        o.ClientSecret = builder.Configuration["Oidc:ClientSecret"]; // server apps only
        o.ResponseType = "code";
        o.UsePkce = true;
    });
```

A background job calling an API with client credentials, using `Azure.Identity`:

```csharp
var credential = new ClientSecretCredential(tenantId, clientId, clientSecret);
var token = await credential.GetTokenAsync(
    new TokenRequestContext(new[] { "api://orders-api/.default" }), ct);

http.DefaultRequestHeaders.Authorization =
    new AuthenticationHeaderValue("Bearer", token.Token);
```

In Azure, prefer a managed identity here, so there is no secret. In Angular, use a tested library such as `@azure/msal-angular`. Do not write the flow by hand.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: MVC 5 | OWIN middleware, for example `UseOpenIdConnectAuthentication`. | "We added OIDC sign-in through OWIN." |
| AngularJS and early Angular | Many apps used the implicit flow. | "Implicit returned tokens in the URL. We should move to code with PKCE." |
| ASP.NET Core | `AddOpenIdConnect` and `AddJwtBearer`, or `Microsoft.Identity.Web` for Entra ID. | "The middleware handles state, nonce and token checks." |
| Current guidance | RFC 9700 advises against implicit and password grants. OAuth 2.1 drafts drop them. | "New apps use authorization code with PKCE." |

## Interview questions

### Q1. What is the difference between OAuth 2.0 and OpenID Connect?

**Say this first:** OAuth is about access: what an app may do. OpenID Connect adds identity: who the user is. OIDC returns an ID token in addition to the access token.

<details>
<summary>Deeper answer</summary>

OIDC adds the `openid` scope, the ID token and a user info endpoint. "Sign in with Google" is OIDC. "Let this app read my calendar" is OAuth.

</details>

**Follow-ups:**
- Who is the ID token for? (The client app.)
- Should an API accept an ID token? (No.)

**Avoid saying:** "OAuth is a login protocol." OAuth alone does not define who the user is.

### Q2. Explain the authorization code flow with PKCE.

**Say this first:** The app sends the user to the identity server with a hash of a random secret. After login, the app gets a one-time code. It swaps the code and the original secret for tokens.

<details>
<summary>Deeper answer</summary>

The secret is the `code_verifier`. The hash is the `code_challenge`. PKCE is needed because a SPA or mobile app cannot keep a client secret. It is recommended for server apps too.

</details>

**Follow-ups:**
- Why not return the token directly in the URL?
- What is `state` for?

**Avoid saying:** "The SPA sends its client secret." Anything in a SPA is public.

### Q3. What is the client credentials flow?

**Say this first:** It is for one service calling another with no user. The service proves its own identity and gets an access token. The token carries app permissions, not user permissions.

<details>
<summary>Deeper answer</summary>

The service proves itself with a secret, a certificate or a federated credential. A certificate is safer than a secret. In Azure, a **managed identity** gives the service an identity with no stored secret.

</details>

**Follow-ups:**
- How do you rotate the secret?
- What if the second API needs to know the user? (Use the on-behalf-of flow in Entra ID.)

**Avoid saying:** "Create a service user with a password." That is the old, weak way.

### Q4. What are access, ID and refresh tokens?

**Say this first:** The access token is sent to the API. The ID token tells the client who signed in. The refresh token gets new access tokens without another login.

<details>
<summary>Deeper answer</summary>

The client should not depend on the access token format. It belongs to the API. An ID token is a JWT by definition. An access token is often a JWT, but it does not have to be.

</details>

**Follow-ups:**
- How long should each live?
- What is an opaque token? (A random string the API must look up.)

**Avoid saying:** "Send the ID token to the API." Its audience is the client, not the API.

### Q5. What are `state`, `nonce` and the redirect URI for?

**Say this first:** `state` ties the response to my request and stops forged redirects. `nonce` ties the ID token to this login. The redirect URI must be registered, so tokens cannot go elsewhere.

<details>
<summary>Deeper answer</summary>

The server should match redirect URIs exactly, with no wildcards. The libraries create and check `state` and `nonce` for you.

</details>

**Follow-ups:**
- What is an open redirect?
- What error do you see when the URI does not match?

**Avoid saying:** "We allow any redirect URL to make testing easy." Attackers use that.

### Q6. Why is the implicit flow not used now?

**Say this first:** It put the access token in the browser URL. The token could leak through history or scripts. Code with PKCE is safer and works in browsers today.

<details>
<summary>Deeper answer</summary>

It was made when browsers could not call the token endpoint across domains. CORS fixed that. The password grant is also dropped, because the app sees the user's password and MFA does not fit.

</details>

**Follow-ups:**
- Your old app uses implicit flow. How do you migrate?
- What does silent refresh with an iframe suffer from? (Third-party cookie blocking.)

**Avoid saying:** "Implicit is for SPAs." That advice is old.

### Q7. What is single sign-on, and how does OIDC give it?

**Say this first:** Single sign-on means one login works for many apps. All apps trust one identity server. That server keeps its own session, so the second app signs in without asking again.

<details>
<summary>Deeper answer</summary>

Logout is harder than login. Each app has its own session too. OIDC has logout specifications, but support differs, so test it. SAML is an older XML standard for SSO that large companies still use.

</details>

**Follow-ups:**
- What happens to other apps when you log out of one?
- SAML or OIDC for a new app? (OIDC, unless the company requires SAML.)

**Avoid saying:** "We copy the password into each app." That is the opposite of SSO.

## Mistakes in real projects

- **A client secret inside the Angular bundle.** Fix: register the SPA as a public client and use PKCE.
- **API accepts any token from the tenant.** Fix: check audience and scopes or roles.
- **Writing the flow by hand.** Fix: use MSAL or another maintained library.
- **A secret that expires with no reminder.** Fix: alerts before expiry, or use managed identity.

## Compare with

| | OAuth 2.0 | OpenID Connect | SAML 2.0 |
| --- | --- | --- | --- |
| Main job | Access to APIs | Sign-in | Sign-in |
| Format | Tokens, any format | ID token as JWT | XML |
| Common in | APIs | Modern web and mobile | Older enterprise apps |

See [Microsoft Entra ID for apps](../12-cloud-devops/microsoft-entra-id-for-apps.md) and [JWT in depth](jwt-in-depth.md).

## Where I used this

- Which identity provider did your app use? Who registered the app there?
- Which flow did you use, and can you draw it?
- How did one service call another without a user?
- Did a redirect or audience error block you? How did you find it?

## Remember this

- OAuth gives access. OIDC gives identity.
- Users: authorization code with PKCE. Services: client credentials.
- Access token to the API, ID token to the client.
- No implicit flow, no password grant, no secrets in the browser.
