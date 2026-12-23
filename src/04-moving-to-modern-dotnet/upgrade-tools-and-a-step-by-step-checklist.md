# Upgrade tools and a step-by-step checklist

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Your manager says, "We are moving the billing app to .NET 10. Give me a plan by Friday." The solution has 25 projects, 80 NuGet packages and a WCF service. You do not know where to start.

Guessing gives a bad estimate and surprises later. Good teams use tools to find problems early, and a fixed checklist to move in a safe order. Interviewers often say, "Walk me through how you would do it." This page gives you that answer.

## The idea in plain words

Think of shifting house with a packers and movers company. First they visit and make a list of every item. Then they pack the small items first and the big furniture last. They label each box. At the new flat they unpack, check the list, and only then return the keys of the old house.

- The visit and list is the **assessment**: tools that scan your code and packages.
- Packing small items first is moving **shared libraries before the web app**.
- The labels are your **tests and baseline numbers**.
- Returning the old keys is **switching off the old app** only after the new one is proven.

An **upgrade checklist** is a fixed list of steps, in a safe order, that takes an app from .NET Framework to modern .NET. **Upgrade tools** scan the code and do the repetitive parts of the work for you.

## How it works

**The tools.** Each one does one part of the job.

| Tool | What it does |
| --- | --- |
| GitHub Copilot upgrade (also called Copilot modernization) | An AI agent from Microsoft in Visual Studio, VS Code and the Copilot CLI. It assesses the app, writes a plan, applies changes and makes Git commits for you to review. |
| .NET Upgrade Assistant (deprecated) | The older Visual Studio extension and command-line tool. Microsoft now says to use the Copilot agent instead. You may still hear its name in interviews. |
| Azure Migrate application and code assessment | Scans the code for things that block hosting on Azure, such as file system use or Windows-only APIs. |
| Platform compatibility analyzer (CA1416) | Built into the .NET SDK. It warns when code calls Windows-only APIs. |
| `dotnet list package` | Shows outdated, deprecated and vulnerable NuGet packages. |
| `dotnet-svcutil` | Generates a client for an old WCF or ASMX service. |
| Visual Studio package migration | "Migrate packages.config to PackageReference" on the right-click menu of `packages.config`. |

**The checklist.** Eight phases, in this order:

1. **Assess.** List projects, packages, and blockers like WebForms, WCF hosting and `System.Web`. Run an analysis tool.
2. **Protect.** Add tests around key flows. Record baseline numbers from Application Insights: response time, error rate, requests per second.
3. **Safe step.** Move all projects to .NET Framework 4.8. Move to `PackageReference`.
4. **Libraries.** Convert class libraries to SDK-style. Target `netstandard2.0`, or multi-target `net48;net10.0`. Start with projects that depend on nothing, then go up the tree.
5. **Packages and APIs.** Replace packages with no modern version. Remove `System.Web` and Windows-only calls from shared code.
6. **Web app.** Create the new ASP.NET Core app. Move it in place, or use strangler fig with YARP. Move config, DI, auth, logging, filters and routes.
7. **Pipeline and hosting.** Update the Azure DevOps pipeline. Deploy to an Azure App Service staging slot.
8. **Verify, switch, clean up.** Compare numbers with the baseline. Swap the slot. Switch off the old app. Remove old targets. Plan the next yearly upgrade.

```mermaid
flowchart LR
    A[1 Assess] --> B[2 Protect with tests]
    B --> C[3 Move to 4.8]
    C --> D[4 Libraries to netstandard2.0 or multi-target]
    D --> E[5 Fix packages and APIs]
    E --> F[6 Web app on .NET 10]
    F --> G[7 Pipeline and staging slot]
    G --> H[8 Verify, swap, clean up]
```

**Order of projects.** A project can only move after the projects it depends on. So you draw the **dependency graph**, which shows which project references which. You move the leaves first. The leaves are the projects that reference no other project of yours.

```mermaid
flowchart BT
    Models[Billing.Models] --> Core[Billing.Core]
    Core --> Data[Billing.Data]
    Core --> Web[Billing.Web MVC 5]
    Data --> Web
```

Here you move `Billing.Models` first, then `Billing.Core`, then `Billing.Data`, and `Billing.Web` last.

## Code you would write at work

**Start the Copilot upgrade agent.** In Visual Studio 2022 17.14.16 or later, or Visual Studio 2026, right-click the solution and choose **Modernize**. You can also type `@Modernize` in Copilot Chat. The agent works in three stages:

1. **Assessment.** It reads the solution and lists problems. You choose a strategy, such as bottom-up.
2. **Planning.** It writes a step-by-step plan that you can edit.
3. **Execution.** It runs the plan task by task and commits each part to Git.

Read each commit like a pull request before you accept it.

Check NuGet packages before you start. Each line answers one question:

```bash
dotnet list package --outdated                          # is a newer version out?
dotnet list package --deprecated                        # has the author retired it?
dotnet list package --vulnerable --include-transitive   # does it have a known security hole?
```

These commands need SDK-style projects or `PackageReference`. That is one more reason to finish phase 3 first.

Stop Windows-only calls from slipping in. Put a `Directory.Build.props` file at the repo root, so every project gets the rule:

```xml
<!-- Directory.Build.props: applies to every project under this folder -->
<Project>
  <PropertyGroup>
    <!-- CA1416 = call to a Windows-only API. Fail the build instead of a warning. -->
    <WarningsAsErrors>$(WarningsAsErrors);CA1416</WarningsAsErrors>
  </PropertyGroup>
</Project>
```

The Azure DevOps pipeline for the new app. It builds, tests, deploys to a staging slot, and then swaps:

```yaml
pool:
  vmImage: 'ubuntu-latest'   # modern .NET builds on Linux agents
steps:
- task: UseDotNet@2
  inputs:
    version: '10.0.x'
- script: dotnet test Billing.Api.Tests -c Release
- script: dotnet publish Billing.Api -c Release -o $(Build.ArtifactStagingDirectory)/api
- task: AzureWebApp@1
  inputs:
    azureSubscription: 'billing-prod-connection'
    appType: 'webAppLinux'
    appName: 'billing-api'
    deployToSlotOrASE: true
    resourceGroupName: 'rg-billing'
    slotName: 'staging'           # users still see production; we test here first
    package: '$(Build.ArtifactStagingDirectory)/api'
- task: AzureAppServiceManage@0
  inputs:
    azureSubscription: 'billing-prod-connection'
    Action: 'Swap Slots'          # swap back is the rollback
    WebAppName: 'billing-api'
    ResourceGroupName: 'rg-billing'
    SourceSlot: 'staging'
```

In a real pipeline, put the swap in a separate stage with an approval check, so a person confirms the release.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Portability Analyzer (older) | Scanned DLLs and reported missing APIs. No longer updated. | "We used to run ApiPort. Now the upgrade tool's assessment does that job." |
| try-convert (older) | A command-line tool that converted old project files to SDK-style. Now archived. | "try-convert was the old way to get SDK-style projects." |
| .NET Upgrade Assistant (2021, now deprecated) | Analyzed and upgraded, as a CLI and a Visual Studio extension. | "We used Upgrade Assistant for our first projects. Microsoft has now replaced it with the Copilot agent." |
| GitHub Copilot upgrade or modernization (from 2025) | An AI agent that assesses, plans and makes upgrade changes. | "AI tools speed up the repetitive changes. We still review every diff and run every test." |
| Azure DevOps pipelines | Old app: `NuGetCommand`, `VSBuild`, `VSTest` on Windows agents. New app: `UseDotNet` and `dotnet` commands on Linux or Windows agents. | "The new pipeline is simpler: the same dotnet commands we run on our laptops." |

## Interview questions

### Q1. Which tools help you upgrade a .NET Framework app?

**Say this first:** I start with the GitHub Copilot upgrade agent in Visual Studio to assess and upgrade projects. It replaces the older .NET Upgrade Assistant. I add the CA1416 analyzer for Windows-only APIs, and `dotnet list package` for outdated and vulnerable packages.

<details>
<summary>Deeper answer</summary>

Each tool covers one part:

- **Analysis:** the Copilot agent's assessment. For Azure readiness, Azure Migrate application and code assessment.
- **Project files:** the agent converts old `.csproj` files to SDK-style and updates the target.
- **Packages:** `dotnet list package` and the Visual Studio package migration.
- **APIs:** the CA1416 analyzer for Windows-only calls.
- **WCF clients:** `dotnet-svcutil`.

No tool moves a big web app by itself. They save time on the repetitive parts.

</details>

**Follow-ups:**
- What did the analysis report show in your project?
- Which parts did you still do by hand?

**Avoid saying:** "The tool converts the whole app, so there is nothing to check." Big rewrites and behaviour still need people and tests.

### Q2. What can an upgrade tool do, and what can it not do?

**Say this first:** It converts project files to SDK-style, changes the target framework, updates NuGet packages and fixes common code patterns. It cannot decide your design or prove the app behaves the same. That is our job, with tests.

<details>
<summary>Deeper answer</summary>

**Does well:**

- Assess the solution and report problems.
- Convert `.csproj` files and move `packages.config` to `PackageReference`.
- Change the target to modern .NET.
- Swap some packages and APIs, and fix many build errors.

**Needs your judgement:**

- Big design changes, such as WebForms to a new front end. The agent has a WebForms-to-Blazor scenario, but someone must still check every screen.
- `HttpContext.Current` calls deep inside business code.
- Windows-only code that must run on Linux.
- WCF hosting, which needs CoreWCF, gRPC or a Web API.
- Proof that the app still behaves the same.

</details>

**Follow-ups:**
- What would you do after the tool finishes?
- Would you run it on the whole solution at once? (No, I review one project or one task at a time.)

**Avoid saying:** "After the tool runs, we just deploy." You still build, fix and test.

### Q3. Walk me through your step-by-step plan for a migration.

**Say this first:** Assess, protect, take the safe step, then move from the bottom up. First I scan the code and add tests. Then I move to 4.8, move shared libraries to `netstandard2.0` or multi-target, and move the web app last. Then I deploy to a staging slot, compare numbers, swap, and clean up.

<details>
<summary>Deeper answer</summary>

1. **Assess:** projects, packages, blockers, owners. Run an analysis tool.
2. **Protect:** tests on key flows. Baseline numbers from Application Insights.
3. **Safe step:** .NET Framework 4.8 and `PackageReference`.
4. **Libraries:** SDK-style, `netstandard2.0` or `net48;net10.0`, leaves first.
5. **Packages and APIs:** replace what has no modern version.
6. **Web app:** in place for small apps, strangler fig with YARP for big ones.
7. **Pipeline and hosting:** new Azure DevOps pipeline, staging slot.
8. **Verify and clean up:** compare numbers, swap, remove the old app.

Every phase ends with a green build and passing tests. That is my checkpoint before the next phase.

</details>

**Follow-ups:**
- Which phase took the longest in your project?
- How do you show progress to management?

**Avoid saying:** "We create a new project and copy the files over." That skips assessment, tests and a safe order.

### Q4. In what order do you upgrade the projects?

**Say this first:** From the bottom of the dependency graph to the top. Projects that reference nothing else go first, like models. The web project goes last. A project can only move after every project it depends on can be used by the new target.

<details>
<summary>Deeper answer</summary>

To find the order:

1. Draw the graph from the `ProjectReference` entries, or use the build order in Visual Studio.
2. Start with the leaves. Convert them to SDK-style and target `netstandard2.0` or multi-target.
3. Build the whole solution after each project. The old 4.8 web app must still build and pass tests.
4. Move up one level at a time.

Keeping the old app working at every step is the key. Then you can stop at any point and still ship.

</details>

**Follow-ups:**
- What if two projects reference each other in a loop? (Break the loop first, with an interface in a shared project.)
- Why multi-target instead of moving a library straight to `net10.0`?

**Avoid saying:** "Web project first, because that is what users see." It depends on everything else, so it must go last.

### Q5. How do you make sure the app behaves the same after the move?

**Say this first:** Tests and numbers. Before the move, I add tests around key flows and record baseline numbers. After the move, I run the same tests and compare response times and error rates in Application Insights.

<details>
<summary>Deeper answer</summary>

- **Characterization tests:** tests that record what the old code does today, even odd behaviour. They catch changes you did not plan.
- **API comparison:** call the same endpoints on the old and new app with the same input. Compare the JSON. Watch dates, number formats and null handling.
- **Load test:** Azure Load Testing or a similar tool, with the same load on both apps.
- **Staging slot:** test in Azure with real settings before you swap.
- **Watch after the swap:** keep the old app ready for a week or two.

JSON is a common difference. ASP.NET Core uses `System.Text.Json` with camelCase names by default. Web API 2 used Newtonsoft.Json. So I check the Angular app still reads every field.

</details>

**Follow-ups:**
- What JSON differences did you find?
- What is a characterization test?

**Avoid saying:** "We tested it manually and it looked fine." Manual checks miss small differences.

### Q6. What do you do with a NuGet package that has no modern .NET version?

**Say this first:** First I check for a newer version or a fork that supports modern .NET. If there is none, I look for a replacement package or a built-in .NET feature. If nothing fits, I wrap the old package behind an interface and keep that part on .NET Framework for now.

<details>
<summary>Deeper answer</summary>

Steps:

1. Check NuGet for a newer version with a `net8.0`, `net10.0` or `netstandard2.0` target.
2. Check the vendor for a new product. Many report and PDF tools have new versions.
3. Look for a built-in replacement. For example, `System.Text.Json` or `Microsoft.Extensions.Caching`.
4. If none, put the code behind an interface. Keep it in a small service on .NET Framework, and call it over HTTP until a replacement is ready.

A modern app can sometimes reference a .NET Framework-only package, with warning NU1701. I avoid that, because it can fail at run time.

</details>

**Follow-ups:**
- Which package was a problem in your project?
- How do you find packages with known security holes?

**Avoid saying:** "We ignore the NU1701 warning." It can turn into a crash in production.

### Q7. How does the Azure DevOps pipeline change?

**Say this first:** The old pipeline uses NuGet, MSBuild and VSTest tasks on Windows agents. The new one uses `UseDotNet` and plain `dotnet` commands, and can run on Linux agents. I also add a staging slot deploy and a slot swap, with an approval before the swap.

<details>
<summary>Deeper answer</summary>

During the migration, I keep both pipelines.

- **Old app:** `NuGetCommand@2`, `VSBuild@1`, `VSTest@2` on `windows-latest`.
- **New app:** `UseDotNet@2`, then `dotnet test` and `dotnet publish`, then `AzureWebApp@1` to a staging slot.
- **Swap:** `AzureAppServiceManage@0` with `Swap Slots`, in its own stage with an approval check.
- **Shared libraries:** if they multi-target `net48`, build them on a Windows agent, so `net48` tests can run.

I also add `dotnet list package --vulnerable` as a build step, so new security holes show up early.

</details>

**Follow-ups:**
- What is a deployment slot, and why swap instead of deploying straight to production?
- How do you store secrets in the pipeline? (Variable groups linked to Azure Key Vault.)

**Avoid saying:** "We deploy straight to production and fix issues after." Slots give a safe test and a quick rollback.

### Q8. How do you estimate a migration?

**Say this first:** I estimate from the assessment, not from project count. Libraries with plain logic are small. WebForms pages, WCF hosting and `System.Web` code inside business logic are large. I add time for tests, pipeline work and a buffer for surprises.

<details>
<summary>Deeper answer</summary>

A simple way:

1. Put each project in a group: easy, Windows-only, or must be replaced.
2. Estimate each group with a typical size from a first sample. For example, move one library and one controller, and time them.
3. Add fixed work: tests, pipeline, hosting, auth, monitoring.
4. Add a buffer, often 20 to 30 percent, for unknown packages and behaviour changes.

Then I re-estimate after the first two or three weeks, when the team has real numbers.

</details>

**Follow-ups:**
- How do you report progress? (Routes or projects moved, out of the total.)
- What would make you stop and rethink the plan?

**Avoid saying:** "About two weeks per project." Projects differ too much in size and blockers.

### Q9. Would you use AI tools for the migration?

**Say this first:** Yes, for the repetitive parts: project files, renames, common API swaps and first drafts of new code. I review every change like a pull request from a new team member. Tests decide if a change is correct, not the tool.

<details>
<summary>Deeper answer</summary>

Good uses:

- Assessments and a first plan.
- Converting many similar files, such as controllers or config classes.
- Explaining old code nobody remembers.

Risks:

- The tool may invent an API or a package version. Always build and test.
- It may change behaviour quietly, such as date formats or null handling.
- It must not see secrets. Keep connection strings out of the code it reads.

So I use it in small steps, with a green build and passing tests after each step.

</details>

**Follow-ups:**
- What would you never let an AI tool do without review?
- How do you check that a generated change is correct?

**Avoid saying:** "The AI tool did the whole migration." An interviewer will doubt that you understand the change.

## Mistakes in real projects

1. **Skipping the assessment.** The team finds the WCF service in month three. Fix: run an analysis tool and list blockers before you estimate.
2. **Upgrading the web project first.** It depends on libraries that are still on .NET Framework, so nothing builds. Fix: move from the leaves up.
3. **No baseline numbers.** After the move, nobody can say if the app is faster or slower. Fix: record response times and error rates before you start.
4. **Running the tool on the whole solution at once.** The diff is too big to review. Fix: upgrade one project per pull request.
5. **Deleting the old pipeline too early.** A hotfix is needed on the old app, and there is no way to deploy it. Fix: keep both pipelines until the old app is switched off.

## Compare with

| | Upgrade tools | Checklist |
| --- | --- | --- |
| What it gives you | Reports and automatic changes | The order and the checkpoints |
| Good at | Repetitive work: project files, packages, simple code swaps | Safe order, tests, rollback, sign-off |
| Not good at | Design choices, WebForms, WCF hosting, proving behaviour | Doing the typing for you |
| You need | Both. Tools do the work inside each step of the checklist. | Both |

## Where I used this

- Have you run an upgrade tool, such as the Copilot upgrade agent or the older Upgrade Assistant? What did it find?
- Draw the dependency graph of your current solution. Which project would you move first?
- What baseline numbers would you record for your app before a migration?
- How would your Azure DevOps pipeline change? Which tasks would stay, and which would go?

## Remember this

- Tools: GitHub Copilot upgrade (Upgrade Assistant is deprecated), CA1416, `dotnet list package`, `dotnet-svcutil`.
- Checklist: assess, protect, 4.8, libraries, packages and APIs, web app, pipeline, verify and clean up.
- Move from the leaves of the dependency graph up. The web project goes last.
- Prove behaviour with tests and baseline numbers, not by looking.
- Deploy to a staging slot and swap. Keep the old app until the new one is proven.
