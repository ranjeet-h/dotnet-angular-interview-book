# Deploying to IIS

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A team deploys by copying files to the server over Remote Desktop. One Friday, someone copies the Debug build. Someone else forgets the new DLL. The site shows a yellow error page for an hour, and nobody knows which version is live.

Deploying should be the same every time, with no manual steps. Interviewers ask how you deploy for three reasons. They want to know if you understand the IIS setup. They want to hear how you automate it in Azure DevOps. They also want to know how you avoid downtime and roll back.

## The idea in plain words

Think of a dabbawala route. The tiffin is packed once at home. It gets a code that says where it goes. Every handler follows the same route and the same steps. If a tiffin is wrong, you know exactly which one it was.

- Packing the tiffin is the **build**. It makes one package.
- The code on the tiffin is the **environment settings**.
- The route is the **release pipeline**.
- Each stop is a stage, like QA, UAT and production.

**Deploying to IIS** means putting a built web app on a Windows server and making IIS serve it. A good deployment builds once, then sends the same package to every environment with only the settings changed.

## How it works

**One-time server setup:**

1. Install the IIS role with the ASP.NET 4.x feature. For ASP.NET Core, install the .NET **Hosting Bundle** instead.
2. Create an **app pool**. Use .NET CLR v4.0 and Integrated mode for .NET Framework. Use "No Managed Code" for ASP.NET Core.
3. Create a **site** with a physical folder and **bindings**. A binding is the protocol, IP, port and host name the site listens on, like `https` on 443 for `orders.example.in`.
4. Add the HTTPS certificate to the binding.
5. Give the app pool identity read rights on the folder. Give write rights only to folders that need it, like `App_Data` or a logs folder.

**Every deployment:**

1. **Build once.** Azure DevOps builds the solution in Release mode and makes a Web Deploy package (a `.zip`) or a publish folder.
2. **Store the artifact.** The pipeline saves the package, so every stage uses the exact same files.
3. **Take the app offline** for a moment. A file named `app_offline.htm` in the site root makes ASP.NET stop the app and show that page. This unlocks DLLs.
4. **Copy the files** with Web Deploy (`msdeploy`), an Azure DevOps IIS task, or a script.
5. **Apply environment settings** like the connection string.
6. **Bring it back online** by removing `app_offline.htm`. Then warm up the app with a test request.
7. **Run a smoke test.** A **smoke test** is a quick check that the main pages and APIs answer.

```mermaid
flowchart LR
    G[Git push] --> B[Build in Release]
    B --> A[Artifact: zip package]
    A --> Q[Deploy to QA]
    Q --> U[Deploy to UAT]
    U -->|approval| P[Deploy to production IIS]
    P --> S[Smoke test]
```

## Code you would write at work

Build stage for an ASP.NET MVC 5 app on .NET Framework 4.6.1 (Azure Pipelines YAML):

```yaml
trigger: [ main ]
pool: { vmImage: 'windows-latest' }   # .NET Framework needs a Windows agent

steps:
- task: NuGetToolInstaller@1
- task: NuGetCommand@2
  inputs: { restoreSolution: '**/*.sln' }
- task: VSBuild@1
  inputs:
    solution: '**/*.sln'
    configuration: 'Release'           # Release also runs Web.Release.config
    msbuildArgs: '/p:DeployOnBuild=true /p:WebPublishMethod=Package /p:PackageAsSingleFile=true /p:PackageLocation="$(Build.ArtifactStagingDirectory)"'
- task: PublishPipelineArtifact@1
  inputs: { targetPath: '$(Build.ArtifactStagingDirectory)', artifact: 'drop' }
```

Deploy stage to an on-premises IIS server. The server is registered as a VM resource in an Azure DevOps **environment**, with an agent on it. When a pipeline has stages, put the build steps above inside a `Build` stage first.

```yaml
- stage: Production
  jobs:
  - deployment: Web
    environment: { name: 'Production', resourceType: VirtualMachine }
    strategy:
      runOnce:
        deploy:
          steps:
          - task: IISWebAppDeploymentOnMachineGroup@0
            inputs:
              WebSiteName: 'OrdersWeb'
              Package: '$(Pipeline.Workspace)/drop/**/*.zip'
              TakeAppOfflineFlag: true        # puts app_offline.htm in place while copying
              XmlVariableSubstitution: true   # pipeline variables replace matching appSettings keys
```

Approvals and checks go on the "Production" environment, so a lead must approve before it runs. Creating the site and app pool the first time, with PowerShell:

```powershell
Import-Module WebAdministration
New-WebAppPool -Name "OrdersPool"
Set-ItemProperty IIS:\AppPools\OrdersPool -Name managedRuntimeVersion -Value "v4.0"
New-Website -Name "OrdersWeb" -Port 80 -HostHeader "orders.example.in" `
            -PhysicalPath "D:\Sites\OrdersWeb" -ApplicationPool "OrdersPool"
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x, manual | Publish to a folder in Visual Studio, then copy to the server. | "Early on we copied files by hand. We moved to pipelines because of mistakes." |
| .NET Framework 4.x, automated | Web Deploy packages with `SetParameters.xml`. Azure DevOps classic releases with **deployment groups**, or YAML with environments. | "We built once and deployed the same zip to QA, UAT and production." |
| ASP.NET Core 2.2 to .NET 10 and later on IIS | `dotnet publish` makes a folder with a generated `web.config`. Install the Hosting Bundle on the server. The pool uses "No Managed Code". | "For Core on IIS, the Hosting Bundle version must match the runtime the app needs." |
| Any version on Azure App Service | Deploy with the Azure Web App task. **Deployment slots** let you deploy to staging, warm it up, then swap with production. | "On App Service we used a staging slot and swapped, so there was no downtime." |

## Interview questions

### Q1. Walk me through how you deploy a .NET app to IIS.

**Say this first:** Our Azure DevOps pipeline builds in Release mode and makes one Web Deploy package. The release takes that same package to QA, UAT and production. On each server, an agent puts the app offline, copies files, applies the settings for that environment and brings it back online. Then we run a smoke test.

<details>
<summary>Deeper answer</summary>

Add the one-time parts: app pool with the right CLR version, site bindings with HTTPS, folder rights for the app pool identity. Mention approvals before production. Mention that secrets come from variable groups linked to Azure Key Vault, not from Git. If there are database changes, say how they deploy: a DACPAC with SqlPackage, or EF6 migrations. Say whether they run before or after the code.

</details>

**Follow-ups:**
- How do you deploy database changes with the code?
- What happens if the smoke test fails?

**Avoid saying:** "I right-click Publish in Visual Studio to production." It is manual and cannot be repeated or checked.

### Q2. What is Web Deploy?

**Say this first:** Web Deploy, also called MSDeploy, is a Microsoft tool for syncing web apps to IIS. It can copy only changed files, set IIS settings and replace parameters like connection strings. MSBuild can create a Web Deploy package as a zip.

<details>
<summary>Deeper answer</summary>

A package contains the files, a `SetParameters.xml` file and a `.deploy.cmd` script. You can run the script with `/T` for a trial run that changes nothing. With `/Y`, it does the real deploy. `SetParameters.xml` holds values per environment, like the connection string. The Web Deploy agent or handler must be installed on the target server for remote deploys.

</details>

**Follow-ups:**
- What does `SetParameters.xml` do?
- How is this different from xcopy?

**Avoid saying:** "Web Deploy is the Visual Studio Publish button." The button can use it, but it is a separate tool.

### Q3. How do you deploy with no downtime?

**Say this first:** On Azure App Service, I deploy to a staging slot, warm it up, then swap. On our own servers, I use two or more servers behind a load balancer. I take one out, deploy, test it and put it back, then do the next.

<details>
<summary>Deeper answer</summary>

This one-at-a-time method is called a **rolling deployment**. **Blue-green** means two full sets of servers. You deploy to the idle set, test it, then switch traffic. Both need:

- Shared session state in SQL Server or Redis, so users stay logged in when they move servers.
- Database changes that work with old and new code at the same time. For example, add a column first, remove the old one in a later release.
- A warm-up request, so the first user does not wait for JIT compilation.

</details>

**Follow-ups:**
- How does a slot swap keep settings per environment? (slot settings, marked "sticky")
- Why must database changes be backward compatible?

**Avoid saying:** "We deploy at night, so downtime does not matter." Some interviewers accept it, but they want to hear the better way.

### Q4. Why do files get locked during deployment, and what is app_offline.htm?

**Say this first:** The worker process holds the app's DLLs open while it runs. So the copy can fail with "file in use". If you put `app_offline.htm` in the site root, ASP.NET shuts the app down and serves that page. Then you can copy files safely.

<details>
<summary>Deeper answer</summary>

When you remove the file, the next request starts the app again. The ASP.NET Core Module also supports `app_offline.htm`. Web Deploy and the Azure DevOps IIS task have an option that does this for you. Keep the page small and friendly, like "We are updating. Back in two minutes."

</details>

**Follow-ups:**
- Does recycling the app pool also release the locks?
- How long does the app stay offline in your process?

**Avoid saying:** "Stop IIS during every deploy." That stops every site on the server.

### Q5. How do you roll back a bad deployment?

**Say this first:** Since every build is stored as an artifact, I redeploy the last good build through the same pipeline. On App Service, I swap the slots back. Database changes need their own rollback plan, so we keep them backward compatible.

<details>
<summary>Deeper answer</summary>

A rollback should take minutes, not hours. Keep build artifacts for enough days to cover a few releases. Tag releases in Git so you know which commit is live. Use feature flags for risky features, so you can turn them off without a deploy. If a migration dropped a column, a code rollback alone will not help. So split risky database changes across two releases.

</details>

**Follow-ups:**
- How do feature flags help with rollback?
- What would you check first after a failed release?

**Avoid saying:** "We fix forward every time." Sometimes that is right, but you must also have a rollback.

### Q6. What do you need to host ASP.NET Core on IIS?

**Say this first:** Install the .NET Hosting Bundle on the server, then restart IIS. Create an app pool with "No Managed Code". Publish with `dotnet publish` and copy the output, which includes a generated `web.config` for the ASP.NET Core Module.

<details>
<summary>Deeper answer</summary>

Common errors and their usual causes:

- **500.19:** IIS cannot read `web.config`. Often the ASP.NET Core Module or URL Rewrite is not installed.
- **500.30:** The app failed to start in-process. Check the Event Log, or turn on `stdoutLogEnabled` for a short time.
- **503:** The app pool stopped, often after rapid crashes.

Install the Hosting Bundle after IIS. If you install it first, repair it after adding IIS.

</details>

**Follow-ups:**
- What is the difference between in-process and out-of-process hosting?
- How do you set `ASPNETCORE_ENVIRONMENT` on IIS?

**Avoid saying:** "Use the same app pool as the .NET Framework app." Core needs "No Managed Code" and its own pool.

### Q7. How do you handle settings for each environment during deployment?

**Say this first:** We build once. At deploy time, the pipeline replaces settings for that environment. For .NET Framework, we use XML variable substitution or `SetParameters.xml`. Secrets come from Azure Key Vault through a variable group.

<details>
<summary>Deeper answer</summary>

Building separately for each environment means production runs a build that QA never tested. So keep one artifact. Use the pipeline only to change values. On App Service, set app settings and connection strings in the portal or pipeline. They override `web.config` values with the same key at run time.

</details>

**Follow-ups:**
- What is a variable group in Azure DevOps?
- How do you stop developers from seeing production secrets?

**Avoid saying:** "We keep a different web.config for each server and copy the right one." It drifts and breaks.

## Mistakes in real projects

1. **Deploying a Debug build.** It runs slower and may show stack traces. Fix: build in Release in the pipeline only.
2. **Different builds per environment.** Production gets code that QA never saw. Fix: build once, promote the same artifact.
3. **Missing folder rights.** The app cannot write logs or uploads. Fix: grant `IIS AppPool\PoolName` write rights on those folders only.
4. **No warm-up.** The first user after a deploy waits 30 seconds. Fix: call a health URL right after the deploy, or use Application Initialization.
5. **Breaking database changes in the same release.** Old servers fail during a rolling deploy. Fix: expand first, contract in the next release.

## Compare with

| | On-premises IIS | Azure App Service |
| --- | --- | --- |
| Who patches Windows and IIS | Your team | Microsoft |
| Zero downtime | Rolling deploy behind a load balancer | Deployment slots and swap |
| Azure DevOps task | IIS web app deploy on a VM agent | Azure Web App deploy |
| Settings per environment | `SetParameters.xml` or variable substitution | App settings in the portal or pipeline |
| Scaling | Add servers yourself | Scale out with a slider or rules |

## Where I used this

- How did your team deploy the 4.6.1 app: manual copy, Web Deploy or Azure DevOps?
- Who approves production releases, and how is that set up in Azure DevOps?
- Did a deployment ever fail? What happened, and how did you roll back?
- How do database scripts go out with the code in your project?

## Remember this

- Build once in Release, store the artifact, deploy the same package everywhere.
- Server setup: app pool, site, bindings with HTTPS, folder rights for the pool identity.
- `app_offline.htm` stops the app and unlocks DLLs during the copy.
- No downtime: slots and swap on Azure, rolling deploy behind a load balancer on-premises.
- Rollback: redeploy the last good artifact; keep database changes backward compatible.
