# Configuration across environments

> Type: A · Level: Mid · Asked in: full stack, backend, frontend, lead · Checked on: 2026-12-22

## Why this exists

A team deploys to QA on Friday evening. The Angular app still calls `https://localhost:5001`, because someone built it with the Development settings. The API in QA connects to the Development database, because a connection string was copied by hand. On Monday, test orders appear in the developers' database.

Every app runs in several places: a developer's laptop, Dev, QA, UAT and Production. The code is the same everywhere. The settings are not: database, API URLs, keys and feature switches.

Configuration across environments means each environment gets the right settings, without changing code and without a new build. Secrets must never sit in Git or in the Angular bundle.

For the .NET details of providers and the options pattern, see [Configuration and the options pattern](../05-aspnet-core/configuration-and-the-options-pattern.md). For web.config transforms, see [web.config, machine.config and config transforms](../03-classic-dotnet-framework/web-config-machine-config-and-config-transforms.md).

## The idea in plain words

Think of a chain of restaurants. Every branch uses the same recipe book. But each branch has its own address, its own supplier and its own cash box key. The head office does not print a new recipe book for each branch. Each branch keeps a small card with its local details, and the key stays in a locked drawer.

- The recipe book is your **build**, made once.
- The branch card is the **environment settings**.
- The locked drawer is **Azure Key Vault**, where secrets live.

**Environment configuration** is the set of values that change between Dev, QA and Production, kept outside the code. The goal is "**build once, deploy many**": one tested build moves from QA to Production, and only the settings change.

## How it works

**On the .NET API (ASP.NET Core):**

1. The **environment name** comes from the `ASPNETCORE_ENVIRONMENT` variable. Common values are `Development`, `Staging` and `Production`. You can use your own, like `QA`. If it is not set, the app runs as `Production`.
2. The default host loads settings in this order. A later source wins over an earlier one:
   - `appsettings.json`, the values shared by all environments
   - `appsettings.{Environment}.json`, such as `appsettings.QA.json`
   - user secrets, only in Development
   - environment variables
   - command line arguments
3. **Environment variables** use a double underscore for nesting. `ConnectionStrings__Default` sets `ConnectionStrings:Default`.
4. On **Azure App Service**, the "Application settings" and "Connection strings" in the portal become environment variables. So they override the JSON files with no code change.
5. **Secrets** like the SQL password or an API key go into **Azure Key Vault**. The API reads them at startup through the Key Vault configuration provider. It signs in with a **managed identity**, an Azure identity that belongs to the app, so no password is needed to reach the vault.

**On the Angular app:**

1. **`environment.ts` files** are swapped at build time. `ng build --configuration=qa` replaces `environment.ts` with `environment.qa.ts`, using `fileReplacements` in `angular.json`. The values are then baked into the JavaScript files.
2. That means **one build per environment**. The build you tested in QA is not the build you ship to Production.
3. **Runtime configuration** fixes this. Angular loads a small `config.json` file when the app starts, before anything else runs. The release pipeline writes a different `config.json` for each environment. The JavaScript bundle stays the same.
4. **Everything in Angular is public.** Anyone can open DevTools and read the bundle and `config.json`. So Angular config holds only public values: API URL, Application Insights connection string, feature flags. Never a secret.

```mermaid
flowchart LR
    B[One build in Azure DevOps] --> A1[Artifact: API zip + Angular dist]
    A1 --> QA[QA stage]
    A1 --> PRD[Production stage]
    QA --> QAS[App settings + Key Vault QA + config.json for QA]
    PRD --> PRS[App settings + Key Vault Prod + config.json for Prod]
```

## Code you would write at work

**1. Shared and per-environment JSON files.** No secrets in either file:

```json
// appsettings.json (shared)
{
  "Cors": { "AllowedOrigins": [ "https://localhost:4200" ] },
  "Features": { "NewCheckout": false }
}
// appsettings.QA.json (only what is different in QA)
{
  "Cors": { "AllowedOrigins": [ "https://orders-qa.contoso.com" ] },
  "Features": { "NewCheckout": true }
}
```

**2. Key Vault in Program.cs, with a managed identity.** Packages `Azure.Extensions.AspNetCore.Configuration.Secrets` and `Azure.Identity`:

```csharp
// Program.cs (ASP.NET Core 6 and later)
var builder = WebApplication.CreateBuilder(args);

if (!builder.Environment.IsDevelopment())
{
    // The vault name comes from an App Service setting, so each environment points to its own vault.
    var vaultUri = new Uri($"https://{builder.Configuration["KeyVaultName"]}.vault.azure.net/");
    builder.Configuration.AddAzureKeyVault(vaultUri, new DefaultAzureCredential());
}
// A secret named "ConnectionStrings--Default" in Key Vault becomes ConnectionStrings:Default.
builder.Services.AddDbContext<AppDbContext>(o =>
    o.UseSqlServer(builder.Configuration.GetConnectionString("Default")));
```

On a developer laptop, use user secrets instead: `dotnet user-secrets set "ConnectionStrings:Default" "Server=..."`.

**3. Angular runtime config.** Load `config.json` before the app starts. Angular 19 and later:

```typescript
// app-config.service.ts
export interface AppConfig { apiUrl: string; appInsightsConnectionString: string; newCheckout: boolean; }

@Injectable({ providedIn: 'root' })
export class AppConfigService {
  private readonly http = inject(HttpClient);
  private config?: AppConfig;

  load(): Promise<void> {
    // Use HttpBackend if your interceptors need the config themselves, to avoid a loop.
    return firstValueFrom(this.http.get<AppConfig>('/config.json')).then(c => { this.config = c; });
  }
  get value(): AppConfig { return this.config!; } // safe: load() finished before the app started
}

// app.config.ts
provideHttpClient(withInterceptors([authInterceptor])),
provideAppInitializer(() => inject(AppConfigService).load()),
```

Before Angular 19, use the `APP_INITIALIZER` token with `multi: true` and a factory function.

**4. Azure DevOps: one artifact, settings per stage.** The same zip goes to QA and Production:

```yaml
# Release stage for QA (multi-stage YAML pipeline)
- task: AzureWebApp@1
  inputs:
    azureSubscription: 'orders-azure-connection'
    appName: 'orders-api-qa'
    package: '$(Pipeline.Workspace)/drop/Orders.Api.zip'
    # Sets App Service settings, which become environment variables for the API.
    appSettings: '-ASPNETCORE_ENVIRONMENT QA -KeyVaultName orders-kv-qa'
```

For the Angular `config.json`, the stage writes the file from pipeline variables before it uploads the files. The File transform task or a small script can do this. Variables for each stage live in **variable groups**. A variable group can link to Key Vault, but Angular must never receive those secrets.

**5. .NET Framework 4.6.1: web.config transforms.** The transform runs at build or publish time:

```xml
<!-- Web.QA.config, applied on top of Web.config when publishing the QA configuration -->
<configuration xmlns:xdt="http://schemas.microsoft.com/XML-Document-Transform">
  <appSettings>
    <add key="Features:NewCheckout" value="true" xdt:Transform="SetAttributes" xdt:Locator="Match(key)" />
  </appSettings>
</configuration>
```

On Azure App Service, application settings with the same key as an `appSettings` entry override it at run time. That works for .NET Framework apps too, and it keeps one build.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x up to 4.7 | `web.config` with `appSettings` and `connectionStrings`. Per-environment `Web.Release.config` style transforms at publish. On App Service, portal settings override `appSettings` and connection strings at run time. | "On 4.6.1 we used transforms, and App Service settings for real values, so secrets stayed out of Git." |
| .NET Framework 4.7.1 to 4.8 | **Configuration builders** can fill `appSettings` from environment variables or Azure Key Vault at run time. | "On 4.7.1 and later, config builders can read Key Vault without code changes." |
| ASP.NET Core 1.0 to 5 | `appsettings.{Environment}.json`, environment variables and user secrets, set up in `Startup` and `CreateDefaultBuilder`. | "Layered config: JSON, then environment JSON, then environment variables." |
| ASP.NET Core 6 to 10 and later | Same providers, set up through `WebApplication.CreateBuilder`. Azure App Configuration and Key Vault providers are common for shared settings and secrets. | "Same layers. Secrets come from Key Vault with a managed identity." |
| AngularJS 1.x | No built-in system. Teams used a `constant` module made by the build (Grunt or Gulp), or a JSON file loaded at start. | "We generated a config constant during the build." |
| Angular 2 to 14 | The CLI created `environment.ts` and `environment.prod.ts`, swapped with `fileReplacements`. Runtime config used `APP_INITIALIZER`. | "Build-time environment files, plus a config.json for build once, deploy many." |
| Angular 15 to 18 | New projects have no environment files. Run `ng generate environments` to add them. | "Since Angular 15 the CLI does not add environment files by default." |
| Angular 19 to 22 and later | `provideAppInitializer()` replaces `APP_INITIALIZER`. The idea of runtime config is the same. | "We load config.json with provideAppInitializer before the app starts." |

## Interview questions

### Q1. How do you manage settings for Dev, QA and Production in a .NET and Angular app?

**Say this first:** On the API, shared values go in `appsettings.json` and differences in `appsettings.{Environment}.json`. Real values and secrets come from App Service settings and Azure Key Vault. On Angular, I load a `config.json` at startup, so the same build runs in every environment. The pipeline writes the right values for each stage.

<details>
<summary>Deeper answer</summary>

The rule I follow: **build once, deploy many**. Azure DevOps builds one artifact. Each release stage adds only settings.

- **Non-secret, per environment:** App Service application settings or the environment JSON file.
- **Secret:** Key Vault, read with a managed identity.
- **Shared across many apps:** Azure App Configuration, with feature flags.
- **Angular:** a public `config.json`, no secrets.

The environment name is set by `ASPNETCORE_ENVIRONMENT` in App Service. If it is missing, the app runs as Production, which is the safe default.

</details>

**Follow-ups:**
- What wins if the same key is in `appsettings.json` and in an environment variable?
- How do you know which environment you are in at run time? (`IWebHostEnvironment`)

**Avoid saying:** "We change the connection string in the file before each deploy." Manual edits are how QA ends up on the Production database.

### Q2. What is the problem with Angular environment.ts files?

**Say this first:** The values are baked in at build time. So you need a separate build for each environment, and the build you tested in QA is not the build you ship. With runtime config, one build reads a different `config.json` in each environment.

<details>
<summary>Deeper answer</summary>

`environment.ts` is fine for values that are truly fixed per build, like `production: true`. For URLs and keys that differ per environment, runtime config is better:

1. Put `config.json` in the `public` folder (or `assets` in older projects).
2. Load it with `provideAppInitializer` (or `APP_INITIALIZER` before Angular 19).
3. In the release, replace the file with values for that stage.

One catch: interceptors that read the config can create a loop when the config call itself goes through them. Use `HttpBackend` to make the config call without interceptors.

Also, the browser can cache `config.json`. Set a no-cache header for it, or add a version query string.

</details>

**Follow-ups:**
- What happens if `config.json` fails to load? (Show an error page. Do not start with empty values.)
- Could the API serve the config instead, from an endpoint like `/api/client-config`?

**Avoid saying:** "environment.prod.ts can hold the API key because it is minified." Minified code is still readable.

### Q3. Where do you keep secrets, like the SQL Server connection string?

**Say this first:** Never in Git. On a laptop, I use user secrets. In Azure, I keep them in Key Vault, and the API reads them with a managed identity. Or I use Azure SQL with Microsoft Entra authentication and a managed identity, so there is no password at all.

<details>
<summary>Deeper answer</summary>

Order of preference:

1. **No secret at all:** managed identity to Azure SQL, Key Vault, Storage and Service Bus.
2. **Secret in Key Vault:** the app reads it at start. Key Vault keeps versions and an access log.
3. **Secret in App Service settings:** acceptable, but anyone with access to the portal can read it.

User secrets are stored as plain text in your user profile folder, outside the project. They are only for development. They are not encryption.

If a secret was ever pushed to Git, treat it as leaked. Rotate it. Deleting the commit is not enough, because clones and forks keep it.

</details>

**Follow-ups:**
- What is a managed identity, system-assigned or user-assigned?
- How does Azure DevOps get secrets for the pipeline? (Variable groups linked to Key Vault, or secret variables)

**Avoid saying:** "We encrypt the connection string in web.config, so it is fine in Git." The key to decrypt it must live somewhere too.

### Q4. In what order does ASP.NET Core read configuration, and why does it matter?

**Say this first:** The default order is `appsettings.json`, then `appsettings.{Environment}.json`, then user secrets in Development, then environment variables, then command line arguments. The last source that sets a key wins. That is why an App Service setting overrides the JSON file without a new build.

<details>
<summary>Deeper answer</summary>

Each source is a **configuration provider**. They are stacked like layers. You can add more, like Key Vault or Azure App Configuration. A provider added later in `Program.cs` overrides the ones before it.

Two rules for environment variables:

- Use `__` (double underscore) for nesting: `Features__NewCheckout=true`. A colon does not work in environment variable names on Linux.
- Arrays use the index: `Cors__AllowedOrigins__0=https://...`.

To debug "where did this value come from?", `IConfigurationRoot.GetDebugView()` lists each key and its provider. Use it only in Development, because it shows secrets.

</details>

**Follow-ups:**
- What does `reloadOnChange` do, and does it work with environment variables?
- How do you read a value that changes at run time? (`IOptionsMonitor`)

**Avoid saying:** "appsettings.Production.json always wins." Environment variables and later providers override it.

### Q5. How do you do this on .NET Framework 4.6.1?

**Say this first:** We use `web.config` transforms, like `Web.QA.config`, applied when we publish. For real values, we use Azure App Service application settings, which override `appSettings` at run time. Configuration builders that read Key Vault need .NET Framework 4.7.1 or later.

<details>
<summary>Deeper answer</summary>

Transforms run at publish time. So they lead to one build per environment, the same problem as `environment.ts`. To keep one build, many teams leave placeholders in `web.config` and replace them in the release. The Azure DevOps File transform task or a replace-tokens step can do this. App Service settings are often simpler: they override values with no file change.

The `configSource` attribute can move a section into a separate file, like `connectionStrings.config`. That file can be kept out of Git.

Moving to 4.8 is a small step that unlocks configuration builders. When moving to ASP.NET Core, the same keys move to `appsettings.json` and `IOptions<T>`.

</details>

**Follow-ups:**
- When does a web.config transform run: build, publish or run time?
- What happens to the app when you edit web.config on the server? (The app domain restarts)

**Avoid saying:** "Transforms happen when the app starts." They happen when you publish.

### Q6. How do you turn a feature on in QA but off in Production?

**Say this first:** I use a feature flag, which is a setting that switches code on or off. For a few flags, a value in each environment's config is enough. For many apps, Azure App Configuration with `Microsoft.FeatureManagement` lets us change flags without a deploy. Angular reads its flags from `config.json` or from an API endpoint.

<details>
<summary>Deeper answer</summary>

On the API:

```csharp
// Package Microsoft.FeatureManagement.AspNetCore. Flags live under the "FeatureManagement" section.
builder.Services.AddFeatureManagement();

public class CheckoutController(IFeatureManager features) : ControllerBase
{
    [HttpPost]
    public async Task<IActionResult> Pay(PaymentDto dto) =>
        await features.IsEnabledAsync("NewCheckout") ? await NewFlow(dto) : await OldFlow(dto);
}
```

On Angular, hide the button with the flag, but always check again on the API. A hidden button can still be called by hand.

Remove old flags after a full release. Each flag doubles the paths you must test.

</details>

**Follow-ups:**
- How would you turn a feature on for 10% of users? (A percentage filter in feature management)
- Where do the Angular and API flags come from, so they agree?

**Avoid saying:** "We comment out the code for Production." That needs a new build and is easy to forget.

### Q7. What can go wrong with configuration, and how do you catch it early?

**Say this first:** Missing or wrong values usually fail late, on the first request that uses them. I validate settings at startup, so a bad deploy fails at once. In .NET, the options pattern with `ValidateOnStart()` does this. In Angular, the app shows an error if `config.json` is missing a required value.

<details>
<summary>Deeper answer</summary>

```csharp
builder.Services.AddOptions<PaymentOptions>()
    .BindConfiguration("Payment")
    .ValidateDataAnnotations()   // [Required], [Url] on PaymentOptions
    .ValidateOnStart();          // .NET 6 and later: fail at startup, not on first use
```

Other habits that help:

- Log the environment name and the app version at startup. Never log secret values.
- Use a health check that tests the database connection. Deploy to a staging slot first, and call the health check before you swap.
- Keep per-environment files small. They should hold only what is different.

</details>

**Follow-ups:**
- How do deployment slots in App Service use "slot settings"? (A setting marked as a slot setting stays with the slot during a swap.)
- How would you compare settings between QA and Production?

**Avoid saying:** "We find config errors when users report them." Startup validation finds them in seconds.

## Mistakes in real projects

1. **Secrets in Git.** A connection string with a password sits in `appsettings.json` or `web.config`. Fix: Key Vault or a managed identity, and rotate the leaked secret.
2. **Secrets in Angular.** A payment key goes into `environment.prod.ts`. Anyone can read it. Fix: keep the secret on the API and let the API call the other service.
3. **One build per environment.** QA tests build 101, Production gets build 102. Fix: one artifact, runtime config for Angular and App Service settings for the API.
4. **`ASPNETCORE_ENVIRONMENT` not set on a new server.** The app runs as Production and uses the wrong file. Or Development is set in Production and shows detailed error pages. Fix: set it in the pipeline and log it at startup.
5. **CORS origins not updated.** The QA API still allows only `localhost:4200`, so every call fails. Fix: keep allowed origins in per-environment config.

## Compare with

| | Build-time config (`environment.ts`, web.config transforms) | Runtime config (`config.json`, App Service settings, Key Vault) |
| --- | --- | --- |
| When values are set | When you build or publish | When the app starts |
| Builds needed | One per environment | One for all environments |
| Change a value | Rebuild and redeploy | Change the setting and restart |
| Risk | Tested build is not the shipped build | Startup fails if the file or setting is missing |
| Good for | Truly fixed values | URLs, keys, flags, connection strings |

## Where I used this

- How many environments does your project have? How does the API know which one it is in?
- Where does your current 4.6.1 app keep its connection strings? Who can see them?
- Does your Angular app have one build per environment, or one build for all? What would it take to change?
- Did a wrong setting ever reach QA or Production? How did you find it, and what did you change after?

## Remember this

- Build once, deploy many. Only settings change between stages.
- ASP.NET Core order: appsettings.json, environment JSON, user secrets, environment variables, command line. Last wins.
- Secrets in Key Vault or no secret at all with a managed identity. Never in Git or in Angular.
- Angular `environment.ts` is build time. Use `config.json` with `provideAppInitializer` for runtime config.
- .NET Framework 4.6.1: transforms plus App Service settings. Config builders need 4.7.1 or later.
