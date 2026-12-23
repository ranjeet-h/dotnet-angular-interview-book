# Upgrading Angular with ng update

> Type: A · Level: Mid · Asked in: frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Your app is on Angular 12. A security scan in the Azure DevOps pipeline flags old packages. A new library you need works only with Angular 17 and later. The team tries `npm install @angular/core@latest`, and the build breaks in 300 places.

Angular releases a new major version every year, and every 6 months before version 22. So every Angular developer upgrades apps again and again. Interviewers ask how you do it to see if you can upgrade safely, without breaking production.

## The idea in plain words

Think of climbing stairs in an old building. You can go up one step at a time and check each step is safe. You cannot jump five steps at once, because a broken step in the middle will make you fall.

- Each step is one **major version** of Angular, like 15 to 16.
- **`ng update`** is the Angular CLI command that moves your project up one step. It changes the package versions, then runs scripts that fix your code for that step.
- Those scripts are **migrations**, also called **migration schematics**. A **schematic** is a script that changes your code for you.

So `ng update` does more than `npm install`. It also rewrites code that the new version changed.

## How it works

1. **Get ready.** Start from a clean git branch. Make sure the app builds and the tests pass before you change anything.
2. **Check what is needed.** Run `ng version` to see your versions. Open the official Angular Update Guide on angular.dev. Pick your current and target versions, and it lists the steps for each hop.
3. **Check Node and TypeScript.** Each Angular version supports certain Node.js, TypeScript and RxJS versions. The "Version compatibility" page on angular.dev lists them. Update Node on your machine and in your pipeline first.
4. **Update Angular core and CLI.** Run `ng update @angular/core@16 @angular/cli@16` for the next major. The CLI updates `package.json`, installs packages, and runs the migrations.
5. **Update Angular libraries.** Run `ng update @angular/material@16`, and the same for other libraries that support `ng update`, like NgRx.
6. **Update other libraries.** Upgrade third-party packages to a version that supports the new Angular. Replace libraries that are no longer maintained.
7. **Build, test, commit.** Fix compile errors and deprecation warnings. Run unit tests and end-to-end tests. Commit this hop.
8. **Repeat for the next major.** Go one major at a time until you reach the target.

```mermaid
flowchart TD
    A[Clean branch, green build] --> B[Read the Update Guide for this hop]
    B --> C[Update Node in local and pipeline]
    C --> D["ng update @angular/core@N @angular/cli@N"]
    D --> E[ng update for Material, NgRx and others]
    E --> F[Build, test, fix warnings]
    F --> G{Target reached?}
    G -->|No, N + 1| B
    G -->|Yes| H[Release]
```

How the migrations run: each Angular package lists its migrations in an `ng-update` section of its `package.json`. `ng update` reads that list and runs every migration between your old and new versions.

## Code you would write at work

**The commands for one hop:**

```bash
ng version                                     # current Angular, CLI, Node and TypeScript
ng update                                      # lists packages that can be updated
ng update @angular/core@17 @angular/cli@17     # one major at a time
ng update @angular/material@17                 # Angular libraries have their own migrations
npm run build && npm test                      # prove the hop works before the next one
git commit -am "Upgrade to Angular 17"
```

**Useful options:**

```bash
ng update @angular/core@17 @angular/cli@17 --create-commits   # one git commit per migration
ng update @angular/core --migrate-only --from=16 --to=17     # run migrations again after a manual install
ng update @angular/core@17 --force                           # ignore peer dependency errors (use with care)
```

**Optional migrations after an upgrade.** These are separate schematics that you run when ready:

```bash
ng generate @angular/core:standalone       # Angular 15.2+: move from NgModules to standalone
ng generate @angular/core:control-flow     # Angular 17+: *ngIf and *ngFor to @if and @for
```

**Updating Node in the Azure DevOps pipeline.** The build agent needs the Node version the new Angular supports:

```yaml
# azure-pipelines.yml
steps:
  - task: NodeTool@0
    inputs:
      versionSpec: '20.x'          # match the Version compatibility table for your Angular version
  - script: npm ci                 # clean install from package-lock.json
  - script: npx ng build --configuration production
  - script: npx ng test --watch=false
```

## Version notes

| Version | What the upgrade changes | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | No `ng update`. Moving to Angular is a migration, not an upgrade. | "AngularJS to Angular needs ngUpgrade or a rewrite." |
| Angular 2 to 5 | Upgrades by hand with `npm install`. Angular 3 was skipped, so 2 went to 4. | "Early upgrades were manual." |
| Angular 6 | `ng update` and `ng add` arrive. RxJS 6 arrives, with `pipe()` and new import paths. | "From 6, ng update runs migrations for us." |
| Angular 9 | The Ivy compiler and renderer become the default. | "9 was a big hop, because of Ivy." |
| Angular 12 to 13 | 12: new projects use strict mode, and Protractor is no longer added. 13: the old View Engine is removed, and IE11 support is dropped. | "Libraries built for View Engine block the move to 13." |
| Angular 14 | Typed reactive forms. The migration changes `FormControl` to `UntypedFormControl`, so old code still compiles. | "After 14 we replaced Untyped forms with typed ones, screen by screen." |
| Angular 15 to 17 | Standalone becomes stable in 15. Angular 17 adds `@if` and `@for` and a new application builder based on esbuild. | "We ran the control flow and standalone schematics after the hop." |
| Angular 18 to 19 | `ng update` offers the `use-application-builder` migration in 18. In 19, standalone is the default, and the migration adds `standalone: false` where needed. | "The 19 migration marked our declared components standalone: false." |
| Angular 20 to 21 | Zoneless is stable from 20.2. In 21, new apps are zoneless and use Vitest for unit tests. Old apps keep zone.js until you move them. | "Updating to 21 does not force zoneless. We plan that move on its own." |
| Angular 22 and later | OnPush becomes the default strategy, and the migration adds the Eager strategy to old components. Check the official release notes for the full list. | "I read the Update Guide for every hop, because each one has its own migrations." |

From version 22, each major gets 24 months of support: 12 months active, then 12 months of long-term support (LTS). LTS gets only critical and security fixes. Older majors came every 6 months with about 18 months of support. In late 2026, only versions 21 and 22 are still supported.

## Interview questions

### Q1. How would you upgrade an Angular app from version 12 to 18?

**Say this first:** I go one major version at a time: 12 to 13, then 13 to 14, and so on. For each hop, I read the Update Guide and update Node if needed. Then I run `ng update` for core and CLI, then for Material and other libraries. I build, test and commit before the next hop.

<details>
<summary>Deeper answer</summary>

Before I start, I list every third-party library and check which Angular versions it supports. One abandoned library can block the whole upgrade. So I plan replacements early.

For 12 to 18, I watch these hops closely:

- **12 to 13.** View Engine is removed. Old libraries that were not built for Ivy break.
- **13 to 14.** Typed forms. The migration adds `UntypedFormControl`.
- **16 to 17.** The new control flow and application builder are available. I run those migrations later, as separate tasks.

I keep each hop in its own pull request, so a reviewer can follow it, and a bad hop can be reverted.

</details>

**Follow-ups:**
- How long would you estimate for this?
- What would you do if a library does not support Angular 14?

**Avoid saying:** "I would change all versions in `package.json` to 18 and fix the errors." That skips the migrations, and the errors pile up.

### Q2. Why should you upgrade one major version at a time?

**Say this first:** Because each major version has its own migrations, and they run in order. The CLI does not support jumping several majors at once. One hop at a time also keeps each change small, so I can find and fix problems.

<details>
<summary>Deeper answer</summary>

If you try `ng update @angular/core@18` from 12, the CLI stops with an error. It says updating several majors at once is not supported. Each migration expects the code shape the previous version left. For example, the version 14 forms migration expects code from version 13.

Minor and patch versions inside one major are safe to take in one go, like 17.0 to 17.3.

</details>

**Follow-ups:**
- What is the difference between a major, minor and patch version? (semantic versioning: major can break, minor adds features, patch fixes bugs)
- Can you skip an LTS version?

**Avoid saying:** "Jumping is fine if you are careful." The CLI blocks it, and the migrations need each step.

### Q3. What does ng update do that npm install does not?

**Say this first:** `npm install` only changes package versions. `ng update` changes the versions of related packages together, and then runs migration schematics. Those schematics rewrite your code for breaking changes, like renamed APIs or new required settings.

<details>
<summary>Deeper answer</summary>

Each Angular package declares its migrations in an `ng-update` section of its `package.json`. It also declares a **package group**: packages that must move together, like `@angular/core`, `@angular/common` and `@angular/router`. So `ng update @angular/core` updates the whole group to the same version.

Examples of what migrations have done: changed `FormControl` to `UntypedFormControl` in 14, and added `standalone: false` in 19. Libraries like Angular Material and NgRx have their own migrations too.

</details>

**Follow-ups:**
- What does `ng update` with no package name do? (lists what can be updated)
- What does `--migrate-only` do?

**Avoid saying:** "ng update is the same as npm update." npm does not change your code.

### Q4. A third-party library does not support the new Angular version. What do you do?

**Say this first:** First I check if a newer version of the library supports it. If not, I look for a maintained fork or a replacement. If neither exists, I wrap the library in one place, so I can replace it later. I avoid `--force` and `--legacy-peer-deps` as a lasting fix.

<details>
<summary>Deeper answer</summary>

Steps I follow:

1. Read the library's changelog and its peer dependencies.
2. Check its last release date. A library with no release in two years is a risk.
3. Look for an official replacement. For example, `@angular/flex-layout` is deprecated, and teams moved to CSS flexbox and grid, or to the CDK layout tools.
4. If I must keep it for one hop, I test it well and note the risk in the pull request.

`--force` tells `ng update` to ignore peer dependency errors. The app may build but break at runtime.

</details>

**Follow-ups:**
- How do you find all libraries that depend on Angular? (`npm ls @angular/core`)
- What is a peer dependency?

**Avoid saying:** "I always use `--legacy-peer-deps`." It hides version conflicts until runtime.

### Q5. What is Angular's release and support policy?

**Say this first:** From version 22, Angular releases one major version a year, with minor and patch releases in between. Each major gets 24 months of support. That is 12 months of active support and 12 months of long-term support. Before version 22, majors came every 6 months.

<details>
<summary>Deeper answer</summary>

So an app that is two or three majors behind may already be out of support. Many companies plan an upgrade at least once a year. Breaking changes go through a **deprecation** first. A deprecated API stays for at least one more major version, and is removed only in a major release. The compiler and the docs warn you, so you can fix it early.

</details>

**Follow-ups:**
- Where would you check if your version is still supported? (the releases page on angular.dev)
- How do you find deprecated APIs in your code? (build warnings, IDE strikethrough, the Update Guide)

**Avoid saying:** "Every Angular version is supported forever." Old majors lose support when their LTS window ends.

### Q6. How do you upgrade without stopping feature work?

**Say this first:** I do the upgrade on its own branch, one hop per pull request, and merge each hop quickly. The CI pipeline in Azure DevOps runs build, tests and lint on each pull request. I keep the feature freeze short, often a day or two per hop, and tell the team before merging.

<details>
<summary>Deeper answer</summary>

Long-running upgrade branches get merge conflicts every day. So I merge `main` into the upgrade branch often, or do the hop quickly and merge. I deploy each hop to a test environment, such as an Azure App Service staging slot. QA runs smoke tests there before production.

Optional modernisation, like signals, control flow or standalone, comes later as separate work. That keeps the upgrade pull request small.

</details>

**Follow-ups:**
- What tests give you confidence after an upgrade?
- Would you mix the upgrade with new features in one pull request?

**Avoid saying:** "We stop all work for a month." Small, frequent hops are safer and cheaper.

### Q7. Which breaking changes have you seen during Angular upgrades?

**Say this first:** The big ones I remember are Ivy in 9 and the removal of View Engine in 13. Typed forms came in 14, and RxJS 7 deprecated `toPromise`. Old tools also went away: TSLint, Protractor, and later Karma for new projects.

<details>
<summary>Deeper answer</summary>

| Change | Fix |
| --- | --- |
| View Engine libraries in 13 | Update or replace the library |
| `toPromise()` deprecated in RxJS 7 | Use `firstValueFrom` or `lastValueFrom` |
| TSLint deprecated | `ng add @angular-eslint/schematics` |
| Protractor deprecated | Move end-to-end tests to Cypress or Playwright |
| Karma deprecated | Move unit tests to Vitest or Jest |
| `HttpClientModule` deprecated in 18 | `provideHttpClient()` |

Pick the ones you really faced, and say what you did. A real story beats a long list.

</details>

**Follow-ups:**
- What is the difference between `firstValueFrom` and `lastValueFrom`?
- How did you move from TSLint to ESLint?

**Avoid saying:** "We never had problems." Every real upgrade has some.

## Mistakes in real projects

1. **Jumping many majors at once.** Migrations are skipped and errors pile up. Fix: one major per hop, with `ng update` each time.
2. **Forgetting the pipeline's Node version.** The upgrade works on your laptop but fails in Azure DevOps. Fix: update the `NodeTool` task in the same pull request.
3. **Using `--force` as the fix.** Peer dependency errors are hidden, and the app breaks at runtime. Fix: upgrade or replace the library.
4. **Mixing the upgrade with refactoring.** The pull request becomes too big to review or revert. Fix: upgrade first, modernise in later pull requests.
5. **Ignoring deprecation warnings.** The next hop removes the API, and the work doubles. Fix: clear deprecations in each hop before moving on.

## Compare with

| | `ng update` | `npm install` / `npm update` |
| --- | --- | --- |
| Changes package versions | Yes, a whole package group together | Yes, one package at a time |
| Runs code migrations | Yes | No |
| Checks peer dependencies | Yes, stops on conflicts | Yes, with npm 7 and later |
| Blocks multi-major jumps | Yes | No |
| Best for | Angular and libraries that support it | Other packages |

## Where I used this

- Which Angular versions did you upgrade from and to? How many hops?
- Which library blocked an upgrade, and what did you do?
- Did you update Node in the Azure DevOps pipeline? Did anything else in CI change?
- How long did each hop take, and how did you keep features moving?

## Remember this

- One major version at a time. Read the Update Guide for each hop.
- `ng update @angular/core@N @angular/cli@N`, then Angular libraries, then the rest.
- Update Node and TypeScript locally and in the pipeline, using the compatibility table.
- Build, test and commit after every hop. Keep refactoring for later.
- From 22: one major a year, 24 months of support (12 active, 12 LTS). Before: every 6 months.
