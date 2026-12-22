# web.config, machine.config and config transforms

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A developer tests an app on the dev server. It points to the dev SQL Server database. The same build goes to production, and nobody changes the connection string. Production users now save orders into the dev database.

Another day, someone edits `web.config` on a live server to fix one setting. All logged-in users lose their session. Both problems come from not knowing how .NET Framework configuration works. Interviewers ask about it because every classic ASP.NET app depends on it.

## The idea in plain words

Think of rules in a housing society.

- The **state government** sets rules for every building. That is `machine.config`.
- The **city** adds rules for all societies. That is the root `web.config` next to `machine.config`.
- Your **society** has its own rules. That is your site's `web.config`.
- One **wing** may have extra rules. That is a `web.config` inside a subfolder.

A lower level can add or change a rule unless the higher level locks it. A **config transform** is a printed list of changes for each building, like "in production, change the water timing to 6 AM".

**web.config** is the XML file that holds settings for an ASP.NET app on .NET Framework. **Config transforms** are small XML files, such as `Web.Release.config`, that change `web.config` for each environment when you publish.

## How it works

1. **The chain.** .NET reads `machine.config` first. Then it reads the root `web.config` in the same folder. Then it reads your site's `web.config`, then any `web.config` in subfolders. Each level merges with the one above.
2. **Where machine.config lives.** For 64-bit .NET 4.x, it is in `C:\Windows\Microsoft.NET\Framework64\v4.0.30319\Config\`.
3. **Main sections.**
   - `appSettings`: key-value settings.
   - `connectionStrings`: database connections.
   - `system.web`: ASP.NET settings like `compilation`, `customErrors`, `authentication`, `sessionState` and `httpRuntime`.
   - `system.webServer`: IIS 7 and later settings like modules, handlers, URL rewrite and HTTP errors.
   - `runtime`: assembly binding redirects.
   - `system.serviceModel`: WCF settings.
4. **Reading values.** Code reads settings with `ConfigurationManager.AppSettings` and `ConfigurationManager.ConnectionStrings`.
5. **Restart on change.** When you save `web.config`, ASP.NET restarts the app domain. An **app domain** is the isolated space inside the worker process where your app runs. In-process session data and cache are lost.
6. **Transforms.** At publish time, MSBuild applies `Web.Release.config` (or another build configuration) to `web.config`. Pressing F5 in Visual Studio does not run the transform.
7. **Locking.** A `<location allowOverride="false">` block in a parent file stops child files from changing a section.

```mermaid
flowchart TD
    M[machine.config] --> R[Root web.config]
    R --> S[Site web.config]
    S --> F[Subfolder web.config]
    S -.->|publish with Release| T[Web.Release.config transform]
    T --> P[Final web.config on the server]
```

## Code you would write at work

A short `web.config` for an MVC 5 app on .NET Framework 4.6.1:

```xml
<configuration>
  <appSettings>
    <add key="PaymentApiUrl" value="https://dev-pay.example.in/api" />
  </appSettings>
  <connectionStrings>
    <add name="Default" providerName="System.Data.SqlClient"
         connectionString="Server=DEV-SQL01;Database=Orders;Integrated Security=True" />
  </connectionStrings>
  <system.web>
    <compilation debug="true" targetFramework="4.6.1" />
    <httpRuntime targetFramework="4.6.1" />
    <customErrors mode="Off" />
  </system.web>
</configuration>
```

`Web.Release.config` changes only what differs in production:

```xml
<configuration xmlns:xdt="http://schemas.microsoft.com/XML-Document-Transform">
  <appSettings>
    <!-- Find the add element whose key matches, then change its value -->
    <add key="PaymentApiUrl" value="https://pay.example.in/api"
         xdt:Transform="SetAttributes" xdt:Locator="Match(key)" />
  </appSettings>
  <connectionStrings>
    <add name="Default" connectionString="__PROD_DB_CONNECTION__"
         xdt:Transform="SetAttributes" xdt:Locator="Match(name)" />
  </connectionStrings>
  <system.web>
    <compilation xdt:Transform="RemoveAttributes(debug)" />  <!-- never run debug in prod -->
    <customErrors mode="RemoteOnly" xdt:Transform="Replace" />
  </system.web>
</configuration>
```

The token `__PROD_DB_CONNECTION__` is replaced in the Azure DevOps release, so no secret sits in Git. Reading the values in C#:

```csharp
using System.Configuration; // add a reference to System.Configuration

var apiUrl = ConfigurationManager.AppSettings["PaymentApiUrl"];
var connStr = ConfigurationManager.ConnectionStrings["Default"].ConnectionString;
// Read once at startup and keep in a settings class; do not scatter these calls.
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 2.0 to 4.6.x | XML `web.config` and `app.config`. Transforms at publish through Web Publishing in Visual Studio and MSBuild. | "We used Web.Debug and Web.Release transforms, and tokens for secrets." |
| .NET Framework 4.7.1 to 4.8 | **Configuration builders** were added. They can fill `appSettings` and `connectionStrings` from environment variables or Azure Key Vault at run time. | "On 4.7.1 and later, config builders can pull secrets from Key Vault without changing code." |
| Azure App Service, any .NET Framework version | App settings and connection strings set in the portal override the same keys in `web.config` at run time. | "On App Service we kept secrets in the portal or Key Vault, not in web.config." |
| ASP.NET Core 1.0 to .NET 10 and later | `appsettings.json`, `appsettings.{Environment}.json`, environment variables, user secrets and the options pattern. `web.config` remains only to tell IIS how to start the app through the ASP.NET Core Module. | "In Core, environment-specific JSON files and environment variables replace transforms." |

## Interview questions

### Q1. What is the difference between web.config and machine.config?

**Say this first:** `machine.config` holds settings for every .NET app on the server. `web.config` holds settings for one web app or one folder. Settings in `web.config` override `machine.config` unless the section is locked.

<details>
<summary>Deeper answer</summary>

There is one `machine.config` per .NET version and bitness, so 32-bit and 64-bit each have their own. Next to it sits a root `web.config` with defaults for all ASP.NET apps. Your app can have many `web.config` files, one per folder. A folder's file applies to that folder and below. You rarely edit `machine.config`, because a mistake breaks every app on the server.

</details>

**Follow-ups:**
- Can one app have more than one web.config?
- What does `allowOverride="false"` do?

**Avoid saying:** "machine.config is for desktop apps and web.config is for web apps." Both apply to web apps.

### Q2. What happens when you change web.config on a live server?

**Say this first:** ASP.NET detects the change and restarts the app domain. In-process session, cache and static data are lost. Users may see a slow first request while the app starts again.

<details>
<summary>Deeper answer</summary>

This is why you avoid editing `web.config` on live servers in working hours. If a setting changes often, keep it in a database table instead. Out-of-process session state, like SQL Server session state, survives the restart.

</details>

**Follow-ups:**
- How does SQL Server session state help here?
- What else restarts the app domain? (changes in the `bin` folder, too many file changes, app pool recycle)

**Avoid saying:** "Nothing happens until IIS is restarted." The app restarts at once.

### Q3. What are config transforms, and when do they run?

**Say this first:** Transforms are XML files like `Web.Release.config` that change `web.config` for one build configuration. They run when you publish or package the app, not when you press F5. They use `xdt:Transform` and `xdt:Locator` attributes.

<details>
<summary>Deeper answer</summary>

Common transforms:

- `SetAttributes`: change attributes on the matched element.
- `Replace`: replace the whole element.
- `Insert`: add a new element.
- `Remove` and `RemoveAttributes(name)`: delete an element or an attribute.

`xdt:Locator="Match(name)"` picks the element whose `name` matches. For `app.config` in console apps or Windows services, Visual Studio needs the SlowCheetah extension. You can also use a File Transform task in Azure DevOps.

</details>

**Follow-ups:**
- How do you transform for many environments, like QA, UAT and production?
- Why is it risky to build once per environment?

**Avoid saying:** "Transforms run every time the app starts." They run once, at publish.

### Q4. How do you keep secrets out of web.config?

**Say this first:** I never commit real passwords to Git. I keep placeholders in the file and replace them in the Azure DevOps release from secret variables or Azure Key Vault. On Azure App Service, I set them as app settings, which override `web.config`.

<details>
<summary>Deeper answer</summary>

Options from simple to strong:

1. **Integrated Security.** Use Windows authentication to SQL Server with the app pool identity. Then there is no password at all.
2. **Token replacement in the pipeline.** Variable groups in Azure DevOps, linked to Key Vault.
3. **Encrypt the section.** `aspnet_regiis -pef "connectionStrings" "C:\inetpub\MySite"` encrypts it on that server. The app reads it as normal.
4. **Configuration builders** (4.7.1 and later). They read from Key Vault at run time.
5. **Managed identity** on Azure. The app gets a token for Azure SQL with no password.

</details>

**Follow-ups:**
- What is a managed identity?
- Who can read an encrypted section? (only accounts allowed to use the key on that server; for a web farm, you export the RSA key to each server)

**Avoid saying:** "web.config is safe because IIS does not serve it." IIS blocks downloads of it. But the secret still sits in Git and on disk.

### Q5. What is a binding redirect?

**Say this first:** A binding redirect tells .NET Framework to load one version of an assembly when code asks for another. It lives in the `runtime` section of `web.config`. It fixes "could not load file or assembly" errors after a NuGet update.

<details>
<summary>Deeper answer</summary>

```xml
<runtime>
  <assemblyBinding xmlns="urn:schemas-microsoft-com:asm.v1">
    <dependentAssembly>
      <assemblyIdentity name="Newtonsoft.Json" publicKeyToken="30ad4fe6b2a6aeed" culture="neutral" />
      <bindingRedirect oldVersion="0.0.0.0-13.0.0.0" newVersion="13.0.0.0" />
    </dependentAssembly>
  </assemblyBinding>
</runtime>
```

Two libraries may need different versions of `Newtonsoft.Json`. Only one version can sit in `bin`. The redirect sends both to that version. NuGet and Visual Studio often add redirects for you. Modern .NET does not use binding redirects in the same way.

</details>

**Follow-ups:**
- What is the GAC?
- Why does modern .NET not need binding redirects?

**Avoid saying:** "Binding redirects download the right version." They only redirect the load.

### Q6. What is the difference between system.web and system.webServer?

**Say this first:** `system.web` holds ASP.NET settings. `system.webServer` holds IIS 7 and later settings. In Integrated pipeline mode, modules and handlers go in `system.webServer`.

<details>
<summary>Deeper answer</summary>

In Classic mode, IIS reads modules from `system.web/httpModules`. In Integrated mode, it reads `system.webServer/modules`. Settings like `customErrors` are for ASP.NET errors. `httpErrors` in `system.webServer` is for IIS errors, like a 404 for a static file. Many teams set both. URL Rewrite rules also live in `system.webServer`.

</details>

**Follow-ups:**
- What is the difference between Classic and Integrated pipeline?
- Why might a custom 404 page work for MVC routes but not for missing `.jpg` files?

**Avoid saying:** "They are the same; both are read." They serve different parts of the stack.

### Q7. How does configuration work in ASP.NET Core instead?

**Say this first:** ASP.NET Core reads settings from many providers, in order. First `appsettings.json`, then `appsettings.{Environment}.json`, then user secrets in Development. Then environment variables, then command-line arguments. The last one wins. You bind sections to classes with the options pattern.

<details>
<summary>Deeper answer</summary>

The environment comes from the `ASPNETCORE_ENVIRONMENT` variable. There is no transform step. You deploy the same build everywhere and change only environment variables or Key Vault values. On IIS, a small `web.config` is still generated. It tells IIS to start the app with the ASP.NET Core Module.

</details>

**Follow-ups:**
- What is `IOptions<T>` vs `IOptionsSnapshot<T>`?
- How do you load Azure Key Vault into configuration?

**Avoid saying:** "ASP.NET Core has no web.config at all." IIS hosting still uses one.

## Mistakes in real projects

1. **`debug="true"` in production.** Pages run slower and bundling is off. Fix: remove it with the Release transform.
2. **Real passwords in Git.** Anyone with repo access sees production credentials. Fix: tokens, Key Vault or Integrated Security.
3. **Building separately for each environment.** The production build is not the build you tested. Fix: build once, then transform or replace tokens at deploy time.
4. **Editing web.config live in working hours.** Every user loses session data. Fix: change it through the pipeline, at a planned time.
5. **Missing binding redirects after a NuGet update.** The app fails with "could not load file or assembly". Fix: add the right redirect, or reinstall packages so Visual Studio adds them.

## Compare with

| | web.config (.NET Framework) | appsettings.json (ASP.NET Core) |
| --- | --- | --- |
| Format | XML | JSON |
| Per environment | Transform files at publish | `appsettings.{Environment}.json` at run time |
| Change at run time | Restarts the app domain | Can reload without restart (`reloadOnChange`) |
| Secrets | Tokens, encryption, config builders | User secrets, environment variables, Key Vault |
| Read in code | `ConfigurationManager` | `IConfiguration` and `IOptions<T>` |

## Where I used this

- How many environments did your project have, and how did each get its connection string?
- Did you use transforms, token replacement in Azure DevOps or both?
- Did you ever break production with a config mistake? What did you change afterwards?
- Did you fix a "could not load file or assembly" error with a binding redirect?

## Remember this

- Order: `machine.config`, root `web.config`, site `web.config`, folder `web.config`.
- Saving `web.config` restarts the app domain and loses in-process session.
- Transforms (`xdt:Transform`, `xdt:Locator`) run at publish, not at F5.
- Keep secrets out of Git: tokens, Key Vault, Integrated Security or App Service settings.
- ASP.NET Core uses `appsettings.{Environment}.json`, environment variables and options instead.
