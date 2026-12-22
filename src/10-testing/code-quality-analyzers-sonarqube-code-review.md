# Code quality: analyzers, SonarQube, code review

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A pull request has 40 comments. Thirty of them are about spaces, names and unused imports. In the middle, nobody notices that a SQL query is built by joining strings. It goes to production with a security hole.

People are poor at finding small, boring problems. Tools are very good at it. When tools check the small things, reviewers have time for the big ones.

This page covers both parts: the automatic checks and the human review.

## The idea in plain words

Think of airport security.

- The **scanner** checks every bag for known problems. It is fast and never gets tired. This is the **analyzer**.
- The **gate** opens only if the scan is clean. This is the **quality gate**.
- The **officer** looks at the unusual cases and asks questions. This is the **code reviewer**.

You need both. A scanner cannot ask "why are you carrying this?" An officer cannot check a thousand bags by eye.

**Static analysis** means that a tool reads your code without running it and reports problems. A **code review** means that another developer reads your change before it is merged.

## How it works

Checks run in layers. The earlier a problem is found, the cheaper the fix.

1. **In the editor.** Analyzers show a warning while you type.
2. **In the build.** The same rules run in `dotnet build` and `ng lint`. Some warnings are set to fail the build.
3. **In the pull request.** The pipeline runs the build, the tests and SonarQube.
4. **At the quality gate.** SonarQube says pass or fail for the new code.
5. **In the human review.** A teammate checks the design, the logic and the risk.
6. **Merge.** A branch policy allows it only if all checks pass.

```mermaid
flowchart LR
    E[Editor: analyzer warnings] --> C[Commit and push]
    C --> P[Pull request pipeline: build, tests, lint]
    P --> S[SonarQube scan]
    S --> Q{Quality gate}
    Q -->|fail| E
    Q -->|pass| H[Human review]
    H -->|changes needed| E
    H -->|approved| M[Merge]
```

### The tools

- **Roslyn analyzers.** Roslyn is the C# compiler. An analyzer is a plug-in that checks code as it compiles. Rule ids start with letters: `CA` for code quality and `IDE` for style.
- **`.editorconfig`.** A text file in the repository. It holds the style rules and how serious each one is. Every developer gets the same rules.
- **StyleCop.Analyzers.** Extra style rules for C#, from a NuGet package.
- **ESLint with angular-eslint.** The same idea for TypeScript and Angular templates.
- **Prettier.** It formats frontend code. It does not look for bugs.
- **SonarQube.** A server that scans the whole project and keeps the history. **SonarQube Cloud** is the hosted version. **SonarQube for IDE** shows the issues in your editor. It was called SonarLint before.

### Words that SonarQube uses

| Word | Meaning |
| --- | --- |
| Bug | Code that is likely wrong at run time |
| Vulnerability | Code that an attacker could use |
| Security hotspot | Sensitive code that a person must check |
| Code smell | Code that works but is hard to maintain |
| Coverage | The share of code that tests run |
| Duplication | The share of repeated code |
| Technical debt | The estimated time to fix the maintainability issues |
| New code | Code changed in this branch or period |
| Quality gate | The pass or fail rules for a scan |

Newer SonarQube versions also group issues by security, reliability and maintainability.

**Clean as you code** is Sonar's main idea. Do not try to fix ten years of old issues first. Keep the new code clean. The old code gets better each time you touch it.

## Code you would write at work

**Turn on analyzers for all projects (.NET 5 SDK and later):**

```xml
<!-- Directory.Build.props, in the root folder. It applies to every project below it. -->
<Project>
  <PropertyGroup>
    <EnableNETAnalyzers>true</EnableNETAnalyzers>
    <AnalysisLevel>latest-recommended</AnalysisLevel>
    <EnforceCodeStyleInBuild>true</EnforceCodeStyleInBuild> <!-- IDE rules also run in the build -->
    <Nullable>enable</Nullable>
    <!-- Strict only on the build server, so local work is not blocked -->
    <TreatWarningsAsErrors Condition="'$(TF_BUILD)' == 'True'">true</TreatWarningsAsErrors>
  </PropertyGroup>
</Project>
```

`TF_BUILD` is a variable that Azure Pipelines sets on its build machines.

**Choose how serious each rule is:**

```ini
# .editorconfig
root = true

[*.cs]
indent_size = 4
csharp_style_namespace_declarations = file_scoped:warning

# SQL built from user text: always stop the build
dotnet_diagnostic.CA2100.severity = error
# Pass the CancellationToken on
dotnet_diagnostic.CA2016.severity = warning
```

**What an analyzer finds.** Rule `CA2100` warns about this query:

```csharp
// Bad: the user's text becomes part of the SQL. This allows SQL injection.
var command = new SqlCommand("SELECT * FROM Orders WHERE City = '" + city + "'", connection);

// Good: the value travels apart from the SQL text.
var safe = new SqlCommand("SELECT * FROM Orders WHERE City = @city", connection);
safe.Parameters.Add("@city", SqlDbType.NVarChar, 100).Value = city;
```

**Format check for .NET and lint for Angular:**

```bash
dotnet format --verify-no-changes   # fails if a file is not formatted (.NET 6 SDK and later)
ng add angular-eslint               # one time: adds ESLint to an Angular project
ng lint                             # runs the rules
```

**SonarQube in Azure Pipelines.** The order is important. The prepare step must come before the build:

```yaml
# Use the task versions that match your installed Sonar extension.
steps:
- checkout: self
  fetchDepth: 0                       # full history, so Sonar can find the new code
- task: SonarQubePrepare@9
  inputs:
    SonarQube: 'sonar-connection'     # the service connection name
    scannerMode: 'dotnet'
    projectKey: 'orders-api'
- script: dotnet build -c Release
- script: dotnet test -c Release --no-build --collect "Code Coverage"
- task: SonarQubeAnalyze@9
- task: SonarQubePublish@9
```

Coverage needs a report in a format that Sonar can read. Check the Sonar docs for your coverage tool.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework before Visual Studio 2015 | **FxCop** checks the compiled DLL. StyleCop checks the source as a separate tool. | "Old projects used FxCop, which ran after the build." |
| .NET Framework 4.x with Visual Studio 2015 and later | Roslyn analyzers come as NuGet packages. They work in classic projects too. | "On our 4.6.1 app, I can add analyzers by NuGet with no change to the target framework." |
| .NET 5 SDK and later | Analyzers are part of the SDK. They are on by default for projects that target .NET 5 or later. | "Now analyzers come with the SDK. I set the level in `Directory.Build.props`." |
| .NET 6 SDK and later | `dotnet format` is part of the SDK. | "We check the format in the pipeline." |
| Angular before 12 | TSLint and Codelyzer. TSLint was deprecated in 2019. | "We moved from TSLint to ESLint." |
| Angular 12 and later | ESLint through angular-eslint. `ng lint` asks to add it if it is missing. | "ESLint checks our TypeScript and our templates." |

## Interview questions

### Q1. How do you keep code quality high in your team?

**Say this first:** We use layers. Analyzers and lint rules run in the editor and in the build. Unit tests and SonarQube run on each pull request. Then a teammate reviews the change, and a branch policy blocks the merge if any check fails.

<details>
<summary>Deeper answer</summary>

Give a few details from your own work:

- One `.editorconfig` in the repository, so all developers have the same rules.
- A branch policy in Azure DevOps: one or two reviewers, a passing build, and a linked work item.
- A quality gate on new code only.
- Small pull requests.
- A short team agreement about naming, error handling and tests.

Then say what you improved. For example: "I added the gate, and review comments about style almost stopped."

</details>

**Follow-ups:**
- Which rule did you turn off, and why?
- What do you do when a deadline is close?

**Avoid saying:** "We have a coding standards document." If no tool checks it, people forget it.

### Q2. What is SonarQube, and what is a quality gate?

**Say this first:** SonarQube scans code and reports bugs, security problems, duplication and test coverage. A quality gate is a set of limits. If the new code does not meet them, the gate fails, and we do not merge.

<details>
<summary>Deeper answer</summary>

The default gate is called **Sonar way**. It looks at new code. Its main conditions are:

- No new issues.
- All new security hotspots are reviewed.
- Coverage on new code is at least 80%.
- Duplication on new code is at most 3%.

The exact list can change between versions. Teams can make their own gate.

A **quality profile** is different. It is the list of rules used for one language. The profile finds issues. The gate decides pass or fail.

The free SonarQube Server edition does not include pull request analysis. The paid editions do, and SonarQube Cloud does too.

</details>

**Follow-ups:**
- What is the difference between a bug, a vulnerability and a code smell?
- How do you add SonarQube to an Azure DevOps pipeline?

**Avoid saying:** "SonarQube tests the application." It reads the code. It does not run your features.

### Q3. SonarQube shows 5,000 issues on an old project. What do you do?

**Say this first:** I do not try to fix all of them. First I look at the serious security issues and bugs. Then I set a gate for new code, so that nothing gets worse. We fix old issues when we work in that file.

<details>
<summary>Deeper answer</summary>

My plan:

1. Turn off rules that do not fit the project. Exclude generated files, such as EF migrations and designer files.
2. Fix the most serious vulnerabilities and bugs, with tests.
3. Set the new code period, and turn on the gate for new code.
4. Use a small part of each sprint for the worst files. Pick files that change often.
5. Show the trend to the team and the manager.

A large cleanup of working code without tests is risky. It can add new bugs.

</details>

**Follow-ups:**
- How do you handle a false positive? (mark it with a reason, so others can see why)
- How do you get time for technical debt?

**Avoid saying:** "I would stop features for a month and fix all." The business will not accept that.

### Q4. What do you look for in a code review?

**Say this first:** I first read what the change should do. Then I check whether it is correct and safe, whether the design fits, and whether the tests prove it. I leave formatting to the tools.

<details>
<summary>Deeper answer</summary>

My order:

1. **Purpose.** Does it do what the work item asks?
2. **Correctness.** Nulls, empty lists, errors, dates and two users at once.
3. **Security.** Permission checks, input checks, SQL injection, secrets, personal data in logs.
4. **Data and speed.** N+1 queries, missing paging, missing indexes, blocking calls like `.Result`.
5. **Design.** Is it in the right layer? Is it simple?
6. **Tests.** Would they fail if the code was wrong?
7. **Release.** Database changes, settings, and how to roll back.

In Angular, I also check unsubscribing, `track` in lists, and `any` types.

</details>

**Follow-ups:**
- How long should a review take?
- How do you review a pull request with 2,000 lines? (ask to split it, or walk through it together)

**Avoid saying:** "I check naming and formatting." That sounds like a junior review.

### Q5. How do you give review comments without upsetting people?

**Say this first:** I write about the code, not the person. I explain why, and I suggest a fix. I mark small points as optional. I also say when something is done well.

<details>
<summary>Deeper answer</summary>

| Weak comment | Better comment |
| --- | --- |
| "This is wrong." | "If `items` is empty, `First()` throws. Can we use `FirstOrDefault()` and handle null?" |
| "Why did you do this?" | "I could not follow this part. Is it for the retry case?" |
| "Use a dictionary." | "Optional: a dictionary avoids a search inside the loop." |

If we go back and forth more than two times, I call the person. We talk for five minutes and write the decision in the pull request.

If we still do not agree, we follow the team rule or ask the lead. A matter of taste should not block a merge.

</details>

**Follow-ups:**
- Tell me about a review comment you did not agree with.
- What if a senior developer ignores your comments?

**Avoid saying:** "I approve it to avoid a fight." The reviewer shares the duty for the change.

### Q6. What is cyclomatic complexity, and what is cognitive complexity?

**Say this first:** Cyclomatic complexity counts the paths through a method. Each `if`, loop or `case` adds one. Cognitive complexity measures how hard the code is for a person to read. Deep nesting makes it higher.

<details>
<summary>Deeper answer</summary>

```csharp
public decimal Discount(Customer customer)       // cyclomatic: starts at 1
{
    if (customer == null) return 0m;             // +1 = 2
    if (customer.IsPremium && customer.Years > 5) // +2 = 4, because && adds a path
        return 0.2m;
    return customer.IsPremium ? 0.1m : 0m;       // +1 = 5
}
```

A cyclomatic value of 5 means about 5 test cases to cover each path. Many teams look at a method again when it goes above 10. That number is a guide.

To lower it: return early, move parts into small methods, or replace a long `switch` with a dictionary or the strategy pattern.

</details>

**Follow-ups:**
- How do you see these numbers? (Visual Studio code metrics, or SonarQube)
- Is a method with a high number always bad?

**Avoid saying:** "It is the number of lines." Lines and paths are different things.

### Q7. Is 100% code coverage a good goal?

**Say this first:** No. Coverage shows which lines ran. It does not show that a test checked the result. I aim for good coverage on new code and on risky business logic.

<details>
<summary>Deeper answer</summary>

A test with no `Assert` still adds coverage. So a high number can hide weak tests.

Coverage is useful in the other direction. If a payment class has 0%, that is a clear risk.

**Line coverage** counts lines that ran. **Branch coverage** counts both sides of each `if`. Branch coverage tells you more.

Mutation testing checks the tests themselves. Stryker.NET changes your code in small ways. A good test should then fail.

</details>

**Follow-ups:**
- Which code do you leave out of coverage? (generated code, simple DTOs, migrations)
- What coverage does your project have now?

**Avoid saying:** "80% means that the code is 80% bug free." It means no such thing.

### Q8. How do you set up branch policies in Azure DevOps?

**Say this first:** I protect the main branch, so nobody can push to it directly. Every change needs a pull request, a passing build and at least one reviewer. New commits reset the old approvals.

<details>
<summary>Deeper answer</summary>

Useful policies under Repos, Branches, Branch policies:

- A minimum number of reviewers. The author's own vote does not count.
- Reset votes when new changes are pushed.
- Build validation: the pull request pipeline must pass.
- Check for linked work items.
- All comments must be resolved.
- Status checks from other tools, such as the SonarQube quality gate.
- Required reviewers for some folders, such as `/database` or `/infra`.

Give the "bypass policies" right to very few people. Emergency fixes still need a review afterwards.

</details>

**Follow-ups:**
- What is a squash merge?
- How do you handle a hotfix at night?

**Avoid saying:** "We trust each other, so we push to main." One wrong push can stop the whole team.

### Q9. Do static analysis tools replace code review?

**Say this first:** No. Tools find known patterns, like a null risk or a possible SQL injection. They do not know the business rule. A person must check whether the change solves the right problem in the right way.

<details>
<summary>Deeper answer</summary>

| Tools are good at | People are good at |
| --- | --- |
| Formatting and naming | Business meaning |
| Known bug patterns | Design and simplicity |
| Known security patterns | Missing cases and missing permission checks |
| Checking every line, each time | Sharing knowledge in the team |

AI review tools sit in between. They can find some logic problems, but they can also be wrong. Treat their comments as suggestions. A person still approves the merge.

Static analysis also does not check packages for known holes. For that, use `dotnet list package --vulnerable` and `npm audit`. NuGet also warns during restore in newer SDKs.

</details>

**Follow-ups:**
- Can SonarQube find a missing `[Authorize]`?
- How do you check open source packages?

**Avoid saying:** "SonarQube passed, so I approved it." That is not a review.

## Mistakes in real projects

1. **Too many rules on day one.** The build shows 3,000 warnings, and everyone ignores them. Fix: start with a few important rules, and add more over time.
2. **Turning rules off in code without a reason.** `#pragma warning disable` is everywhere. Fix: ask for a comment that says why.
3. **Huge pull requests.** The reviewer writes "looks good" after two minutes. Fix: keep changes small, ideally under a few hundred lines.
4. **Reviews that wait for days.** People start new work and forget the old. Fix: agree on a time, such as a first reply in one working day.
5. **A gate that nobody enforces.** The gate is red, but the merge goes on. Fix: make it a required status check in the branch policy.

## Compare with

| | Compiler | Analyzer or linter | SonarQube | Code review |
| --- | --- | --- | --- | --- |
| Finds | Code that cannot compile | Known bad patterns and style | The same, plus trends, duplication and coverage | Wrong logic, weak design, missing cases |
| When | Each build | While you type and in the build | On a pull request or main | Before the merge |
| Keeps history | No | No | Yes | Yes, in the pull request |
| Knows the business | No | No | No | Yes |

## Where I used this

- Which analyzers or SonarQube rules does your project use? Who chose them?
- Name one real bug that you found in a review. What would it have caused?
- Which review comment taught you something?
- How did you handle a teammate who did not agree with your comment?

## Remember this

- Let tools check style and known patterns. Let people check logic and design.
- Quality profile = the rules. Quality gate = pass or fail.
- On old code, keep the new code clean first.
- Coverage shows what ran, not what was checked.
- Write review comments about the code, with a reason and a suggestion.
