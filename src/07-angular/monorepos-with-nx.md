# Monorepos with Nx

> Type: A · Level: Mid · Asked in: frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A company has three Angular apps: a customer portal, an admin portal and an agent app. Each one lives in its own Git repo. Each has its own copy of the login code, the date picker and the `Order` model. A bug fix in login must be made three times, and one copy is always forgotten.

They move everything into one repo. Now the shared code lives in one place. But the build runs every test of every app on every commit, and it takes 40 minutes. **Nx** fixes this. It knows which projects a change touches, and it builds and tests only those.

## The idea in plain words

Think of a big housing society with many buildings. All buildings share one water tank, one security gate and one maintenance office. When a pipe breaks in building C, the plumber fixes only building C. He does not visit every flat in the society.

- The society is the **monorepo**: one Git repo with many apps and libraries.
- The shared tank and gate are shared libraries.
- The plumber who knows which pipes connect where is **Nx**.

A **monorepo** is one repository that holds many projects, like several apps and the libraries they share.

**Nx** is a build system for monorepos. It understands how the projects depend on each other. It runs tasks like build, test and lint only for projects that a change affects, and it caches results.

## How it works

1. **Workspace.** You create an Nx workspace. Apps go in `apps/` and libraries in `libs/`.
2. **Projects.** Every app and library is a project. Each has a `project.json`, or Nx reads the settings from its config files.
3. **Imports through aliases.** Libraries are imported by a short name, like `@shop/orders/data-access`. The mapping is in `tsconfig.base.json`.
4. **Project graph.** Nx reads your imports and builds a graph: which project uses which. You can see it with `nx graph`.
5. **Affected.** When you change a file, Nx compares your branch with the main branch. It finds the changed projects and every project that depends on them. `nx affected -t test` tests only those.
6. **Caching.** Before a task runs, Nx makes a hash of its inputs: source files, config and dependency versions. If the same hash ran before, Nx replays the saved output in a second. With **Nx Cloud**, the cache is shared between developers and CI agents.
7. **Boundaries.** You tag projects, like `scope:orders` or `type:ui`. An ESLint rule stops imports that break your rules, for example a UI library importing a data-access library.

```mermaid
flowchart TD
    CP[apps/customer-portal] --> OF[libs/orders/feature]
    AP[apps/admin-portal] --> OF
    OF --> OD[libs/orders/data-access]
    OF --> UI[libs/shared/ui]
    OD --> UT[libs/shared/util]
    AG[apps/agent-app] --> UI
```

If you change `libs/orders/data-access`, Nx affects `orders/feature`, `customer-portal` and `admin-portal`. It does not touch `agent-app`.

## Code you would write at work

**Creating a workspace and projects** (recent Nx versions):

```bash
npx create-nx-workspace@latest shop --preset=angular-monorepo
npx nx@latest init                       # or add Nx to an existing Angular CLI workspace

# newer Nx takes the folder path; older versions used --directory and --name
npx nx g @nx/angular:library libs/orders/data-access
npx nx g @nx/angular:library libs/shared/ui
```

**Running tasks:**

```bash
npx nx serve customer-portal
npx nx build admin-portal
npx nx run-many -t test                  # every project
npx nx affected -t lint test build       # only what this branch changed
npx nx graph                             # open the dependency graph in the browser
```

**Path alias** in `tsconfig.base.json`, so apps import a library like a package:

```json
"paths": {
  "@shop/orders/data-access": ["libs/orders/data-access/src/index.ts"],
  "@shop/shared/ui": ["libs/shared/ui/src/index.ts"]
}
```

Only what `index.ts` exports is public. Other files in the library stay private.

**Tags and boundary rules:**

```json
// libs/shared/ui/project.json
{ "name": "shared-ui", "tags": ["scope:shared", "type:ui"] }
```

```javascript
// eslint.config.mjs (flat config); older workspaces put this in .eslintrc.json
'@nx/enforce-module-boundaries': ['error', {
  depConstraints: [
    { sourceTag: 'type:feature', onlyDependOnLibsWithTags: ['type:ui', 'type:data-access', 'type:util'] },
    { sourceTag: 'type:ui', onlyDependOnLibsWithTags: ['type:ui', 'type:util'] }, // UI never calls APIs
    { sourceTag: 'scope:orders', onlyDependOnLibsWithTags: ['scope:orders', 'scope:shared'] },
  ],
}]
```

**Affected builds in Azure DevOps:**

```yaml
steps:
  - checkout: self
    fetchDepth: 0                        # Nx needs Git history to compare with main
  - task: NodeTool@0
    inputs: { versionSpec: '22.x' }
  - script: npm ci
  - script: npx nx affected -t lint test build --base=origin/main --head=HEAD
```

On pull requests, compare with the target branch, as above. On the main branch, compare with the last commit that built green. The Nx docs show how to find that commit in Azure Pipelines.

**Upgrading Nx and Angular together:**

```bash
npx nx migrate latest                    # updates package.json and writes migrations.json
npm install
npx nx migrate --run-migrations          # changes code for breaking changes
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | No monorepo tools for Angular. Shared code was copied, or shared as Bower or npm packages. | "Old projects shared code by copying it or publishing packages." |
| Angular 6 and later, Angular CLI | One CLI workspace can hold many apps and libraries. `ng generate library` creates a library, built with ng-packagr. There is no affected or caching. | "The Angular CLI supports many projects, but it builds and tests everything." |
| Nx before 16 | Packages are named `@nrwl/...`, like `@nrwl/angular`. Settings live in `workspace.json` or `angular.json` in many older repos. | "Old Nx repos use `@nrwl` packages." |
| Nx 16 and later | Packages are renamed to `@nx/...`, like `@nx/angular` and `@nx/eslint-plugin`. Each project usually has its own `project.json`. | "From Nx 16, the scope is `@nx`. `nx migrate` handles the rename." |
| Nx 18 and later | Nx can infer tasks from tool config files, like a Vite or Jest config, so `project.json` files get shorter. Check the Nx docs for your version. | "Newer Nx reads tasks from the tools' own config." |
| Newer Nx | Generators take a folder path. Flat ESLint config is the default. Nx keeps adding plugins for other tools, and there is a community plugin for .NET projects. | "Nx changes fast, so I check the docs and use `nx migrate` for upgrades." |

Nx has its own version numbers. Each Nx version supports certain Angular versions. `nx migrate` moves both to a matching pair.

## Interview questions

### Q1. What is a monorepo, and why would a team use Nx?

**Say this first:** A monorepo is one Git repository with many apps and shared libraries. It makes sharing code and changing things across apps easy. Nx makes it fast. It builds a dependency graph, runs tasks only for affected projects, and caches results. It also enforces rules on who can import what.

<details>
<summary>Deeper answer</summary>

Benefits of a monorepo:
- One version of shared code. A fix reaches every app in one pull request.
- Changes across apps and libraries happen in one commit, so nothing is half-updated.
- One set of tools, lint rules and versions.

Problems it brings:
- CI gets slow if every commit builds everything.
- Teams can import each other's internal code.
- The repo can grow large.

Nx answers the first two with affected commands, caching and module boundaries.

</details>

**Follow-ups:**
- Is Google's monorepo the same as an Nx monorepo? (Same idea, different tools.)
- What is a project graph?

**Avoid saying:** "A monorepo means one big app." It is many separate apps and libraries in one repo.

### Q2. Monorepo or polyrepo: how do you decide?

**Say this first:** A monorepo suits apps that share a lot of code and change together, usually under one team or one company. Separate repos, called a polyrepo, suit projects that are independent, owned by different companies or released on very different schedules. Many companies use a monorepo for the front end and keep big .NET services in their own repos.

<details>
<summary>Deeper answer</summary>

| | Monorepo | Polyrepo |
| --- | --- | --- |
| Sharing code | Import directly | Publish and install npm packages |
| Changing many projects | One pull request | Many pull requests, in the right order |
| Versions | One version of Angular for all | Each repo can differ |
| Access control | Harder to limit per team | Easy, per repo |
| CI | Needs affected and caching | Simple per repo |

"One version for all" is good and bad. Upgrades happen once, but every app must move to the new Angular version together.

</details>

**Follow-ups:**
- How would you limit who can change a shared library? (A CODEOWNERS file, or branch policies with required reviewers in Azure Repos.)

**Avoid saying:** "Monorepos are always better." They need good tooling and team discipline.

### Q3. How does `nx affected` work?

**Say this first:** Nx compares the current commit with a base commit, usually main. It finds the changed files and maps them to projects. Then it uses the project graph to add every project that depends on those projects. Only that list runs the task.

<details>
<summary>Deeper answer</summary>

Example: you change a file in `libs/shared/util`. The graph shows that `orders/data-access` uses it, `orders/feature` uses that, and two apps use `orders/feature`. So `nx affected -t test` runs tests for those five projects. Other projects are skipped.

Some changes affect everything, like `package.json` or `tsconfig.base.json`. Nx treats those as global inputs.

In CI, the checkout needs Git history. In Azure Pipelines, set `fetchDepth: 0` on the checkout step. Otherwise Nx cannot find the base commit.

</details>

**Follow-ups:**
- What base commit do you use on the main branch?
- Why does changing `package.json` affect all projects?

**Avoid saying:** "Nx looks at which folders changed." It uses the project graph, so dependent projects are included too.

### Q4. What is computation caching, and what does Nx Cloud add?

**Say this first:** Before running a task, Nx hashes its inputs. If it has run with the same hash before, Nx restores the saved output and logs instead of running again. Nx Cloud shares this cache between machines. If CI already built a project, a developer's machine can reuse that result.

<details>
<summary>Deeper answer</summary>

The hash includes the project's source files, the files of the projects it depends on, config files and the versions of npm packages. Some tasks should never be cached, like `serve` or a deploy step. Nx lets you mark which targets are cacheable.

Remote caching can cut CI time a lot. Many runs in a monorepo repeat work another run already did.

Nx Cloud can also split tasks across several CI agents. This is called **distributed task execution**.

</details>

**Follow-ups:**
- What happens if a task reads an environment variable that is not in its inputs? (The cache may replay an old result. Add it to the task's inputs.)

**Avoid saying:** "Caching skips tests, so they might be wrong." Nx skips a task only when all its inputs match an earlier run.

### Q5. How do you organize libraries in an Nx workspace?

**Say this first:** I group them by domain first, like `orders` or `customers`, and then by type. The usual types are `feature`, `ui`, `data-access` and `util`. Apps stay thin. They mostly set up routes and load feature libraries.

<details>
<summary>Deeper answer</summary>

The four library types:
- **feature:** smart components and pages for one use case, like the order list page. They call data-access and use ui.
- **ui:** presentational components that only use inputs and outputs, like an order card. No API calls.
- **data-access:** services, state (NgRx or Signal Store) and API calls to the .NET backend.
- **util:** pure functions and models, like date helpers or the `Order` type.

A folder might look like `libs/orders/feature-list`, `libs/orders/data-access` and `libs/shared/ui-buttons`. Small libraries make affected and caching work better, because a change touches fewer projects.

</details>

**Follow-ups:**
- Should every library be buildable? (No. Most can be built as part of the app. Make a library buildable or publishable only if you need to.)
- Where would the shared `Order` model go? (A util library, or one generated from the .NET API's OpenAPI file.)

**Avoid saying:** "We put all shared code in one `shared` library." It grows huge and every change affects everything.

### Q6. How do you stop one team from importing another team's internal code?

**Say this first:** Two ways. Each library exports only its public API from `index.ts`. And I add tags to projects and turn on the `@nx/enforce-module-boundaries` ESLint rule. Then a wrong import, like `orders` code using `customers` internals, fails lint in the pull request.

<details>
<summary>Deeper answer</summary>

Tags usually have two dimensions:
- **scope:** which domain, like `scope:orders`, `scope:customers` or `scope:shared`.
- **type:** which layer, like `type:feature` or `type:ui`.

Rules then say, for example, that `scope:orders` may use only `scope:orders` and `scope:shared`, and that `type:ui` may not use `type:data-access`. The same rule also blocks **deep imports**, like `@shop/orders/data-access/src/lib/internal.service`. Code must import from the library's public entry.

It also stops circular dependencies between libraries.

</details>

**Follow-ups:**
- What is a circular dependency, and why is it bad?

**Avoid saying:** "We trust developers to follow the folder rules." Rules that lint checks are kept. Rules in a wiki are forgotten.

### Q7. Nx or a plain Angular CLI workspace with many projects?

**Say this first:** The Angular CLI can hold many apps and libraries in one workspace. But it builds and tests everything, and it has no caching, graph or import rules. For two small projects, the CLI is enough. For many apps or teams, Nx saves a lot of CI time and keeps the structure clean.

<details>
<summary>Deeper answer</summary>

Nx runs the same Angular builders underneath, so the build output is the same. You can add Nx to an existing CLI workspace with `nx init` and keep using familiar commands.

Other monorepo tools exist. Turborepo is popular for JavaScript projects. Lerna was the old standard for publishing many npm packages, and the Nx team now maintains it. For Angular, Nx has the deepest support, with Angular generators and migrations.

</details>

**Follow-ups:**
- Can Nx hold the .NET API too? (Yes, through plugins, but many teams keep .NET in its own solution and repo. Check the Nx docs for current .NET support.)

**Avoid saying:** "Nx is a different framework from Angular." It is a build tool. The app is still normal Angular.

### Q8. How do you upgrade Angular in an Nx workspace?

**Say this first:** I run `nx migrate latest`. It updates Nx and Angular package versions that work together and writes a `migrations.json` file. After `npm install`, `nx migrate --run-migrations` changes the code, like Angular's own `ng update` migrations. I do it on a branch and run all tests with `nx run-many`.

<details>
<summary>Deeper answer</summary>

In a monorepo, all apps move to the new Angular version in one go. That is the main cost. Plan it like a small project:
1. Read the Angular and Nx release notes for breaking changes.
2. Run the migrations on a branch.
3. Run lint, test and build for every project, not only the affected ones.
4. Fix and review in small commits.
5. Release the apps one by one if you can.

Do not use `ng update` alone in an Nx workspace. Nx's migrations include Angular's, plus Nx's own config changes.

</details>

**Follow-ups:**
- Can one app stay on an older Angular version? (Not easily in one workspace. That is a trade-off of monorepos.)

**Avoid saying:** "I update the versions in `package.json` by hand." You miss the code migrations.

## Mistakes in real projects

1. **One giant shared library.** Every change affects every app, so caching helps little. Fix: small libraries by domain and type.
2. **No boundary rules.** Feature code imports internal files of other teams. Fix: tags plus `@nx/enforce-module-boundaries`, and public exports in `index.ts`.
3. **Shallow Git clone in CI.** `nx affected` cannot find main and runs everything, or fails. Fix: `fetchDepth: 0` on the checkout in Azure Pipelines.
4. **Running all tests on every commit.** CI takes 40 minutes. Fix: `nx affected` and remote caching.
5. **Upgrading Angular with plain `ng update` in an Nx repo.** Nx config gets out of step. Fix: use `nx migrate`.

## Compare with

| | Nx | Angular CLI workspace | Turborepo |
| --- | --- | --- | --- |
| Many projects in one repo | Yes | Yes | Yes |
| Affected commands | Yes | No | Yes, with filters |
| Local and remote caching | Yes | Build cache only | Yes |
| Import rules between projects | Yes, ESLint rule with tags | No | Only an experimental check in newer versions |
| Angular generators and migrations | Yes | Yes, Angular's own | No |

## Where I used this

- Did you work in a monorepo or separate repos? What was shared between apps?
- How long did CI take? Did you use affected builds or caching to cut it?
- How were libraries organized? Did you have rules about who could import what?
- Did you upgrade Angular across many apps at once? What went wrong, and how did you plan it?

## Remember this

- Monorepo: many apps and libraries in one repo. Nx: graph, affected, caching, boundaries.
- `nx affected -t lint test build` runs only what a change touches. CI needs full Git history.
- Library types: feature, ui, data-access, util. Group by domain first.
- Tags plus `@nx/enforce-module-boundaries` stop wrong imports.
- Upgrade with `nx migrate`, not plain `ng update`.
