# GitHub Actions

> Type: A · Level: Mid · Asked in: backend, frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Your team keeps its code on GitHub. A developer opens a pull request. The reviewer must download the branch, build it and run the tests by hand. On a busy day, the reviewer skips this. A broken change goes into `main`.

You could use a separate build server. But then someone must set it up, update it and connect it to GitHub.

GitHub Actions runs the build inside GitHub itself. The result shows on the pull request in a few minutes.

## The idea in plain words

Think of the staff in a housing society.

- A bell rings when a visitor comes, or at 7 AM each day. This is the **event**.
- The notice board says what to do for each bell. This is the **workflow**.
- Each duty, such as security or cleaning, is a **job**. Different people can do them at the same time.
- Each duty has small actions in order. These are the **steps**.
- The person who does the duty is the **runner**.

**GitHub Actions** is the CI/CD tool built into GitHub. A **workflow** is a YAML file in `.github/workflows`. It runs jobs when an event happens in the repo.

## How it works

1. **Event.** Something happens: a push, a pull request, a schedule or a button click.
2. **Workflow.** GitHub finds the workflow files that listen to this event.
3. **Jobs.** Each job gets its own runner. Jobs run in parallel unless one `needs` another.
4. **Steps.** Steps run in order on the same runner. So they share files.
5. **Action.** A step can run a command with `run`, or use a ready-made action with `uses`. An **action** is a small reusable program, such as `actions/checkout`.
6. **Result.** The PR shows a green or red check.

A **runner** is the machine for the job. **GitHub-hosted** runners are clean machines with Linux, Windows or macOS. **Self-hosted** runners are your own machines.

```mermaid
flowchart LR
    E[Event: pull request] --> W[Workflow file]
    W --> J1[Job: api on Linux]
    W --> J2[Job: web on Linux]
    J1 --> D[Job: deploy, needs both]
    J2 --> D
    D --> G{Environment rules}
    G --> P[Azure App Service]
```

## Code you would write at work

Build and test a .NET API and an Angular app on each PR:

```yaml
# .github/workflows/ci.yml
name: CI
on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read            # give the token only what it needs

concurrency:
  group: ci-${{ github.ref }}
  # a new push stops the old PR run, but never a deploy from main
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}

jobs:
  api:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-dotnet@v4
        with:
          dotnet-version: 10.0.x
      - run: dotnet restore
      - run: dotnet build -c Release --no-restore
      - run: dotnet test -c Release --no-build
      - run: dotnet publish src/Shop.Api -c Release -o out/api
      - uses: actions/upload-artifact@v4   # jobs do not share a disk
        with:
          name: api
          path: out/api

  web:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: web
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 24        # use a version your Angular supports
          cache: npm              # keeps the npm download cache between runs
          cache-dependency-path: web/package-lock.json
      - run: npm ci
      - run: npm test -- --watch=false
      - run: npm run build
```

Deploy to Azure App Service with no stored password. Add this job to the same file:

```yaml
  deploy:
    needs: [api, web]
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    environment: production       # approval rules are set on this environment
    permissions:
      id-token: write             # lets the job ask for an OIDC token
      contents: read
    steps:
      - uses: actions/download-artifact@v4
        with:
          name: api
          path: api
      - uses: azure/login@v2
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
      - uses: azure/webapps-deploy@v3
        with:
          app-name: app-shop-api
          package: api
```

These action versions were common when this page was written. Check each action's page for the latest one.

A .NET Framework 4.x build needs a Windows runner:

```yaml
jobs:
  build:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v4
      - uses: microsoft/setup-msbuild@v2   # puts msbuild on the PATH
      - uses: nuget/setup-nuget@v2
      - run: nuget restore Shop.sln
      - run: msbuild Shop.sln /p:Configuration=Release
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | `windows-latest` runner, `nuget restore`, `msbuild`. | "Classic projects need a Windows runner and MSBuild." |
| .NET Core and modern .NET | Any runner, `setup-dotnet` and the `dotnet` CLI. | "We build on Linux and set the SDK version in the workflow or in `global.json`." |
| Angular (older, with Karma) | Tests need a headless Chrome browser. | "We ran `ng test` with ChromeHeadless and watch turned off." |
| Angular 21 and later | New projects use Vitest by default. | "New Angular tests run with Vitest, so many of them do not need a real browser." |
| Actions themselves | Each action has its own major version, such as `@v4`. Old ones stop working after some time. | "We let Dependabot open PRs for new action versions." |

## Interview questions

### Q1. What is GitHub Actions, and what are its main parts?

**Say this first:** It is the CI/CD tool built into GitHub. An event starts a workflow. A workflow has jobs, a job has steps, and each job runs on a runner. Steps run commands or use ready-made actions.

<details>
<summary>Deeper answer</summary>

It can do more than CI/CD. Teams also use it to label issues, run nightly checks or publish documents. This works because almost any event in GitHub can start a workflow.

</details>

**Follow-ups:**
- Where is the workflow file saved?
- What is the difference between an action and a workflow?

**Avoid saying:** "An action is the same as a workflow." An action is one reusable step. A workflow is the full process.

### Q2. How is GitHub Actions different from Azure Pipelines?

**Say this first:** Both use YAML and can build and deploy .NET apps. Azure Pipelines has stages and stronger release controls, like many kinds of checks. GitHub Actions sits next to the code in GitHub and has a very large marketplace.

<details>
<summary>Deeper answer</summary>

| Idea | Azure Pipelines | GitHub Actions |
| --- | --- | --- |
| File | `azure-pipelines.yml` | `.github/workflows/*.yml` |
| Big parts | Stages, jobs, steps | Jobs, steps (no stages) |
| Machine | Agent | Runner |
| Ready-made step | Task | Action |
| Order | `dependsOn` | `needs` |
| Reuse | Templates | Reusable workflows and composite actions |
| Azure sign-in | Service connection | `azure/login` with OIDC |
| Shared settings | Variable groups | Secrets and variables at org, repo or environment level |

</details>

**Follow-ups:**
- Your code is in GitHub. Can you still use Azure Pipelines?
- Which one would you choose for a new project?

**Avoid saying:** "Microsoft owns both, so they are the same." They are separate products with different features.

### Q3. Which events can start a workflow?

**Say this first:** The common ones are `push`, `pull_request`, `schedule` and `workflow_dispatch`. The last one adds a manual Run button. I can filter by branch and by path.

<details>
<summary>Deeper answer</summary>

```yaml
on:
  push:
    branches: [main]
    paths: ['src/**']        # skip the run when only docs change
  schedule:
    - cron: '30 1 * * *'     # 01:30 UTC, which is 7:00 AM in India
  workflow_dispatch:
    inputs:
      environment:
        type: choice
        options: [test, production]
```

A schedule uses UTC by default and runs from the default branch. It may start late when GitHub is busy.

</details>

**Follow-ups:**
- How do you start one workflow after another?
- What happens if a required check is skipped by a path filter?

**Avoid saying:** "It runs only on push." Many events can start it.

### Q4. How do you pass data between jobs?

**Say this first:** Each job runs on a different machine, so files are not shared. For files, I upload and download an artifact. For small values, I use job outputs.

<details>
<summary>Deeper answer</summary>

```yaml
jobs:
  build:
    runs-on: ubuntu-latest
    outputs:
      version: ${{ steps.ver.outputs.version }}
    steps:
      - id: ver
        run: echo "version=1.4.${{ github.run_number }}" >> "$GITHUB_OUTPUT"
  deploy:
    needs: build            # needed to read the output
    runs-on: ubuntu-latest
    steps:
      - run: echo "Deploying ${{ needs.build.outputs.version }}"
```

A **cache** is different from an artifact. A cache makes the next run faster and may be missing. An artifact is a result you need.

</details>

**Follow-ups:**
- What is `GITHUB_ENV` used for?
- When do you use a cache, and when an artifact?

**Avoid saying:** "The next job can read the same folder." Only steps in the same job share files.

### Q5. How do you keep secrets safe in GitHub Actions?

**Say this first:** I store them as GitHub secrets, at repo, environment or organization level. For Azure, I use OIDC, so there is no stored password. I also give the workflow token only the rights it needs.

<details>
<summary>Deeper answer</summary>

**OIDC** (OpenID Connect) here means GitHub gives the job a short-lived token. Azure trusts tokens from your repo and branch, and gives access for a short time. Nothing can leak later.

`GITHUB_TOKEN` is a token that GitHub makes for each run. Limit it with the `permissions` block.

Secrets are not given to workflows from **fork** pull requests with the `pull_request` event. A fork is another person's copy of your repo.

</details>

**Follow-ups:**
- What is the risk of `pull_request_target`?
- How do you use Key Vault with GitHub Actions?

**Avoid saying:** "Secrets are hidden in logs, so they are always safe." A changed form, like base64 text, may not be masked.

### Q6. How do you add an approval before production?

**Say this first:** I create an environment called production and add required reviewers to it. The deploy job names that environment. The job waits until a reviewer approves.

<details>
<summary>Deeper answer</summary>

An environment can also have a wait timer, allowed branches and its own secrets. So the production secret is not visible to other jobs.

Some of these rules depend on your GitHub plan, mainly for private repos. Check this before you promise it to the team.

</details>

**Follow-ups:**
- Can the person who started the run approve it?
- How is this different from a branch protection rule?

**Avoid saying:** "We control it by telling people not to click Run." A rule in the tool is safer.

### Q7. How do you reuse workflow code?

**Say this first:** There are two ways. A reusable workflow shares whole jobs, and I call it with `uses` at the job level. A composite action shares a group of steps, and I call it as one step.

<details>
<summary>Deeper answer</summary>

```yaml
# The shared workflow starts with: on: workflow_call
jobs:
  build:
    uses: my-org/workflows/.github/workflows/dotnet-build.yml@v2
    with:
      project: src/Shop.Api
    secrets: inherit
```

| | Reusable workflow | Composite action |
| --- | --- | --- |
| Shares | Full jobs | Steps inside a job |
| Chooses the runner | Yes | No, uses the caller's runner |
| Good for | The same pipeline in many repos | A short setup used in many jobs |

</details>

**Follow-ups:**
- What is a matrix build?
- How do you version shared workflows?

**Avoid saying:** "I copy the file to every repo." One small fix must then be done many times.

### Q8. What is a matrix strategy?

**Say this first:** A matrix runs the same job many times with different values. For example, I can test a library on Windows and Linux, with two .NET versions, from one job definition.

<details>
<summary>Deeper answer</summary>

```yaml
strategy:
  fail-fast: false            # let the others finish if one fails
  matrix:
    os: [ubuntu-latest, windows-latest]
    dotnet: ['8.0.x', '10.0.x']
runs-on: ${{ matrix.os }}
```

This makes 2 x 2 = 4 jobs. It is useful for libraries. A normal web app usually runs in one environment, so it does not need this.

</details>

**Follow-ups:**
- How do you leave out one combination?
- What does it do to the cost?

**Avoid saying:** "Matrix makes one job faster." It makes more jobs. They may run in parallel.

### Q9. Is it safe to use any action from the marketplace?

**Say this first:** No. An action is someone else's code, and it can read my source and my secrets. I use known publishers and pin the action to a full commit ID, because a tag can be moved.

<details>
<summary>Deeper answer</summary>

```yaml
- uses: some-org/some-action@<full-commit-sha>   # v3.1.0
```

- Read the source of small, unknown actions.
- Limit which actions the organization allows.
- Use Dependabot to update pinned versions.
- Keep `permissions` small, so a bad action can do less damage.

Also be careful with text from users, such as a PR title. Do not put `${{ github.event.pull_request.title }}` directly inside a `run` script. It can run as a command. Pass it through `env` instead.

</details>

**Follow-ups:**
- What is a supply chain attack?
- Why is a self-hosted runner dangerous for a public repo?

**Avoid saying:** "It is on the marketplace, so GitHub has checked it." GitHub does not review all the code.

## Mistakes in real projects

1. **No `permissions` block.** The token may have more rights than the job needs. Fix: set `contents: read` at the top and add more only where needed.
2. **Azure passwords stored for years as secrets.** They leak or expire. Fix: use `azure/login` with OIDC.
3. **Every push starts a full run, and old runs continue.** You waste minutes. Fix: add `concurrency` with `cancel-in-progress` for CI. Do not cancel a running deploy.
4. **Public repo with a self-hosted runner.** A stranger's PR can run code on your machine. Fix: use GitHub-hosted runners for public repos.
5. **The check is not required.** People merge with a red build. Fix: make the check required in branch protection rules.

## Compare with

| | GitHub Actions | Azure Pipelines | Jenkins |
| --- | --- | --- | --- |
| Setup | None, built into GitHub | Small, in Azure DevOps | You host and update it |
| File | YAML workflows | YAML or classic | Jenkinsfile (Groovy) |
| Extra parts | Marketplace actions | Tasks and extensions | Plugins |
| Best fit | Code on GitHub | Microsoft companies, strong release control | Teams with old, custom setups |

## Where I used this

- Did you use GitHub Actions at work or in a personal project? What did it build?
- If you use only Azure DevOps, how would you write the same pipeline here?
- Which checks did you make required on a pull request?
- How did your workflow sign in to Azure?

## Remember this

- Event, workflow, job, step. The runner is the machine.
- Jobs do not share files. Use artifacts for files and outputs for values.
- `needs` sets the order. Without it, jobs run in parallel.
- Sign in to Azure with OIDC, not a stored password.
- Pin outside actions to a commit ID and keep `permissions` small.
