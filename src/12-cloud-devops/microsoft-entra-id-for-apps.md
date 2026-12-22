# Microsoft Entra ID for apps

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Your company has 12 internal apps. Each one has its own user table and its own password. A person who leaves the company still has a working login in three of them. Nobody knows which three.

One company account should open all apps. When HR closes that account, every door should close. Microsoft Entra ID does this job.

## The idea in plain words

Think of a large office campus with one main security desk.

- You show your ID at the main desk once. The desk gives you a **visitor pass**.
- Each building checks the pass. It does not ask for your ID again.
- The pass says who you are, which building it is for, and when it ends.

The main desk is Entra ID. The pass is a **token**. Each building is one of your apps or APIs. A pass for building A does not open building B.

**Microsoft Entra ID** is Microsoft's cloud service for sign-in and access. Its old name was Azure Active Directory, or Azure AD. The name changed in 2023, but the service is the same.

## How it works

First, some words you must know:

| Word | Meaning |
| --- | --- |
| Tenant | Your company's own space in Entra ID |
| App registration | The record of your app: its id, redirect addresses and permissions |
| Client id | The public id of your app. It is not a secret |
| Service principal | The app's account inside one tenant. The portal calls it "Enterprise application" |
| Scope | One permission that a client asks for, such as `Orders.Read` |
| App role | A role that you define for your app, such as `Admin` |

An Angular app signs in with the **authorization code flow with PKCE**. PKCE is said "pixy". It proves that the app that started the login is the one that finishes it.

1. The user clicks Sign in. Angular makes a random secret and sends only its hash to Entra ID.
2. The user signs in on the Microsoft page, with MFA if needed. MFA means a second check, such as a phone prompt.
3. Entra ID sends the browser back to Angular with a short-lived **code**.
4. Angular sends the code and the random secret. Entra ID checks them and returns tokens.
5. Angular calls the API with the **access token** in the `Authorization` header.
6. The API checks the token and the permission, then replies.

```mermaid
sequenceDiagram
    participant U as User
    participant NG as Angular app
    participant E as Entra ID
    participant API as ASP.NET Core API
    U->>NG: Click Sign in
    NG->>E: Redirect, with hash of a secret
    U->>E: Password and MFA
    E-->>NG: Code
    NG->>E: Code and the secret
    E-->>NG: ID token and access token
    NG->>API: Request with access token
    API->>API: Check signature, audience, expiry, scope
    API-->>NG: Data
```

There are three tokens:

- **ID token:** tells the client app who the user is. Never send it to an API.
- **Access token:** opens one API. It usually lives for about an hour.
- **Refresh token:** gets new access tokens without a new login.

## Code you would write at work

Protect an API with `Microsoft.Identity.Web` (ASP.NET Core 6 and later):

```csharp
// Program.cs
builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddMicrosoftIdentityWebApi(builder.Configuration.GetSection("AzureAd"));

builder.Services.AddAuthorization(o =>
    o.AddPolicy("CanApprove", p => p.RequireRole("Approver"))); // an app role in the token

var app = builder.Build();
app.UseAuthentication(); // who are you? This must come first
app.UseAuthorization();  // what may you do?
app.MapControllers();
app.Run();
```

```json
{
  "AzureAd": {
    "Instance": "https://login.microsoftonline.com/",
    "TenantId": "your-tenant-id",
    "ClientId": "client-id-of-the-API-registration"
  }
}
```

```csharp
[Authorize]
[ApiController]
[Route("api/orders")]
public class OrdersController : ControllerBase
{
    [HttpGet]
    [RequiredScope("Orders.Read")]           // the client app was given this permission
    public IActionResult Get() => Ok();

    [HttpPost("{id:int}/approve")]
    [Authorize(Policy = "CanApprove")]       // the user has this role
    public IActionResult Approve(int id) => NoContent();
}
```

In Angular, use the `@azure/msal-angular` package. MSAL means Microsoft Authentication Library. The interceptor adds the token to API calls:

```typescript
// msal.config.ts, used from the providers list
export function msalInstanceFactory(): IPublicClientApplication {
  return new PublicClientApplication({
    auth: {
      clientId: 'client-id-of-the-Angular-registration', // not a secret
      authority: 'https://login.microsoftonline.com/your-tenant-id',
      redirectUri: '/',
    },
    cache: { cacheLocation: 'sessionStorage' }, // cleared when the tab closes
  });
}

export function msalInterceptorConfigFactory(): MsalInterceptorConfiguration {
  return {
    interactionType: InteractionType.Redirect,
    protectedResourceMap: new Map([
      // Only calls to this address get the token.
      ['https://shop-api.example.com/api', ['api://api-client-id/Orders.Read']],
    ]),
  };
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework, company network | Windows Authentication with on-premises Active Directory. IIS checks the user. | "On-premises AD uses Kerberos or NTLM. Entra ID uses OAuth 2.0 and OpenID Connect over the web." |
| .NET Framework 4.x (MVC 5, Web API 2) | OWIN middleware: `UseOpenIdConnectAuthentication` for sites and `UseJwtBearerAuthentication` for APIs. | "In MVC 5 we added OWIN OpenID Connect in Startup.Auth.cs." |
| ADAL library | The old Microsoft login library. Out of support since 2023. | "We moved from ADAL to MSAL." |
| ASP.NET Core 3.1 to 10 and later | `Microsoft.Identity.Web` on top of the normal JWT and OpenID Connect handlers. | "Two or three lines set up token checks for our tenant." |
| Angular | `@azure/msal-angular` with the code flow and PKCE. The older implicit flow is no longer advised. | "SPAs use the code flow with PKCE, not the implicit flow." |

## Interview questions

### Q1. What is Microsoft Entra ID, and how is it different from on-premises Active Directory?

**Say this first:** Entra ID is Microsoft's cloud sign-in service, earlier called Azure AD. Apps use it through OAuth 2.0 and OpenID Connect. On-premises Active Directory manages Windows computers and users in an office network with Kerberos and LDAP.

<details>
<summary>Deeper answer</summary>

Entra ID is not a copy of Active Directory in the cloud. It has no organisational units and no group policy in the old sense. Many companies link both with Entra Connect. It copies users from the office directory to the cloud. People then use one account for Windows, Office 365 and your apps.

</details>

**Follow-ups:**
- What is a tenant?
- What is single sign-on? (One login opens many apps.)

**Avoid saying:** "Azure AD and Entra ID are two products." It is a new name for the same service.

### Q2. What is the difference between OAuth 2.0 and OpenID Connect?

**Say this first:** OAuth 2.0 is about access: may this app call that API? OpenID Connect adds identity on top: who is the user? OAuth gives an access token. OpenID Connect also gives an ID token.

<details>
<summary>Deeper answer</summary>

**Authentication** means proving who you are. **Authorization** means what you may do. Angular reads the ID token to show the user's name. The API reads the access token to decide what is allowed. If you use only OAuth, you know the app has access, but you have no standard way to learn who signed in.

</details>

**Follow-ups:**
- Where does SAML fit? (an older XML standard for company single sign-on)
- What is inside an ID token?

**Avoid saying:** "OAuth is for login." OAuth alone is for access.

### Q3. What is the difference between an app registration and an enterprise application?

**Say this first:** The app registration is the design of the app: its id, redirect addresses and permissions. The enterprise application is the app's account in one tenant. There, admins assign users and give consent.

<details>
<summary>Deeper answer</summary>

The technical name for the second one is **service principal**. An app used by three companies has one registration in the home tenant. It has three service principals, one in each tenant.

For Angular plus an API, make two registrations. The API one **exposes** scopes. The Angular one **asks** for those scopes. Its platform type must be "Single-page application", or the browser call for the token fails with a CORS error.

</details>

**Follow-ups:**
- Why does an Angular app have no client secret?
- What does the error "redirect URI mismatch" mean?

**Avoid saying:** "Both are the same thing in two menus."

### Q4. What is the difference between delegated and application permissions?

**Say this first:** Delegated permission means the app acts for a signed-in user. Application permission means the app acts as itself, with no user, such as a nightly job. Application permissions always need an admin's consent.

<details>
<summary>Deeper answer</summary>

With delegated permission, the token has a `scp` claim, which lists scopes. The app can never do more than the user can. With application permission, the token has a `roles` claim and no user. The app may reach all users' data, so give it carefully.

A nightly job uses the **client credentials flow**. In Azure, use a managed identity, so there is no secret.

</details>

**Follow-ups:**
- Which claim does your API check in each case?
- What is admin consent? (An admin agrees once for the whole company.)

**Avoid saying:** "We gave the app `Mail.Read` application permission, to read the user's mail." That opens every mailbox in the company.

### Q5. How does your API validate a token from Entra ID?

**Say this first:** It checks the signature with Entra ID's public keys. It then checks the issuer, the audience and the expiry. After that, my code checks the scope or role. The middleware does all but the last part.

<details>
<summary>Deeper answer</summary>

- **Signature:** the token was not changed.
- **Issuer (`iss`):** it came from our tenant.
- **Audience (`aud`):** it was made for this API.
- **Expiry (`exp`):** it is still valid.

The API downloads the public keys and caches them. It does not call Entra ID for every request.

A common error is "audience validation failed". The usual cause is that Angular asked for a Microsoft Graph scope, such as `User.Read`, and sent that token to your API. Each API needs its own token.

</details>

**Follow-ups:**
- The API returns 401. How do you find the cause?
- What is the difference between 401 and 403?

**Avoid saying:** "I decode the token and read the user id." Decoding is not checking. Anyone can write a token.

### Q6. How do you handle roles: app roles or groups?

**Say this first:** I prefer app roles. I define roles like `Approver` in the app registration and assign users or groups to them. They come in the token as clear names in the `roles` claim.

<details>
<summary>Deeper answer</summary>

Groups come in the token as ids by default, not names. A user in too many groups causes a problem. The JWT limit is 200 groups. Above that, the token holds only a link, and you must call Microsoft Graph. App roles avoid this.

Keep fine rules in your own database, such as "a manager can approve up to ₹50,000". Entra ID is not the place for business rules. Assigning a group to an app role may need a paid licence.

</details>

**Follow-ups:**
- A role was added but the user still gets 403. Why? (The old token has no new role. The user needs a new token.)
- How do you test roles in integration tests?

**Avoid saying:** "I check roles in Angular, so the API is safe." The API must always check.

### Q7. API A must call API B for the same user. How?

**Say this first:** I use the **on-behalf-of flow**. API A sends the user's token to Entra ID and gets a new token for API B. The user stays the same through the whole chain.

<details>
<summary>Deeper answer</summary>

Do not pass the first token on. Its audience is API A, so API B should refuse it. With `Microsoft.Identity.Web` you add this:

```csharp
builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddMicrosoftIdentityWebApi(builder.Configuration.GetSection("AzureAd"))
    .EnableTokenAcquisitionToCallDownstreamApi()
    .AddInMemoryTokenCaches(); // use a distributed cache when you have many instances
```

Then inject `ITokenAcquisition` and call `GetAccessTokenForUserAsync`. If API B does not need the user, use a managed identity instead. That is easier.

</details>

**Follow-ups:**
- When would you use client credentials here instead?
- Why should tokens be cached?

**Avoid saying:** "I forward the same token to every service."

### Q8. How do you let customers sign in, not only employees?

**Say this first:** For customers I use Microsoft Entra External ID. It supports sign-up, email login and social login, like Google. The company tenant for employees stays separate.

<details>
<summary>Deeper answer</summary>

The earlier product was Azure AD B2C. Many running apps still use it, but new customers can no longer buy it. For partners from another company, invite them as **guest users**. This is called B2B.

If you need only a small user table inside your own app, ASP.NET Core Identity can be enough. Then password storage, reset and MFA are your job.

</details>

**Follow-ups:**
- What is the difference between B2B and B2C?
- What is a multi-tenant app? (Users from many companies can sign in.)

**Avoid saying:** "I add all customers to our company tenant." That mixes customers with staff.

## Mistakes in real projects

1. **Client secret inside the Angular code.** Anyone can read it in the browser. Fix: SPAs use PKCE and no secret.
2. **Sending the ID token to the API.** It is made for the client, not the API. Fix: ask for an API scope and send the access token.
3. **Accepting any tenant by mistake.** With `common` as the authority, users of other companies can get in. Fix: use your tenant id, or check the tenant.
4. **Using email as the user key.** An email can change. Fix: store the `oid` claim (user id) with the `tid` claim (tenant id).
5. **An expired client secret.** The nightly job stops one day. Fix: use a managed identity or set a reminder alert.

## Compare with

| | Entra ID | ASP.NET Core Identity | On-premises AD | Entra External ID |
| --- | --- | --- | --- | --- |
| Users | Employees and guests | Any user in your own table | Office network users | Customers |
| Passwords kept by | Microsoft | Your SQL Server | Your domain servers | Microsoft |
| Works with | OpenID Connect, OAuth, SAML | Cookies, tokens | Kerberos, NTLM, LDAP | OpenID Connect, OAuth |
| Best for | Company apps | Small apps that own their users | Old intranet apps | Public sites and apps |

## Where I used this

- How do people sign in to your current app: Windows login, forms login or Entra ID?
- How many app registrations did you have, and why?
- Tell a story about a 401 or a redirect error. What was the cause?
- Did you use app roles, groups or your own role table? Why?

## Remember this

- Entra ID is the new name of Azure AD.
- ID token = who the user is, for the client. Access token = for one API.
- Angular uses the code flow with PKCE and has no secret.
- `scp` = app acts for a user. `roles` without a user = app acts as itself.
- The API checks signature, issuer, audience, expiry, and then scope or role.
