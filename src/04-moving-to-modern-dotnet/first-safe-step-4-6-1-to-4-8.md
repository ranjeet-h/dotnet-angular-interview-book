# First safe step: 4.6.1 to 4.8

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Your app is on .NET Framework 4.6.1, which lost support in April 2022. The team agrees to move to .NET 10 one day. But that is months of work, and the security issue is open today.

There is a much smaller step that fixes the support problem in days or weeks. You move the app to .NET Framework 4.8. Interviewers ask about this step to check if you know how to lower risk first, before a big change.

## The idea in plain words

Think of a housing society that replaces the old lift with a new one. Every flat in the building uses the same lift. So the day the new lift starts, every family rides it, whether they asked for it or not. A few families also change their own habits to use its new buttons.

- The building is one **Windows server**.
- The lift is the **.NET Framework 4.x runtime**. All 4.x apps on the server share it.
- Replacing the lift is **installing 4.8** on the server.
- A family learning the new buttons is **retargeting** one project to 4.8.

**Moving to 4.8** means two things. You install the 4.8 runtime on every server. Then you change each project to target 4.8, and test it.

## How it works

First, learn two words.

- **In-place update:** .NET Framework 4.5 to 4.8.1 all share one runtime. Installing 4.8 replaces the older 4.x runtime on that machine. Every 4.x app on the server now runs on 4.8.
- **Retarget:** change the target framework of a project from 4.6.1 to 4.8. This turns on the newer behaviour of 4.8 for that app.

Microsoft lists two kinds of changes for this move:

- **Runtime changes** affect every app as soon as 4.8 is installed, even apps that still target 4.6.1.
- **Retargeting changes** affect an app only after you retarget it.

The steps:

1. **Check the servers.** Find which Windows versions you run. 4.8 installs on Windows Server 2012 R2 and later. Azure App Service on Windows supports 4.8 too.
2. **Check what is installed.** Read the `Release` value in the registry. A value of 528040 or more means 4.8 or later.
3. **Install the 4.8 Developer Pack** on developer machines. A **developer pack** holds the reference files that Visual Studio needs to build for 4.8.
4. **Retarget all projects in one branch.** A 4.6.1 project cannot reference a project that targets 4.8. So change them all together.
5. **Update web.config.** Set `targetFramework="4.8"` on both `<compilation>` and `<httpRuntime>`.
6. **Reinstall NuGet packages.** With `packages.config`, each package was installed for `net461`. Reinstall them, so NuGet picks the files built for 4.8 where they exist.
7. **Review binding redirects.** A **binding redirect** is a line in `web.config` that tells .NET to load one version of a DLL instead of another. Remove the ones you no longer need, and fix the ones that break.
8. **Remove old workarounds.** Many 4.6.1 apps force TLS 1.2 in code. On 4.7 and later, the app can use the operating system's TLS settings.
9. **Test, then deploy.** Run all tests. Deploy to a staging server or an Azure deployment slot first. Then install 4.8 on production servers.

```mermaid
flowchart LR
    A[Check servers and Windows versions] --> B[Install 4.8 on dev machines and build agents]
    B --> C[Retarget all projects to 4.8]
    C --> D[Update web.config and reinstall packages]
    D --> E[Test on staging or a slot]
    E --> F[Install 4.8 on production and deploy]
```

## Code you would write at work

Change the target framework in each old-style `.csproj` file (.NET Framework project format):

```xml
<!-- Before -->
<TargetFrameworkVersion>v4.6.1</TargetFrameworkVersion>
<!-- After. Visual Studio does the same from Project Properties > Application. -->
<TargetFrameworkVersion>v4.8</TargetFrameworkVersion>
```

Update `web.config`. The `httpRuntime` value is the one that turns on new ASP.NET behaviour:

```xml
<system.web>
  <!-- compilation: which framework the Razor views and App_Code build against -->
  <compilation debug="false" targetFramework="4.8" />
  <!-- httpRuntime: which behaviour ASP.NET uses at run time. Easy to forget. -->
  <httpRuntime targetFramework="4.8" />
</system.web>
```

Reinstall packages in the Visual Studio Package Manager Console, so each package uses its 4.8 files:

```powershell
# One project at a time is easier to review in the Git diff
Update-Package -Reinstall -ProjectName Billing.Web
Update-Package -Reinstall -ProjectName Billing.Core
```

Remove forced TLS code after testing. This is common in old 4.6.1 apps:

```csharp
// Old workaround in Global.asax. On 4.7 and later, delete it and let Windows choose the TLS version.
// Keeping it blocks TLS 1.3 where Windows supports it.
ServicePointManager.SecurityProtocol = SecurityProtocolType.Tls12;
```

Check a server before you deploy (PowerShell):

```powershell
$release = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\NET Framework Setup\NDP\v4\Full').Release
if ($release -ge 528040) { "4.8 or later is installed ($release)" } else { "Older than 4.8 ($release)" }
```

Build it in Azure DevOps. Microsoft-hosted Windows agents already have Visual Studio and the 4.8 targeting pack:

```yaml
pool:
  vmImage: 'windows-latest'
steps:
- task: NuGetToolInstaller@1
- task: NuGetCommand@2
  inputs:
    restoreSolution: '**/*.sln'
- task: VSBuild@1
  inputs:
    solution: '**/*.sln'
    configuration: 'Release'
- task: VSTest@2
  inputs:
    testAssemblyVer2: |
      **\*Tests.dll
      !**\obj\**
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.6.1 | Released 2015. Out of support since 26 April 2022. .NET Standard 2.0 libraries often cause missing-DLL errors here. | "We were on 4.6.1, so we had no security fixes and many binding redirect problems." |
| .NET Framework 4.6.2 to 4.7.1 | Still supported, but no reason to stop here. | "If we move at all, we go straight to 4.8. It costs the same effort." |
| .NET Framework 4.7.2 | Much better support for .NET Standard 2.0 libraries. Microsoft recommends at least this version for them. | "4.7.2 is the lowest version I would accept for using .NET Standard libraries." |
| .NET Framework 4.8 | Released April 2019. Runs on Windows Server 2012 R2 and later and on Windows App Service. | "4.8 is the safe target for most servers today." |
| .NET Framework 4.8.1 | Released August 2022. The last version. Adds native Arm64 support. Installs only on newer Windows, such as Windows 11 and Windows Server 2022. | "We chose 4.8 because our servers ran Windows Server 2019. 4.8.1 needs newer Windows. Check the system requirements for your servers." |
| Modern .NET (.NET 10 and later) | A different runtime, installed side by side. Not an in-place update. | "4.8 is a safe stop, not the end. The next step is modern .NET." |

## Interview questions

### Q1. Why move to 4.8 first, instead of going straight to .NET 10?

**Say this first:** Because 4.8 fixes the support problem fast and with low risk. The code stays almost the same, so it takes days or weeks, not months. It also makes the later move to .NET 10 easier.

<details>
<summary>Deeper answer</summary>

Going to .NET 10 means new hosting, new configuration, new middleware and often a new data layer. That is a project of months. Moving to 4.8 is mostly a target change and testing.

4.8 also helps the later move:

- It uses .NET Standard 2.0 libraries without the missing-DLL problems of 4.6.1.
- You can start moving shared code into libraries that work on both 4.8 and .NET 10.
- Tools like the .NET Upgrade Assistant work better from a clean 4.8 base.

So the order is: 4.8 now, then shared libraries, then the web app.

</details>

**Follow-ups:**
- How long did the 4.8 move take in your project?
- What broke after you moved?

**Avoid saying:** "4.8 is the final goal." It is supported, but it gets no new features.

### Q2. What is an in-place update in .NET Framework?

**Say this first:** .NET Framework 4.5 to 4.8.1 all share one runtime on a machine. Installing a newer 4.x replaces the older one. So every 4.x app on that server starts running on the new version at once.

<details>
<summary>Deeper answer</summary>

This is very different from modern .NET, where .NET 8 and .NET 10 can sit side by side.

It matters for deployment. If your server hosts five apps on 4.6.1 and you install 4.8 for one of them, all five now run on 4.8. Most apps keep working, because .NET keeps old behaviour for apps that still target 4.6.1. But **runtime changes** still apply to them. So you test all apps on that server, not only the one you changed.

On Azure App Service, you pick the .NET Framework version in the app settings. The platform manages the runtime for you.

</details>

**Follow-ups:**
- Can you run 4.6.1 and 4.8 side by side on one server? (No, only one 4.x runtime exists per machine.)
- Can .NET 3.5 and 4.8 run side by side? (Yes, they use different runtimes: CLR 2 and CLR 4.)

**Avoid saying:** "Each app gets its own copy of .NET Framework." That is true for modern .NET, not for .NET Framework.

### Q3. What steps do you follow to move an MVC 5 app from 4.6.1 to 4.8?

**Say this first:** I install the 4.8 developer pack, retarget all projects in one branch, and update `targetFramework` in `web.config`. Then I reinstall NuGet packages and fix binding redirects. Then I test on staging and deploy.

<details>
<summary>Deeper answer</summary>

1. Check every server's Windows version, and the build agents.
2. Install the 4.8 Developer Pack on developer machines.
3. Change `TargetFrameworkVersion` to `v4.8` in every project.
4. Set `targetFramework="4.8"` on `<compilation>` and `<httpRuntime>` in `web.config`.
5. Run `Update-Package -Reinstall` for each project.
6. Review binding redirects in `web.config`.
7. Remove old workarounds, such as forced TLS 1.2.
8. Run unit tests and a full manual test of key flows.
9. Deploy to a staging slot, then install 4.8 on production servers or switch the App Service setting.

</details>

**Follow-ups:**
- Why reinstall NuGet packages after retargeting?
- How did you test it?

**Avoid saying:** "I only change the csproj." The `web.config` and the packages also need attention.

### Q4. What does `httpRuntime targetFramework` do?

**Say this first:** It tells ASP.NET which framework behaviour to use at run time. If it says 4.8, the app gets the newer, safer 4.8 behaviour. If it is missing, ASP.NET runs in an older compatibility mode, even when the project targets 4.8.

<details>
<summary>Deeper answer</summary>

There are two `targetFramework` settings in `web.config`:

- `<compilation targetFramework="4.8">` tells the build which framework to compile views against.
- `<httpRuntime targetFramework="4.8">` tells ASP.NET which set of behaviours to switch on.

ASP.NET keeps old behaviours, called **quirks**, for apps that do not ask for the new ones. So the `httpRuntime` value decides whether your app gets the new defaults. Many teams forget it, so the app looks upgraded but still behaves like an old one.

</details>

**Follow-ups:**
- What other places in `web.config` change between versions?
- What are app compatibility switches? (`AppContext` switches that turn single behaviours on or off.)

**Avoid saying:** "It is the same as the csproj setting." They are separate, and both matter.

### Q5. What is the difference between runtime changes and retargeting changes?

**Say this first:** Runtime changes affect every app as soon as 4.8 is installed on the machine. Retargeting changes affect an app only when you change its target to 4.8. Microsoft lists both on its application compatibility pages.

<details>
<summary>Deeper answer</summary>

- **Runtime change example:** a bug fix inside the runtime. All apps on the server get it, even apps that still target 4.6.1.
- **Retargeting change example:** a new default, such as letting the operating system choose the TLS version for apps that target 4.7 or later. Only apps that target the newer version get it.

So you test two things. First, all apps on the server after installing 4.8. Second, each app after retargeting it.

</details>

**Follow-ups:**
- Where would you find the list of changes? (Microsoft docs: "Application compatibility in .NET Framework".)
- How can you turn off one new behaviour? (An `AppContext` switch in config.)

**Avoid saying:** "Nothing changes if you keep the old target." Runtime changes still apply.

### Q6. Should you pick 4.8 or 4.8.1?

**Say this first:** It depends on your Windows servers. 4.8.1 is the last version and adds native Arm64 support, but it installs only on newer Windows. 4.8 runs on Windows Server 2012 R2 and later, so it is the usual safe choice.

<details>
<summary>Deeper answer</summary>

For most web apps, 4.8 and 4.8.1 behave almost the same. The gain from 4.8.1 is small for a server app. So the deciding question is: does 4.8.1 install on all our servers? Check the system requirements page for each Windows version. If even one server cannot take 4.8.1, choose 4.8 for all of them, so every environment is the same.

</details>

**Follow-ups:**
- What Windows version are your production servers on?
- Does Azure App Service support 4.8? (Yes, on Windows plans.)

**Avoid saying:** "Always pick the newest one." The newest one may not install on your servers.

### Q7. What happens to NuGet packages when you retarget?

**Say this first:** With `packages.config`, each package remembers the framework it was installed for, like `net461`. After retargeting, NuGet warns that some packages may need to be reinstalled. I run `Update-Package -Reinstall` so each package uses the right files for 4.8.

<details>
<summary>Deeper answer</summary>

Many packages ship different DLLs for different frameworks, in folders like `lib/net461` and `lib/net48`. If you do not reinstall, the project keeps using the old folder. It may still work, but you miss fixes and can get binding redirect errors.

This is also a good time to move from `packages.config` to `PackageReference`. **PackageReference** lists packages inside the `.csproj` and handles dependencies better. Visual Studio has a "Migrate packages.config to PackageReference" option. It is not available for every project type, such as some older ASP.NET web projects, so check the docs.

</details>

**Follow-ups:**
- What is a binding redirect?
- What is the difference between `packages.config` and `PackageReference`?

**Avoid saying:** "NuGet updates packages by itself after retargeting." It only warns you.

### Q8. How do you deploy this change safely?

**Say this first:** I test on a staging server that matches production, or an Azure deployment slot. Then I install 4.8 on production servers one at a time, behind the load balancer. Removing a .NET Framework update is hard, so I keep a server snapshot as my rollback.

<details>
<summary>Deeper answer</summary>

- **On VMs or on-premises servers:** take a snapshot. Remove one server from the load balancer. Install 4.8, which may need a restart. Deploy the app, test, and add it back. Repeat for the next server.
- **On Azure App Service:** change the .NET Framework version setting on a staging slot first. Test there, then swap the slot into production.
- **Other apps on the same server:** test them too, because the in-place update affects them.

</details>

**Follow-ups:**
- What is a deployment slot in Azure App Service?
- How do you roll back if something breaks?

**Avoid saying:** "We install it on all servers at once on Friday evening." That gives no safe way back.

## Mistakes in real projects

1. **Forgetting `httpRuntime targetFramework`.** The app targets 4.8 but behaves like 4.6.1. Fix: update both `targetFramework` values in `web.config`.
2. **Retargeting one library first.** The 4.6.1 web project can no longer reference it, and the build shows warnings. Fix: retarget all projects in the solution together.
3. **Testing only the app you changed.** Another app on the same server breaks after the in-place update. Fix: list all apps on each server and test each one.
4. **Leaving old binding redirects.** A redirect points to a DLL version that no longer ships, so the app fails at startup. Fix: review redirects after reinstalling packages.
5. **Build agent without the targeting pack.** The build passes on a laptop but fails in the pipeline. Fix: use a Microsoft-hosted Windows agent, or install the 4.8 developer pack on self-hosted agents.

## Compare with

| | Move to .NET Framework 4.8 | Move to .NET 10 |
| --- | --- | --- |
| Effort | Days to weeks | Months for a big app |
| Code changes | Few: config, packages, small fixes | Many: hosting, config, middleware, data access |
| Runs on | Windows only | Windows and Linux |
| How it installs | In-place update, shared by all 4.x apps on the server | Side by side, or bundled with the app |
| Future | Security fixes only | New features every year |
| Role | First safe step | The real goal |

## Where I used this

- Which .NET Framework version did your project move from and to? Was it 4.6.1 to 4.8 or 4.8.1?
- What broke after the move? A package, a binding redirect, TLS calls, or something in IIS?
- How many apps shared your servers, and how did you test them all?
- How did your Azure DevOps pipeline change for the new target?

## Remember this

- 4.8 fixes the support problem fast. It is the first step, not the goal.
- .NET Framework 4.x is an in-place update: one runtime per machine, shared by all 4.x apps.
- Update both the csproj target and `httpRuntime targetFramework` in `web.config`.
- Reinstall NuGet packages and review binding redirects after retargeting.
- 4.8 runs on Windows Server 2012 R2 and later; 4.8.1 needs newer Windows.
