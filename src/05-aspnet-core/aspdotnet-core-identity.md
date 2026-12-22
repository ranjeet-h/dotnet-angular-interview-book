# ASP.NET Core Identity

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Every app with users needs the same features. Sign up, log in, hash passwords, lock the account after wrong tries, confirm the email, reset a forgotten password, and maybe two-factor login. Writing all of this yourself takes weeks. It is also easy to get wrong, for example by storing passwords with plain MD5.

**ASP.NET Core Identity** gives you all of this, tested and secure, on top of your own SQL Server database.

## The idea in plain words

Think of a bank branch's account-opening desk. It has ready-made forms and a locked register of customers. It has a rule book, like "three wrong PINs and the card is blocked". It also has a process to send a new PIN by post. Each branch does not invent its own process.

- The ready-made forms and process are `UserManager` and `SignInManager`.
- The locked register is the set of `AspNetUsers` tables in your database.
- The rule book is `IdentityOptions`: password length, lockout and email confirmation.

**ASP.NET Core Identity** is a membership library. It stores users, password hashes, roles and claims, and gives you services to sign up, sign in and manage accounts. It works with cookies by default. It is not a token server for other apps.

## How it works

1. You add the packages and make your `DbContext` extend `IdentityDbContext<ApplicationUser>`.
2. EF Core migrations create the Identity tables in SQL Server: `AspNetUsers`, `AspNetRoles`, `AspNetUserRoles`, `AspNetUserClaims`, `AspNetRoleClaims`, `AspNetUserLogins` and `AspNetUserTokens`.
3. On sign-up, `UserManager.CreateAsync(user, password)` checks the password rules. It hashes the password with **PBKDF2**, a slow hashing method with a random **salt**, so the same password gives different hashes. Then it saves the user.
4. On login, `SignInManager.PasswordSignInAsync` finds the user and checks the hash. It counts failed tries for **lockout**. If all is fine, it writes the authentication cookie.
5. For "forgot password", `UserManager.GeneratePasswordResetTokenAsync` creates a one-time token. You email a link with it. `ResetPasswordAsync` checks the token and sets the new password.
6. Each user has a **security stamp**. It is a random value that changes when the password or important data changes. Cookies carry the stamp. The app checks it now and then (every 30 minutes by default), so old cookies stop working after a password change.

```mermaid
flowchart LR
    UI[Login page or API] --> SM[SignInManager]
    SM --> UM[UserManager]
    UM --> PH[PasswordHasher: PBKDF2]
    UM --> ST[UserStore: EF Core]
    ST --> DB[(SQL Server: AspNetUsers ...)]
    SM --> CK[Auth cookie or bearer token]
```

The three main services:

- **UserManager&lt;TUser&gt;**: create, find and update users; passwords, roles, claims, tokens.
- **SignInManager&lt;TUser&gt;**: log in, log out, lockout, two-factor.
- **RoleManager&lt;TRole&gt;**: create and find roles.

## Code you would write at work

Set up Identity with a custom user (ASP.NET Core 6 and later, packages `Microsoft.AspNetCore.Identity.EntityFrameworkCore` and `Microsoft.EntityFrameworkCore.SqlServer`):

```csharp
public class ApplicationUser : IdentityUser // add your own columns here
{
    public string FullName { get; set; } = "";
}

public class AppDbContext(DbContextOptions<AppDbContext> options)
    : IdentityDbContext<ApplicationUser>(options) { } // adds the AspNet* tables

// Program.cs
builder.Services.AddDbContext<AppDbContext>(o =>
    o.UseSqlServer(builder.Configuration.GetConnectionString("Default")));

builder.Services.AddIdentity<ApplicationUser, IdentityRole>(o =>
    {
        o.Password.RequiredLength = 10;
        o.Lockout.MaxFailedAccessAttempts = 5;                    // block brute force
        o.Lockout.DefaultLockoutTimeSpan = TimeSpan.FromMinutes(15);
        o.User.RequireUniqueEmail = true;
        o.SignIn.RequireConfirmedEmail = true;                    // no login before email is confirmed
    })
    .AddEntityFrameworkStores<AppDbContext>()
    .AddDefaultTokenProviders(); // tokens for email confirmation and password reset
```

Register and log in:

```csharp
public async Task<IdentityResult> RegisterAsync(RegisterDto dto)
{
    var user = new ApplicationUser { UserName = dto.Email, Email = dto.Email, FullName = dto.Name };
    var result = await _userManager.CreateAsync(user, dto.Password); // hashes the password
    if (!result.Succeeded) return result; // errors like "Passwords must have at least one digit"

    await _userManager.AddToRoleAsync(user, "Customer");
    var token = await _userManager.GenerateEmailConfirmationTokenAsync(user);
    await _emailSender.SendConfirmLinkAsync(user.Email, user.Id, token); // URL-encode the token
    return result;
}

public async Task<bool> LoginAsync(LoginDto dto)
{
    var result = await _signInManager.PasswordSignInAsync(
        dto.Email, dto.Password, isPersistent: dto.RememberMe, lockoutOnFailure: true);
    return result.Succeeded; // also check result.IsLockedOut and result.RequiresTwoFactor
}
```

For an Angular app, .NET 8 added ready-made API endpoints:

```csharp
// ASP.NET Core 8 and later
builder.Services.AddIdentityApiEndpoints<ApplicationUser>()
    .AddEntityFrameworkStores<AppDbContext>();
builder.Services.AddAuthorization();

var app = builder.Build();
app.MapGroup("/api/account").MapIdentityApi<ApplicationUser>();
// Gives /register, /login, /refresh, /confirmEmail, /forgotPassword, /resetPassword, /manage/info ...
```

`/login` returns an access token and a refresh token. These are not JWTs. They are protected by ASP.NET Core **Data Protection**, so only this app can read them. Call `/login?useCookies=true` to get a cookie instead.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 2.0 to 4.x: Membership | `SqlMembershipProvider` and `SqlRoleProvider`, tables made with `aspnet_regsql`. Fixed schema, hard to extend. | "Old apps used the Membership provider. It was hard to add custom fields." |
| MVC 4: Simple Membership | `WebSecurity` class, simpler schema. Short-lived. | "Simple Membership came between Membership and Identity." |
| .NET Framework 4.5 and later: ASP.NET Identity 2 | Packages `Microsoft.AspNet.Identity.*`, OWIN cookie middleware, EF6 `IdentityDbContext`, `ApplicationUserManager`. | "Our MVC 5 app used ASP.NET Identity 2 with OWIN and EF6." |
| ASP.NET Core 1.0 and later | ASP.NET Core Identity on EF Core. Built into DI. Schema adds columns such as `NormalizedUserName` and `ConcurrencyStamp`. | "Core Identity is a new library. The schema is close but not the same, so we wrote a migration." |
| ASP.NET Core 2.1 and later | Default UI ships as a Razor Class Library (`AddDefaultIdentity`). Scaffold pages to change them. | "We scaffolded only the pages we needed to change." |
| ASP.NET Core 8 | `AddIdentityApiEndpoints` and `MapIdentityApi` give JSON endpoints for SPAs, with bearer and refresh tokens. | "For an Angular app on .NET 8, MapIdentityApi saves a lot of code." |
| ASP.NET Core 10 | Adds passkey (WebAuthn) support to Identity. Check the docs for your version. | "Newer versions support passkeys, so users can log in without a password." |

## Interview questions

### Q1. What is ASP.NET Core Identity?

**Say this first:** It is a membership library for ASP.NET Core. It stores users, password hashes, roles and claims in your database, usually SQL Server through EF Core. It gives you `UserManager`, `SignInManager` and `RoleManager` for sign-up, login, lockout, password reset and two-factor login.

<details>
<summary>Deeper answer</summary>

Identity handles the user store and the login process. It writes a cookie by default, through the cookie authentication handler. In .NET 8 and later it can also issue bearer tokens with `MapIdentityApi`. It does not make your app an OAuth or OpenID Connect server. If other apps need to log in through yours, you need a token server like Duende IdentityServer, or a hosted service like Microsoft Entra ID.

</details>

**Follow-ups:**
- Which tables does Identity create?
- How do you add a custom field to the user?

**Avoid saying:** "Identity is the same as Azure AD." Identity is a library inside your app; Entra ID is a hosted identity service.

### Q2. How does Identity store passwords?

**Say this first:** It never stores the password. It stores a hash made with PBKDF2, with a random salt and many iterations. On login it hashes the typed password the same way and compares. The salt makes equal passwords give different hashes.

<details>
<summary>Deeper answer</summary>

The hash, salt and settings are saved together in the `PasswordHash` column. PBKDF2 is slow on purpose, so attackers cannot try billions of guesses quickly. Newer versions raised the iteration count. When a user logs in with an old-format hash, `VerifyHashedPassword` returns `SuccessRehashNeeded`. Identity then saves a new hash in the stronger format.

You can replace `IPasswordHasher<TUser>` if you need a different algorithm. Most teams should not.

</details>

**Follow-ups:**
- Why not use SHA-256 or MD5?
- What is a salt?

**Avoid saying:** "It encrypts the password." Encryption can be reversed; hashing cannot.

### Q3. What is the difference between UserManager and SignInManager?

**Say this first:** `UserManager` manages user data: create, find, update, passwords, roles, claims and tokens. `SignInManager` handles the login process: check the password, count failed tries, handle two-factor, and write or remove the cookie. `SignInManager` uses `UserManager` inside.

<details>
<summary>Deeper answer</summary>

Use `UserManager.CheckPasswordAsync` when you only want to check a password, for example before issuing your own JWT. Use `SignInManager.CheckPasswordSignInAsync` if you also want lockout counting without a cookie. Use `PasswordSignInAsync` when you want the cookie too.

</details>

**Follow-ups:**
- Which one would you use in a JWT login endpoint?
- What does `RoleManager` do?

**Avoid saying:** "They are the same." They have different jobs.

### Q4. How do you use Identity with an Angular SPA and JWT?

**Say this first:** I use Identity for the user store and password checks. In the login endpoint I call `CheckPasswordSignInAsync` with lockout on. If it succeeds, I read the roles and create my own JWT and refresh token. Since .NET 8, `MapIdentityApi` is another choice, but its tokens are not JWTs.

<details>
<summary>Deeper answer</summary>

Steps in my own login endpoint:

1. `FindByEmailAsync`.
2. `CheckPasswordSignInAsync(user, password, lockoutOnFailure: true)`.
3. If the email is not confirmed, return a clear error.
4. `GetRolesAsync` and `GetClaimsAsync`.
5. Create the JWT and a refresh token, and return them.

`MapIdentityApi` tokens can only be read by the same app, because they use Data Protection. That is fine for one API. If several APIs must read the token, a JWT or Entra ID is a better fit.

</details>

**Follow-ups:**
- Why use `CheckPasswordSignInAsync` and not `CheckPasswordAsync`?
- What do the `MapIdentityApi` endpoints include?

**Avoid saying:** "Identity creates JWTs out of the box." It does not create JWTs by itself.

### Q5. How does lockout work?

**Say this first:** Identity counts failed logins in the `AccessFailedCount` column. When the count reaches `MaxFailedAccessAttempts`, it sets `LockoutEnd` to a future time. Until then, login fails even with the right password. A successful login resets the count.

<details>
<summary>Deeper answer</summary>

Lockout counting only happens when you pass `lockoutOnFailure: true`. New users have `LockoutEnabled` set to true by default. Admins can unlock with `SetLockoutEndDateAsync(user, null)`. Show the user a general message like "Invalid login". Do not say "wrong password", or attackers learn which emails exist.

</details>

**Follow-ups:**
- Could lockout be used to block a real user on purpose? How do you reduce that?
- How do you add CAPTCHA after several failures?

**Avoid saying:** "Lockout is on for every login call." You must ask for it.

### Q6. What is the security stamp?

**Say this first:** It is a random value stored for each user. Identity changes it when the password, email or two-factor settings change. The cookie holds the stamp. The app checks it now and then, and if it changed, the cookie is rejected. So changing the password logs out other devices.

<details>
<summary>Deeper answer</summary>

The check runs every 30 minutes by default. You change this with `SecurityStampValidatorOptions.ValidationInterval`. Setting it to zero checks on every request, which costs a database call each time. To log out a user everywhere at once, call `UpdateSecurityStampAsync`. For JWTs, you would put the stamp in a claim and check it yourself.

</details>

**Follow-ups:**
- How would you force logout on all devices?
- Does this help with JWT tokens?

**Avoid saying:** "It is the same as ConcurrencyStamp." `ConcurrencyStamp` is for EF update conflicts.

### Q7. How would you move users from ASP.NET Identity 2 (.NET Framework) to ASP.NET Core Identity?

**Say this first:** The tables are close but not the same. Core adds columns like `NormalizedUserName`, `NormalizedEmail` and `ConcurrencyStamp`, and some types differ. I write a SQL migration script and fill the new columns. Old password hashes still work, because Core can verify the old format and rehash on login.

<details>
<summary>Deeper answer</summary>

Identity 2 used PBKDF2 with HMAC-SHA1. Core's `PasswordHasher` reads both formats. You can set `PasswordHasherOptions.CompatibilityMode` to `IdentityV2` if both old and new apps must read the same hashes during the move. Users never need to reset their passwords. Normalized columns hold the upper-case name and email, used for fast lookup.

</details>

**Follow-ups:**
- Can old and new apps share one user table during the move?
- What else changes? (OWIN cookie setup becomes `AddIdentity` and the cookie handler.)

**Avoid saying:** "All users must reset their passwords." That is not needed.

### Q8. When would you not use ASP.NET Core Identity?

**Say this first:** When the company already has a central identity provider, like Microsoft Entra ID. When many apps need single sign-on. Or when you need OAuth and OpenID Connect for other clients. Then the app trusts tokens from that provider and does not store passwords at all.

<details>
<summary>Deeper answer</summary>

Options in the Microsoft world:

- **Microsoft Entra ID** for company staff.
- **Microsoft Entra External ID** for customers. Microsoft points new customer apps here instead of Azure AD B2C.
- **Duende IdentityServer** to run your own token server. It needs a paid license for most companies. Its older free version, IdentityServer4, is no longer supported.

Identity is still a good choice for a single app with its own users.

</details>

**Follow-ups:**
- What is single sign-on?
- What is the difference between OAuth 2.0 and OpenID Connect?

**Avoid saying:** "Identity is outdated." It is current and maintained.

## Mistakes in real projects

1. **Error messages that reveal accounts.** "Email not found" tells attackers which emails exist. Fix: one general message for all login failures.
2. **Lockout not turned on.** `lockoutOnFailure: false` allows unlimited guesses. Fix: pass `true` and set sensible lockout options.
3. **Reset token not URL-encoded.** The link breaks, because tokens contain `+` and `/`. Fix: encode with `WebEncoders.Base64UrlEncode` and decode on the way back.
4. **Editing the default UI by copying pages by hand.** Upgrades then break. Fix: scaffold only the pages you need.
5. **Using `IdentityUser` everywhere and adding fields later.** Changing the user type later touches many files. Fix: create your own `ApplicationUser` on day one.

## Compare with

| | ASP.NET Core Identity | Microsoft Entra ID / External ID | Duende IdentityServer |
| --- | --- | --- | --- |
| What it is | Library inside your app | Hosted identity service from Microsoft | Token server you host yourself |
| Stores passwords | In your SQL Server | In Microsoft's cloud | In your store, often with Identity |
| Single sign-on across apps | No | Yes | Yes |
| OAuth / OpenID Connect server | No | Yes | Yes |
| Cost | Free | Per-user pricing | Paid license for most companies |

## Where I used this

- Which user system did your .NET Framework app use: Membership, ASP.NET Identity 2, or your own tables?
- Did you add custom columns to the user? What were they?
- How did your "forgot password" flow work, and how did you send the email?
- Did your company use Entra ID for staff login? Why or why not?

## Remember this

- Identity = users, password hashes, roles, claims, lockout, tokens, in your database.
- `UserManager` manages data. `SignInManager` runs the login.
- Passwords are hashed with PBKDF2 and a salt, never encrypted.
- .NET 8 and later: `MapIdentityApi` gives SPA endpoints, but its tokens are not JWTs.
- For single sign-on across many apps, use Entra ID or a token server.
