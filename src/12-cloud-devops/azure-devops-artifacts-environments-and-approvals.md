# Azure DevOps: Artifacts, environments and approvals

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Five teams copy the same `Company.Logging.dll` into their projects. One team fixes a bug in it. The other four never get the fix.

In the same company, a developer starts the wrong pipeline at 2 PM. New code goes live in the middle of a sale. Nobody was asked.

Azure Artifacts solves the first problem. It gives shared packages a home and a version. Environments and approvals solve the second. They put a gate before production.

## The idea in plain words

Think of a medicine company.

- The central store keeps sealed medicine with batch numbers. Shops order "batch 1.4.2". This is a **feed** in Azure Artifacts.
- A batch number is never used again for a different medicine. Packages have the same rule.
- Before medicine goes to a hospital, an inspector signs a form. This is an **approval**.
- The hospital has a register of every batch it received. This is the **environment** history.

**Azure Artifacts** is a private store for packages such as NuGet and npm. An **environment** is a named place you deploy to, such as Test or Production. An **approval** is a check where a person must say yes before the stage runs.

## How it works

The word "artifact" is used for two different things:

| Name | What it is | Who uses it |
| --- | --- | --- |
| **Pipeline artifact** | Files from one run, such as the published API | Later stages of the pipeline |
| **Azure Artifacts package** | A versioned NuGet or npm package in a feed | Other projects and developers |

How a shared package moves:

1. A pipeline builds the library and packs it, for example `Company.Logging 1.4.2`.
2. It pushes the package to a **feed**. A feed is one private package store.
3. Other projects add the feed to `nuget.config` and install the package.
4. The feed can also read from nuget.org. This is an **upstream source**. It keeps a copy of public packages you use.

How a deployment passes a gate:

1. The pipeline reaches a stage with a **deployment job** that names an environment.
2. Azure DevOps looks at the checks on that environment.
3. The stage waits. The approvers get a notification.
4. Someone approves, and the job starts. If someone rejects it, or time runs out, the stage does not run.
5. The environment saves which run was deployed, with its commits and work items.

```mermaid
flowchart LR
    B[Build stage] --> A[(Pipeline artifact)]
    A --> T[Deploy to Test]
    T --> C{Checks on Production}
    C -->|approved| P[Deploy to Production]
    C -->|rejected or timed out| X[Stage does not run]
    P --> H[(Environment history)]
```

The approval is **not** written in the YAML file. It is set on the environment in the web page. So a developer cannot remove it by editing the YAML.

## Code you would write at work

Deploy one artifact to Test, then to Production:

```yaml
# These stages come after the Build stage
- stage: Test
  jobs:
  - deployment: DeployApi
    environment: shop-test          # no approval on this one
    pool:
      vmImage: ubuntu-latest
    strategy:
      runOnce:
        deploy:
          steps:
          # A deployment job downloads the artifacts of this run by itself
          - task: AzureWebApp@1
            inputs:
              azureSubscription: sc-shop-test     # service connection name
              appName: app-shop-api-test
              package: $(Pipeline.Workspace)/api

- stage: Production
  dependsOn: Test
  condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))
  jobs:
  - deployment: DeployApi
    environment: shop-production    # the approval is set on this environment
    pool:
      vmImage: ubuntu-latest
    strategy:
      runOnce:
        deploy:
          steps:
          - task: AzureWebApp@1
            inputs:
              azureSubscription: sc-shop-prod     # different identity for production
              appName: app-shop-api
              package: $(Pipeline.Workspace)/api
```

Pack and push a NuGet package from a pipeline:

```yaml
steps:
- task: NuGetAuthenticate@1         # signs in to the feed, no password in the file
- script: dotnet pack src/Company.Logging -c Release -o out -p:PackageVersion=1.4.$(Build.BuildId)
- script: >
    dotnet nuget push "out/*.nupkg"
    --source "https://pkgs.dev.azure.com/my-org/_packaging/shared/nuget/v3/index.json"
    --api-key az
```

The feed needs some text for `--api-key`, but it does not use the value. The real sign-in comes from `NuGetAuthenticate`.

Use the feed in a project:

```xml
<!-- nuget.config, next to the .sln file -->
<configuration>
  <packageSources>
    <clear />  <!-- ignore feeds set on the developer's machine -->
    <add key="shared"
         value="https://pkgs.dev.azure.com/my-org/_packaging/shared/nuget/v3/index.json" />
  </packageSources>
</configuration>
```

Here nuget.org is not in the list. The feed brings public packages through its upstream source.

For Angular, an `.npmrc` file does the same work for your company's packages:

```text
@mycompany:registry=https://pkgs.dev.azure.com/my-org/_packaging/shared/npm/registry/
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| Shared DLL in a `lib` folder (old projects) | A copy in each repo. No version and no history. | "We replaced copied DLLs with NuGet packages in a private feed." |
| .NET Framework 4.x with `packages.config` | Works with Azure Artifacts. Restore with `nuget.exe`. | "Old projects can use the feed too. Only the restore command is different." |
| `PackageReference` and SDK-style projects | Restore with `dotnet restore` or MSBuild. | "We add the feed in `nuget.config` and restore as usual." |
| Classic release pipelines | Approvals before and after each stage, plus gates. | "In classic, we set pre-deployment approvals on the stage." |
| YAML pipelines | Approvals and checks on environments and other resources. | "In YAML, the approval lives on the environment, outside the file." |

To share one library with both old and new .NET apps, target `netstandard2.0`. See [.NET Standard and multi-targeting](../04-moving-to-modern-dotnet/dotnet-standard-and-multi-targeting.md).

## Interview questions

### Q1. What is Azure Artifacts, and why use it?

**Say this first:** Azure Artifacts is a private package store inside Azure DevOps. We use it to share our own NuGet and npm packages with versions. It also keeps copies of the public packages we use.

<details>
<summary>Deeper answer</summary>

It supports several types, such as NuGet, npm, Maven, Python and Universal Packages. Access is controlled by feed roles, such as reader and contributor.

The benefit is clear ownership. One team fixes the library and publishes 1.4.3. Other teams move to it when they are ready.

</details>

**Follow-ups:**
- How is it different from nuget.org?
- How do you decide when shared code should be a package?

**Avoid saying:** "It is where the build output goes." That is a pipeline artifact. A feed holds packages.

### Q2. What is the difference between a pipeline artifact and an Azure Artifacts package?

**Say this first:** A pipeline artifact is the output of one run, and later stages deploy it. An Azure Artifacts package is a versioned library in a feed, and other projects install it.

<details>
<summary>Deeper answer</summary>

Pipeline artifacts are deleted with their run, by the retention rules. Packages stay in the feed until a retention rule or a person removes them.

You may also hear **build artifacts**. That is the older way, with the `PublishBuildArtifacts` task. The `publish` keyword makes pipeline artifacts, which are faster in Azure DevOps Services.

</details>

**Follow-ups:**
- How long do you keep production artifacts?
- What happens if you need to roll back to a run that was deleted?

**Avoid saying:** "Both are the same because both are called artifacts." This is exactly what the question tests.

### Q3. What is an upstream source? Why does it help?

**Say this first:** An upstream source lets our feed read packages from another place, like nuget.org. The first time we use a package, the feed saves a copy. So builds work even if the public site has a problem.

<details>
<summary>Deeper answer</summary>

It also helps with security. In a **dependency confusion** attack, someone publishes a public package with the same name as your private one. If NuGet looks in both places, it may take the wrong one.

Use one feed with upstream sources, and `<clear />` in `nuget.config`. If you need several sources, use **package source mapping**. It says which package names may come from which source.

</details>

**Follow-ups:**
- What is dependency confusion?
- Who may save new public packages to the feed?

**Avoid saying:** "It only makes restore faster." The safety part is more important.

### Q4. Can you change a package after you publish it?

**Say this first:** No. A published version cannot be changed, and the number cannot be used again, even after a delete. I publish a new version with the fix.

<details>
<summary>Deeper answer</summary>

This rule keeps builds repeatable. Version 1.4.2 is the same today and next year.

Use **semantic versioning**: major, minor, patch. A breaking change moves the major number. A new feature moves the minor number. A fix moves the patch number.

For tests, publish a pre-release such as `1.5.0-beta.3`. **Views** help too. You can promote a tested version to the `@Release` view, and other teams read only from that view.

</details>

**Follow-ups:**
- What do you do with a version that has a serious bug?
- How do you choose the version number in the pipeline?

**Avoid saying:** "I delete it and push the same version again." The feed refuses it.

### Q5. What is an environment in Azure Pipelines?

**Say this first:** An environment is a named target like Test or Production. It keeps the history of what was deployed there. It is also the place where I set approvals and other checks.

<details>
<summary>Deeper answer</summary>

An environment can be only a name, which is enough for Azure App Service. It can also hold resources, such as virtual machines or a Kubernetes namespace. With virtual machines, an agent runs on each server. This is how you deploy to IIS on your own servers from YAML.

Only a **deployment job** can use an environment. A normal job does not record deployment history.

</details>

**Follow-ups:**
- How is it different from a stage?
- What replaced deployment groups?

**Avoid saying:** "An environment creates the servers." It only describes the target. Bicep or Terraform creates resources.

### Q6. How do you add an approval before production in YAML?

**Say this first:** I create an environment for production and add an approval check on it with the right people. The deployment job names that environment. When the run reaches the stage, it waits for a yes.

<details>
<summary>Deeper answer</summary>

Other useful checks on an environment:

| Check | What it does |
| --- | --- |
| Branch control | Only runs from allowed branches, such as `main`, can deploy |
| Business hours | Deploys only inside a set time |
| Exclusive lock | Only one run deploys at a time |
| Required template | The pipeline must use the company's template |
| Invoke REST API or Azure Function | Asks another system, such as a change ticket tool |

You can also put checks on a service connection or a variable group. Then the approval still holds if someone writes a new pipeline.

</details>

**Follow-ups:**
- Can the person who started the run approve it?
- What happens when nobody approves for a long time?

**Avoid saying:** "I write the approval in the YAML." Then anyone who can edit the file could remove it.

### Q7. What is a deployment job? How is it different from a normal job?

**Say this first:** A deployment job is a job made for releases. It names an environment, records the history and supports strategies like `runOnce` and `rolling`. It also downloads the artifacts by itself.

<details>
<summary>Deeper answer</summary>

It does **not** check out the source code by default. If you need a script from the repo, add `- checkout: self`.

Strategies:

- `runOnce`: deploy one time. This is the common one.
- `rolling`: update virtual machines in small groups.
- `canary`: send the change to a small part first. This one is for Kubernetes.

Each strategy has hooks, such as `preDeploy`, `deploy`, `routeTraffic` and `postRouteTraffic`. There is also `on: failure`, where you can put rollback steps.

</details>

**Follow-ups:**
- Why does your script file not exist in the deployment job?
- Where would you put a smoke test?

**Avoid saying:** "It is the same as a job with a different name." You lose the history and the checks with a normal job.

### Q8. How do you keep different settings for Test and Production?

**Say this first:** The artifact is the same. The settings come from variable groups, from App Service configuration or from Key Vault. Each stage uses its own group and its own service connection.

<details>
<summary>Deeper answer</summary>

```yaml
- stage: Production
  variables:
  - group: shop-production     # a group with the same names, other values
```

For .NET Framework, the release step can replace values in `web.config`, or a Web Deploy package can take parameters. For modern .NET, use App Service settings. They become environment variables and win over `appsettings.json`.

</details>

**Follow-ups:**
- Why use a separate service connection for production?
- How does Angular get its API URL?

**Avoid saying:** "We keep production passwords in `appsettings.Production.json`." Everyone with repo access can read them.

### Q9. How do you deploy with no downtime, using Azure DevOps and App Service?

**Say this first:** I deploy to a staging slot, not to production. I warm it up and run a smoke test. Then I swap the slots. If there is a problem, I swap back.

<details>
<summary>Deeper answer</summary>

A **slot** is a second live copy of your app inside the same App Service. Slots need the Standard tier or higher.

1. Deploy the artifact to the `staging` slot.
2. Call the health URL until it answers.
3. Wait for approval on the production environment.
4. Swap with the `AzureAppServiceManage` task or the Azure CLI.
5. Watch errors in Application Insights.

Mark settings that must not move, such as a test connection string, as **slot settings**. The database must work with both versions.

</details>

**Follow-ups:**
- What happens to users who are signed in during the swap?
- What can go wrong after a swap back?

**Avoid saying:** "The swap also rolls back the database." It only changes which app gets the traffic.

## Mistakes in real projects

1. **Approval by the same person who wrote the code.** The gate means nothing. Fix: block self-approval in the approval settings.
2. **The production service connection is open to all pipelines.** Anyone can write a new pipeline that deploys. Fix: give access to chosen pipelines and add a check on the connection.
3. **Private and public feeds both listed in `nuget.config`.** A fake public package can win. Fix: use one feed with upstream sources, or package source mapping.
4. **A breaking change in a patch version.** Other teams break after a small update. Fix: follow semantic versioning.
5. **Artifacts deleted too early.** You cannot roll back. Fix: keep the runs that went to production.

## Compare with

| | Approval on an environment | Pull request approval | Classic pre-deployment approval |
| --- | --- | --- | --- |
| Question it answers | Can this build go live now? | Is this code good? | Can this release go to this stage? |
| When | Before a stage runs | Before the merge | Before a release stage |
| Where it is set | Environment checks | Branch policy | Release pipeline stage |
| Who | Lead, QA, client | Developers | Lead, QA, client |

You usually want both a PR approval and a production approval.

## Where I used this

- Which shared packages does your company have? Where do they live?
- Who approves a production release in your team? What do they check first?
- Tell one story where an approval or a check stopped a bad release.
- How would you roll back your app today? Which artifact would you use?

## Remember this

- A pipeline artifact is one run's output. A feed holds versioned packages.
- A published package version never changes. Publish a new one.
- Approvals live on the environment, not in the YAML.
- Use a deployment job to get history, checks and strategies.
- One artifact goes through all environments. Settings come from outside.
