# Key Vault and managed identity

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A developer puts the database password in `web.config` and pushes it to Git. Later the repository is shared with a vendor. Now a stranger has the production password. Changing it means editing five apps and releasing them all.

Two questions come from this story. Where do you keep secrets? And how does the app prove who it is, without another secret? Key Vault answers the first one. Managed identity answers the second.

## The idea in plain words

Think of a bank locker and an office ID card.

- **Key Vault** is the locker room. Secrets stay inside. A register notes every visit.
- **Managed identity** is the ID card that the office gives to a staff member. The staff member did not make it. The office renews it.
- The **role** is the list at the locker room door. It says who may open which locker.

The app shows its ID card, the door checks the list, and the app gets the secret. The app never holds a password for the locker room.

**Azure Key Vault** is a service that stores secrets, keys and certificates, and controls who can read them.

A **managed identity** is an account in Microsoft Entra ID that Azure creates for your app. Azure keeps its password and changes it for you. You never see it.

## How it works

1. **Turn on the identity.** You switch it on for the App Service or the function app. Azure creates an account in Entra ID.
2. **Give it a role.** For example, "Key Vault Secrets User" on one vault. This role can only read secrets.
3. **The app asks for a token.** The Azure SDK calls a local address that works only inside that Azure resource. A **token** is a short-lived pass.
4. **The app calls Key Vault** with the token.
5. **Key Vault checks** the token and the role, then returns the secret. It can also log the call.

```mermaid
sequenceDiagram
    participant App as App Service app
    participant Id as Local identity endpoint
    participant Entra as Microsoft Entra ID
    participant KV as Key Vault
    App->>Id: Give me a token for Key Vault
    Id->>Entra: Ask for the token
    Entra-->>App: Short-lived token
    App->>KV: Read secret, with token
    KV-->>App: Secret value
```

Key Vault stores three kinds of things:

| Item | Example | Note |
| --- | --- | --- |
| Secret | Password, API key, connection string | You can read the value back |
| Key | RSA key for encryption or signing | The private part does not leave the vault |
| Certificate | TLS certificate for your domain | The vault can renew it with some providers |

## Code you would write at work

Load secrets as normal configuration (ASP.NET Core 6 and later). Packages: `Azure.Identity` and `Azure.Extensions.AspNetCore.Configuration.Secrets`.

```csharp
var builder = WebApplication.CreateBuilder(args);

if (builder.Environment.IsProduction())
{
    builder.Configuration.AddAzureKeyVault(
        new Uri("https://kv-shop-prod.vault.azure.net/"),
        new DefaultAzureCredential());   // uses the managed identity in Azure
}

// The secret name "Payment--ApiKey" becomes the key "Payment:ApiKey",
// because a secret name cannot contain a colon.
builder.Services.Configure<PaymentOptions>(builder.Configuration.GetSection("Payment"));
```

Or use no code at all. Put a **Key Vault reference** in the App Service setting:

```text
Name:  Payment__ApiKey
Value: @Microsoft.KeyVault(SecretUri=https://kv-shop-prod.vault.azure.net/secrets/PaymentApiKey/)
```

The best secret is no secret. Azure SQL accepts the managed identity directly:

```csharp
// No user name and no password. Needs Microsoft.Data.SqlClient.
var conn = "Server=tcp:shop.database.windows.net;Database=ShopDb;" +
           "Authentication=Active Directory Managed Identity;Encrypt=True";
```

```sql
-- Run once in ShopDb, signed in as the Entra admin.
-- The name is the App Service name.
CREATE USER [shop-api] FROM EXTERNAL PROVIDER;
ALTER ROLE db_datareader ADD MEMBER [shop-api];
ALTER ROLE db_datawriter ADD MEMBER [shop-api]; -- no db_owner: give only what it needs
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x, old style | Secrets in `web.config`, at times encrypted with `aspnet_regiis`. | "We encrypted config sections, but the key lived on the same server." |
| .NET Framework 4.7.1 and later | Configuration builders can fill `appSettings` from Key Vault (`AzureKeyVaultConfigBuilder`). | "Config builders gave our old app Key Vault values with little code change." |
| Any app on App Service, .NET Framework too | Key Vault references in app settings. No code change. | "For our 4.6.1 app, references were the easiest way." |
| Old SDK (`Microsoft.Azure.KeyVault`, `AppAuthentication`) | Used `KeyVaultClient` and `AzureServiceTokenProvider`. Replaced by the newer packages. | "We moved to Azure.Identity and Azure.Security.KeyVault.Secrets." |
| ASP.NET Core 3.1 to 10 and later | `AddAzureKeyVault` with `DefaultAzureCredential`. | "Secrets look like normal configuration to the code." |

## Interview questions

### Q1. Where do you store secrets in your application?

**Say this first:** In Azure Key Vault for test and production. On my own machine I use the .NET user secrets tool. Secrets never go into Git, and where possible we use a managed identity, so there is no secret at all.

<details>
<summary>Deeper answer</summary>

There is an order of choice:

1. No secret: managed identity for SQL, Storage and Service Bus.
2. A secret in Key Vault: for outside services, such as a payment gateway key.
3. App settings: only for values that are not secret.

User secrets are kept outside the project folder, so Git does not see them. They are plain text, so they are for development only.

</details>

**Follow-ups:**
- A password was pushed to Git. What do you do? (Change the password first, then clean the history.)
- How do your pipelines get secrets?

**Avoid saying:** "In appsettings.json, but the repo is private." Everyone with access can read it.

### Q2. What is a managed identity, and why is it better than a client secret?

**Say this first:** It is an identity that Azure creates and looks after for my app. There is no password in my code, and nothing to renew. A client secret can leak, and it also expires.

<details>
<summary>Deeper answer</summary>

Behind the scenes it is a service principal in Entra ID. A service principal is an account for an app, not a person. Only code that runs on that Azure resource can get its token. So a copied config file is of no use to an attacker.

It works only for resources in Azure. For a partner's server, use a certificate, or **workload identity federation**. That means Entra ID trusts a token from another system.

</details>

**Follow-ups:**
- Does it work on your laptop? (No. There you use your own Azure login.)
- Can a managed identity call your own API? (Yes, with an app role.)

**Avoid saying:** "Managed identity stores my password safely." You have no password to store.

### Q3. What is the difference between system-assigned and user-assigned identity?

**Say this first:** A system-assigned identity belongs to one resource and is deleted with it. A user-assigned identity is a separate resource. Many apps can share it, and it lives on when an app is deleted.

<details>
<summary>Deeper answer</summary>

Use system-assigned for one app with its own rights. Use user-assigned when several apps need the same rights. It also helps when roles must exist before the app is created. With user-assigned, tell the SDK which one to use, by its client id:

```csharp
new DefaultAzureCredential(new DefaultAzureCredentialOptions
{
    ManagedIdentityClientId = "<client id of the identity>"
});
```

A deployment slot has its own system-assigned identity. Give it access too, or staging will fail.

</details>

**Follow-ups:**
- Why does the app fail with 403 only in the staging slot?
- Which one do you prefer with Terraform or Bicep, and why?

**Avoid saying:** "User-assigned means a real user signs in." No person is involved.

### Q4. What does DefaultAzureCredential do?

**Say this first:** It tries several ways to get a token, one after another. In Azure it finds the managed identity. On my laptop it finds my Visual Studio or Azure CLI login. So the same code runs in both places.

<details>
<summary>Deeper answer</summary>

It checks environment variables first, then workload identity and managed identity, then developer tools. The exact list depends on the package version.

It is handy, but it can be slow at first, and it may pick an account you did not expect. In production many teams use `ManagedIdentityCredential` directly. The behaviour is then clear.

Create one credential and reuse it, because it caches tokens.

</details>

**Follow-ups:**
- It works on your machine but gives 403 in Azure. Why? (Your account has the role, but the app's identity does not.)
- What is the difference between 401 and 403 here?

**Avoid saying:** "It uses a default password." It uses tokens only.

### Q5. How do you control access to Key Vault?

**Say this first:** With Azure roles, also called RBAC. I give each app only the "Key Vault Secrets User" role on its own vault. I also limit network access with a private endpoint.

<details>
<summary>Deeper answer</summary>

There are two models. **Access policies** are the older one, set on the whole vault. **Azure RBAC** is the advised one. It uses the same roles as other resources.

There are also two planes. The **management plane** covers the vault itself, such as creating or deleting it. The **data plane** covers the secrets inside. With RBAC, a Contributor can manage the vault but cannot read its secrets.

Use one vault per app and per environment. Then a leak in test does not touch production.

</details>

**Follow-ups:**
- Why can an Owner see the vault but not the secret values?
- How do you know who read a secret? (Send the audit logs to Log Analytics.)

**Avoid saying:** "All apps share one vault with full rights." One weak app then exposes everything.

### Q6. How do you change a secret without downtime?

**Say this first:** This is called rotation. I use two valid keys. I put the second key in the vault, wait until all apps use it, then change the first key.

<details>
<summary>Deeper answer</summary>

Each secret in Key Vault has versions. If the app asks without a version, it gets the newest one.

The app may not see the change at once:

- `AddAzureKeyVault` reads at start-up only, unless you set `ReloadInterval`.
- A Key Vault reference without a version refreshes within about 24 hours. A settings change or restart triggers it sooner.

`IOptions<T>` also keeps the old value. Use `IOptionsMonitor<T>` to see new ones.

</details>

**Follow-ups:**
- How can you automate rotation? (An Event Grid event before expiry, and a function that makes a new key.)
- Why do storage accounts have two keys?

**Avoid saying:** "We change the password at night and restart everything." That is downtime, and it often breaks one app.

### Q7. What are soft delete and purge protection?

**Say this first:** Soft delete keeps a deleted secret or vault for some days, so I can bring it back. Purge protection stops anyone from removing it for good before that time ends.

<details>
<summary>Deeper answer</summary>

The time can be 7 to 90 days, and the default is 90. During this time the vault name stays taken. So a script that deletes and creates the same vault can fail with a "name already exists" error. Turn on purge protection for production. If you lose an encryption key for good, you lose the data too.

</details>

**Follow-ups:**
- Why does your Terraform or Bicep run fail after you delete a vault?
- Can you turn off purge protection later? (No.)

**Avoid saying:** "Deleted secrets are gone at once." They are kept for the retention time.

### Q8. Key Vault returns 429 errors. What is wrong?

**Say this first:** 429 means too many requests. The app is likely reading the secret on every web request. I read it once, keep it in memory, and reuse the client.

<details>
<summary>Deeper answer</summary>

Key Vault has a request limit per vault. It is not a database for each call. Load secrets into configuration at start-up, or cache them for some minutes. The SDK already retries with waits. Splitting apps into their own vaults also helps.

</details>

**Follow-ups:**
- What happens if Key Vault is down when your app starts?
- Is it safe to keep a secret in memory? (Yes, in normal cases. The app needs it there to use it.)

**Avoid saying:** "I would raise the limit in the portal." Fix the caching first.

## Mistakes in real projects

1. **Secret in Git.** Deleting the line does not help, because history keeps it. Fix: change the secret at once, then turn on secret scanning.
2. **Role given to the developer, not to the app.** It works locally and fails in Azure with 403. Fix: give the role to the app's identity.
3. **Reading Key Vault on every request.** It is slow and hits limits. Fix: load once and cache.
4. **Writing the full configuration to the log at start-up.** Secrets land in the logs. Fix: log only key names.
5. **Client secret expires on a holiday.** All logins fail. Fix: use managed identity, or set an alert before the expiry date.

## Compare with

| | Key Vault | App settings | User secrets | Azure App Configuration |
| --- | --- | --- | --- | --- |
| For | Secrets, keys, certificates | Normal settings | Your laptop only | Shared settings and feature flags |
| Access control | Per role, with audit logs | Anyone who can edit the app | Your Windows or Linux user | Per role |
| Versions | Yes | No | No | Has history |
| Use for passwords | Yes | No, only a reference | Development only | No, only a reference |

## Where I used this

- Where did your project keep the connection string before? What was the risk?
- Which service did you call with a managed identity?
- Did a secret ever expire or leak? What did you do first?
- How would you bring Key Vault into your .NET Framework 4.6.1 app without changing much code?

## Remember this

- Key Vault keeps secrets. Managed identity removes the need for many of them.
- System-assigned: one app, same life. User-assigned: shared, own life.
- 403 in Azure but fine on your laptop: the app's identity has no role.
- Read secrets once and cache them. Do not call the vault per request.
- Soft delete brings things back. Purge protection stops final deletion.
