# Authentication vs authorization

> Type: A · Level: Basic · Asked in: backend, frontend, full stack · Checked on: 2026-12-22

## Why this exists

A clerk logs in to the payroll app with the right password. Then the clerk opens the "Approve salary" page and approves their own raise. The app knew who they were. It never asked if they were allowed to do that.

These are two different checks, and you need both.

## The idea in plain words

At an airport, you first show your ID at the gate. That proves who you are. Then your boarding pass decides which flight and which seat you may use.

- **Authentication** answers "Who are you?"
- **Authorization** answers "What may you do?"

Authentication always comes first.

## How it works

In ASP.NET Core, a request passes through these steps.

1. The request arrives with proof, such as a cookie or a token.
2. **Authentication middleware** checks the proof and builds a `ClaimsPrincipal`. This object is `User` in your controller.
3. A **claim** is one fact about the user, such as name, email or role.
4. **Authorization** reads those claims and the rules on the endpoint.
5. No valid identity gives **401 Unauthorized**. A valid identity without rights gives **403 Forbidden**.

```mermaid
flowchart LR
    R[Request] --> A{Who are you?}
    A -->|unknown| U[401]
    A -->|known| Z{Allowed?}
    Z -->|no| F[403]
    Z -->|yes| C[Controller runs]
```

The name "401 Unauthorized" is confusing. It really means "not authenticated".

## Code you would write at work

ASP.NET Core 7 and later:

```csharp
builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddJwtBearer(o =>
    {
        o.Authority = builder.Configuration["Auth:Authority"];
        o.Audience = builder.Configuration["Auth:Audience"];
    });

builder.Services.AddAuthorizationBuilder()
    .AddPolicy("CanApprove", p => p.RequireRole("Manager"))
    // Deny by default: an endpoint with no attribute still needs a login.
    .SetFallbackPolicy(new AuthorizationPolicyBuilder()
        .RequireAuthenticatedUser().Build());

var app = builder.Build();
app.UseAuthentication(); // first find out who
app.UseAuthorization();  // then decide what
```

Sometimes the rule depends on the record. Check it after you load it:

```csharp
var leave = await _db.Leaves.FindAsync(id);
if (leave is null) return NotFound();

var result = await _authorization.AuthorizeAsync(User, leave, "CanApproveThisLeave");
if (!result.Succeeded) return Forbid(); // 403: we know you, but no
```

In Angular, a guard only improves the user experience:

```typescript
// Angular 15 and later
export const managerGuard: CanActivateFn = () => {
  const auth = inject(AuthService);
  return auth.hasRole('Manager') || inject(Router).parseUrl('/forbidden');
};
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: WebForms | Forms or Windows authentication in `web.config`, `<authorization>` rules per folder. | "We allowed or denied folders in web.config." |
| .NET Framework 4.x: MVC 5, Web API 2 | `[Authorize(Roles = "...")]`, often with OWIN middleware. MVC and Web API use different attribute namespaces. | "I check that the Web API one is from System.Web.Http." |
| ASP.NET Core 2.x to 6 | Authentication schemes and policy-based authorization. | "Policies keep rules in one place." |
| ASP.NET Core 7 and later | Same model, with `AddAuthorizationBuilder` for shorter setup. | "Same idea, less code." |

## Interview questions

### Q1. What is the difference between authentication and authorization?

**Say this first:** Authentication checks who the user is. Authorization checks what that user is allowed to do. Authentication happens first, and authorization uses its result.

<details>
<summary>Deeper answer</summary>

Login with password and OTP is authentication. "Only managers can approve leave" is authorization. In ASP.NET Core they are separate middleware and separate services.

</details>

**Follow-ups:**
- Can you have authorization without authentication?
- Where do you write each in ASP.NET Core?

**Avoid saying:** "Both mean login." Only the first one is login.

### Q2. What is the difference between 401 and 403?

**Say this first:** 401 means the server does not know who you are, so sign in again. 403 means it knows you, but you do not have the right.

<details>
<summary>Deeper answer</summary>

In Angular, an interceptor can react to each. On 401, refresh the token or go to login. On 403, show "You do not have access". Sending a user to login on 403 can cause a loop.

</details>

**Follow-ups:**
- What is `Challenge` vs `Forbid`?
- When would you return 404 instead of 403? (To hide that a record exists.)

**Avoid saying:** "401 is for wrong role." A wrong role is 403.

### Q3. What is role-based vs policy-based authorization?

**Say this first:** Role-based checks a role name, such as Admin. Policy-based checks a named rule that can use roles, claims or custom code. I prefer policies, because the rule lives in one place.

<details>
<summary>Deeper answer</summary>

A policy has **requirements**. A **handler** is the class that decides if a requirement is met. For example, "same department and amount below the user's limit". See [Authorization with roles, claims and policies](../05-aspnet-core/authorization-roles-claims-and-policies.md).

</details>

**Follow-ups:**
- What is a claim?
- What is resource-based authorization?

**Avoid saying:** "Put `if (User.IsInRole(...))` in every action." Rules drift apart over time.

### Q4. What is a ClaimsPrincipal?

**Say this first:** It is the object that represents the current user. It holds one or more identities, and each identity holds claims. In a controller I read it through `User`.

<details>
<summary>Deeper answer</summary>

A claim has a type and a value, for example `role = Manager`. The authentication handler creates the principal from a cookie or token. Authorization only reads it. In .NET Framework, `ClaimsPrincipal` also exists from .NET 4.5.

</details>

**Follow-ups:**
- How do you get the current user's id?
- Can you add claims after login? (Yes, with claims transformation.)

**Avoid saying:** "It is the session." It is rebuilt on each request.

### Q5. Is hiding a button in Angular enough?

**Say this first:** No. Anything in the browser can be changed by the user. The API must check the permission again on every request.

<details>
<summary>Deeper answer</summary>

Guards and `@if` blocks make the screen clean. They are not security. Someone can call the API with Postman or edit the JavaScript. Test the API directly with a low-rights account.

</details>

**Follow-ups:**
- How does Angular learn the user's permissions?
- What happens if permissions change during a session?

**Avoid saying:** "The guard blocks the route, so the data is safe." The data comes from the API.

### Q6. What are the common ways to authenticate users?

**Say this first:** Cookies for server-rendered apps, bearer tokens for APIs, and single sign-on through OpenID Connect. Windows authentication is common for internal apps. Many companies add multi-factor authentication.

<details>
<summary>Deeper answer</summary>

**Multi-factor authentication (MFA)** asks for two kinds of proof, such as a password and a phone. **Single sign-on (SSO)** means one login works for many apps. In Azure shops, Microsoft Entra ID usually provides both.

</details>

**Follow-ups:**
- Cookie or JWT for your Angular app, and why?
- How do two services authenticate each other?

**Avoid saying:** "JWT is an authentication protocol." JWT is only a token format.

### Q7. How do you secure all endpoints by default?

**Say this first:** I set a fallback authorization policy that requires a logged-in user. Public endpoints then need `[AllowAnonymous]`. A forgotten attribute no longer leaves an endpoint open.

<details>
<summary>Deeper answer</summary>

In MVC 5 and Web API 2 you can add `AuthorizeAttribute` as a global filter. Be careful with static files, health checks and login endpoints, which may need to stay public.

</details>

**Follow-ups:**
- What does `[AllowAnonymous]` override?
- How do you test that no endpoint is open by mistake?

**Avoid saying:** "We add `[Authorize]` by hand and never forget." People do forget.

### Q8. A user changes the id in the URL and sees another user's record. What is wrong?

**Say this first:** The API checks that the user is signed in, but not that the record is theirs. This is broken object level access control. The fix is an ownership check on the server.

<details>
<summary>Deeper answer</summary>

Filter by the owner in the query itself:

```csharp
var userId = User.FindFirstValue(ClaimTypes.NameIdentifier);
var leave = await db.Leaves
    .SingleOrDefaultAsync(l => l.Id == id && l.EmployeeId == userId);
if (leave is null) return NotFound();   // does not reveal that it exists
```

Using a random id is not a fix. It only makes guessing harder. Add a test where one user asks for another user's record.

</details>

**Follow-ups:**
- Why return 404 and not 403 here?
- Where else can this happen? (Downloads, exports and updates.)

**Avoid saying:** "The screen never shows that id, so it is safe."

### Q9. Roles are in the token, and an admin removes a role. When does it take effect?

**Say this first:** Usually when the token is renewed. So I keep access tokens short and check very risky actions against current data.

<details>
<summary>Deeper answer</summary>

A token is a snapshot. Options are a short lifetime, refresh token revocation, or a permission lookup with a short cache for sensitive actions. Each costs some speed or complexity.

</details>

**Follow-ups:**
- How short is short enough?

**Avoid saying:** "It changes at once, because the role is removed."

## Mistakes in real projects

- **Wrong middleware order.** Authorization runs before the user is known. Fix: authentication first.
- **Only checking "logged in".** Any user can call admin APIs. Fix: add role or policy checks.
- **Wrong `[Authorize]` namespace in MVC 5 plus Web API 2.** The check does nothing as expected. Fix: check the `using` line.
- **Trusting a user id from the request body.** Fix: take the id from the token.

## Compare with

| | Authentication | Authorization |
| --- | --- | --- |
| Question | Who are you? | What may you do? |
| Failure code | 401 | 403 |
| Uses | Password, OTP, token | Roles, claims, policies |
| ASP.NET Core call | `UseAuthentication` | `UseAuthorization` |

## Where I used this

- How did users sign in to your app? Which system checked the password?
- Which roles did you have, and who decided them?
- Did a rule depend on the record, such as "own branch only"? How did you write it?
- Did you find an endpoint without a check? What did you change?

## Remember this

- Authentication is identity. Authorization is permission.
- 401 means "who are you". 403 means "not allowed".
- Deny by default.
- The browser is never the security boundary.
