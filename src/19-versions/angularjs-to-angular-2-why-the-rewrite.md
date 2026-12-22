# AngularJS to Angular 2: why the rewrite

> Type: Guide · Checked on: 2026-12-22

## In one line

The Angular team rebuilt AngularJS as Angular 2 to get components, TypeScript, better speed and better tooling.

## Release facts

| Item | When |
|---|---|
| AngularJS 1.0 | 2012 |
| Angular 2 announced | 2014 |
| Angular 2 final release | September 2016 |
| Angular 4 (there was no 3) | 2017 |
| AngularJS support ended | December 2021 |

## What changed that matters

**Performance.** AngularJS checks many values again and again in the [digest cycle](../07-angular/angularjs-1-x-the-digest-cycle.md). Big pages became slow, mostly on phones.

**Design.** AngularJS uses `$scope` and controllers. State could be changed from many places. Angular 2 is built from [components](../07-angular/how-angular-works.md) in a tree. Data goes down with inputs and up with events.

**Language.** Angular 2 uses TypeScript. You get types, classes and safer refactoring.

**Compilation.** Angular can compile templates at build time. This is called AOT, ahead-of-time compilation. It catches errors early and starts faster.

**Modules and loading.** It uses JavaScript modules and lazy-loaded routes.

**Why no Angular 3.** The router package was already at version 3. The team jumped to 4 to keep all packages in line.

| AngularJS | Angular |
|---|---|
| Controllers and `$scope` | Components |
| Digest cycle | Change detection over a component tree |
| `ng-repeat`, `ng-if` | `*ngFor`, `*ngIf`, then `@for`, `@if` |
| JavaScript | TypeScript |
| `$http` with promises | `HttpClient` with Observables |

## What interviewers ask

### Q1. Why did Angular not stay compatible with AngularJS?

**Say this first:** The problems were in the core design: the digest cycle, scope and controllers. Fixing them needed new ideas. Keeping old behaviour would have kept the old problems.

<details>
<summary>Deeper answer</summary>

The team offered `ngUpgrade` so both can run in one app. You move screen by screen. See [hybrid migration](../07-angular/angularjs-vs-angular-and-hybrid-migration.md).

</details>

**Follow-ups:**
- How does a hybrid app work?
- What would you migrate first?

**Avoid saying:** "Angular 2 is just AngularJS with TypeScript." It is a different framework.

### Q2. What is the difference between AngularJS and Angular?

**Say this first:** AngularJS is version 1, in JavaScript, with scopes and controllers. Angular is version 2 and later, in TypeScript, with components. AngularJS no longer gets official support.

<details>
<summary>Deeper answer</summary>

Change detection, dependency injection, routing and templates all work differently. Treat a move as a rewrite of the front end.

</details>

**Follow-ups:**
- Do you still have AngularJS in your project?

**Avoid saying:** "AngularJS apps stopped working." They still run, but get no security fixes from Google.

### Q3. How would you plan a migration from AngularJS?

**Say this first:** I would first list screens and shared services. Then I would move to components in AngularJS 1.5 style. After that I would use `ngUpgrade` and move route by route.

<details>
<summary>Deeper answer</summary>

Steps: add tests around key flows. Remove `$scope` use where you can. Bootstrap both frameworks. Move shared services first, then screens. Remove AngularJS when nothing uses it.

</details>

**Follow-ups:**
- When is a full rewrite better?

**Avoid saying:** "We will rewrite everything in one go." That is risky for a large live app.

## Remember this

- Rewrite reasons: speed, components, TypeScript, tooling.
- Angular 2 shipped in September 2016.
- There is no Angular 3.
- AngularJS support ended in December 2021.
- `ngUpgrade` lets both run together.
