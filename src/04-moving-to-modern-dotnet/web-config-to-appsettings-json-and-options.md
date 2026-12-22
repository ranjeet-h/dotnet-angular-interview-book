# web.config to appsettings.json and options

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

In a .NET Framework app, every setting lives in `web.config`. The SMTP host, the API keys and the SQL Server connection string all sit in one XML file. Different servers need different values, so the team keeps `Web.Debug.config` and `Web.Release.config` transforms. Passwords often end up in source control.

The code reads settings with `ConfigurationManager.AppSettings["SmtpHost"]`. Every value is a string, the key is typed by hand in many places, and a typo fails only at run time. ASP.NET Core replaces all this with layered configuration and the **options pattern**. Interviewers ask about it in almost every .NET Core round.

## The idea in plain words

Think of a school timetable. The school prints one main timetable for all classes. Your class teacher adds a note: "Our class has sports on Friday." On exam day, the principal announces a change for everyone. The latest instruction wins.

- The printed timetable is `appsettings.json`.
- The class teacher's note is `appsettings.Production.json`, the file for one environment.
- The principal's announcement is an environment variable or Azure Key Vault.

**Configuration in ASP.NET Core** is a list of sources read in order. A later source overrides a key from an earlier one. The **options pattern** binds a section of that configuration to a typed C# class, so your code reads `options.Host` instead of a string key.

## How it works

1. **Sources are read in order.** `WebApplication.CreateBuilder` adds these, from lowest to highest priority:
   1. `appsettings.json`
   2. `appsettings.{Environment}.json`, for example `appsettings.Production.json`
   3. User secrets, only when the environment is Development
   4. Environment variables
   5. Command-line arguments
2. **Keys are flattened with a colon.** `{"Smtp": {"Host": "x"}}` becomes the key `Smtp:Host`. In environment variables you write `Smtp__Host`, with a double underscore, because some systems do not allow `:` in names.
3. **The environment decides the second file.** The app reads the environment name from `ASPNETCORE_ENVIRONMENT` or `DOTNET_ENVIRONMENT`. If neither is set, it is `Production`.
4. **You bind a section to a class.** `builder.Services.Configure<SmtpOptions>(...)` or `AddOptions<SmtpOptions>().Bind(...)` tells DI how to fill the class.
5. **Your class asks for options through DI.** It takes `IOptions<SmtpOptions>` in its constructor and reads `.Value`.
6. **You can validate at startup.** With `ValidateDataAnnotations()` and `ValidateOnStart()`, a missing setting stops the app at startup, not at the first email.

```mermaid
flowchart LR
    A[appsettings.json] --> M[One merged IConfiguration]
    B[appsettings.Production.json] --> M
    C[User secrets - Development only] --> M
    D[Environment variables / Azure App Service settings] --> M
    E[Azure Key Vault] --> M
    M --> O[Options classes bound by DI]
    O --> S[Your services]
```

Sources further down the list win. Azure Key Vault is not added by default. You add it in `Program.cs`, usually after the defaults, so it wins too.

## Code you would write at work

**The old way, .NET Framework 4.x.** Settings and a connection string in `web.config`:

```xml
<!-- web.config -->
<appSettings>
  <add key="Smtp:Host" value="smtp.office365.com" />
  <add key="Smtp:Port" value="587" />
</appSettings>
<connectionStrings>
  <add name="ShopDb" connectionString="Server=.;Database=Shop;Integrated Security=True"
       providerName="System.Data.SqlClient" />
</connectionStrings>
```

```csharp
// .NET Framework: every value is a string, parsed by hand
var host = ConfigurationManager.AppSettings["Smtp:Host"];
var port = int.Parse(ConfigurationManager.AppSettings["Smtp:Port"]); // fails at run time if missing
var conn = ConfigurationManager.ConnectionStrings["ShopDb"].ConnectionString;
```

**The new way.** The same settings in `appsettings.json`. No secrets here:

```json
{
  "ConnectionStrings": {
    "ShopDb": "Server=.;Database=Shop;Trusted_Connection=True;TrustServerCertificate=True"
  },
  "Smtp": {
    "Host": "smtp.office365.com",
    "Port": 587,
    "FromAddress": "noreply@shop.example.com"
  }
}
```

**A typed options class** with validation rules:

```csharp
using System.ComponentModel.DataAnnotations;

public class SmtpOptions
{
    public const string SectionName = "Smtp";   // one place for the section name

    [Required] public string Host { get; set; } = "";
    [Range(1, 65535)] public int Port { get; set; }
    [Required, EmailAddress] public string FromAddress { get; set; } = "";
    public string? Password { get; set; }       // comes from Key Vault, never from the JSON file
}
```

**`Program.cs`** binds and checks it. Works in .NET 6 and later:

```csharp
builder.Services.AddOptions<SmtpOptions>()
    .Bind(builder.Configuration.GetSection(SmtpOptions.SectionName))
    .ValidateDataAnnotations()   // checks [Required], [Range] and the others
    .ValidateOnStart();          // fails at startup, not on the first email

var conn = builder.Configuration.GetConnectionString("ShopDb"); // reads ConnectionStrings:ShopDb
```

**A service that uses the options:**

```csharp
public class EmailSender
{
    private readonly SmtpOptions _smtp;

    // IOptions<T> is read once. Fine for settings that do not change while the app runs.
    public EmailSender(IOptions<SmtpOptions> smtp) => _smtp = smtp.Value;

    public string Describe() => $"{_smtp.Host}:{_smtp.Port}";
}
```

**Reading changes without a restart** with `IOptionsMonitor<T>`:

```csharp
public class FeatureGate
{
    private readonly IOptionsMonitor<FeatureOptions> _features;
    public FeatureGate(IOptionsMonitor<FeatureOptions> features) => _features = features;

    // CurrentValue gives the latest value after appsettings.json changes on disk.
    public bool NewCheckoutOn => _features.CurrentValue.NewCheckout;
}
```

**Secrets from Azure Key Vault.** Use the packages `Azure.Extensions.AspNetCore.Configuration.Secrets` and `Azure.Identity`:

```csharp
// The app's managed identity reads the vault, so there is no password in config at all.
builder.Configuration.AddAzureKeyVault(
    new Uri("https://shop-prod-kv.vault.azure.net/"),
    new DefaultAzureCredential());
// A secret named "Smtp--Password" becomes the key "Smtp:Password".
```

**An environment variable override.** For example, in Azure App Service application settings or a container:

```text
ConnectionStrings__ShopDb = Server=tcp:shop.database.windows.net;Database=Shop;Authentication=Active Directory Default
Smtp__Port = 2525
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | `web.config` with `appSettings`, `connectionStrings` and custom `ConfigurationSection` classes. Read with `ConfigurationManager`. Transforms like `Web.Release.config` change values at publish time. Editing `web.config` restarts the app. | "We used config transforms per environment and ConfigurationManager in code." |
| .NET Framework 4.7.1 and later | **Configuration builders** can fill `appSettings` from environment variables or Key Vault at run time. You add them in a `<configBuilders>` section. | "On 4.7.1+ we can pull secrets from Key Vault without changing code." |
| ASP.NET Core 1.x to 5 | `IConfiguration` with JSON, environment variable and other providers. Options pattern with `IOptions`, `IOptionsSnapshot`, `IOptionsMonitor`. Set up in `Startup`. | "Configuration became layered, and settings became typed classes." |
| .NET 6 and later | Same model, set up in `Program.cs` through `builder.Configuration` and `builder.Services`. `ValidateOnStart()` arrives in .NET 6. | "We validate options at startup, so bad config fails fast." |
| .NET 8, .NET 10 and later | Same model. Newer versions add helpers, such as source-generated binding and validation for AOT. Check the docs for your version. | "The core idea has not changed since Core 1.0." |

## Interview questions

### Q1. How is configuration in ASP.NET Core different from web.config?

**Say this first:** `web.config` is one XML file, read with `ConfigurationManager`, and every value is a string. ASP.NET Core reads many sources in order, like JSON files, environment variables and Key Vault, and merges them. Code reads typed classes through the options pattern.

<details>
<summary>Deeper answer</summary>

- **Layers:** a later source overrides an earlier one. You can override one key for one server without touching the file.
- **Environments:** `appsettings.Production.json` replaces web.config transforms.
- **Typed:** options classes give IntelliSense, defaults and validation.
- **Secrets:** user secrets for local work, Key Vault or App Service settings for Azure.
- **Reload:** JSON files reload on change without restarting the app. `IOptionsMonitor` sees the new values.
- **Not only web:** the same system works in console apps and worker services.

</details>

**Follow-ups:**
- Is `web.config` still used in ASP.NET Core?
- How do you read a value directly? (`builder.Configuration["Smtp:Host"]` or `GetValue<int>("Smtp:Port")`.)

**Avoid saying:** "appsettings.json is just web.config in JSON." The layering and the options pattern are the real change.

### Q2. If the same key is in appsettings.json and an environment variable, which one wins?

**Say this first:** The environment variable wins. The default order is `appsettings.json`, then `appsettings.{Environment}.json`, then user secrets in Development, then environment variables, then command-line arguments. The last source that has the key wins.

<details>
<summary>Deeper answer</summary>

This is why Azure App Service application settings override the JSON file. App Service passes them to the app as environment variables.

For nested keys, use a double underscore: `Smtp__Host`. Values added under "Connection strings" in App Service also reach `GetConnectionString`.

If you add a source yourself, like Key Vault, it goes after the defaults. So it wins over all of them unless you add something after it.

</details>

**Follow-ups:**
- Why a double underscore and not a colon? (Linux does not allow `:` in environment variable names.)
- How do you see the final value of a key? (Debug with `builder.Configuration.GetDebugView()`.)

**Avoid saying:** "appsettings.json always wins because it is the main file." It has the lowest priority.

### Q3. What is the options pattern, and why use it instead of IConfiguration?

**Say this first:** The options pattern binds a config section to a C# class and gives it to classes through DI as `IOptions<T>`. Code reads `options.Host`, not a string key. It is typed, testable and can be validated at startup.

<details>
<summary>Deeper answer</summary>

Problems with injecting `IConfiguration` everywhere:

- Magic strings like `"Smtp:Host"` are repeated, and a typo returns null.
- Every class can read every setting, even ones it should not see.
- Tests must build a fake configuration.

With options, a test only does `Options.Create(new SmtpOptions { Host = "test" })`. Each class sees only its own section. This follows the **interface segregation** idea: depend only on what you need.

</details>

**Follow-ups:**
- How do you test a class that takes `IOptions<T>`?
- What are named options? (Several instances of one options class, read with `Get("name")`.)

**Avoid saying:** "IConfiguration is wrong to use." It is fine in `Program.cs`. The point is not to spread it through every class.

### Q4. What is the difference between IOptions, IOptionsSnapshot and IOptionsMonitor?

**Say this first:** `IOptions<T>` is a singleton and reads the value once. `IOptionsSnapshot<T>` is scoped and reads the latest value at the start of each request. `IOptionsMonitor<T>` is a singleton that always gives the latest value through `CurrentValue`, and can tell you when it changes.

<details>
<summary>Deeper answer</summary>

| | Lifetime | Sees changes? | Use when |
| --- | --- | --- | --- |
| `IOptions<T>` | Singleton | No | Settings that never change at run time |
| `IOptionsSnapshot<T>` | Scoped | Yes, once per request | Per-request code that wants fresh values |
| `IOptionsMonitor<T>` | Singleton | Yes, any time | Singletons and background services; `OnChange` callbacks |

You cannot inject `IOptionsSnapshot<T>` into a singleton, because it is scoped. That is a captive dependency. Use `IOptionsMonitor<T>` there.

</details>

**Follow-ups:**
- Which one would you use in a `BackgroundService`? (`IOptionsMonitor<T>`.)
- Does `IOptions<T>` see a change in Key Vault? (No, not without a restart.)

**Avoid saying:** "They are the same, just different names." The lifetime and reload behaviour differ.

### Q5. How do you keep secrets like passwords out of source control?

**Say this first:** On my machine I use user secrets. In Azure I use Key Vault, read by the app's **managed identity**, which is an identity Azure gives the app so it needs no password. The JSON file holds only non-secret values. Azure DevOps pipelines read secrets from Key Vault-linked variable groups.

<details>
<summary>Deeper answer</summary>

- **User secrets:** `dotnet user-secrets set "Smtp:Password" "..."`. The value is stored in a JSON file in your user profile, outside the project. It is not encrypted. It loads only in Development.
- **Azure Key Vault:** add it with `AddAzureKeyVault` and `DefaultAzureCredential`. Or use **Key Vault references** in App Service settings, like `@Microsoft.KeyVault(SecretUri=...)`, so the app code does not change.
- **Managed identity for SQL:** use `Authentication=Active Directory Default` in the connection string. Then there is no SQL password at all.
- **Azure DevOps:** link a variable group to Key Vault. Mark other values as secret variables.

</details>

**Follow-ups:**
- What is `DefaultAzureCredential`? (It tries several sign-in methods in order: environment, managed identity, Visual Studio, Azure CLI and others.)
- A secret was pushed to Git by mistake. What do you do? (Rotate it first, then clean the history.)

**Avoid saying:** "We encrypt the password in appsettings.json." The key to decrypt it must live somewhere, so the problem just moves.

### Q6. How do you replace web.config transforms for each environment?

**Say this first:** Each environment gets its own `appsettings.{Environment}.json` for non-secret values. The environment is set with `ASPNETCORE_ENVIRONMENT`. Server-specific values and secrets come from App Service settings, environment variables or Key Vault, not from files.

<details>
<summary>Deeper answer</summary>

This follows the **build once, deploy many** rule. The same build goes to Dev, QA and Production. Only the settings change.

In Azure DevOps, you can also replace values in `appsettings.json` at release time. The File Transform task, and JSON variable substitution in the App Service deploy task, do this. A pipeline variable named `Smtp.Host` replaces the nested key `Smtp:Host`.

Keep `appsettings.Development.json` for local values. Do not put Production secrets in `appsettings.Production.json`.

</details>

**Follow-ups:**
- Where is the environment name set when you run locally? (`launchSettings.json`.)
- Can you add a custom environment like `Staging` or `UAT`? (Yes, any name works.)

**Avoid saying:** "We build a separate package for each environment." That means Production runs code that QA never tested.

### Q7. How do you make the app fail fast when a setting is missing?

**Say this first:** I add data annotation rules to the options class, then call `ValidateDataAnnotations()` and `ValidateOnStart()`. If a required value is missing, the app does not start. We see the error right after deployment, not hours later from a user.

<details>
<summary>Deeper answer</summary>

For rules that annotations cannot express, use `Validate`:

```csharp
builder.Services.AddOptions<SmtpOptions>()
    .Bind(builder.Configuration.GetSection("Smtp"))
    .Validate(o => o.FromAddress.EndsWith("@shop.example.com"), "FromAddress must use our own domain")
    .ValidateOnStart();
```

Without `ValidateOnStart()`, validation runs the first time someone reads `.Value`. That could be hours after deployment.

You can also write a class that implements `IValidateOptions<T>` for bigger checks.

</details>

**Follow-ups:**
- What exception do you get when validation fails? (`OptionsValidationException`.)
- How do you test options validation?

**Avoid saying:** "We check for null everywhere we use the value." That repeats code and fails late.

### Q8. Is web.config still used in ASP.NET Core?

**Say this first:** Only when you host on IIS. There it holds settings for the **ASP.NET Core Module**, the IIS module that starts and forwards requests to your app. It is not used for app settings. On Linux, in containers or on Kestrel alone, there is no `web.config`.

<details>
<summary>Deeper answer</summary>

The publish step creates a small `web.config` like this:

```xml
<aspNetCore processPath="dotnet" arguments=".\Shop.Web.dll" hostingModel="inprocess">
  <environmentVariables>
    <environmentVariable name="ASPNETCORE_ENVIRONMENT" value="Staging" />
  </environmentVariables>
</aspNetCore>
```

You can set environment variables there for IIS. Other IIS settings, like request size limits or URL rewrite rules, can also live there.

For old libraries, the `System.Configuration.ConfigurationManager` NuGet package still exists. But it does not read `appsettings.json`. Use it only as a short bridge during migration.

</details>

**Follow-ups:**
- What is the difference between in-process and out-of-process hosting?
- How would you move a custom `ConfigurationSection` to Core? (Make it an options class bound to a JSON section.)

**Avoid saying:** "Core reads appSettings from web.config." It does not.

## Mistakes in real projects

1. **Secrets in `appsettings.json` in Git.** Anyone with repo access sees the production password. Fix: user secrets locally, Key Vault in Azure, and rotate any leaked secret.
2. **Wrong environment name in Azure.** `ASPNETCORE_ENVIRONMENT` is not set, so the app runs as Production with the wrong file. Or a typo like `Prod` loads no environment file. Fix: set it in App Service settings and log it at startup.
3. **Single underscore in environment variables.** `Smtp_Host` does not map to `Smtp:Host`. Fix: use a double underscore.
4. **`IOptionsSnapshot<T>` inside a singleton.** The app throws at startup in Development. Fix: use `IOptionsMonitor<T>` in singletons.
5. **No validation.** A missing setting shows up as a null error deep in the code, days later. Fix: `ValidateDataAnnotations()` with `ValidateOnStart()`.

## Compare with

| | web.config (.NET Framework) | appsettings.json and options (ASP.NET Core) |
| --- | --- | --- |
| Format | XML | JSON, plus env variables, Key Vault and more |
| Read in code | `ConfigurationManager.AppSettings["key"]` | `IOptions<T>` or `IConfiguration` |
| Types | Strings, parsed by hand | Bound to typed classes |
| Per environment | Config transforms at publish time | `appsettings.{Environment}.json` and overrides at run time |
| Change at run time | Restarts the app | Reloads; `IOptionsMonitor` sees it |
| Secrets | Often in the file, or encrypted sections | User secrets, Key Vault, managed identity |
| Validation | Custom code | Data annotations, `Validate`, `ValidateOnStart` |

Related pages:

- [Dependency injection and service lifetimes](../05-aspnet-core/dependency-injection.md)
- [MVC 5 to ASP.NET Core MVC](mvc-5-to-aspdotnet-core-mvc.md)

## Where I used this

- How does your current app manage settings for Dev, QA and Production? Transforms, or something else?
- Where do your SQL Server passwords live today? How would you move them to Key Vault?
- Name one setting you would bind to an options class. What validation would it need?
- How do your Azure DevOps pipelines change config values during a release?

## Remember this

- Order: appsettings.json, appsettings.{Env}.json, user secrets (Dev), env variables, command line. Last one wins.
- Nested keys: `Smtp:Host` in code, `Smtp__Host` in environment variables, `Smtp--Host` in Key Vault.
- `IOptions` = read once. `IOptionsSnapshot` = per request. `IOptionsMonitor` = live, safe in singletons.
- Validate with `ValidateDataAnnotations()` and `ValidateOnStart()`.
- No secrets in JSON files. Use user secrets locally and Key Vault with managed identity in Azure.
