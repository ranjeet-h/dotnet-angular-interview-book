# OWASP top 10 with .NET and Angular fixes

> Type: A · Level: Mid · Asked in: backend, frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A user changes `/api/invoices/101` to `/api/invoices/102` in the browser. The API returns another company's invoice. The login worked, the code compiled and all tests passed. Still, the app leaked data.

Most attacks use a small set of common mistakes. The OWASP list names them so teams can check for them.

## The idea in plain words

Think of a security checklist for a housing society. Is the gate locked? Does the guard check who goes to which flat? Is the register filled? Each item is a known way thieves get in.

**OWASP** is a non-profit group for web security. Its **Top 10** is a list of the most serious risks in web apps.

## How it works

The list is updated every few years. The 2025 edition is the newest one. Many interviewers still quote the 2021 edition, so know both.

| 2025 risk | Plain meaning | .NET and Angular fix |
| --- | --- | --- |
| A01 Broken access control | A user does what they should not | Check ownership on the server, on every request |
| A02 Security misconfiguration | Unsafe settings left on | No detailed errors in production, remove default accounts |
| A03 Software supply chain failures | A bad or old package or build tool | Scan NuGet and npm, lock versions, protect pipelines |
| A04 Cryptographic failures | Weak or missing encryption | HTTPS, proper password hashing, keys in Key Vault |
| A05 Injection | Input runs as code | Parameterized SQL, encoded output |
| A06 Insecure design | The design itself is unsafe | Think about attacks before you code |
| A07 Authentication failures | Login can be beaten | MFA, lockout, a trusted identity provider |
| A08 Software or data integrity failures | You trust data or code without checking it | Verify signatures, avoid unsafe deserialization |
| A09 Security logging and alerting failures | Nobody notices the attack | Log sign-ins and denials, raise alerts |
| A10 Mishandling of exceptional conditions | Errors lead to unsafe behaviour | Fail closed, one global error handler |

"Fail closed" means that when something breaks, you deny access.

Cross-site scripting (XSS) sits under injection. Server-side request forgery (SSRF) sits under access control in 2025. SSRF means an attacker makes your server call a URL of their choice.

## Code you would write at work

Broken access control is the one to show. The query itself filters by owner (ASP.NET Core 7 and later for `FindFirstValue` and records):

```csharp
[Authorize]
[HttpGet("invoices/{id:int}")]
public async Task<ActionResult<InvoiceDto>> Get(int id)
{
    var userId = User.FindFirstValue(ClaimTypes.NameIdentifier);

    // Filter by owner in SQL. Another user's id simply finds nothing.
    var invoice = await _db.Invoices
        .Where(i => i.Id == id && i.OwnerId == userId)
        .Select(i => new InvoiceDto(i.Id, i.Total))
        .SingleOrDefaultAsync();

    return invoice is null ? NotFound() : Ok(invoice);
}
```

SSRF: never fetch any URL the user sends. Allow only known hosts:

```csharp
private static readonly HashSet<string> Allowed =
    new(StringComparer.OrdinalIgnoreCase) { "api.partner.com" };

public bool IsSafe(string url) =>
    Uri.TryCreate(url, UriKind.Absolute, out var uri)
    && uri.Scheme == Uri.UriSchemeHttps
    && Allowed.Contains(uri.Host); // also turn off auto-redirects on the HttpClient
```

In Angular, keep the built-in escaping. Do not turn it off for user content:

```html
<!-- Safe: Angular shows the text, it does not run it -->
<p>{{ comment.text }}</p>
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: MVC 5, WebForms | Turn off `debug`, set `customErrors`, use antiforgery tokens, keep packages patched. | "Our old app is safe only if we set these ourselves." |
| AngularJS 1.x | Out of support. No more official security fixes. | "Staying on AngularJS is itself a risk. We plan a migration." |
| ASP.NET Core | Safer defaults, policy-based authorization, data protection and rate limiting (.NET 7 and later). | "The defaults help, but access checks are still our job." |
| Angular 2 and later | Escapes and sanitizes template bindings by default. | "XSS is hard by accident, but easy if we bypass the sanitizer." |

## Interview questions

### Q1. What is the OWASP Top 10?

**Say this first:** It is a list of the most serious security risks in web applications, published by OWASP. Teams use it as a checklist during design, code review and testing. The newest edition is from 2025.

<details>
<summary>Deeper answer</summary>

It is an awareness list, not a full standard. For a detailed checklist, teams use OWASP ASVS, the Application Security Verification Standard. In the 2021 edition the first three were broken access control, cryptographic failures and injection.

</details>

**Follow-ups:**
- Name five items.
- Which one have you fixed in a real project?

**Avoid saying:** "It is a list of the ten types of hackers." It lists risks in applications.

### Q2. What is broken access control, and how do you prevent it?

**Say this first:** It means a user can read or change something they should not. I check permissions on the server for every request. I check the role and also who owns the record.

<details>
<summary>Deeper answer</summary>

The common form is **IDOR**, insecure direct object reference. The user changes an id in the URL and sees another user's data. Fixes: filter by owner or tenant in the query, and use authorization policies. Deny by default. Write tests where user A asks for user B's data.

</details>

**Follow-ups:**
- Do GUID ids solve this? (No. They are harder to guess, but you still need the check.)
- Where do you put tenant filters in EF Core? (Global query filters.)

**Avoid saying:** "We hide the button in Angular." Anyone can call the API directly.

### Q3. How do you prevent injection attacks in .NET?

**Say this first:** I never join user input into a command string. I use parameters for SQL, and EF Core LINQ does that for me. For output, Razor and Angular encode text by default.

<details>
<summary>Deeper answer</summary>

Injection also covers operating system commands, LDAP queries and scripts. Validate input with an allow list where you can. Give the database account only the rights it needs. See [SQL injection](sql-injection.md).

</details>

**Follow-ups:**
- Is a stored procedure always safe?
- What is second-order injection?

**Avoid saying:** "We block single quotes." Block lists are easy to get around.

### Q4. What are software supply chain failures?

**Say this first:** Your app uses many packages and build tools written by others. If one is old or has been tampered with, your app is at risk. We scan dependencies and control what can enter the build.

<details>
<summary>Deeper answer</summary>

Run `dotnet list package --vulnerable` and `npm audit`. Use `npm ci` with a lock file, so the build gets the exact versions. Use a private feed for internal packages. Limit who can change pipeline files and service connections.

</details>

**Follow-ups:**
- What is a lock file?
- What do you do when a critical package alert arrives?

**Avoid saying:** "Packages from NuGet and npm are always safe." Bad packages do get published.

### Q5. What is security misconfiguration? Give examples.

**Say this first:** The code is fine but a setting is unsafe. Examples are detailed error pages in production, default passwords, open storage containers and CORS that allows every origin.

<details>
<summary>Deeper answer</summary>

In classic apps, check `debug="false"` and `customErrors` in `web.config`. In ASP.NET Core, the developer exception page must run only in Development. Keep settings in code or templates, so each environment is the same.

</details>

**Follow-ups:**
- How do you stop stack traces from reaching users?
- Should Swagger be open in production?

**Avoid saying:** "That is only the infrastructure team's job." Developers write many of these settings.

### Q6. What is SSRF?

**Say this first:** Server-side request forgery means an attacker makes your server call an address they choose. That address may be an internal service the attacker cannot reach. I allow only known hosts.

<details>
<summary>Deeper answer</summary>

Typical places are "import from URL", webhooks and image fetchers. Require HTTPS, check the host against an allow list, and do not follow redirects blindly. On cloud servers, the internal metadata address is a common target.

</details>

**Follow-ups:**
- Why is a block list of IP addresses weak?
- How can network rules help?

**Avoid saying:** "It is the same as CSRF." CSRF abuses the user's browser. SSRF abuses your server.

### Q7. How do you handle security in your daily work?

**Say this first:** I think about access checks during design. In code review I look for unsafe queries, missing authorization and secrets. The pipeline scans packages on every build.

<details>
<summary>Deeper answer</summary>

Add concrete habits. Examples are a threat talk for new features and a review checklist. Others are static analysis with .NET analyzers or SonarQube, dependency alerts and scheduled patching. Say honestly which of these your team does today.

</details>

**Follow-ups:**
- What is threat modelling?
- Tell me about a security bug you found.

**Avoid saying:** "Security is checked by the testing team at the end." Late fixes cost much more.

## Mistakes in real projects

- **Checking the role but not the owner.** A manager of one branch reads another branch. Fix: filter by branch or tenant too.
- **Catching an error and allowing the action.** A failed permission call returns "allowed". Fix: deny when the check fails.
- **Detailed exceptions in API responses.** They show table names and paths. Fix: return `ProblemDetails` without internals.
- **Old packages nobody owns.** Fix: give someone the job of reading alerts each week.
- **No record of failed logins or denied requests.** Fix: log them and alert on spikes.

## Compare with

| Term | What it is | When you use it |
| --- | --- | --- |
| OWASP Top 10 | Short list of the biggest risks | Awareness and review |
| OWASP ASVS | Long list of requirements | Verifying an app properly |
| Penetration test | People try to break in | Before releases, or yearly |

## Where I used this

- Which access check did you add or fix? Who could see what before?
- Did a scan report a vulnerable package? What did you upgrade, and what broke?
- Which setting did you harden before going live?
- What do you now check in every code review?

## Remember this

- Access control is number one. Check it on the server, per record.
- Never join user input into commands. Keep output encoding on.
- Patch packages and protect the pipeline.
- Fail closed, log the event and alert someone.
