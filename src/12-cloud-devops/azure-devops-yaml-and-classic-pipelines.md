# Azure DevOps: YAML and classic pipelines

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A team made its build by clicking in a web page. One day, someone changes a build step. The next build fails. Nobody reviewed the change, and it is hard to see what changed.

Later, a hotfix is needed on last year's release branch. The build now has new steps that the old code does not support. It fails again.

YAML pipelines fix this. The build steps live in a file next to the code. They go through a pull request like any other change.

## The idea in plain words

Think of a family recipe.

- In one house, grandmother cooks from memory and changes things as she likes. You must stand in her kitchen to learn it. This is a **classic pipeline**.
- In another house, the recipe is written in a notebook. Each change is written down with a date. Anyone can cook it. This is a **YAML pipeline**.
- The dish can be the same. The difference is that one is written down and can be checked.

A **classic pipeline** is made in the web editor, with separate build and release parts. A **YAML pipeline** is a text file, usually `azure-pipelines.yml`, stored in your repo.

## How it works

A YAML pipeline has levels, from big to small:

1. **Trigger.** What starts the run, such as a push to `main`.
2. **Stage.** A big part of the work, such as Build, Test or Production.
3. **Job.** A group of steps that runs on one agent. Jobs in a stage run in parallel unless you add `dependsOn`.
4. **Step.** One script or one task. Steps run in order.
5. **Task.** A ready-made step from Microsoft or the Marketplace, such as `DotNetCoreCLI@2`. The number after `@` is the major version.

An **agent** is the machine that runs the job. An **agent pool** is a group of agents.

- **Microsoft-hosted agent:** a clean virtual machine for each job. It is deleted after the job.
- **Self-hosted agent:** your own machine. You install the tools and keep it safe and updated.

```mermaid
flowchart LR
    T[Push to main] --> B
    subgraph B[Stage: Build]
      J1[Job: API]
      J2[Job: Angular]
    end
    B --> A[(Artifacts)]
    A --> S1[Stage: Test]
    S1 --> S2[Stage: Production]
```

In classic, the same work has two parts. A **build pipeline** makes the artifact. A **release pipeline** takes the artifact through stages such as Dev, QA and Prod.

## Code you would write at work

A build for a modern .NET API and an Angular app:

```yaml
# azure-pipelines.yml
trigger:
  branches:
    include: [ main ]

pool:
  vmImage: ubuntu-latest

variables:
  buildConfiguration: Release

stages:
- stage: Build
  jobs:
  - job: Api
    steps:
    - task: UseDotNet@2
      inputs:
        version: 10.0.x        # the SDK version your project needs
    - script: dotnet restore
      displayName: Restore
    - script: dotnet build -c $(buildConfiguration) --no-restore
      displayName: Build
    - task: DotNetCoreCLI@2     # this task also publishes test results
      displayName: Test
      inputs:
        command: test
        arguments: -c $(buildConfiguration) --no-build
    - script: dotnet publish src/Shop.Api -c $(buildConfiguration) -o $(Build.ArtifactStagingDirectory)/api
      displayName: Publish
    - publish: $(Build.ArtifactStagingDirectory)/api
      artifact: api             # later stages download this

  - job: Web                    # runs at the same time as Api
    steps:
    - task: UseNode@1
      inputs:
        version: 24.x           # use a version your Angular supports
    - script: npm ci
      workingDirectory: web
    - script: npm run build
      workingDirectory: web
    - publish: web/dist
      artifact: web
```

A build for a .NET Framework 4.x web app needs a Windows agent:

```yaml
pool:
  vmImage: windows-latest       # MSBuild and .NET Framework need Windows

steps:
- task: NuGetToolInstaller@1
- task: NuGetCommand@2
  inputs:
    restoreSolution: '**/*.sln'
- task: VSBuild@1
  inputs:
    solution: '**/*.sln'
    configuration: Release
    # Create a Web Deploy package for IIS
    msbuildArgs: >-
      /p:DeployOnBuild=true /p:WebPublishMethod=Package
      /p:PackageAsSingleFile=true
      /p:PackageLocation="$(Build.ArtifactStagingDirectory)"
- task: VSTest@2
  inputs:
    testAssemblyVer2: |
      **\*Tests.dll
      !**\obj\**
- publish: $(Build.ArtifactStagingDirectory)
  artifact: web-package
```

If the project targets .NET Framework 4.6.1, the agent may not have that targeting pack. A **targeting pack** holds the files needed to compile for one version. Install it on a self-hosted agent, or move the project to 4.8.

A **template** lets many pipelines share the same steps:

```yaml
# templates/dotnet-build.yml
parameters:
- name: project
  type: string
steps:
- script: dotnet build ${{ parameters.project }} -c Release

# In azure-pipelines.yml:
# steps:
# - template: templates/dotnet-build.yml
#   parameters:
#     project: src/Shop.Api
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| TFS XAML builds (very old) | A workflow file edited in Visual Studio. No longer supported. | "I know the name. It was replaced by the web build editor." |
| Classic build and release | Made in the web editor. Still works, but new features go to YAML. An admin can block creating new ones. | "Our old .NET Framework project uses classic. We move to YAML when we touch it." |
| YAML pipelines | Build and deploy stages in one file in the repo. | "All new pipelines are YAML, so changes get reviewed." |
| .NET Framework 4.x apps | Windows agent, `NuGetCommand`, `VSBuild`, `VSTest`. | "We need `windows-latest` or our own Windows agent." |
| .NET Core and modern .NET apps | Any agent, `dotnet` commands. | "We build on Linux agents. They are often faster to run." |

Task versions change. Check the task page for the latest number.

## Interview questions

### Q1. What is the difference between YAML and classic pipelines?

**Say this first:** Classic pipelines are made by clicking in the web editor. YAML pipelines are a file in the repo. With YAML, changes go through a PR, each branch has its own version, and I can reuse templates.

<details>
<summary>Deeper answer</summary>

Classic has separate build and release pipelines. YAML puts build and deployment in one file with stages. Classic is easy to start with, and its release screen is very clear. But its history is separate from the code.

Some classic features look different in YAML. Approvals are set on an **environment**, not in the file. Deployment groups become virtual machines in an environment.

</details>

**Follow-ups:**
- How do you move a classic pipeline to YAML?
- When would you leave a classic pipeline as it is?

**Avoid saying:** "Classic pipelines do not work any more." They still work. Microsoft suggests YAML for new work.

### Q2. Explain stages, jobs, steps and tasks.

**Say this first:** A stage is a big part, like Build or Production. A stage has jobs, and each job runs on one agent. A job has steps, which run in order. A task is a ready-made step.

<details>
<summary>Deeper answer</summary>

Default order:

- Stages run one after another.
- Jobs in a stage run in parallel, if you have enough parallel jobs.
- Steps in a job run one after another.

Each job starts on a fresh agent when you use Microsoft-hosted agents. So files from one job are not there in the next. You must publish an artifact and download it.

</details>

**Follow-ups:**
- How do you make two stages run in parallel?
- How do you pass a file from one job to another?

**Avoid saying:** "All jobs share the same folder." They may run on different machines.

### Q3. What are Microsoft-hosted and self-hosted agents? When do you use each?

**Say this first:** Microsoft-hosted agents are clean virtual machines that Microsoft manages. Self-hosted agents are our own machines. I use hosted by default, and self-hosted when I need a private network, special software or a faster cache.

<details>
<summary>Deeper answer</summary>

| | Microsoft-hosted | Self-hosted |
| --- | --- | --- |
| Setup and updates | Microsoft | You |
| State | New machine for each job | Files stay from the last job |
| Private servers | Cannot reach them directly | Can reach them, if inside the network |
| Common reason | Normal builds | Old SDKs, on-premises IIS, large repos |

Self-hosted agents need care. Old files can break a build, and untrusted code can stay on the machine.

</details>

**Follow-ups:**
- How would you deploy to an IIS server with no public access?
- What is a scale set agent?

**Avoid saying:** "Self-hosted is always cheaper." You also pay for the machine and the time to look after it.

### Q4. What are the three ways to write a variable in YAML?

**Say this first:** `$(name)` is macro syntax, and it is filled in just before a task runs. `${{ }}` is a template expression, filled in before the run starts. `$[ ]` is a runtime expression, used in conditions and variables.

<details>
<summary>Deeper answer</summary>

| Syntax | When it is read | Typical use |
| --- | --- | --- |
| `${{ parameters.env }}` | When the YAML is compiled | Templates, parameters, adding or removing steps |
| `$(Build.BuildId)` | Before each task runs | Inputs and scripts |
| `$[ variables.isMain ]` | When a job or stage starts | Conditions, output from earlier jobs |

If a `$(name)` variable does not exist, the text stays as it is. You then see `$(name)` in the log. That is a good hint when you debug.

</details>

**Follow-ups:**
- What is the difference between a variable and a parameter?
- How do you pass a variable from one job to the next?

**Avoid saying:** "They are all the same." A value created during the run is not known to `${{ }}`.

### Q5. How do you run a step only for the main branch?

**Say this first:** I add a `condition` on the step, job or stage. It checks the source branch. I keep `succeeded()` in the condition, so it does not run after a failure.

<details>
<summary>Deeper answer</summary>

```yaml
- stage: Production
  dependsOn: Test
  condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))
```

If you write your own condition without `succeeded()`, the default check is replaced. The stage could then run even when Test failed.

Other useful checks are `always()`, `failed()` and `succeededOrFailed()`. For example, publish test results with `succeededOrFailed()`.

</details>

**Follow-ups:**
- How do you skip the build for docs changes?
- What does `[skip ci]` in a commit message do?

**Avoid saying:** "I make a second pipeline for main." One condition is enough.

### Q6. How do you use secrets in a pipeline?

**Say this first:** I keep secrets in Azure Key Vault and connect them through a variable group or the Key Vault task. In YAML I only use the variable name. Secrets are masked in the logs.

<details>
<summary>Deeper answer</summary>

A **variable group** is a named set of variables that many pipelines can share. It can read values from Key Vault.

Secret variables are not given to scripts automatically. You must map them:

```yaml
- script: ./deploy.sh
  env:
    DB_PASSWORD: $(dbPassword)   # without this line, the script cannot see it
```

To sign in to Azure, use a **service connection** with workload identity federation. It is a saved, safe link to Azure that needs no stored password.

</details>

**Follow-ups:**
- Who can use a variable group?
- Why should you not `echo` a secret to test it?

**Avoid saying:** "I put the password in the YAML, the repo is private." It stays in Git history for ever.

### Q7. How do you share pipeline code across many projects?

**Say this first:** I use templates. A template is a YAML file with parameters. I keep common templates in one repo, and other pipelines refer to it with a fixed tag.

<details>
<summary>Deeper answer</summary>

```yaml
resources:
  repositories:
  - repository: templates
    type: git
    name: Platform/pipeline-templates
    ref: refs/tags/v2          # a fixed tag, so a change does not surprise us

steps:
- template: dotnet-build.yml@templates
  parameters:
    project: src/Shop.Api
```

There are two kinds. **Include** templates add steps, jobs or stages. **Extends** templates control the whole pipeline. A company can require an extends template, so every pipeline runs the security scan.

</details>

**Follow-ups:**
- What is the difference between a template and a variable group?
- What is the risk of pointing to `main` of the template repo?

**Avoid saying:** "We copy the YAML to each repo." One fix then needs 30 pull requests.

### Q8. How do you move a classic pipeline to YAML?

**Say this first:** I move the build first and the release later. In the classic editor, "View YAML" or the export option gives me a start. Then I run both side by side, compare the artifacts, and switch when they match.

<details>
<summary>Deeper answer</summary>

1. List the steps, variables, service connections and triggers.
2. Export the build steps to YAML and clean them.
3. Move secrets to a variable group or Key Vault.
4. Turn each release stage into a YAML stage with a deployment job.
5. Create environments and set approvals on them.
6. Run the old and new pipelines together for one or two releases.
7. Disable the classic pipeline. Do not delete it on the first day.

Variables and triggers often do not come across in the export. Check them by hand.

</details>

**Follow-ups:**
- What did not move as it was?
- How did you get the team to accept the change?

**Avoid saying:** "I would rewrite all pipelines in one weekend." One small app first is safer.

### Q9. A pipeline works for you locally but fails on the agent. How do you debug it?

**Say this first:** I read the first error in the log, not the last one. Then I compare tool versions, because the agent may have a different SDK. If needed, I run again with `system.debug` set to true.

<details>
<summary>Deeper answer</summary>

Common causes:

- A different .NET SDK or Node version. Fix it with `UseDotNet`, `global.json` or `UseNode`.
- A file on your machine that was never committed.
- File name case. Linux treats `Order.cs` and `order.cs` as different files.
- A private feed that needs a sign-in step.
- A wrong path. Print the folder with `ls` or `dir`.

</details>

**Follow-ups:**
- What does `global.json` do?
- How do you see what is installed on a hosted agent?

**Avoid saying:** "It works on my machine, so it is a DevOps problem." The difference between the machines is the thing to find.

## Mistakes in real projects

1. **Using `pr:` with Azure Repos.** It is ignored there. Fix: add a build validation policy on the branch.
2. **A custom condition without `succeeded()`.** Production deploys after a failed test stage. Fix: always write `and(succeeded(), ...)`.
3. **Building again in each stage.** QA and production get different files. Fix: publish one artifact and download it in later stages.
4. **Depending on what `latest` images have.** An image update breaks the build. Fix: install the exact SDK in the pipeline.
5. **One long script step.** The log does not show which part failed. Fix: use small steps with a clear `displayName`.

## Compare with

| | YAML pipeline | Classic pipeline |
| --- | --- | --- |
| Where it lives | In the repo | In Azure DevOps only |
| Review of changes | Pull request | History page, no review |
| Per-branch version | Yes | No |
| Build and release | One file, many stages | Two separate parts |
| Reuse | Templates | Task groups |
| Approvals | On environments | On release stages |
| Server groups | VMs in an environment | Deployment groups |

## Where I used this

- Is your current pipeline YAML or classic? Who changes it?
- Which steps does your .NET Framework build have? Why does it need Windows?
- Tell one story of a build that failed only on the agent. What was the cause?
- What did you do to make a pipeline faster or safer?

## Remember this

- Order: trigger, stage, job, step. A task is a ready-made step.
- Each hosted job gets a clean machine. Share files with artifacts.
- `${{ }}` before the run, `$( )` before the task, `$[ ]` at runtime.
- .NET Framework builds need Windows. Modern .NET builds run anywhere.
- Classic still works, but YAML is reviewed, versioned and reusable.
