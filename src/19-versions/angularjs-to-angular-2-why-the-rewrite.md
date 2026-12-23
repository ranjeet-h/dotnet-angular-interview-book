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

### The same screen, both ways

```javascript
// AngularJS 1.x
angular.module('shop').controller('CartCtrl', function ($scope, CartService) {
  $scope.items = [];
  CartService.load().then(function (items) { $scope.items = items; });
});
```

```typescript
// Angular 2 style: a component owns its data and template
@Component({
  selector: 'app-cart',
  template: '<li *ngFor="let item of items">{{ item.name }}</li>',
})
export class CartComponent implements OnInit {
  items: Item[] = [];
  constructor(private cart: CartService) {}
  ngOnInit() { this.cart.load().subscribe(items => (this.items = items)); }
}
```

The second one has types, so a wrong property name fails at build time.

### Why it matters to you

- Many service companies still keep one or two AngularJS apps.
- Migration work is common, and interviewers like real stories about it.
- "Why the rewrite?" tests if you understand design, not only syntax.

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

### Q4. What is the digest cycle, and why is it slow on big pages?

**Say this first:** AngularJS checks watched values again and again until nothing changes. With thousands of watchers, each event costs a lot.

<details>
<summary>Deeper answer</summary>

Each `{{ }}` and `ng-model` adds a watcher. One change can trigger several passes. Teams used one-time binding `::` to cut the number.

</details>

**Follow-ups:**
- What does `$scope.$apply` do?

### Q5. What is a component in AngularJS 1.5, and why did it help migration?

**Say this first:** `.component()` gives a self-contained piece with inputs and a controller. It is close to how Angular works.

<details>
<summary>Deeper answer</summary>

Rewrite directives and controllers into this style first. Use one-way `<` bindings. The later move to Angular is then much smaller.

</details>

**Follow-ups:**
- What is `bindings` with `<`?

### Q6. What does `ngUpgrade` let you do?

**Say this first:** It runs both frameworks in one app. An Angular component can sit inside AngularJS, and the other way round.

<details>
<summary>Deeper answer</summary>

"Downgrade" makes an Angular piece usable in AngularJS. "Upgrade" does the reverse. The bundle is bigger while both are loaded.

</details>

**Follow-ups:**
- What is the cost of running both?

### Q7. Why did Angular choose TypeScript?

**Say this first:** Large apps need types, refactoring support and good editor help. Decorators also give a clear way to describe classes.

<details>
<summary>Deeper answer</summary>

TypeScript compiles to JavaScript. Types exist only at build time, so data from a server still needs checking.

</details>

**Follow-ups:**
- What is a decorator?

### Q8. Your client wants to keep AngularJS for two more years. What do you say?

**Say this first:** I explain the risk: no official security fixes and fewer developers. Then I offer a staged plan.

<details>
<summary>Deeper answer</summary>

Reduce risk now: scan dependencies, set a content security policy, and stop adding new screens in AngularJS. Paid support from a third party is one option to check.

</details>

**Follow-ups:**
- Which screen would you move first?

## Common mistakes

- Saying Angular and AngularJS are versions of one codebase.
- Saying there was an Angular 3.
- Starting a migration with no tests on the main user journeys.
- Moving screens first while shared services still live only in AngularJS.
- Promising a date before you have counted the screens and custom directives.

## Remember this

- Rewrite reasons: speed, components, TypeScript, tooling.
- Angular 2 shipped in September 2016.
- There is no Angular 3.
- AngularJS support ended in December 2021.
- `ngUpgrade` lets both run together.
