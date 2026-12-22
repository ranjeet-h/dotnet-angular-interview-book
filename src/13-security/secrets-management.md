# Secrets management

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A developer commits `appsettings.json` with the production database password. Months later the repository is shared with a vendor. Now outsiders can reach the database. Deleting the line does not help, because Git keeps the history.

Secrets need their own safe place.

## The idea in plain words

You do not write your locker code on the locker door. You keep it in a safe place, and only some people may open that place.

A **secret** is any value that gives access: a password, API key, connection string or signing key. **Secrets management** means storing, giving out and replacing them safely.

## How it works

1. Keep secrets out of source code.
2. Give each environment its own secrets.
3. The app reads them at start-up or when needed.
4. Give access only to the identities that need it.
5. **Rotate** them, which means replace old values with new ones.
6. Log who reads them.

| Where you run | Where the secret lives |
| --- | --- |
| Your laptop | .NET user secrets |
| Pipeline | Azure DevOps secret variables, or a Key Vault link |
| Azure | Azure Key Vault, read with a managed identity |

A **managed identity** is an identity Azure gives to your app. The app signs in to Key Vault without any stored password.

```mermaid
flowchart LR
    App[API on App Service] -->|managed identity| KV[Azure Key Vault]
    App --> SQL[(Azure SQL)]
    Dev[Developer laptop] --> US[User secrets]
    Pipe[Azure DevOps] -->|service connection| KV
```

## Code you would write at work

Local development (ASP.NET Core). The file sits outside the project folder:

```bash
dotnet user-secrets init
dotnet user-secrets set "ConnectionStrings:Default" "<your local connection string>"
```

User secrets are not encrypted. They only keep values out of Git.

Reading Key Vault in production, with the `Azure.Identity` and `Azure.Extensions.AspNetCore.Configuration.Secrets` packages:

```csharp
var builder = WebApplication.CreateBuilder(args);

if (!builder.Environment.IsDevelopment())
{
    builder.Configuration.AddAzureKeyVault(
        new Uri(builder.Configuration["KeyVault:Url"]!),
        new DefaultAzureCredential()); // uses the managed identity in Azure
}

// Secret "ConnectionStrings--Default" becomes "ConnectionStrings:Default".
var connection = builder.Configuration.GetConnectionString("Default");
```

Even better, Azure SQL can accept the managed identity itself, so there is no password:

```text
Server=myserver.database.windows.net;Database=Shop;Authentication=Active Directory Default;
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | Values in `web.config`. You can encrypt sections with `aspnet_regiis`, or keep a separate file outside Git. | "We encrypted the connection strings section and used config transforms." |
| .NET Framework 4.7.1 and later | Configuration builders can read from environment variables or Key Vault. | "Old apps can use Key Vault without a rewrite." |
| ASP.NET Core | Layered configuration: JSON files, user secrets, environment variables, Key Vault. | "Later sources override earlier ones." |
| Angular, all versions | No secrets possible. All files go to the browser. | "environment.ts is public." |

## Interview questions

### Q1. Where do you keep connection strings and API keys?

**Say this first:** Not in source code. On my machine I use user secrets. In Azure I use Key Vault with a managed identity.

<details>
<summary>Deeper answer</summary>

`appsettings.json` holds only safe defaults and names. Environment variables or App Service settings are a step up from files, but people with portal access can read them. Key Vault adds access control, versions and logs.

</details>

**Follow-ups:**
- What is a Key Vault reference in App Service?
- How does a pipeline get the value?

**Avoid saying:** "In web.config, because the server is private." The file also goes into Git and backups.

### Q2. A secret was pushed to Git. What do you do?

**Say this first:** I treat it as leaked. First I replace the secret, so the old value stops working. Then I check logs for misuse, clean the history and tell the security team.

<details>
<summary>Deeper answer</summary>

Rewriting history does not remove copies that people already pulled. So rotation is the real fix. Then add secret scanning and push protection, which block such commits.

</details>

**Follow-ups:**
- Why is deleting the file not enough?
- How do you stop it happening again?

**Avoid saying:** "I delete the line and commit again." The old commit still holds it.

### Q3. What is a managed identity?

**Say this first:** It is an identity in Microsoft Entra ID that Azure manages for a resource. The app uses it to get tokens. So there is no password to store or rotate.

<details>
<summary>Deeper answer</summary>

**System-assigned** belongs to one resource and is deleted with it. **User-assigned** is a separate resource that many apps can share. You still grant it rights, such as the "Key Vault Secrets User" role. See [Key Vault and managed identity](../12-cloud-devops/key-vault-and-managed-identity.md).

</details>

**Follow-ups:**
- How does this work on your laptop? (`DefaultAzureCredential` uses your developer sign-in.)
- Can an on-premises server use it? (Not directly, unless Azure manages that server.)

**Avoid saying:** "Managed identity means Azure stores my password." There is no password.

### Q4. Can Angular keep a secret?

**Say this first:** No. Everything Angular ships runs in the user's browser and can be read. A secret key must stay on the server.

<details>
<summary>Deeper answer</summary>

If the front end needs a paid third-party service, call your own API. The API adds the key and calls the service. Some keys are meant to be public, such as a map key locked to your domain.

</details>

**Follow-ups:**
- What about obfuscating the key?
- Is an OAuth client id secret? (No.)

**Avoid saying:** "We minify it, so nobody can find it." Anyone can read network calls.

### Q5. How do you rotate a secret without downtime?

**Say this first:** Many services give two keys. I move the app to the second key, then renew the first one. The app keeps working the whole time.

<details>
<summary>Deeper answer</summary>

The app must pick up the new value. With Key Vault configuration, set `ReloadInterval`, or restart instances one by one. Consumers that read options once at start-up will not see the change.

</details>

**Follow-ups:**
- How often do you rotate?
- How do you learn a certificate is about to expire? (Alerts.)

**Avoid saying:** "We never change keys, to avoid breaking things." Old keys pile up with old staff and vendors.

### Q6. How do you handle secrets in Azure DevOps pipelines?

**Say this first:** I use secret variables or a variable group linked to Key Vault. They are hidden in logs. I pass them to a script only where needed.

<details>
<summary>Deeper answer</summary>

Secret variables are not put into environment variables automatically. You map them with `env:`. Do not print them or change their form, because masking can then fail. Prefer service connections that use workload identity federation, which needs no secret.

</details>

**Follow-ups:**
- Who can edit the variable group?
- Can a pull request build read secrets?

**Avoid saying:** "We put the password in the YAML file." YAML lives in Git.

### Q7. What is least privilege for secrets?

**Say this first:** Each app and person gets only the access it needs. A web app reads its own secrets and nothing else. Production secrets are not open to every developer.

<details>
<summary>Deeper answer</summary>

Use one Key Vault per app and environment. That keeps access simple and limits damage. Turn on soft delete and purge protection, so a deleted secret can be recovered.

</details>

**Follow-ups:**
- Who has production access in your team?
- How do you audit reads?

**Avoid saying:** "Everyone is Owner, it saves time." One stolen account then opens everything.

## Mistakes in real projects

- **The same password in dev and production.** Fix: separate secrets for each environment.
- **Secrets printed in logs at start-up.** Fix: never dump configuration.
- **Secrets shared on chat or email.** Fix: give access to the vault instead.
- **Reading Key Vault on every request.** Requests slow down and get throttled. Fix: load once and cache.

## Compare with

| | Configuration | Secret |
| --- | --- | --- |
| Example | Page size, feature flag | Password, signing key |
| In Git? | Yes | Never |
| Store | `appsettings.json`, App Configuration | Key Vault |

## Where I used this

- Where did your app keep its connection string? Was that safe?
- Did you move secrets to Key Vault? What changed in the code?
- Did a key ever leak or expire? What did you do?
- How did your pipeline get deployment credentials?

## Remember this

- Secrets never go in Git or in the front end.
- User secrets locally, Key Vault in Azure.
- Managed identity removes passwords.
- A leaked secret must be rotated, not only deleted.
