# Password hashing and Identity

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A backup of the user table is copied to a laptop and the laptop is lost. If passwords are stored as plain text, every account is now open. Many users reuse passwords, so their other accounts are open too.

Proper hashing keeps the passwords hard to recover, even after a leak.

## The idea in plain words

Think of making a fruit juice. You can turn a mango into juice. You cannot turn the juice back into the mango. To compare, you make juice again and check that it matches.

A **hash** is a one-way result made from data. You store the hash, never the password.

## How it works

1. At sign-up, the server creates a random **salt**. A salt is extra random data, different for each user.
2. It runs a slow hashing function on the password and the salt.
3. It stores the salt, the cost settings and the hash.
4. At login, it repeats the steps with the typed password.
5. It compares the two hashes.

The salt means two users with the same password get different hashes. It also defeats **rainbow tables**, which are ready-made lists of hashes.

The function must be slow on purpose. MD5 and SHA-256 alone are very fast, so attackers can try billions of guesses.

| Function | Notes |
| --- | --- |
| Argon2id | First choice in OWASP guidance. Needs a library in .NET. |
| scrypt | Uses a lot of memory. Needs a library. |
| bcrypt | Widely used. Reads only the first 72 bytes of input. |
| PBKDF2 | Built into .NET. Used by ASP.NET Core Identity. |

A **pepper** is one extra secret for all users, kept outside the database, for example in Key Vault.

## Code you would write at work

Use ASP.NET Core Identity and let it hash for you (.NET 6 and later):

```csharp
builder.Services.AddIdentityCore<AppUser>(o =>
    {
        o.Password.RequiredLength = 12;
        o.Lockout.MaxFailedAccessAttempts = 5;
        o.Lockout.DefaultLockoutTimeSpan = TimeSpan.FromMinutes(15);
    })
    .AddEntityFrameworkStores<AppDbContext>()
    .AddSignInManager();

// Later, at login:
var result = await signInManager.CheckPasswordSignInAsync(
    user, request.Password, lockoutOnFailure: true); // counts failed tries
```

If you must hash yourself, use the built-in PBKDF2 (.NET 6 and later):

```csharp
// Check the OWASP Password Storage Cheat Sheet for the current count.
const int Iterations = 210_000;

byte[] salt = RandomNumberGenerator.GetBytes(16);
byte[] hash = Rfc2898DeriveBytes.Pbkdf2(
    password, salt, Iterations, HashAlgorithmName.SHA512, 32);

// At login: compute again, then compare in constant time.
bool ok = CryptographicOperations.FixedTimeEquals(hash, storedHash);
```

**Constant time** means the comparison takes the same time for right and wrong values. So timing gives no hint.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: Membership provider | Old system. Settings in `web.config`. Some apps stored weak or reversible passwords. | "I would check the password format setting and plan to move." |
| .NET Framework 4.5+: ASP.NET Identity 2 | PBKDF2 with HMAC-SHA1 and a low count by today's standards. | "It was fine then. Today we should raise the strength." |
| ASP.NET Core Identity up to .NET 6 | PBKDF2 with HMAC-SHA256, 10,000 iterations by default. | "The count is configurable." |
| .NET 7 and later | PBKDF2 with HMAC-SHA512, 100,000 iterations by default. Old hashes still verify. | "Identity can rehash on the next login." |
| .NET 8 and .NET 10 | .NET 8 added Identity API endpoints. .NET 10 added passkey support. | "Passkeys sign in without a password." |

## Interview questions

### Q1. How should you store passwords?

**Say this first:** Never as plain text and never with reversible encryption. I store a salted hash made with a slow algorithm. In .NET I use ASP.NET Core Identity, which does this.

<details>
<summary>Deeper answer</summary>

Store the algorithm, cost and salt with the hash. Then you can raise the cost later. Better still, do not store passwords at all. Use an identity provider such as Microsoft Entra ID.

</details>

**Follow-ups:**
- Which algorithm and why?
- Can you email a user their old password? (No.)

**Avoid saying:** "We encrypt passwords with AES." Whoever has the key gets every password.

### Q2. What is the difference between hashing and encryption?

**Say this first:** Encryption can be reversed with a key. Hashing cannot be reversed. Passwords need hashing, while data you must read back needs encryption.

<details>
<summary>Deeper answer</summary>

Base64 is neither one. It is only encoding, a change of format that anyone can undo. A plain hash also differs from an **HMAC**, which is a hash made with a secret key to prove origin.

</details>

**Follow-ups:**
- Where do you use HMAC? (Webhook signatures.)
- Is Base64 secure? (No.)

**Avoid saying:** "Hashing is a kind of encryption you can undo." It cannot be undone.

### Q3. What is a salt, and does it need to be secret?

**Say this first:** A salt is random data added to each password before hashing. Each user gets a different one. It does not need to be secret and is stored next to the hash.

<details>
<summary>Deeper answer</summary>

Its job is to make pre-computed tables useless. It also forces the attacker to crack each user separately. A pepper is different. It is secret and shared, and stored apart from the database.

</details>

**Follow-ups:**
- Why not one salt for all users?
- How long should a salt be? (16 random bytes is common.)

**Avoid saying:** "We use the username as salt." It is predictable and repeats across sites.

### Q4. Why not SHA-256?

**Say this first:** SHA-256 is designed to be fast. That helps attackers try huge numbers of guesses. Password functions are designed to be slow and costly.

<details>
<summary>Deeper answer</summary>

The cost setting is called the **work factor**. Raise it as hardware improves. Tune it so one login takes a small fraction of a second on your server.

</details>

**Follow-ups:**
- Can a high cost cause a denial of service? (Yes, so add rate limiting.)
- Where is SHA-256 still right? (File checksums.)

**Avoid saying:** "SHA-256 with a salt is enough." The salt does not make it slow.

### Q5. What does ASP.NET Core Identity give you?

**Say this first:** It manages users, roles, password hashing, lockout, email confirmation, password reset and two-factor login. It stores data with EF Core. It saves writing risky code by hand.

<details>
<summary>Deeper answer</summary>

The main classes are `UserManager`, `SignInManager` and `RoleManager`. It is not a full OAuth server. For that, teams use Entra ID, or products such as OpenIddict or Duende IdentityServer. See [ASP.NET Core Identity](../05-aspnet-core/aspdotnet-core-identity.md).

</details>

**Follow-ups:**
- Can you use your own user table?
- How do you add a custom field to the user?

**Avoid saying:** "Identity and Identity Server are the same thing." They are different products.

### Q6. How do you stop password guessing?

**Say this first:** I lock or slow the account after several failures and add rate limiting. I ask for MFA. I show the same error for a wrong user and a wrong password.

<details>
<summary>Deeper answer</summary>

**Credential stuffing** means trying passwords leaked from other sites. Check new passwords against known leaked lists. Current NIST guidance favours longer passwords over forced symbols and regular changes.

</details>

**Follow-ups:**
- Can lockout be abused to block real users?
- Why the same error message? (So attackers cannot learn which users exist.)

**Avoid saying:** "We force a password change every month." People then pick weak patterns.

### Q7. How should password reset work?

**Say this first:** Send a random, single-use link that expires soon. Never send the old password. After reset, end the other sessions.

<details>
<summary>Deeper answer</summary>

Identity creates reset tokens with `GeneratePasswordResetTokenAsync`. Reply "If the account exists, we sent an email" in all cases. Rate limit the endpoint.

</details>

**Follow-ups:**
- How long should the link work?
- What if the email account is also taken over? (MFA helps.)

**Avoid saying:** "We ask a security question and show the password." Both parts are unsafe.

## Mistakes in real projects

- **Logging the login request body.** Passwords end up in logs. Fix: never log it.
- **A custom hashing scheme.** Fix: use Identity or a known library.
- **Lockout left off.** `lockoutOnFailure: false` allows endless tries. Fix: set it to `true`.
- **Old weak hashes never upgraded.** Fix: rehash when the user next logs in.

## Compare with

| | Hashing | Encryption | Encoding |
| --- | --- | --- | --- |
| Can reverse? | No | Yes, with a key | Yes, by anyone |
| Use for | Passwords, checksums | Stored secrets | Moving data as text |
| Example | PBKDF2 | AES | Base64 |

## Where I used this

- How were passwords stored in your app? Did you check?
- Did you move an old user table to Identity? How did users keep their passwords?
- Which lockout or MFA rules did you set up?
- Did you use an external identity provider instead?

## Remember this

- Store a salted, slow hash. Never the password.
- Use Identity or an identity provider.
- Add lockout, rate limits and MFA.
- Reset with a one-time link that expires.
