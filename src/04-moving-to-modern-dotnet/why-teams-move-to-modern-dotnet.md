# Why teams move to modern .NET

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Your app runs on .NET Framework 4.6.1. It works, and customers use it every day. Then the security team runs a scan. The report says "unsupported framework" in red.

Your manager asks three questions. Why must we move? What do we gain? What does it cost? Interviewers ask the same questions, because many Indian service and product companies are in the middle of this move right now. A clear, honest answer shows you think like a senior developer, not only a coder.

## The idea in plain words

Think of an old family car that runs on a fuel type that petrol pumps are slowly removing. The car still drives well. But every year fewer garages stock its parts, and new safety features never come to it. One day the insurance company asks for an upgrade.

- The old car is **.NET Framework**.
- The garages that stop stocking parts are the **library authors** who drop .NET Framework support.
- The insurance company is your **security and compliance team**.
- The new car is **modern .NET**, such as .NET 10.

**Modern .NET** means .NET Core 3.1 and every version from .NET 5 onwards. It is the open source, cross-platform .NET that gets a new version every November. **Cross-platform** means it runs on Windows, Linux and macOS.

## How it works

Teams usually move for six reasons. Learn them in this order, because the first one is the strongest.

1. **Support and security.** .NET Framework 4.5.2, 4.6 and 4.6.1 lost support on 26 April 2022. **End of support** means Microsoft sends no more security fixes for that version. Auditors and clients often reject unsupported software.
2. **No new features.** .NET Framework 4.8.1 is the last version. It gets security and reliability fixes only. Every new feature goes to modern .NET.
3. **Speed.** Modern .NET is much faster. It has a faster web server called **Kestrel**, better JIT compiling, and new types like `Span<T>`. The same server often handles more requests, so you need fewer servers.
4. **Linux and containers.** Modern .NET runs on Linux. A **container** is a small package that holds your app and everything it needs to run. Linux container images for .NET are much smaller than Windows images for .NET Framework.
5. **Libraries and language.** New versions of libraries such as EF Core and many NuGet packages no longer support .NET Framework. Microsoft supports C# 7.3 on .NET Framework, and newer C# versions only on modern .NET.
6. **Hiring and developer life.** New developers learn ASP.NET Core. Tooling such as the `dotnet` command line, hot reload and built-in dependency injection makes daily work faster.

There is also a cost side. Moving takes time, testing and money. Some old parts, like WebForms, cannot move without a rewrite. So a good answer always weighs gains against cost.

```mermaid
flowchart TD
    A[App on .NET Framework 4.6.1] --> B{Is it still growing?}
    B -->|No, retire soon| C[Move to 4.8 only. Keep it safe.]
    B -->|Yes, new features planned| D{Big WebForms or WCF parts?}
    D -->|No| E[Upgrade step by step to .NET 10]
    D -->|Yes| F[Strangler fig: new parts on .NET 10, old parts stay for now]
```

## Code you would write at work

Before you argue for a move, find out what you have. This PowerShell script lists every project and the framework it targets:

```powershell
# Run from the repo root. Works for old-style and SDK-style .csproj files.
Get-ChildItem -Recurse -Filter *.csproj |
  Select-String -Pattern '<TargetFramework(Version|s)?>(.+?)<' |
  ForEach-Object { "{0}: {1}" -f $_.Filename, $_.Matches[0].Groups[2].Value }
# Example output:
# Billing.Web.csproj: v4.6.1
# Billing.Core.csproj: v4.6.1
```

This is what you gain in a new ASP.NET Core app. Dependency injection, configuration, logging and health checks come built in:

```csharp
// .NET 8 and later. In MVC 5 you needed Global.asax, a DI library and extra NuGet packages.
var builder = WebApplication.CreateBuilder(args);   // config, logging and DI are ready

builder.Services.AddControllers();
builder.Services.AddHealthChecks();   // Azure App Service health check can call this

var app = builder.Build();
app.MapControllers();
app.MapHealthChecks("/health");
app.Run();
```

The same app can now run in a small Linux container on Azure Container Apps or Azure App Service:

```dockerfile
# Linux image. A .NET Framework app would need a much bigger Windows Server Core image.
FROM mcr.microsoft.com/dotnet/aspnet:10.0
WORKDIR /app
COPY ./publish .
ENTRYPOINT ["dotnet", "Billing.Api.dll"]
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.5.2, 4.6, 4.6.1 | Out of support since 26 April 2022. No security fixes. | "Our app was on 4.6.1, so it had no security fixes after April 2022. That was our first reason to act." |
| .NET Framework 4.8 and 4.8.1 | Still supported as part of Windows. Security fixes only. No new features. Windows only. | "4.8 is safe for now, but it is a dead end for new features. It buys time, it is not the goal." |
| .NET Core 1.0 to 3.1 | Cross-platform and fast. All versions are out of support now. | "Teams that moved to Core 3.1 years ago must upgrade again. Modern .NET needs regular small upgrades." |
| .NET 5 to .NET 9 | Yearly releases. All of them are out of support by the end of 2026. | ".NET 8 and .NET 9 both ended on 10 November 2026." |
| .NET 10 (LTS) | Released November 2025. Supported until November 2028. | "For a migration today, I would target .NET 10, because it is the current LTS." |
| .NET 11 and later | A new version every November. Even numbers are LTS. | "After the move, we plan one upgrade every year or two. Each step is small." |

For full dates, see [Support lifecycle: LTS, STS and end-of-support dates](../02-dotnet-runtime/support-lifecycle-lts-sts-and-end-of-support-dates.md).

## Interview questions

### Q1. Why would a team move from .NET Framework to modern .NET?

**Say this first:** The main reason is support. Old versions like 4.6.1 get no security fixes, and .NET Framework gets no new features at all. Modern .NET is also faster, runs on Linux and in containers, and has the libraries new projects need.

<details>
<summary>Deeper answer</summary>

I group the reasons into three buckets.

- **Risk:** security fixes, compliance audits, and clients who ask which framework you use.
- **Cost:** faster code needs fewer servers. Linux hosting and containers are often cheaper on Azure.
- **Speed of the team:** built-in DI, config and logging, the `dotnet` CLI, newer C#, and libraries that only support modern .NET.

I also say the honest part. Migration costs time, and some parts, like WebForms, need a rewrite. So we plan it in steps.

</details>

**Follow-ups:**
- Which reason convinced your management?
- How long did the move take in your project?

**Avoid saying:** "Because .NET Framework is dead." It is still supported on Windows. Say "it gets no new features" instead.

### Q2. Is .NET Framework still supported?

**Say this first:** Yes, versions 4.6.2 to 4.8.1 are still supported, because they ship as part of Windows. They follow the support life of the Windows version they run on. But 4.5.2, 4.6 and 4.6.1 ended on 26 April 2022.

<details>
<summary>Deeper answer</summary>

.NET Framework 4.8.1 is the last version. Microsoft has said there will be no 4.9. It still gets security and reliability fixes through Windows Update. So an app on 4.8 is safe for now. But no new APIs, no new C# support and no performance work will come to it. That is why "supported" and "has a future" are two different things.

</details>

**Follow-ups:**
- What is the first step if you are on 4.6.1? (Move to 4.8.)
- How do you check which .NET Framework is installed on a server? (The `Release` value in the registry.)

**Avoid saying:** "All .NET Framework versions are out of support." That is wrong and an interviewer will correct you.

### Q3. What is the real risk of staying on 4.6.1?

**Say this first:** No security patches since April 2022. Any new security hole in that version stays open. It also blocks you from newer NuGet packages and can fail client audits.

<details>
<summary>Deeper answer</summary>

There are hidden risks too.

- Newer versions of common packages may not install on 4.6.1.
- Using .NET Standard 2.0 libraries on 4.6.1 often causes missing-DLL and binding redirect errors. Microsoft recommends 4.7.2 or later for that.
- Developers who know the old stack leave, and new hires do not know it.

The cheapest fix is to move to 4.8 first. Then plan the move to modern .NET.

</details>

**Follow-ups:**
- Why is 4.6.1 bad with .NET Standard 2.0 libraries?
- How would you explain this risk to a non-technical manager?

**Avoid saying:** "The app will stop working." It keeps running. The risk is security and the future, not a sudden crash.

### Q4. How would you convince management to fund a migration?

**Say this first:** I talk in their terms: risk, cost and speed. I show the support dates, the audit findings, and the hosting cost we can save. Then I propose a small first step, not a big rewrite.

<details>
<summary>Deeper answer</summary>

A good business case has four parts.

1. **Risk today:** "We are on an unsupported framework. Client X asks about this in every audit."
2. **Gain:** "We can run on Linux App Service plans or containers, which are often cheaper. Pages respond faster."
3. **Plan:** "Step 1, move to 4.8 in two weeks. Step 2, move shared libraries. Step 3, move one module at a time."
4. **Proof:** "We will move one small API first and measure response time and cost."

Small, measured steps are easier to approve than a six-month rewrite.

</details>

**Follow-ups:**
- What if management says no budget this year?
- How do you measure success after the move?

**Avoid saying:** "We should rewrite everything in .NET 10." Big rewrites scare managers, and they often fail.

### Q5. When would you not migrate?

**Say this first:** When the app is stable, gets few changes, and will be retired soon. Then I move it to 4.8 for security and leave it. I also wait if the app depends on something that has no modern .NET version yet.

<details>
<summary>Deeper answer</summary>

Examples where staying on 4.8 is reasonable:

- An internal tool used by ten people, planned to be replaced next year.
- A large WebForms app with no budget for a rewrite. Here a strangler fig approach can still move new features out over time.
- A desktop app that uses a vendor control library with no modern .NET version.

The decision is a trade-off, not a rule. I write down the reason, so the team can review it later.

</details>

**Follow-ups:**
- What is the strangler fig pattern?
- How do you keep a 4.8 app safe while it waits?

**Avoid saying:** "Every app must move now." That ignores cost and shows no judgment.

### Q6. What do you gain on Azure after moving to modern .NET?

**Say this first:** More hosting choices and lower cost. A modern .NET app can run on Linux App Service plans, Azure Container Apps or AKS. A .NET Framework app needs Windows hosting.

<details>
<summary>Deeper answer</summary>

- **App Service on Linux:** often cheaper than Windows plans. Check Azure pricing for your region.
- **Containers:** small Linux images start fast and scale well on Azure Container Apps or AKS. **AKS** is Azure Kubernetes Service, a managed cluster for containers.
- **Azure Functions:** the isolated worker model runs your own .NET version.
- **Observability:** modern .NET has built-in support for OpenTelemetry. That works well with Application Insights.

In Azure DevOps, the build is also simpler. The same `dotnet build` and `dotnet test` commands run on Linux or Windows agents.

</details>

**Follow-ups:**
- Can .NET Framework run in a container? (Yes, in Windows containers only.)
- Which Azure service would you pick for a new API?

**Avoid saying:** ".NET Framework cannot run on Azure." It runs well on Windows App Service plans and Windows VMs.

### Q7. Which .NET version would you target for a migration today?

**Say this first:** .NET 10, because it is the current LTS release, supported until November 2028. LTS gives the team three years before the next forced upgrade.

<details>
<summary>Deeper answer</summary>

**LTS** means Long Term Support, which is three years of fixes. .NET 11 is an STS release, which means Standard Term Support. It came out in November 2026 and has newer features, but a migration project usually takes months. So I pick the LTS. After the move, upgrading from .NET 10 to .NET 12 is a much smaller job than leaving .NET Framework.

</details>

**Follow-ups:**
- What is the difference between LTS and STS?
- How do you keep the app current after the migration?

**Avoid saying:** "I would target .NET Core 3.1 because it is stable." It has been out of support since December 2022.

### Q8. Is moving to modern .NET only a framework change?

**Say this first:** No. It also changes hosting, configuration, the build pipeline and sometimes the database access layer. So I plan it as a project, with testing and a rollback plan.

<details>
<summary>Deeper answer</summary>

Things that change along with the framework:

- `web.config` becomes `appsettings.json` and environment variables.
- IIS modules and `Global.asax` become middleware in `Program.cs`.
- EF6 may become EF Core, with different behaviour in some queries.
- The Azure DevOps pipeline moves from MSBuild and NuGet tasks to `dotnet` CLI tasks.
- Deployment can move from Windows IIS to Linux App Service or containers.

</details>

**Follow-ups:**
- What does not move as is from .NET Framework?
- How did you test that behaviour stayed the same?

**Avoid saying:** "We just change the target framework in the csproj." That works only for very small libraries.

## Mistakes in real projects

1. **Selling it as a rewrite.** The team asks for six months, and the business says no. Fix: propose small steps, starting with 4.8 and shared libraries.
2. **Moving with no tests.** Nobody can prove the new app behaves the same. Fix: add tests around the most used features before you move them.
3. **Targeting a version that ends soon.** A team moved to .NET 7 and was out of support in 18 months. Fix: target the current LTS for big migrations.
4. **Forgetting the hosting cost.** The new app runs on Linux, but the team keeps paying for Windows servers too. Fix: plan when to switch off the old hosting.
5. **Stopping after the migration.** The app moves to .NET 6 and then sits there for years. Fix: add a yearly upgrade task to the team plan.

## Compare with

| | .NET Framework 4.8 | .NET 10 |
| --- | --- | --- |
| Runs on | Windows only | Windows, Linux, macOS |
| New features | None. Fixes only. | A new version every November |
| Web stack | WebForms, MVC 5, Web API 2 on IIS | ASP.NET Core on Kestrel, behind IIS, Nginx or Azure |
| Install | One per machine, updated in place | Many versions side by side, or bundled with the app |
| Containers | Large Windows images | Small Linux images |
| C# support | C# 7.3 officially | Latest C# |

## Where I used this

- Which framework version is your current project on, and when did it last change?
- Has a security scan or a client audit ever flagged the framework version? What happened next?
- If you had to make the case to your manager tomorrow, which two reasons would you lead with?
- Is there a part of your app, like WebForms or WCF, that would make the move hard? How would you handle it?

## Remember this

- 4.6.1 lost support on 26 April 2022. 4.8 and 4.8.1 are supported but get no new features.
- Reasons in order: support and security, no new features, speed, Linux and containers, libraries, hiring.
- Always mention the cost and propose small steps, not a big rewrite.
- Target the current LTS for a migration. Today that is .NET 10, supported until November 2028.
- Staying on 4.8 is a fair choice for an app that will be retired soon.
