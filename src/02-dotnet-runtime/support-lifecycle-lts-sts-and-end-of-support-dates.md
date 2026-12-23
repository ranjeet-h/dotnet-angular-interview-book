# Support lifecycle: LTS, STS and end-of-support dates

> Type: A · Level: Basic · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A security team scans your servers and flags an app on ".NET 6, out of support". Your manager asks, "Why are we on an old version, and what should we move to?" You need a clear answer with dates.

Every .NET version has an end date. After that day, Microsoft stops sending security fixes. The app still runs, but each new security hole stays open. Interviewers ask about LTS and STS to see if you can choose a version for a new project and plan upgrades for old ones. Leads get this question often.

## The idea in plain words

Think of a mobile phone. The company sends software updates for a fixed number of years. After that, the phone still works, but it gets no new security patches. Some phone models get longer support than others.

- The phone model is a **.NET version**, like .NET 8 or .NET 10.
- The models with longer support are **LTS** (Long Term Support) releases.
- The models with shorter support are **STS** (Standard Term Support) releases.
- The monthly software update is the **patch**, also called a servicing update.
- The day updates stop is the **end of support**.

In one line: LTS versions get 3 years of free patches, and STS versions get 24 months. You must install each monthly patch to stay supported.

## How it works

**Modern .NET (.NET 5 and later):**

1. **A new major version comes every November.** .NET 8 came in November 2023, .NET 9 in November 2024, .NET 10 in November 2025, and .NET 11 in November 2026.
2. **Even numbers are LTS.** .NET 6, 8 and 10 are LTS. They get 3 years of support.
3. **Odd numbers are STS.** .NET 5, 7, 9 and 11 are STS. They used to get 18 months. In 2025 Microsoft raised STS support to 24 months, starting with .NET 9.
4. **Patches come every month,** usually on Patch Tuesday, the second Tuesday of the month. They have security and bug fixes.
5. **You must be on the latest patch.** "Supported" means "the newest patch of a supported version". `8.0.1` is not supported once `8.0.x` with a higher number is out.
6. **ASP.NET Core and EF Core follow the .NET version** they ship with. ASP.NET Core 10 has the same dates as .NET 10.

**.NET Framework:**

1. .NET Framework 4.x is a **component of Windows**. Its support depends on the Windows version it runs on.
2. 4.8.1 is the last version. There will be no 4.9.
3. Microsoft retires old 4.x versions from time to time. **4.5.2, 4.6 and 4.6.1 lost support on 26 April 2022.**
4. **4.6.2 support ends on 12 January 2027.** Do not plan to stay on it.

```mermaid
gantt
    dateFormat YYYY-MM
    axisFormat %Y
    title Modern .NET support windows
    section LTS (3 years)
    .NET 6   :2021-11, 2024-11
    .NET 8   :2023-11, 2026-11
    .NET 10  :2025-11, 2028-11
    section STS
    .NET 7 (18 months)  :2022-11, 2024-05
    .NET 9 (24 months)  :2024-11, 2026-11
    .NET 11 (24 months) :2026-11, 2028-11
```

**Release and end-of-support dates:**

| Version | Released | Type | End of support |
| --- | --- | --- | --- |
| .NET Core 2.1 | May 2018 | LTS | 21 August 2021 |
| .NET Core 3.1 | December 2019 | LTS | 13 December 2022 |
| .NET 5 | November 2020 | STS (then called "Current") | 10 May 2022 |
| .NET 6 | November 2021 | LTS | 12 November 2024 |
| .NET 7 | November 2022 | STS | 14 May 2024 |
| .NET 8 | November 2023 | LTS | 10 November 2026 |
| .NET 9 | November 2024 | STS | 10 November 2026 (moved from May 2026 by the 24-month change) |
| .NET 10 | November 2025 | LTS | November 2028 |
| .NET 11 | November 2026 | STS | About November 2028; check the official page |
| .NET Framework 4.5.2, 4.6, 4.6.1 | 2014 to 2015 | Windows component | 26 April 2022 |
| .NET Framework 4.6.2 | 2016 | Windows component | 12 January 2027 |
| .NET Framework 4.7 to 4.8.1 | 2017 to 2022 | Windows component | Follows Windows; check the official page |

So, as of late 2026, the supported modern versions are **.NET 10 (LTS)** and **.NET 11 (STS)**. Dates can change, so always check Microsoft's ".NET and .NET Core Support Policy" page before you plan.

## Code you would write at work

See which SDKs and runtimes a machine or build agent has:

```bash
dotnet --list-sdks       # for example: 10.0.101 [C:\Program Files\dotnet\sdk]
dotnet --list-runtimes   # for example: Microsoft.AspNetCore.App 10.0.1 [...]
dotnet --info            # everything, including the OS and the SDK in use
```

Pin the SDK for the whole repo, so every developer and the pipeline build the same way. Put `global.json` at the repo root:

```json
{
  "sdk": {
    "version": "10.0.100",
    "rollForward": "latestFeature"
  }
}
```

`latestFeature` means "use 10.0.100 or any newer 10.0 SDK patch or feature band". So builds pick up security patches but do not jump to .NET 11.

Install the right SDK in an Azure DevOps pipeline:

```yaml
steps:
- task: UseDotNet@2
  inputs:
    useGlobalJson: true          # read the version from global.json
- script: dotnet build -c Release
- script: dotnet list package --vulnerable --include-transitive   # also check packages
```

In Docker, use the major tag and rebuild often. The `10.0` tag moves to each new monthly patch:

```dockerfile
# The 10.0 tag always points to the newest 10.0.x patch; rebuild the image monthly
FROM mcr.microsoft.com/dotnet/aspnet:10.0
WORKDIR /app
COPY ./publish .
ENTRYPOINT ["dotnet", "MyApi.dll"]
```

For .NET Framework, the installed version is in the Windows registry. Read the `Release` value under `HKLM\SOFTWARE\Microsoft\NET Framework Setup\NDP\v4\Full`, and compare it with Microsoft's table on the page "How to determine which .NET Framework versions are installed".

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | Part of Windows. Patched through Windows Update. 4.8 and 4.8.1 are the safe targets. 4.5.2 to 4.6.1 ended 26 April 2022. 4.6.2 ends 12 January 2027. | "Our app targets 4.6.1, which has been out of support since April 2022. Moving to 4.8 is a small, low-risk step." |
| .NET Core 1.0 to 3.1 | LTS and "Current" releases. Not on a fixed yearly plan yet. All are out of support. | "All .NET Core versions are past end of support. 3.1 ended in December 2022." |
| .NET 5 to .NET 8 | Yearly November releases. LTS = 3 years. STS = 18 months. | "We moved from .NET 6 to .NET 8, from one LTS to the next." |
| .NET 9 and later | STS raised to 24 months. So an STS and the LTS before it now end on the same day. | ".NET 8 and .NET 9 both ended on 10 November 2026. Today we target .NET 10." |
| Azure Functions | The in-process model for .NET ends on 10 November 2026. The isolated worker model is the way forward. | "We moved our Functions to the isolated worker model before the in-process end date." |

For the front end, Angular changed its cycle with version 22 in June 2026. It now ships one major version a year. Each gets 24 months: 12 months active, then 12 months of LTS with critical fixes. Older majors came every 6 months and had 18 months.

## Interview questions

### Q1. What is the difference between LTS and STS?

**Say this first:** LTS means Long Term Support: 3 years of free patches. STS means Standard Term Support: now 24 months. LTS versions come in even years, like .NET 8 and .NET 10, and STS in odd ones, like .NET 9 and .NET 11.

<details>
<summary>Deeper answer</summary>

Both get the same quality and the same monthly patches. The only difference is how long they are supported. STS used to be 18 months. Microsoft changed it to 24 months starting with .NET 9. Now an STS version ends on the same day as the LTS version before it. For example, .NET 8 and .NET 9 both ended on 10 November 2026. STS versions bring new features one year earlier, so some teams use them for new services and upgrade every year.

</details>

**Follow-ups:**
- Is STS less stable than LTS? (No. Same quality, shorter support.)
- What was "Current" in .NET Core? (The old name for STS.)

**Avoid saying:** "STS is a preview or beta." STS releases are full production releases.

### Q2. Which .NET version would you choose for a new project today?

**Say this first:** .NET 10, because it is the current LTS and is supported until November 2028. It gives the team three years of patches with no forced upgrade. I would choose .NET 11 only if we need one of its new features and we are happy to upgrade within two years.

<details>
<summary>Deeper answer</summary>

Things to check before you decide:

- **Hosting:** does Azure App Service, Azure Functions or your container base image support it? New versions usually arrive on Azure quickly, but check.
- **Libraries:** do your key NuGet packages support it?
- **Team plan:** an LTS-to-LTS upgrade every two years is a common plan. It fits budgets and release cycles.
- **Company policy:** some companies allow only LTS in production.

</details>

**Follow-ups:**
- How long would you wait before using a new LTS in production? (Many teams wait for the first one or two patches.)
- Would you start on .NET Framework today? (No, only to maintain existing apps.)

**Avoid saying:** "Always the latest version." Give the support reason, not only "it's new".

### Q3. What happens when a .NET version reaches end of support?

**Say this first:** The app keeps running, but Microsoft stops releasing security fixes and technical help for it. Any new security hole stays open. Security scans and audits will flag it, so it becomes a risk and a compliance problem.

<details>
<summary>Deeper answer</summary>

Other effects:

- Azure services slowly drop old runtimes. They may disappear from App Service and Functions settings, so new deployments get harder.
- New NuGet package versions stop supporting the old target.
- Docker base images for that version stop getting updates.
- Paid support from Microsoft ends too.

For a .NET Framework app on 4.6.1, the fix is a move to 4.8 or 4.8.1. That is usually a target change plus a full test run.

</details>

**Follow-ups:**
- How do you convince the business to pay for an upgrade? (Show the security risk, the end date, and a small, planned effort.)
- What if you cannot upgrade before the end date? (Plan earlier next time. Some third-party companies sell extra support for old versions.)

**Avoid saying:** "The app stops working on the end date." It keeps running; it just stops getting fixes.

### Q4. How do you keep a .NET app supported between major versions?

**Say this first:** Install the monthly patch. For apps on Azure App Service, the platform patches the runtime. For containers, we rebuild the image every month so it picks up the newest patch. In the pipeline, we pin the major SDK with `global.json` and let it roll forward to new patches.

<details>
<summary>Deeper answer</summary>

A simple routine:

1. A scheduled Azure DevOps pipeline rebuilds and tests each service every month, after Patch Tuesday.
2. It checks packages with `dotnet list package --vulnerable`.
3. Images use tags like `aspnet:10.0`, which move to each new patch.
4. Self-contained apps carry their own runtime, so they must be rebuilt to get patches. Framework-dependent apps use the runtime on the machine.

</details>

**Follow-ups:**
- What is the difference between self-contained and framework-dependent deployment?
- What does `rollForward` in `global.json` do?

**Avoid saying:** "We stay on 10.0.0 until the next major." Only the latest patch is supported.

### Q5. Is .NET Framework 4.6.1 still supported?

**Say this first:** No. Support for 4.5.2, 4.6 and 4.6.1 ended on 26 April 2022. I would move to 4.8 or 4.8.1, which are supported as part of Windows. I would not stop at 4.6.2, because it ends on 12 January 2027.

<details>
<summary>Deeper answer</summary>

Microsoft retired those versions partly because they used SHA-1 signed parts, and SHA-1 is no longer trusted. Moving 4.6.1 to 4.8:

1. Install the 4.8 developer pack on dev machines and build agents.
2. Change the target framework in each project.
3. Re-run NuGet restore, and update packages that offer better builds for 4.7.2 or later.
4. Check binding redirects, then run all tests.
5. Make sure the servers have 4.8 installed. Recent Windows Server versions include it.

This also makes `netstandard2.0` libraries work better, because 4.6.1 had many problems with them.

</details>

**Follow-ups:**
- What is the long-term plan after 4.8? (Move to .NET 10 step by step.)
- Will there be a .NET Framework 4.9? (No. 4.8.1 is the last version.)

**Avoid saying:** "All .NET Framework versions are out of support." 4.8 and 4.8.1 are still supported.

### Q6. How would you plan .NET upgrades for a team with many services?

**Say this first:** I would keep a list of every service with its .NET version and end date. We move from one LTS to the next every two years, starting a few months before the old one ends. Shared libraries move first, then services, with tests and a staging slot for each.

<details>
<summary>Deeper answer</summary>

- **Inventory:** service, .NET version, hosting (App Service, AKS, VM), owner, end date.
- **Order:** shared NuGet libraries first. Multi-target them, like `net8.0;net10.0`, so services can move one by one.
- **Tools:** the GitHub Copilot upgrade agent for big jumps (it replaces the deprecated .NET Upgrade Assistant). Analyzers catch breaking changes.
- **Safety:** deploy to an Azure App Service staging slot, run smoke tests, then swap.
- **Rule:** no service runs a version past its end date.

</details>

**Follow-ups:**
- How do you handle a library used by both .NET Framework and .NET 10 apps? (Target `netstandard2.0`, or multi-target `net48;net10.0`.)
- What breaking changes did you hit in an upgrade?

**Avoid saying:** "We upgrade only when something breaks." That leaves you out of support for months.

### Q7. How do Angular versions and support work, compared to .NET?

**Say this first:** From version 22, Angular ships one major version a year. Each gets 12 months of active support, then 12 months of LTS. Before version 22, majors came every 6 months with 18 months of support. A .NET LTS lasts 36 months, so Angular apps still upgrade more often.

<details>
<summary>Deeper answer</summary>

For a full stack team, this means two upgrade cycles: Angular about once a year, and .NET every one or two years. In late 2026, Angular 22 is active and Angular 21 is in LTS. `ng update` helps move one major version at a time, for example from 19 to 20, then 20 to 21. Skipping many versions at once is harder, so small regular steps are cheaper. AngularJS (1.x) is a different, older framework. Its long-term support ended at the end of December 2021.

</details>

**Follow-ups:**
- How do you upgrade Angular across several major versions?
- How do you keep the .NET API and the Angular app in step during upgrades?

**Avoid saying:** "Angular and .NET use the same support policy." They have different cycles.

### Q8. What is the difference between framework-dependent and self-contained deployment?

**Say this first:** A framework-dependent app uses the .NET runtime already installed on the machine. A self-contained app ships the runtime inside its own folder. The first is small and gets runtime patches from the machine. The second needs no install, but I must rebuild it to patch it.

<details>
<summary>Deeper answer</summary>

| | Framework-dependent | Self-contained |
| --- | --- | --- |
| Runtime | Installed on the server | Shipped with the app |
| Size | Small | Much bigger |
| Patching | Patch the server's runtime | Rebuild and redeploy |
| Build target | Any OS with the runtime | One OS and CPU, such as `win-x64` |

```bash
dotnet publish -c Release -r win-x64 --self-contained true
```

On Azure App Service, framework-dependent is the usual choice. Self-contained helps when the server cannot have the version you need.

</details>

**Follow-ups:**
- What is a single-file publish? (The app is packed into one file.)
- Which one does Native AOT use? (It is always self-contained.)

**Avoid saying:** "Self-contained apps never need patching." They carry their own runtime, so you patch them by rebuilding.

## Mistakes in real projects

1. **Not tracking end dates.** A security scan finds apps on .NET 6 or 4.6.1 long after support ended. Fix: keep a version inventory and review it every quarter.
2. **Choosing STS for a long-lived app with no upgrade plan.** Fix: choose LTS, or plan the yearly STS upgrade from day one.
3. **Building self-contained apps once and never again.** They carry an old runtime with known holes. Fix: rebuild and redeploy every month.
4. **Different SDKs on dev machines and build agents.** Builds behave differently. Fix: pin the SDK with `global.json` and use `UseDotNet@2` with `useGlobalJson`.
5. **Upgrading .NET but not NuGet packages.** Old packages bring their own holes. Fix: run `dotnet list package --vulnerable --include-transitive` in the pipeline.

## Compare with

| | LTS | STS |
| --- | --- | --- |
| Which versions | Even: .NET 6, 8, 10 | Odd: .NET 5, 7, 9, 11 |
| Support length | 3 years | 24 months (18 months before .NET 9) |
| Patches | Monthly | Monthly |
| Quality | Production-ready | Production-ready |
| Good for | Long-lived business apps | Teams that upgrade every year and want new features sooner |

## Where I used this

- Which .NET version runs your main app, and when does its support end?
- Have you led or helped with a version upgrade? What broke, and how long did it take?
- How does your team patch the .NET runtime: Windows Update, App Service, or image rebuilds?
- If your manager asked for a 2-year upgrade plan tomorrow, what would be on it?

## Remember this

- New .NET every November; even = LTS (3 years), odd = STS (24 months from .NET 9).
- Only the latest monthly patch of a version counts as supported.
- .NET 8 and .NET 9 ended on 10 November 2026; .NET 10 (LTS) runs to November 2028.
- .NET Framework 4.5.2, 4.6 and 4.6.1 ended on 26 April 2022; 4.8 and 4.8.1 are supported with Windows.
- .NET Framework 4.6.2 ends on 12 January 2027, so target 4.8 or later.
- Angular from v22: one major a year, supported for 24 months.
