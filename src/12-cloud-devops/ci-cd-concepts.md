# CI/CD concepts

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A team releases once a month. One developer builds the project on their own laptop. They copy the DLL files to the server by hand. They edit `web.config` on the server.

One Friday, they forget one DLL. The site goes down. Nobody can repeat the exact steps, and nobody knows which code is live.

CI/CD fixes this. A machine builds, tests and deploys the code the same way every time.

## The idea in plain words

Think of a sweet shop that packs boxes for a festival.

- Every new batch is tasted at once, not at the end of the day. This is **continuous integration**.
- A good batch is packed and sealed, ready to send. This is **continuous delivery**.
- If sealed boxes leave the shop on their own, with nobody saying "send", this is **continuous deployment**.
- The sealed box is the **artifact**. Nobody opens it and changes the sweets on the way.

**Continuous integration (CI)** means developers merge small changes often, and each change is built and tested automatically.

**Continuous delivery** means every good build is ready to go live, and a person decides when. **Continuous deployment** means every good build goes live automatically.

## How it works

A **pipeline** is the list of automatic steps from code to a running app.

1. **Trigger.** A push or a pull request starts the pipeline.
2. **Restore.** It downloads NuGet and npm packages.
3. **Build.** It compiles the .NET API and builds the Angular app.
4. **Test.** It runs unit tests, lint and other checks. A failure stops the pipeline.
5. **Publish an artifact.** The output is saved once, with a build number. An **artifact** is the packed result of a build, such as a zip or a container image.
6. **Deploy to test.** The artifact goes to a test environment. Integration or smoke tests run there.
7. **Approve.** In continuous delivery, a person approves production.
8. **Deploy to production.** The **same** artifact goes live with production settings.
9. **Check and roll back.** Health checks run. If they fail, the old version comes back.

```mermaid
flowchart LR
    P[Push or PR] --> B[Build]
    B --> T[Unit tests and checks]
    T --> A[Publish artifact]
    A --> D1[Deploy to test]
    D1 --> S[Smoke tests]
    S --> G{Approval}
    G --> D2[Deploy to production]
    D2 --> H{Healthy?}
    H -->|no| R[Roll back]
```

Two rules matter most:

- **Build once, deploy many.** Do not build again for production. A new build may pick up something different.
- **Keep settings outside the artifact.** The same package runs in test and production. Only the configuration changes.

## Code you would write at work

The core steps are normal commands. You can run them on your own machine too.

For modern .NET and Angular:

```bash
# API (.NET 8 and later)
dotnet restore --locked-mode          # fails if packages differ from the lock file
dotnet build -c Release --no-restore
dotnet test  -c Release --no-build
dotnet publish src/Shop.Api -c Release -o out/api   # this folder is the artifact

# Angular
npm ci                                # exact versions from package-lock.json
npm run lint
npm test -- --watch=false             # run once, do not wait for file changes
npm run build
```

`--locked-mode` needs a `packages.lock.json` file in the project. If you do not use lock files, leave it out.

For .NET Framework 4.x, you need Windows, NuGet and MSBuild:

```bat
nuget restore Shop.sln
msbuild Shop.sln /p:Configuration=Release /p:DeployOnBuild=true ^
  /p:WebPublishMethod=Package /p:PackageAsSingleFile=true
vstest.console.exe Shop.Tests\bin\Release\Shop.Tests.dll
```

A smoke test after deploy. A **smoke test** is a very small check that the app is alive:

```bash
# Try for about one minute, because the app may need time to start
for i in $(seq 1 12); do
  if curl --fail --silent https://shop-test.example.com/health; then exit 0; fi
  sleep 5
done
exit 1   # a non-zero exit code fails the pipeline
```

A database change also goes through the pipeline. With EF Core you can create a script that is safe to run again:

```bash
# --idempotent: the script checks which migrations already ran
dotnet ef migrations script --idempotent -o out/db/migrate.sql
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | Build with MSBuild on a Windows agent. Deploy with Web Deploy to IIS. Settings change with `web.config` transforms or release variables. | "We built a Web Deploy package once and set the values at release time." |
| .NET Core and modern .NET | Build with the `dotnet` CLI on Linux or Windows. Settings come from environment variables and `appsettings.json`. | "The same package runs everywhere. Environment variables change the settings." |
| AngularJS | Often built with Gulp, Grunt or webpack, or with no build at all. | "We added a build step to bundle and minify the files." |
| Angular 2 and later | `ng build` makes static files. API URLs are often fixed at build time in environment files. | "We load a runtime config file, so one build works in all environments." |

The CI/CD ideas are the same for every version.

## Interview questions

### Q1. What is the difference between continuous integration, delivery and deployment?

**Say this first:** CI means every change is built and tested automatically. Continuous delivery means each good build is ready for production, but a person approves it. Continuous deployment removes that manual step, so each good build goes live.

<details>
<summary>Deeper answer</summary>

The only difference between the last two is the final button. Continuous deployment needs strong tests, monitoring and fast rollback. Many Indian service projects use continuous delivery, because the client wants to approve each release.

</details>

**Follow-ups:**
- Which one does your project use?
- What must be ready before you remove the manual approval?

**Avoid saying:** "CI/CD means Azure DevOps." That is one tool. CI/CD is the practice.

### Q2. Explain the CI/CD pipeline in your project.

**Say this first:** When we raise a PR, the pipeline restores, builds and runs unit tests. After the merge, it publishes one artifact and deploys it to the test environment. After QA and an approval, the same artifact goes to production.

<details>
<summary>Deeper answer</summary>

Give the interviewer real details:

- Tool: for example Azure DevOps YAML or classic pipelines.
- Agent: Windows for .NET Framework, Linux or Windows for modern .NET.
- Checks: unit tests, lint, code coverage, security scan.
- Target: IIS on a virtual machine, or Azure App Service.
- Secrets: from Azure Key Vault or secret variables.
- Rollback: deploy the last good artifact again, or swap slots back.

</details>

**Follow-ups:**
- How long does it take, and how did you make it faster?
- What happens when a test fails?

**Avoid saying:** "The DevOps team handles that." Say what you know about the flow, even if you did not build it.

### Q3. Why should you build once and deploy the same artifact everywhere?

**Say this first:** Because I want production to run exactly what QA tested. If I build again, a package version or a tool version may change. With one artifact, only the settings are different.

<details>
<summary>Deeper answer</summary>

It also makes rollback easy. The old artifact is still stored, so you deploy it again.

Angular needs care here. If the API URL is in an environment file, it is fixed inside the JavaScript at build time. Then you need one build per environment. A better way is to load a small `config.json` file when the app starts.

</details>

**Follow-ups:**
- How do you change settings per environment in .NET and in Angular?
- Where are artifacts stored, and for how long?

**Avoid saying:** "We build from the production branch for production." That gives you a package nobody tested.

### Q4. What are blue-green, canary and rolling deployments?

**Say this first:** Blue-green has two full environments, and traffic switches from old to new. Canary sends a small part of the users to the new version first. Rolling replaces servers a few at a time.

<details>
<summary>Deeper answer</summary>

| Way | How it works | Good | Cost |
| --- | --- | --- | --- |
| Blue-green | Switch all traffic at once | Very fast rollback | Two environments |
| Canary | 5%, then 25%, then all | Few users see a bug | Needs good monitoring |
| Rolling | Replace instances in groups | No extra environment | Both versions run together for a while |

Azure App Service **deployment slots** give you blue-green. You deploy to a staging slot, warm it up, then swap. Slots can also send a percentage of traffic, which works like a canary.

</details>

**Follow-ups:**
- What happens to the database when two versions run together?
- Which one do you use, and why?

**Avoid saying:** "Blue-green means zero risk." Both versions often share one database, so a bad schema change breaks both.

### Q5. How do you handle database changes in CI/CD?

**Say this first:** Schema changes are in source control as migrations or scripts. The pipeline runs them as a separate step before the app deploys. I make each change work with both the old and the new code.

<details>
<summary>Deeper answer</summary>

Use the **expand and contract** way to rename a column:

1. Expand: add the new column. The old code still works.
2. Deploy code that writes to both columns.
3. Copy the old data to the new column.
4. Deploy code that reads only the new column.
5. Contract: drop the old column in a later release.

Running `Database.Migrate()` when the app starts is risky with many instances. The app also needs strong database rights for it. A script or a migration bundle in the pipeline is safer.

</details>

**Follow-ups:**
- How do you roll back a database change?
- What is a DACPAC?

**Avoid saying:** "We run the SQL by hand after the deploy." It gets forgotten, and environments become different.

### Q6. How do you roll back a bad release?

**Say this first:** The fastest way is to deploy the last good artifact or swap the slot back. If only one feature is bad, I turn off its feature flag. Then I fix the cause and release again through the pipeline.

<details>
<summary>Deeper answer</summary>

Rollback of code is easy. Rollback of data is hard. If the new version already changed the data, the old code may not understand it. That is why database changes must stay compatible with the older version.

Sometimes **roll forward** is better. It means you release a small fix instead of going back.

</details>

**Follow-ups:**
- Who decides to roll back, and by what signal?
- When is roll forward the better choice?

**Avoid saying:** "I restore the database backup." You lose every order made after the backup.

### Q7. How do you keep secrets safe in a pipeline?

**Say this first:** Secrets never go into code or YAML files. I keep them in Azure Key Vault or in secret pipeline variables. Where possible, the pipeline and the app use an identity, so there is no password at all.

<details>
<summary>Deeper answer</summary>

- The app reads secrets with a **managed identity**. This is an Azure identity that Azure manages for the app.
- The pipeline signs in to Azure with **workload identity federation**. It uses short-lived tokens and stores no secret.
- Give each identity only the rights it needs.
- Do not print secrets in logs. Masking helps, but it can miss changed forms of the value.

</details>

**Follow-ups:**
- How do you rotate a secret with no downtime?
- Can a pull request from a stranger read your secrets?

**Avoid saying:** "The repo is private, so secrets in it are safe." Many people and tools can read a private repo.

### Q8. The pipeline takes 40 minutes. How do you make it faster?

**Say this first:** I first look at which step takes the most time. Then I cache packages, run independent jobs in parallel and run only the checks that a PR needs. Slow end-to-end tests can run after the merge.

<details>
<summary>Deeper answer</summary>

- Cache NuGet and npm downloads.
- Build the API and Angular in two parallel jobs.
- Use path filters. A change in docs should not build everything.
- Split tests into groups that run at the same time.
- Do not restore and build again in each step. Use `--no-restore` and `--no-build`.
- Remove or fix **flaky tests**. These pass and fail without any code change.

</details>

**Follow-ups:**
- What is the risk of too much caching?
- What do you do with a flaky test?

**Avoid saying:** "We removed the tests from the pipeline." Then the pipeline no longer protects you.

### Q9. How do you know your CI/CD is good?

**Say this first:** I look at four numbers. How often do we deploy, and how long does a change take to go live? How many releases fail, and how fast do we recover? These are often called the DORA metrics.

<details>
<summary>Deeper answer</summary>

| Metric | Question it answers |
| --- | --- |
| Deployment frequency | How often do we release? |
| Lead time for changes | How long from commit to production? |
| Change failure rate | How many releases cause a problem? |
| Time to restore | How fast do we fix a failed release? |

Use them to improve the team. Do not use them to judge one person.

</details>

**Follow-ups:**
- Which one would you improve first in your project?
- How do small releases help all four?

**Avoid saying:** "We measure the number of commits." That says nothing about value or safety.

## Mistakes in real projects

1. **Building again for each environment.** Production runs code nobody tested. Fix: publish one artifact and move it forward.
2. **Editing files on the server.** The next deploy removes the change, or the servers differ. Fix: every change goes through source control.
3. **Ignoring a red build.** After a week, nobody trusts the pipeline. Fix: a broken `main` is the team's first job.
4. **Dropping a column in the same release as the code change.** The old version fails during the deploy. Fix: use expand and contract.
5. **No check after deploy.** Users report the outage first. Fix: add a health endpoint, a smoke test and alerts.

## Compare with

| | CI | Continuous delivery | Continuous deployment |
| --- | --- | --- | --- |
| Ends with | A tested build | A build ready for production | A live release |
| Who starts the production release | Not covered | A person | The pipeline |
| Needs most | Fast unit tests | Repeatable deploys | Strong tests, monitoring and rollback |

## Where I used this

- Draw your pipeline from commit to production. Which tool runs each step?
- Which manual step did you remove? How much time did it save?
- Tell one story of a failed release. How did you find it, and how did you roll back?
- How does your team move database changes to production?

## Remember this

- CI: build and test every change. Delivery: ready to release. Deployment: released automatically.
- Build once. Deploy the same artifact everywhere. Change only the settings.
- Database changes must work with the old and the new code.
- Blue-green switches all traffic. Canary starts with a few users. Rolling replaces servers in groups.
- A deploy is not finished until a health check passes.
