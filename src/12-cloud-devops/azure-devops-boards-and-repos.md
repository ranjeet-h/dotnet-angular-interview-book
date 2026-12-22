# Azure DevOps: Boards and Repos

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A client asks, "Is the GST bug fixed, and is it live?" The tester looks in an Excel sheet. The developer searches old emails. The lead checks the server. It takes one hour to answer.

The problem is that the task, the code and the release live in different places. No one can follow the line from one to the next.

Azure DevOps keeps them together. You open the bug and see the branch, the pull request, the build and the release.

## The idea in plain words

Think of a courier company.

- Each parcel has a tracking number. This is the **work item** in Boards.
- The parcel goes through a sorting centre, where staff check it. This is the **pull request** in Repos.
- Every scan is saved against the same number. This is the **link** between the work item, commit, PR and build.
- You type the number and see the whole journey.

**Azure Boards** plans and tracks work. **Azure Repos** stores the code in Git and protects it with rules.

## How it works

Azure DevOps has five main services:

| Service | What it does |
| --- | --- |
| Boards | Work items, backlogs, sprints, queries, dashboards |
| Repos | Git repositories, pull requests, branch policies |
| Pipelines | Build and release automation |
| Artifacts | Private package feeds for NuGet, npm and others |
| Test Plans | Manual test cases and test runs |

The structure has three levels:

1. **Organization.** The top level, usually one per company. The address is `dev.azure.com/your-org`.
2. **Project.** One product or client. It has its own boards, repos and pipelines.
3. **Team.** A group inside a project, with its own backlog and board.

Work items have a parent and child order. In the Agile process, the order is **Epic, Feature, User Story, Task**. An epic is a very large goal. A feature is a part of it. A user story is one need of a user. A task is a few hours of work.

A change moves like this:

```mermaid
flowchart LR
    S[User story 1234] --> B[Branch feature/1234]
    B --> C[Commits with #1234]
    C --> P[Pull request]
    P --> V[Policies: build, reviewers, comments]
    V --> M[Merge to main]
    M --> D[Pipeline and deploy]
    D --> S
```

1. You take a story from the sprint board and move it to Active.
2. You create a branch from the work item. Azure DevOps links them.
3. You push commits and open a PR.
4. **Branch policies** check the PR. A branch policy is a rule that must pass before the merge.
5. You complete the PR. The work item can close at the same time.

## Code you would write at work

Link code to a work item from the command line:

```bash
git switch -c feature/1234-gst-rounding
git commit -m "Fix GST rounding on invoice total #1234"   # #1234 links the work item
git push -u origin feature/1234-gst-rounding

# Azure CLI with the azure-devops extension
az repos pr create --title "Fix GST rounding" --target-branch main --work-items 1234
```

If your code is in GitHub and your board is in Azure Boards, write `AB#1234` instead.

A good set of policies for `main`:

| Policy | Setting | Why |
| --- | --- | --- |
| Minimum number of reviewers | 1 or 2, author cannot approve own change | A second person sees every change |
| Reset votes on new changes | On | An old approval does not cover new code |
| Linked work items | Required | You can trace why the code changed |
| Comment resolution | Required | Review comments are not forgotten |
| Build validation | The PR pipeline must pass | `main` always builds |
| Limit merge types | Squash only, for example | The history stays in one style |

A pull request template. Save it as `.azuredevops/pull_request_template.md` on the default branch:

```markdown
## What changed
## Why
## How I tested it
- [ ] Unit tests added or changed
- [ ] Database script works with the old code
- [ ] Screenshots added for UI changes
```

A saved query in **WIQL**. This is a small query language that looks like SQL and works on work items:

```sql
SELECT [System.Id], [System.Title], [System.State]
FROM WorkItems
WHERE [System.TeamProject] = @project
  AND [System.WorkItemType] = 'Bug'
  AND [System.State] <> 'Closed'
  AND [System.AssignedTo] = @Me
ORDER BY [Microsoft.VSTS.Common.Priority]
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| Team Foundation Server (TFS) | Installed on the company's own server. Code often in TFVC, which is central version control. | "Our older .NET Framework projects were in TFS with TFVC check-ins." |
| Visual Studio Team Services (VSTS) | The cloud version of TFS. | "VSTS was renamed Azure DevOps Services in 2018." |
| Azure DevOps Services | The cloud product today. Microsoft runs and updates it. | "We use the cloud service, so we get updates without any server work." |
| Azure DevOps Server | The new name for TFS, starting with the 2019 version. You host it. | "Some banks and government clients use the server version to keep data inside." |

Your .NET or Angular version does not change how Boards and Repos work.

## Interview questions

### Q1. What is Azure DevOps, and which parts have you used?

**Say this first:** Azure DevOps is Microsoft's set of tools for planning, code, builds, packages and testing. I use Boards for stories and bugs, Repos for code and pull requests, and Pipelines for build and release.

<details>
<summary>Deeper answer</summary>

You can use the parts separately. For example, a team can keep code in GitHub and use only Boards and Pipelines. Azure DevOps is also not limited to Azure. It can deploy to IIS on your own server or to another cloud.

</details>

**Follow-ups:**
- What is the difference between Azure and Azure DevOps?
- How is it different from GitHub?

**Avoid saying:** "Azure DevOps is the same as Azure." Azure is the cloud where apps run. Azure DevOps is the tool that helps you build and ship them.

### Q2. What are the work item types, and how do they connect?

**Say this first:** In the Agile process we have epics, features, user stories and tasks. An epic has features, a feature has stories, and a story has tasks. Bugs track defects and can sit at the story or task level.

<details>
<summary>Deeper answer</summary>

The names depend on the **process** of the project:

| Process | Requirement item | States for that item |
| --- | --- | --- |
| Basic | Issue | To Do, Doing, Done |
| Agile | User Story | New, Active, Resolved, Closed |
| Scrum | Product Backlog Item | New, Approved, Committed, Done |
| CMMI | Requirement | Proposed, Active, Resolved, Closed |

A company can copy a process and add its own fields and states.

</details>

**Follow-ups:**
- Who moves a bug from Resolved to Closed?
- What do you write in acceptance criteria?

**Avoid saying:** "Everything is a task." Then nobody can see which user need the work belongs to.

### Q3. What are branch policies, and which ones do you use?

**Say this first:** Branch policies are rules that protect an important branch like `main`. Nobody can push directly. A PR needs a reviewer, a passing build, a linked work item and all comments resolved.

<details>
<summary>Deeper answer</summary>

Once a required policy is on, all changes must come through a PR. You can also add **automatically included reviewers** for a path. For example, any change under `/db` adds the database lead.

A few people may get the "bypass policies" permission for emergencies. Keep that list very short, and review each use.

</details>

**Follow-ups:**
- What is the difference between branch policies and branch permissions?
- How do you apply one policy to all `release/*` branches?

**Avoid saying:** "We trust the team, so we do not need policies." Policies catch honest mistakes too.

### Q4. What merge types does Azure Repos offer when you complete a PR?

**Say this first:** There are four. They are a basic merge, squash commit, rebase and fast-forward, and semi-linear merge. We use squash so each PR becomes one commit on `main`.

<details>
<summary>Deeper answer</summary>

| Type | Result on main |
| --- | --- |
| Merge (no fast-forward) | All commits plus a merge commit |
| Squash commit | One new commit for the whole PR |
| Rebase and fast-forward | Each commit replayed in a straight line, no merge commit |
| Semi-linear merge | Commits rebased first, then one merge commit |

The "Limit merge types" policy keeps the whole team on one style.

</details>

**Follow-ups:**
- What problem do you see if you reuse a branch after a squash?
- How do you revert a completed PR?

**Avoid saying:** "It does not matter which one." It decides how easy it is to read and revert history.

### Q5. How do you run a build on every pull request in Azure Repos?

**Say this first:** I add a build validation policy on the target branch and choose the pipeline. The PR cannot complete until that build passes. For Azure Repos, the `pr:` trigger in YAML does not do this.

<details>
<summary>Deeper answer</summary>

This is a common trap. The `pr:` keyword in YAML works for GitHub and Bitbucket Cloud repos. For Azure Repos Git, you must use the branch policy.

The build runs on a temporary merge of your branch and the target. So it finds problems that appear only after the merge. You can also set when a build expires, for example when `main` changes.

</details>

**Follow-ups:**
- How do you run the build only when API files change?
- What does "build expiration" mean?

**Avoid saying:** "I add `pr: main` to the YAML." It is ignored for Azure Repos.

### Q6. How do you trace a production bug back to the code change?

**Say this first:** I open the bug and look at its links. They show the PR, the commits, the build and sometimes the release. If I start from the code, I use `git blame` to find the commit, then open its PR and work item.

<details>
<summary>Deeper answer</summary>

This works only when people link their work. Three things help:

- The "linked work items" policy on `main`.
- Work item numbers in branch names and commits.
- The build number shown in the app, for example on a version page or in the logs.

</details>

**Follow-ups:**
- How do you know which version is live now?
- What is the value of this for an audit?

**Avoid saying:** "I search commit messages by hand." The links already hold the answer.

### Q7. How do you plan a sprint in Azure Boards?

**Say this first:** We keep the backlog in priority order. In planning, we move stories to the sprint, split them into tasks and add hours. We use team capacity to see if we took too much work.

<details>
<summary>Deeper answer</summary>

- **Backlog:** the ordered list of work that is not done.
- **Sprint** (also called an iteration): a fixed time, often two weeks.
- **Capacity:** the hours each person can work, minus leave.
- **Velocity:** story points finished in past sprints. It helps you guess the next one.
- **Burndown chart:** work left for each day of the sprint.
- **Area path:** groups work by team or product part.

</details>

**Follow-ups:**
- What do you do with a story that is not finished?
- What is the difference between a task board and a Kanban board?

**Avoid saying:** "Velocity tells us which team is better." Points mean different things in different teams.

### Q8. What is the difference between Git and TFVC in Azure Repos?

**Say this first:** Git is distributed, so I have the full history on my machine and can commit offline. TFVC is central, so check-ins and history need the server. New projects should use Git.

<details>
<summary>Deeper answer</summary>

In TFVC, a branch is a folder copy on the server, and people often keep few branches. In Git, a branch is cheap, so each task gets one. TFVC still exists for old projects. To move, you can import recent TFVC history or start Git from the latest version. Keep the old repo read-only.

</details>

**Follow-ups:**
- Did you ever move a project from TFVC to Git?
- What would you do with very large files?

**Avoid saying:** "TFVC and Git are the same, only the commands differ." The way they store history is different.

## Mistakes in real projects

1. **`main` has no policies.** Someone pushes broken code on Friday evening. Fix: require a PR, a build and one reviewer.
2. **Approvals stay after new commits.** Code goes in that nobody reviewed. Fix: turn on the reset of votes for new changes.
3. **Stories with only a title.** The developer guesses and builds the wrong thing. Fix: write acceptance criteria before the sprint starts.
4. **PRs with no work item.** Six months later, nobody knows why the code changed. Fix: use the linked work item policy.
5. **Too many custom states.** People stop updating the board. Fix: keep only the states that change what someone does next.

## Compare with

| | Azure DevOps | GitHub | Jira with Bitbucket |
| --- | --- | --- | --- |
| Planning | Boards, strong for large teams | Issues and Projects, lighter | Jira, very flexible |
| Code | Azure Repos (Git or TFVC) | GitHub (Git) | Bitbucket (Git) |
| CI/CD | Azure Pipelines | GitHub Actions | Bitbucket Pipelines |
| Often chosen by | Companies on the Microsoft stack | Open source and new projects | Teams already using Jira |

Both Azure DevOps and GitHub belong to Microsoft. They also work together.

## Where I used this

- Which process does your project use: Basic, Agile, Scrum or CMMI?
- Which policies protect your `main` branch? Which one would you add?
- Tell one story where a linked work item or PR helped you find a bug fast.
- What do you check first when you review someone's PR?

## Remember this

- Boards tracks work. Repos holds code. Links join work item, commit, PR and build.
- Agile order: Epic, Feature, User Story, Task.
- Branch policies protect `main`: reviewers, build, work item, comments.
- For Azure Repos, PR builds come from a build validation policy, not `pr:` in YAML.
- TFS became Azure DevOps Server. VSTS became Azure DevOps Services.
