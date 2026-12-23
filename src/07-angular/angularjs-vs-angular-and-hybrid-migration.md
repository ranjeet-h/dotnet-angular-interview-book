# AngularJS vs Angular, and hybrid migration

> Type: A · Level: Senior · Asked in: frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Your company has a large AngularJS app inside an ASP.NET MVC 5 project. It has 200 screens and real customers. AngularJS has had no official support since 31 December 2021, so security teams and clients start asking questions. A full rewrite would stop new features for a year, and the business will not accept that.

So the team must move to modern Angular while the app keeps running. Interviewers for senior and lead roles ask how you would plan this. They want to hear a safe, step-by-step plan, not "we will rewrite everything".

## The idea in plain words

Think of rebuilding a busy railway station while trains keep running. You cannot close the station for a year. So you rebuild one platform at a time. For a while, old and new platforms work side by side. Passengers walk between them on a shared bridge. When the last old platform is rebuilt, you remove the bridge.

- The old platforms are AngularJS screens.
- The new platforms are Angular components.
- The bridge is **ngUpgrade**, the official library that lets both frameworks run on one page.

**AngularJS** is the JavaScript framework, versions 1.x. **Angular** is the TypeScript framework that started at version 2. They share a name, but Angular is a full rewrite, not an upgrade. A **hybrid app** runs AngularJS and Angular together in one page during a migration.

## How it works

A hybrid migration with ngUpgrade follows these steps.

1. **Prepare the AngularJS code.** Update to AngularJS 1.8. Move screens to `.component()` style with `<` and `&` bindings. Use `controllerAs`, one component per file, and services for logic.
2. **Add a modern build.** Add TypeScript and a bundler, so both old and new code build together. Old ASP.NET bundles (`BundleConfig`) cannot build Angular.
3. **Bootstrap both frameworks.** Angular starts first. Its `UpgradeModule` then starts AngularJS on the same page. Remove `ng-app` from the HTML.
4. **Downgrade new Angular parts.** Write new screens in Angular. Wrap them with `downgradeComponent`, so AngularJS templates can use them.
5. **Upgrade old parts you still need.** Wrap an AngularJS component with `UpgradeComponent`, so an Angular template can use it. Share AngularJS services with a provider that reads AngularJS's `$injector`.
6. **Move routes one by one.** Each route belongs to one router. Move routes from the AngularJS router to the Angular router over time.
7. **Remove AngularJS.** When no AngularJS code is left, remove `UpgradeModule` and the AngularJS script.

Each DOM element is owned by only one framework. Angular components render Angular templates, and AngularJS components render AngularJS templates. ngUpgrade also keeps change detection in step. After an AngularJS digest, Angular runs its own check, and the other way round.

```mermaid
flowchart LR
    subgraph Hybrid page
      NG[Angular root: UpgradeModule] --> AJS[AngularJS app]
      AJS -->|uses downgraded| NC[New Angular component]
      NC -->|uses upgraded| OC[Old AngularJS component]
      AJS -.->|downgradeInjectable| S1[Angular service]
      NC -.->|$injector provider| S2[AngularJS service]
    end
```

## Code you would write at work

**Bootstrapping a hybrid app.** Code from `@angular/upgrade/static`. This needs an NgModule, even in new Angular versions:

```typescript
// app.module.ts
@NgModule({
  imports: [BrowserModule, UpgradeModule],
  declarations: [LegacyChartDirective],        // upgraded AngularJS component
})
export class AppModule {
  constructor(private upgrade: UpgradeModule) {}
  ngDoBootstrap() {
    // Angular is ready, now start AngularJS on the same page
    this.upgrade.bootstrap(document.body, ['shop'], { strictDi: true });
  }
}

// Angular 20 and later: platformBrowser() from @angular/platform-browser
platformBrowserDynamic().bootstrapModule(AppModule);
```

**Using a new Angular component in an AngularJS template:**

```typescript
import { downgradeComponent } from '@angular/upgrade/static';

angular.module('shop').directive(
  'orderSummary',                                        // used as <order-summary>
  downgradeComponent({ component: OrderSummaryComponent }) as angular.IDirectiveFactory
);
```

```html
<!-- inside an AngularJS template; inputs and outputs use Angular syntax -->
<order-summary [order]="vm.order" (paid)="vm.onPaid($event)"></order-summary>
```

**Using an old AngularJS component inside Angular:**

```typescript
@Directive({ selector: 'legacy-chart', standalone: false }) // Angular 19+ needs standalone: false here
export class LegacyChartDirective extends UpgradeComponent {
  @Input() data: number[] = [];
  constructor(elementRef: ElementRef, injector: Injector) {
    super('legacyChart', elementRef, injector);              // name of the AngularJS component
  }
}
```

**Sharing services both ways:**

```typescript
// Angular service for AngularJS code
angular.module('shop').factory('cartApi', downgradeInjectable(CartApiService));

// AngularJS service for Angular code
export const authServiceProvider = {
  provide: AuthService,
  useFactory: (i: any) => i.get('authService'),   // read it from the AngularJS injector
  deps: ['$injector'],
};
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.0 to 1.4 | Controllers and `$scope`. Hard to migrate as is. | "First we would refactor to components." |
| AngularJS 1.5 to 1.8 | `.component()` with one-way bindings and lifecycle hooks. Support ended on 31 December 2021. | "1.5+ components map well to Angular components." |
| Angular 2 (2016) and later | A full rewrite in TypeScript. ngUpgrade ships as `@angular/upgrade`. The `static` entry point works with ahead-of-time compiling. | "Angular is a new framework, so we need a bridge or a rewrite." |
| Angular 6 and later | Angular Elements arrives. It wraps an Angular component as a standard custom element. AngularJS pages can use it without ngUpgrade. | "Angular Elements is a lighter option for a few widgets." |
| Angular 14 to 19 | Standalone components arrive and become the default in 19. Hybrid apps still bootstrap through `UpgradeModule`, which is an NgModule. | "The hybrid root stays on NgModule. New components can be standalone." |
| Angular 21 and later | New apps are zoneless by default. ngUpgrade uses `NgZone` to keep both frameworks in sync, so a hybrid app keeps zone.js. | "We keep zone.js until AngularJS is gone, then plan zoneless." |

Check that `@angular/upgrade` supports your target Angular version before you plan the work.

## Interview questions

### Q1. What are the main differences between AngularJS and Angular?

**Say this first:** AngularJS is a JavaScript framework built on `$scope`, controllers and the digest cycle. Angular is a full rewrite in TypeScript, built on components and typed dependency injection. Angular checks changes in one pass, has a CLI, and is much faster on large pages.

<details>
<summary>Deeper answer</summary>

| Area | AngularJS 1.x | Angular 2 and later |
| --- | --- | --- |
| Language | JavaScript | TypeScript |
| Building block | Controller, `$scope`, directive | Component class |
| Change detection | Digest loop over all watchers | One pass, with zone.js or signals |
| DI | By name strings | By type, hierarchical injectors |
| Routing | `ngRoute` or UI-Router | `@angular/router`, lazy loading |
| HTTP | `$http` returns promises | `HttpClient` returns observables |
| Tooling | Grunt, Gulp, or ASP.NET bundles | Angular CLI |
| Status | End of life | Actively developed. One major version a year from Angular 22 (before that, every 6 months) |

</details>

**Follow-ups:**
- Why did Google not keep improving AngularJS?
- Is Angular 2 to Angular 20 also a rewrite? (no, those are upgrades with `ng update`)

**Avoid saying:** "Angular is AngularJS version 2." It is a different framework with a similar name.

### Q2. How would you migrate a large AngularJS app to Angular?

**Say this first:** I would not do a big-bang rewrite for a large app. First I prepare the AngularJS code: components, services and a TypeScript build. Then I run a hybrid app with ngUpgrade, or split by route. New work goes into Angular, and old screens move one at a time, starting with the simplest.

<details>
<summary>Deeper answer</summary>

A plan I would present:

1. **Audit.** Count screens, directives, third-party plugins and test coverage.
2. **Prepare.** Update to 1.8, refactor to `.component()`, remove `$scope` and `$rootScope` events.
3. **Choose the path.** Use ngUpgrade for mixed screens. Use a route split when screens are separate.
4. **Migrate leaves first.** Shared services and small widgets go first, then whole screens.
5. **Keep shipping.** Every sprint delivers features and some migration.
6. **Finish.** Remove AngularJS, then move to standalone and zoneless.

Set a deadline. A hybrid app costs more to run than either framework alone.

</details>

**Follow-ups:**
- How would you decide which screen goes first?
- How would you keep login working across both?

**Avoid saying:** "We will stop features and rewrite in six months." Big rewrites often run late and miss old business rules.

### Q3. What is ngUpgrade, and what do downgradeComponent and UpgradeComponent do?

**Say this first:** ngUpgrade is the official library that runs AngularJS and Angular on one page. `downgradeComponent` lets AngularJS templates use an Angular component. `UpgradeComponent` lets Angular templates use an AngularJS component. `downgradeInjectable` shares an Angular service with AngularJS.

<details>
<summary>Deeper answer</summary>

"Down" means going down to AngularJS, the older framework. "Up" means going up to Angular. So you downgrade new things and upgrade old things.

Only AngularJS components written in component style can be upgraded. A directive that uses `compile`, `replace` or `terminal` cannot. That is one more reason to refactor to `.component()` first.

To share an AngularJS service with Angular, write a provider. Its factory reads the service from AngularJS's `$injector`.

</details>

**Follow-ups:**
- Who owns a DOM element in a hybrid app?
- How does change detection work across both? (ngUpgrade runs Angular's check after each digest)

**Avoid saying:** "Downgrade means making the component older." It means making it usable from AngularJS.

### Q4. What are the other ways to migrate, besides ngUpgrade?

**Say this first:** I know three other ways. A route split runs the old and new apps side by side, and a proxy sends each URL to one app. Angular Elements wraps new Angular components as custom elements for old pages. A full rewrite fits small apps.

<details>
<summary>Deeper answer</summary>

| Path | Good for | Costs |
| --- | --- | --- |
| ngUpgrade hybrid | Screens that mix old and new parts | Complex setup, both frameworks in one bundle |
| Route split (strangler) | Screens that are separate pages | Full page reload between apps, shared layout twice |
| Angular Elements | A few new widgets on old pages | Each element carries Angular runtime code |
| Full rewrite | Small apps, or apps with good tests | Feature freeze, risk of missed rules |

For a route split on Azure, Azure Front Door or Application Gateway can send `/app/*` to the new Angular app. IIS URL Rewrite can do the same on a Windows server. Both apps share the login through a cookie or token on the same domain.

The **strangler fig pattern** means the new system grows around the old one and slowly replaces it.

</details>

**Follow-ups:**
- What is the strangler fig pattern?
- How would you share the header and menu across two apps?

**Avoid saying:** "ngUpgrade is the only official way." Route splits and Angular Elements are common too.

### Q5. What should you change in AngularJS code before the migration starts?

**Say this first:** I make the AngularJS code look like Angular. That means `.component()` with one-way `<` and `&` bindings, `controllerAs`, and no `$scope` in controllers. Business logic moves into services. I add TypeScript and a bundler, and I update to AngularJS 1.8.

<details>
<summary>Deeper answer</summary>

More preparation steps:

- Replace `$rootScope` events with services.
- Replace two-way `=` bindings with `<` and `&`.
- Move code from `link` functions into component controllers where you can.
- Write unit tests for services. They prove the behaviour stays the same after the move.
- Replace jQuery plugins that have no Angular version, or plan wrappers for them.

Each of these steps also improves the old app, even if the migration stops.

</details>

**Follow-ups:**
- Why does `=` binding make migration harder?
- How do you test AngularJS code? (Karma and Jasmine with `angular-mocks`)

**Avoid saying:** "We can start the migration on day one with the code as it is." Upgrading controller-heavy code is very hard.

### Q6. How do routing and login work in a hybrid app?

**Say this first:** Each URL should belong to one router. AngularJS routes stay in UI-Router or `ngRoute`, and new routes go to the Angular router. Login state lives in one shared service or a cookie, so both sides see the same user.

<details>
<summary>Deeper answer</summary>

Angular's router can be told to ignore URLs it does not own, with a custom `UrlHandlingStrategy`. `setUpLocationSync` from `@angular/router/upgrade` helps keep the two routers in step. Keep one HTTP interceptor path for the token. Downgrade the Angular auth service so AngularJS code uses the same one. Then a token refresh happens in one place.

</details>

**Follow-ups:**
- What happens if both routers try to handle the same URL?
- Where would you store the token?

**Avoid saying:** "Both routers can own every route." They will fight over the URL.

### Q7. What are the risks of a hybrid app, and how do you reduce them?

**Say this first:** The bundle is larger, because both frameworks load. Change detection runs in both frameworks, so busy pages can get slower. Debugging is harder, and the team must know both. I reduce the risk with a clear end date, leaf-first moves, and tests on each moved screen.

<details>
<summary>Deeper answer</summary>

Other risks:

- **Performance.** Every AngularJS digest triggers an Angular check. `downgradeModule` starts Angular lazily and avoids some of this, but it has more limits. Read the official upgrade guide before you choose it.
- **Third-party plugins.** Old jQuery plugins may have no Angular version.
- **Team skills.** New joiners must learn AngularJS too.
- **Long life.** A hybrid that never finishes is the worst result. Track the number of old screens every sprint.

</details>

**Follow-ups:**
- How would you measure progress?
- When would you stop the hybrid approach and rewrite the rest?

**Avoid saying:** "Hybrid has no cost." It is a bridge, and bridges have upkeep.

## Mistakes in real projects

1. **Starting ngUpgrade on controller-heavy code.** Upgrading `$scope` code is painful and slow. Fix: refactor to `.component()` with one-way bindings first.
2. **No end date.** The app stays hybrid for years and is harder to run than before. Fix: set a target and track old screens every sprint.
3. **Two sources of truth.** The same data lives in an AngularJS service and an Angular service. Fix: keep one service and share it with `downgradeInjectable`.
4. **Both routers on one URL.** Navigation loops and blank screens. Fix: give each URL one owner.
5. **Moving big screens first.** The first move takes months and the team loses faith. Fix: start with small leaf components and shared services.

## Compare with

| | ngUpgrade hybrid | Route split | Full rewrite |
| --- | --- | --- | --- |
| Old and new on one page | Yes | No, one app per URL | No |
| Setup effort | High | Medium | Low at the start |
| Feature freeze needed | No | No | Often yes |
| Risk | Medium, spread over time | Low to medium | High, at the end |
| Best for | Large apps with mixed screens | Apps with separate areas | Small apps or good test coverage |

## Where I used this

- Did you work on an AngularJS app that needed to move? What path did the team choose, and why?
- Did you use `downgradeComponent` or Angular Elements? What problems did you hit?
- How did the AngularJS app connect to the .NET backend, through MVC views or Web API?
- If you have not migrated one, how would you plan it for an app you know?

## Remember this

- AngularJS and Angular are different frameworks. Angular is a rewrite, not an upgrade.
- Prepare first: AngularJS 1.8, `.component()`, `<` and `&` bindings, services, TypeScript build.
- Downgrade new Angular parts for AngularJS. Upgrade old AngularJS parts for Angular.
- Other paths: route split, Angular Elements, or a rewrite for small apps.
- Set an end date, move leaves first, and keep shipping features.
