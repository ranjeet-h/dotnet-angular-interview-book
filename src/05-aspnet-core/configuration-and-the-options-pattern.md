# Configuration and the options pattern

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your app talks to SQL Server, an SMTP server and a payment API. On your laptop it uses a local database. In QA it uses a test database. In production it uses the real one, and the password must stay secret.

If you hard-code these values, you must rebuild the app for each environment. If you put the password in a file in Git, anyone with repo access can see it. Configuration solves both problems. The options pattern then gives your classes these settings as clean, typed objects.

## The idea in plain words

Think of a school uniform rule. The school gives a printed rule book: "white shirt, blue trousers". Then the class teacher adds a note: "Friday is sports dress". Then a parent sends a letter: "my child has a medical reason to wear shoes". The latest, most specific note wins for that one item. Everything else still comes from the rule book.

ASP.NET Core **configuration** works the same way. It reads settings from many **providers**, like JSON files, environment variables and Azure Key Vault. It merges them into one set of key-value pairs. When two providers have the same key, the one added last wins.

The **options pattern** means you bind a section of configuration to a small C# class. Then you inject that class wherever you need the settings.

## How it works

1. `WebApplication.CreateBuilder(args)` adds the default providers in this order:
   1. `appsettings.json`
   2. `appsettings.{Environment}.json`, for example `appsettings.Production.json`
   3. **User secrets**, only when the environment is Development
   4. Environment variables
   5. Command-line arguments
2. A later provider overrides an earlier one for the same key.
3. Keys are **hierarchical**. In code you join levels with a colon: `Smtp:Host`. In environment variables you use a double underscore instead: `Smtp__Host`. This works on every operating system.
4. The **environment name** comes from the `ASPNETCORE_ENVIRONMENT` variable. Common values are Development, Staging and Production. If it is not set, it is Production.
5. You bind a section to a class with `builder.Services.Configure<T>(section)` or `AddOptions<T>().Bind(section)`.
6. Classes ask for `IOptions<T>`, `IOptionsSnapshot<T>` or `IOptionsMonitor<T>` in their constructor.

```mermaid
flowchart LR
    A[appsettings.json] --> M[Merged configuration]
    B[appsettings.Production.json] --> M
    C[User secrets: Dev only] --> M
    D[Environment variables / App Service settings] --> M
    E[Command line] --> M
    K[Azure Key Vault] --> M
    M --> O[Options classes: SmtpOptions]
    O --> S[Your services]
```

The three options interfaces:

| Interface | Lifetime | Sees changes after start? | Use it when |
| --- | --- | --- | --- |
| `IOptions<T>` | Singleton | No. Read once. | Settings that never change while the app runs. |
| `IOptionsSnapshot<T>` | Scoped | Yes, a fresh value per request | You want new values on the next request. Not usable in singletons. |
| `IOptionsMonitor<T>` | Singleton | Yes, `CurrentValue` is always fresh, plus an `OnChange` event | Singletons and background services that must see changes. |

## Code you would write at work

The settings file:

```json
{
  "ConnectionStrings": {
    "Default": "Server=.;Database=Shop;Trusted_Connection=True;TrustServerCertificate=True"
  },
  "Smtp": {
    "Host": "smtp.office365.com",
    "Port": 587,
    "FromAddress": "noreply@shop.example"
  }
}
```

Bind and validate it at start-up (ASP.NET Core 6 and later):

```csharp
public class SmtpOptions
{
    public const string SectionName = "Smtp";

    [Required] public string Host { get; set; } = "";
    [Range(1, 65535)] public int Port { get; set; }
    [Required, EmailAddress] public string FromAddress { get; set; } = "";
    public string? Password { get; set; } // comes from Key Vault, never from the JSON file
}

// Program.cs
builder.Services.AddOptions<SmtpOptions>()
    .Bind(builder.Configuration.GetSection(SmtpOptions.SectionName))
    .ValidateDataAnnotations() // checks the attributes above
    .ValidateOnStart();        // fail at start-up, not on the first email

var connStr = builder.Configuration.GetConnectionString("Default"); // reads ConnectionStrings:Default
```

Use it in a service:

```csharp
public class EmailSender
{
    private readonly SmtpOptions _smtp;

    public EmailSender(IOptions<SmtpOptions> options) => _smtp = options.Value; // typed, no magic strings

    public Task SendAsync(string to, string body)
    {
        // use _smtp.Host, _smtp.Port, _smtp.FromAddress ...
        return Task.CompletedTask;
    }
}
```

Read secrets from Azure Key Vault in production. This needs the `Azure.Extensions.AspNetCore.Configuration.Secrets` and `Azure.Identity` packages:

```csharp
if (builder.Environment.IsProduction())
{
    var vaultUri = new Uri(builder.Configuration["KeyVault:Uri"]!);
    // Managed identity on Azure, your Visual Studio login on your laptop
    builder.Configuration.AddAzureKeyVault(vaultUri, new DefaultAzureCredential());
}
// A secret named "Smtp--Password" in Key Vault becomes the key "Smtp:Password"
```

On your own machine, keep secrets out of the project folder with **user secrets**:

```bash
dotnet user-secrets init
dotnet user-secrets set "Smtp:Password" "my-local-password"
```

The same thing in .NET Framework 4.x reads `web.config`:

```csharp
// .NET Framework 4.x, System.Configuration
string host = ConfigurationManager.AppSettings["SmtpHost"];          // <appSettings><add key="SmtpHost" .../>
string conn = ConfigurationManager.ConnectionStrings["Default"].ConnectionString;
int port = int.Parse(ConfigurationManager.AppSettings["SmtpPort"]); // everything is a string; you parse it
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | `web.config` with `<appSettings>` and `<connectionStrings>`, read by `ConfigurationManager`. Values are strings. Per-environment values use **config transforms** like `Web.Release.config`, applied at publish. Custom typed sections need a `ConfigurationSection` class. | "We used web.config transforms per environment, and Azure DevOps replaced values during release." |
| .NET Framework 4.7.1 and later | Adds **configuration builders**, which can pull values from environment variables or Key Vault into `web.config` at run time. | "On 4.7.1 and later you can feed web.config from Key Vault. On 4.6.1 we used transforms and App Service settings." |
| ASP.NET Core 1.x to 5 | `IConfiguration` with providers, JSON files, environment variables, user secrets. Options pattern with `IOptions`, `IOptionsSnapshot` and `IOptionsMonitor`. Set up in `Startup`. | "Configuration is a merged set of providers. The options pattern gives typed settings." |
| ASP.NET Core 6 to 10 and later | Same model, in `Program.cs` through `builder.Configuration`. .NET 6 added `ValidateOnStart()`. `builder.Configuration` is a `ConfigurationManager` you can read while you are still adding sources. | "Same providers and options. I always use ValidateOnStart so bad settings fail the deployment, not a user." |

On Azure App Service, app settings in the portal reach a .NET Framework app too. App Service overrides matching `appSettings` and `connectionStrings` keys in `web.config` at run time. So a 4.6.1 app can keep secrets out of the file as well.

## Interview questions

### Q1. How does configuration work in ASP.NET Core?

**Say this first:** Configuration is a set of key-value pairs merged from many providers. By default these are `appsettings.json`, the environment file, user secrets in Development, environment variables and command-line arguments. If two providers have the same key, the one added later wins.

<details>
<summary>Deeper answer</summary>

You can read values directly: `builder.Configuration["Smtp:Host"]` or `GetValue<int>("Smtp:Port")`. For connection strings, `GetConnectionString("Default")` reads `ConnectionStrings:Default`.

You can add more providers, like Azure Key Vault, Azure App Configuration or an INI file. Add them in the right order. Usually Key Vault comes last, so secrets override everything else. In real code I prefer the options pattern over reading strings directly.

</details>

**Follow-ups:**
- Which value wins: `appsettings.json` or an environment variable? (The environment variable.)
- How do you write a nested key as an environment variable? (`Smtp__Host`.)

**Avoid saying:** "ASP.NET Core reads settings from web.config." It does not, except for IIS hosting settings.

### Q2. What is the options pattern, and why use it?

**Say this first:** The options pattern binds a configuration section to a C# class, like `SmtpOptions`. Classes then inject `IOptions<SmtpOptions>` instead of reading strings. This gives type safety, one place for defaults and start-up validation.

<details>
<summary>Deeper answer</summary>

Without it, code has magic strings like `config["Smtp:Port"]` in many places, and a typo returns null at run time. With options, the class depends only on what it needs. It does not depend on the whole `IConfiguration`. That follows the **interface segregation** idea, and unit tests are easy:

```csharp
var sender = new EmailSender(Options.Create(new SmtpOptions { Host = "localhost", Port = 25 }));
```

</details>

**Follow-ups:**
- How do you validate options?
- What are named options? (Several instances of one options type, read with `Get("name")`.)

**Avoid saying:** "Options pattern means injecting IConfiguration everywhere." That is the thing it replaces.

### Q3. What is the difference between IOptions, IOptionsSnapshot and IOptionsMonitor?

**Say this first:** `IOptions` is a singleton and reads the value once, so it never sees changes. `IOptionsSnapshot` is scoped and gives a fresh value on each request. `IOptionsMonitor` is a singleton that always gives the current value and can notify you on change.

<details>
<summary>Deeper answer</summary>

When `appsettings.json` changes on disk, the file reloads. `IOptions<T>.Value` still shows the old value until restart. `IOptionsSnapshot<T>` shows the new value on the next request. You cannot inject it into a singleton, because it is scoped. `IOptionsMonitor<T>.CurrentValue` shows the new value right away, and `OnChange` lets you react:

```csharp
monitor.OnChange(newValue => _logger.LogInformation("Smtp host is now {Host}", newValue.Host));
```

Use the monitor in background services and other singletons.

</details>

**Follow-ups:**
- Which one would you use in a `BackgroundService`? (`IOptionsMonitor`.)
- Do environment variables reload while the app runs? (No. The process reads them at start.)

**Avoid saying:** "IOptionsSnapshot works in singletons." It is scoped, so the container will not allow it there, or it gets captured.

### Q4. How do you keep secrets like passwords and connection strings safe?

**Say this first:** I never put real secrets in `appsettings.json` in Git. On my machine I use user secrets. In Azure I use Key Vault with managed identity, or App Service settings that reference Key Vault. In Azure DevOps, secrets live in secret pipeline variables or variable groups linked to Key Vault.

<details>
<summary>Deeper answer</summary>

- **User secrets** store values in a JSON file in your user profile, outside the project. They are not encrypted. They are only for development.
- **Azure Key Vault** stores secrets centrally. The app reads them with `DefaultAzureCredential`. On Azure that means **managed identity**: Azure gives the app its own identity, so you need no password to get the other passwords.
- **App Service Key Vault references** let an app setting point to a Key Vault secret. The app sees a normal environment variable.
- For SQL Server on Azure, managed identity can also replace the database password completely.

</details>

**Follow-ups:**
- What is managed identity?
- A secret was committed to Git by mistake. What do you do? (Rotate it first, then clean history.)

**Avoid saying:** "We encrypt the password in appsettings.json." Then the key to decrypt it becomes the new secret.

### Q5. How do you handle different settings for Dev, QA and Production?

**Say this first:** I set `ASPNETCORE_ENVIRONMENT` per environment. The app loads `appsettings.json` first, then `appsettings.{Environment}.json` on top. Values that differ per server, and all secrets, come from App Service settings, Key Vault or pipeline variables, not from files.

<details>
<summary>Deeper answer</summary>

In Azure DevOps there are two common ways:

- Build once, then let the release stage set App Service app settings per environment. The same build output goes to every stage.
- Use the **File Transform** task to replace JSON values, such as `Smtp.Host`, from pipeline variables before deploy.

For .NET Framework apps, the old way is `Web.Debug.config` and `Web.Release.config` transforms. But "build once, configure per stage" is better, because transforms tie a build to one environment.

In code, `app.Environment.IsDevelopment()` lets you turn on dev-only features, like the developer exception page.

</details>

**Follow-ups:**
- What happens if `ASPNETCORE_ENVIRONMENT` is not set? (Production.)
- Can you add a custom environment name like "QA"? (Yes, and `appsettings.QA.json` loads.)

**Avoid saying:** "We build a separate package for each environment." It works, but you then test one build and ship another.

### Q6. How do you validate configuration?

**Say this first:** I use `AddOptions<T>().Bind(...).ValidateDataAnnotations().ValidateOnStart()`. The attributes on the options class are checked when the app starts. A missing or wrong value stops the app at deployment, not on the first real request.

<details>
<summary>Deeper answer</summary>

For rules that attributes cannot express, add a lambda or a class:

```csharp
builder.Services.AddOptions<SmtpOptions>()
    .Bind(builder.Configuration.GetSection("Smtp"))
    .Validate(o => o.Port != 25 || o.Host == "localhost", "Port 25 is only allowed locally")
    .ValidateOnStart();
```

For bigger rules, implement `IValidateOptions<T>` and register it. Without `ValidateOnStart`, validation runs only the first time someone reads `.Value`.

</details>

**Follow-ups:**
- What is `PostConfigure`? (Code that runs after binding, to set computed defaults.)
- How does an Azure App Service health check help here?

**Avoid saying:** "I check for null in every method that uses the setting." That spreads checks everywhere and fails late.

### Q7. How did configuration work in .NET Framework, and how did you manage it per environment?

**Say this first:** We used `web.config` with `appSettings` and `connectionStrings`, and read them with `ConfigurationManager`. For each environment we used config transforms like `Web.Release.config`. On Azure App Service, app settings in the portal override the matching `web.config` keys.

<details>
<summary>Deeper answer</summary>

All values are strings, so you parse them yourself. For typed settings you can write a custom `ConfigurationSection` class, but it is a lot of code. Many teams wrap `ConfigurationManager` in a small settings class and inject that, so tests do not need a real `web.config`.

On .NET Framework 4.7.1 and later, configuration builders can load values from environment variables or Key Vault. On 4.6.1 that feature is not there. So we relied on transforms, release-time replacement in Azure DevOps and App Service settings.

</details>

**Follow-ups:**
- What is the risk of a config transform? (A wrong transform can ship debug settings.)
- How would you move these settings to ASP.NET Core?

**Avoid saying:** "web.config changes need a rebuild." Editing `web.config` restarts the app, but does not need a rebuild.

## Mistakes in real projects

1. **Secrets committed in `appsettings.json`.** Fix: rotate the secret, then move it to user secrets locally and Key Vault in Azure.
2. **Using a single underscore in environment variables.** `Smtp_Host` does not map to `Smtp:Host`. Fix: use a double underscore, `Smtp__Host`.
3. **Expecting `IOptions<T>` to see a changed file.** It reads once. Fix: use `IOptionsSnapshot` in scoped code or `IOptionsMonitor` in singletons.
4. **Section name typo.** `GetSection("Smpt")` binds nothing, and every property stays at its default with no error. Fix: use a `SectionName` constant and `ValidateOnStart`.
5. **Injecting `IConfiguration` into every class.** Hidden dependencies and magic strings everywhere. Fix: one options class per feature.

## Compare with

| | web.config (.NET Framework) | appsettings.json + options (ASP.NET Core) |
| --- | --- | --- |
| Format | XML | JSON, plus any provider |
| Types | Strings; you parse | Bound to typed classes |
| Per environment | Config transforms at publish | `appsettings.{Environment}.json` and environment variables at run time |
| Secrets | Encrypted sections or App Service settings | User secrets, Key Vault, App Service settings |
| Reload | An edit restarts the app | Files reload; `IOptionsMonitor` sees it without a restart |
| Validation | Your own code | `ValidateDataAnnotations`, `ValidateOnStart` |

## Where I used this

- Where does your project keep its SQL Server connection string in each environment?
- How does your Azure DevOps pipeline set values for QA and Production: transforms, File Transform task or App Service settings?
- Have you used Key Vault or managed identity? What did it replace?
- Did a missing or wrong setting ever break a release? How would `ValidateOnStart` have helped?

## Remember this

- Providers merge; the last one added wins. Env vars use `__` for `:`.
- Default order: appsettings, appsettings.{Env}, user secrets (Dev), env vars, command line.
- `IOptions` = once. `IOptionsSnapshot` = per request. `IOptionsMonitor` = always current.
- Validate with `ValidateDataAnnotations().ValidateOnStart()`.
- Secrets: user secrets on your laptop, Key Vault with managed identity in Azure.
