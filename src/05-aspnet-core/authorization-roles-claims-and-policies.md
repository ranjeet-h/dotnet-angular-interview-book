# Authorization: roles, claims and policies

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A hospital app has doctors, nurses and billing staff. All of them can log in. But only a doctor should change a prescription. Billing staff should see invoices, not medical notes. And a doctor should edit only their own patients' records.

Login alone cannot answer these questions. **Authorization** decides what a logged-in user may do. It starts simple with roles, and grows into claims, policies and checks on the data itself.

## The idea in plain words

Think of a housing society with a security guard.

- The guard first checks your ID card. That is **authentication**.
- Then the guard checks the rules. Residents can enter the gym. Only committee members can open the office. Delivery staff can go only to the flat on the parcel.
- "Resident" or "committee member" is a **role**.
- "Lives in flat B-402" is a **claim**. A claim is one fact about you.
- "Delivery staff may enter only the flat on the parcel" is a **policy** that looks at the claim and the resource.

**Authorization** means checking whether the known user is allowed to do this action, on this data. In ASP.NET Core, you write the rules once as **policies**, then use them with `[Authorize]`.

## How it works

1. Authentication runs first. It fills `HttpContext.User`, a `ClaimsPrincipal`. A `ClaimsPrincipal` is the user object. It holds a list of claims, like `email`, `role` and `department`.
2. Authorization middleware finds the endpoint and reads its `[Authorize]` data.
3. With no `[Authorize]`, the endpoint is open, unless you set a **fallback policy**.
4. `[Authorize]` alone means "any logged-in user".
5. `[Authorize(Roles = "Admin")]` checks for a role claim.
6. `[Authorize(Policy = "CanApproveOrders")]` runs a named policy. A policy is a list of **requirements**. Each requirement has one or more **handlers** that decide.
7. If the user is not logged in, the result is a **challenge** (401). If the user is logged in but fails, the result is a **forbid** (403).

```mermaid
flowchart TD
    R[Request with token or cookie] --> AU[Authentication: build ClaimsPrincipal]
    AU --> AZ{Endpoint has Authorize?}
    AZ -->|no| OK[Run endpoint]
    AZ -->|yes| P[Evaluate policy: every requirement]
    P -->|all pass| OK
    P -->|not logged in| C[401 Challenge]
    P -->|logged in, fails| F[403 Forbid]
```

**Rules for combining:**

- Roles in one attribute, `Roles = "Admin,Manager"`, mean **OR**. Either role is enough.
- Two separate `[Authorize]` attributes mean **AND**. Both must pass.
- Inside one policy, **every** requirement must pass.
- For one requirement, one handler calling `Succeed` is enough, unless another handler calls `Fail`.

## Code you would write at work

Register policies (ASP.NET Core 7 and later; older versions use `AddAuthorization(options => options.AddPolicy(...))`):

```csharp
builder.Services.AddAuthorizationBuilder()
    .AddPolicy("AdminOnly", p => p.RequireRole("Admin"))
    .AddPolicy("CanApproveOrders", p => p.RequireClaim("permission", "orders.approve"))
    .AddPolicy("SeniorStaff", p => p.AddRequirements(new MinimumYearsRequirement(3)))
    .SetFallbackPolicy(new AuthorizationPolicyBuilder()
        .RequireAuthenticatedUser().Build()); // every endpoint needs login unless [AllowAnonymous]

builder.Services.AddScoped<IAuthorizationHandler, MinimumYearsHandler>(); // scoped: it may use DbContext
```

Use them on controllers and minimal APIs:

```csharp
[Authorize(Policy = "CanApproveOrders")]
[HttpPost("{id}/approve")]
public async Task<IActionResult> Approve(int id) { /* ... */ return NoContent(); }

[AllowAnonymous] // the login page must stay open even with a fallback policy
[HttpPost("login")]
public IActionResult Login(LoginRequest request) { /* ... */ return Ok(); }

// Minimal API (.NET 6 and later)
app.MapDelete("/api/users/{id}", DeleteUser).RequireAuthorization("AdminOnly");
```

A custom requirement and its handler:

```csharp
public record MinimumYearsRequirement(int Years) : IAuthorizationRequirement;

public class MinimumYearsHandler : AuthorizationHandler<MinimumYearsRequirement>
{
    protected override Task HandleRequirementAsync(
        AuthorizationHandlerContext context, MinimumYearsRequirement requirement)
    {
        var joined = context.User.FindFirst("joined_on")?.Value;
        if (DateTime.TryParse(joined, out var date) &&
            date.AddYears(requirement.Years) <= DateTime.UtcNow)
        {
            context.Succeed(requirement);
        }
        return Task.CompletedTask; // not calling Succeed means "this handler did not approve"
    }
}
```

**Resource-based authorization** checks the data, not only the user. A doctor may edit a record only if the record is theirs:

```csharp
public class PatientRecordHandler
    : AuthorizationHandler<OperationAuthorizationRequirement, PatientRecord>
{
    protected override Task HandleRequirementAsync(AuthorizationHandlerContext context,
        OperationAuthorizationRequirement requirement, PatientRecord record)
    {
        var userId = context.User.FindFirstValue(ClaimTypes.NameIdentifier);
        if (requirement.Name == "Edit" && record.DoctorId == userId)
            context.Succeed(requirement);
        return Task.CompletedTask;
    }
}

// In the controller: load the record first, then ask.
var record = await _db.PatientRecords.FindAsync(id);
var result = await _authorizationService.AuthorizeAsync(User, record,
    new OperationAuthorizationRequirement { Name = "Edit" });
if (!result.Succeeded) return Forbid(); // 403, the user is known but not allowed
```

The old way in ASP.NET MVC 5 on .NET Framework 4.x, with a custom attribute:

```csharp
public class PermissionAuthorizeAttribute : AuthorizeAttribute // System.Web.Mvc
{
    private readonly string _permission;
    public PermissionAuthorizeAttribute(string permission) => _permission = permission;

    protected override bool AuthorizeCore(HttpContextBase httpContext)
    {
        var user = httpContext.User as ClaimsPrincipal;
        return user != null && user.Identity.IsAuthenticated
            && user.HasClaim("permission", _permission);
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: MVC 5, Web API 2 | `[Authorize(Roles = "...")]` and `[AllowAnonymous]`. Custom rules by subclassing `AuthorizeAttribute` (`AuthorizeCore` in MVC, `IsAuthorized` in Web API). Roles came from a `RoleProvider` or ASP.NET Identity. `User.IsInRole` in code. | "In MVC 5 we wrote custom AuthorizeAttribute classes. Logic was spread across attributes." |
| .NET Framework 4.5 and later | Every user is a `ClaimsPrincipal`, so claims work in old apps too. | "Claims already existed in .NET Framework 4.5." |
| ASP.NET Core 1.0 to 6 | Policy-based authorization: requirements, handlers, `IAuthorizationService`. `AddAuthorization(o => o.AddPolicy(...))`. Core 3.0 added the fallback policy and endpoint routing. | "In Core, roles are a simple kind of policy. We put rules in handlers, which are testable." |
| ASP.NET Core 7 | `AddAuthorizationBuilder()` for a shorter way to add policies. | "Since .NET 7 we chain policies with AddAuthorizationBuilder." |
| ASP.NET Core 8 and later | `IAuthorizationRequirementData` lets a custom attribute carry its own requirements, so `[MinimumYears(3)]` needs less code. | "In .NET 8 a custom attribute can bring its own requirement." |

## Interview questions

### Q1. What is the difference between authentication and authorization?

**Say this first:** Authentication checks who you are, like checking an ID card. Authorization checks what you are allowed to do. In ASP.NET Core, authentication runs first and builds `HttpContext.User`. Then authorization reads that user's claims.

<details>
<summary>Deeper answer</summary>

Failing authentication gives 401 for an API. Failing authorization for a known user gives 403. That is why `app.UseAuthentication()` must come before `app.UseAuthorization()` in `Program.cs`.

</details>

**Follow-ups:**
- What is the difference between 401 and 403?
- What happens if you swap the two middleware lines?

**Avoid saying:** "They are the same thing, both are login." The interviewer wants a clear split.

### Q2. What is the difference between roles, claims and policies?

**Say this first:** A role is a group, like Admin or Doctor. A claim is any fact about the user, like department or a permission. A policy is a named rule that can check roles, claims or custom logic. In ASP.NET Core, even a role check is a simple policy underneath.

<details>
<summary>Deeper answer</summary>

Roles are easy but coarse. When a business adds "Admin who can approve but not delete", roles multiply. Claims, often permission claims like `orders.approve`, are finer. Policies give the rule a name. The controller then says what it needs, like `CanApproveOrders`. It does not say which roles have that right. If the rule changes, you change one place.

</details>

**Follow-ups:**
- When would you use permission claims instead of roles?
- Where do the claims come from? (The token, the cookie, or a claims transformation.)

**Avoid saying:** "Claims are only for Azure AD." Every ASP.NET user is a set of claims.

### Q3. How do you write a custom authorization rule?

**Say this first:** I create a requirement class that implements `IAuthorizationRequirement`. Then I write a handler that extends `AuthorizationHandler<TRequirement>` and calls `context.Succeed` when the rule passes. I add the requirement to a policy and register the handler in DI.

<details>
<summary>Deeper answer</summary>

The handler can use DI, so it can read the database or a cache. If it uses a `DbContext`, register it as scoped. A requirement can have several handlers. One `Succeed` is enough for that requirement, unless a handler calls `context.Fail()`, which forces failure. Not calling either means "no opinion".

</details>

**Follow-ups:**
- Can one requirement have two handlers?
- What is the difference between not calling `Succeed` and calling `Fail`?

**Avoid saying:** "I put if-checks in every action." It repeats code and is easy to forget.

### Q4. What is resource-based authorization?

**Say this first:** It is when the rule depends on the data, not just the user. For example, a user may edit only their own orders. You cannot know that from an attribute, because the order is not loaded yet. So you load the order and call `IAuthorizationService.AuthorizeAsync(User, order, requirement)`.

<details>
<summary>Deeper answer</summary>

The handler extends `AuthorizationHandler<TRequirement, TResource>`. It gets the resource and compares it with the user's claims. If it fails, the action returns `Forbid()`. Some teams return 404 instead, so attackers cannot learn which ids exist.

This is how you stop **IDOR** bugs. IDOR (Insecure Direct Object Reference) means a user changes `/orders/101` to `/orders/102` and sees someone else's order.

</details>

**Follow-ups:**
- What is IDOR?
- Would you return 403 or 404 in that case?

**Avoid saying:** "The Angular app hides other users' orders, so it is safe." The server must check.

### Q5. How do you make every endpoint require login by default?

**Say this first:** I set a fallback policy that requires an authenticated user. Then every endpoint without its own `[Authorize]` needs login. I mark the few public ones, like login and health checks, with `[AllowAnonymous]`.

<details>
<summary>Deeper answer</summary>

The **fallback policy** applies to endpoints with no authorization data at all. The **default policy** is used when you write `[Authorize]` with no policy name. Another way is `app.MapControllers().RequireAuthorization()`. A fallback policy is safer, because a new endpoint is protected even if the developer forgets the attribute.

</details>

**Follow-ups:**
- What is the difference between the default policy and the fallback policy?
- Does `[AllowAnonymous]` override everything? (Yes, it skips authorization for that endpoint.)

**Avoid saying:** "We add [Authorize] to each controller." It works, but one forgotten controller is a hole.

### Q6. If a method has two Authorize attributes, how are they combined?

**Say this first:** Two attributes mean AND, so both must pass. Inside one attribute, `Roles = "Admin,Manager"` means OR, so either role is enough. Inside one policy, every requirement must pass.

<details>
<summary>Deeper answer</summary>

```csharp
[Authorize(Roles = "Admin,Manager")] // Admin OR Manager
[Authorize(Policy = "EmailVerified")] // AND the email is verified
public IActionResult Reports() => Ok();
```

An `[Authorize]` on the controller and another on the action also combine with AND.

</details>

**Follow-ups:**
- How would you write "Admin OR has claim X" in one policy? (`RequireAssertion`.)
- Where does `[AllowAnonymous]` fit?

**Avoid saying:** "The action attribute replaces the controller attribute." They add up.

### Q7. Is an Angular route guard enough to protect a page?

**Say this first:** No. A route guard only hides the page for normal users. Anyone can call the API directly with Postman or the browser tools. The API must check authorization on every endpoint. The guard is for a good user experience.

<details>
<summary>Deeper answer</summary>

In Angular 15 and later, we write functional guards with `CanActivateFn`. They read the roles from the token or from a user endpoint, and redirect if needed. We also hide buttons with a structural directive. But the source of truth is always the server policy.

</details>

**Follow-ups:**
- How does Angular know the user's roles?
- How do you keep Angular and API role names in sync?

**Avoid saying:** "We hide the button, so the user cannot do it." Hiding is not security.

### Q8. How did you do authorization in .NET Framework?

**Say this first:** We used `[Authorize(Roles = "...")]` from MVC 5 or Web API 2. For complex rules, we wrote a class that extends `AuthorizeAttribute` and overrides `AuthorizeCore` in MVC or `IsAuthorized` in Web API. Roles came from ASP.NET Identity or a custom `RoleProvider`.

<details>
<summary>Deeper answer</summary>

MVC and Web API have different `AuthorizeAttribute` classes, in `System.Web.Mvc` and `System.Web.Http`. Using the wrong one does nothing. In MVC 5, `HandleUnauthorizedRequest` decides the response. When moving to Core, each custom attribute becomes a requirement and a handler, and the attribute becomes a policy name.

</details>

**Follow-ups:**
- What happens if you use the MVC `AuthorizeAttribute` on a Web API controller?
- How would you move these rules to ASP.NET Core?

**Avoid saying:** "We checked `Session["Role"]` in each action." It is common in old code, but say you know the better way.

## Mistakes in real projects

1. **Role names hard-coded everywhere.** `[Authorize(Roles = "Admin,SuperAdmin,Manager")]` is copied into 40 places. Fix: name a policy once and use it.
2. **Checking only on the frontend.** The API trusts any logged-in user. Fix: a policy on every endpoint, plus resource checks.
3. **No data-level check.** Users can read other users' records by changing the id. Fix: resource-based authorization or a filter on the query by user id.
4. **Role claim not mapped.** Tokens from another issuer use `role` or `roles`, so `IsInRole` always returns false. Fix: set `TokenValidationParameters.RoleClaimType`.
5. **A singleton handler that uses `DbContext`.** This is a captive dependency. Fix: register the handler as scoped. See [Dependency injection](dependency-injection.md).

## Compare with

| | Role-based | Claim or permission-based | Resource-based |
| --- | --- | --- | --- |
| Checks | The user's group | A fact or permission on the user | The user and the data together |
| Where it runs | Attribute | Attribute with a policy | Inside the action, after loading data |
| Example | `Roles = "Admin"` | `RequireClaim("permission", "orders.approve")` | "Only the owner can edit this order" |
| Good for | Small apps | Most business apps | Multi-user data, multi-tenant apps |

## Where I used this

- Did your app use roles only, or permissions too? Where were they stored in SQL Server?
- Name one rule that needed data, like "only the creator can edit". How did you check it?
- Did your Angular app hide menus by role? How did it get the roles?
- Did you move any custom `AuthorizeAttribute` from MVC 5 to a Core policy?

## Remember this

- Authentication first, then authorization. 401 = not known. 403 = not allowed.
- Roles are groups, claims are facts, policies are named rules.
- Two attributes = AND. `Roles = "A,B"` = OR.
- Use a fallback policy so new endpoints need login by default.
- Check the data too (resource-based), and never trust the frontend alone.
