# How Angular works: components, templates and bootstrapping

> Type: A · Level: Basic · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

In an old jQuery page, you find a `div` by its id and change its text by hand. Every click handler updates the screen itself. As the page grows, two handlers change the same `div`, and the screen shows the wrong value. Nobody knows which code owns which part of the page.

Angular fixes this. You describe the screen once, in a template. You keep the data in a class. Angular keeps the screen in sync with the data. Interviewers start with "How does an Angular app start and run?" to see if you know the parts behind the magic.

## The idea in plain words

Think of a wedding hall with a caterer. The hall manager (Angular) opens the hall in the morning. Each counter (a component) has a menu card (the template) and a cook (the class). When the cook changes a dish, the menu card on that counter is updated. The manager also supplies the shared things, like gas and water (services), through one store room (dependency injection).

**Angular** is a framework for building single-page apps. A **single-page app** loads one HTML page and then changes the screen with JavaScript, without full page reloads.

## How it works

1. **The browser loads `index.html`.** It holds an empty tag such as `<app-root></app-root>`. It also loads the JavaScript files that the Angular CLI built.
2. **`main.ts` starts the app.** This step is called **bootstrapping**. New apps call `bootstrapApplication(App, appConfig)`. Older apps call `platformBrowserDynamic().bootstrapModule(AppModule)`.
3. **Angular creates the root injector.** An **injector** is the object that creates and hands out services. The providers in `appConfig` (router, `HttpClient`, and so on) go into it.
4. **Angular finds `<app-root>` and creates the root component.** A **component** is a TypeScript class plus a template, styles and a CSS selector. The selector tells Angular which tag the component owns.
5. **Angular renders the template.** The compiler has already turned the HTML template into JavaScript instructions. These instructions create the real DOM nodes. Angular does not use a virtual DOM.
6. **Child components render inside.** When the template has `<app-order-list>`, Angular creates that component too. So the app becomes a **tree of components**.
7. **Change detection keeps the screen in sync.** When data changes, Angular checks the components and updates only the DOM nodes whose values changed.
8. **The router swaps pages.** The router shows a different component inside `<router-outlet>` when the URL changes. The browser does not reload.

```mermaid
flowchart TD
    A[Browser loads index.html] --> B[main.ts runs]
    B --> C[bootstrapApplication or bootstrapModule]
    C --> D[Root injector with providers]
    C --> E[Root component App]
    E --> F[Child components]
    F --> G[Real DOM]
    H[Data changes] --> I[Change detection]
    I --> G
```

Two more words come up often:

- **AOT (ahead-of-time) compilation** means the CLI compiles templates at build time. The browser gets ready JavaScript, so the app starts faster and template errors show at build time.
- **Ivy** is the name of the current Angular compiler and runtime. It has been the default since Angular 9.

## Code you would write at work

A modern start-up (Angular 17 and later, standalone):

```typescript
// main.ts
import { bootstrapApplication } from '@angular/platform-browser';
import { App } from './app/app';
import { appConfig } from './app/app.config';

bootstrapApplication(App, appConfig)          // start the app with the root component
  .catch(err => console.error(err));          // log start-up errors instead of a blank page

// app.config.ts
export const appConfig: ApplicationConfig = {
  providers: [
    provideRouter(routes),                    // the router, for page navigation
    provideHttpClient(),                      // HttpClient, to call the .NET API
  ],
};
```

A simple component:

```typescript
// order-summary.ts (Angular 19+ is standalone by default)
@Component({
  selector: 'app-order-summary',              // used as <app-order-summary> in a template
  template: `
    <h2>Order {{ orderId() }}</h2>
    <p>Total: {{ total() | currency:'INR' }}</p>
    <button (click)="refresh()">Refresh</button>
  `,
  imports: [CurrencyPipe],                    // what this template uses
})
export class OrderSummary {
  orderId = input.required<number>();         // value comes from the parent
  total = signal(0);                          // local state; the screen updates when it changes

  refresh() { this.total.set(1499); }
}
```

The older NgModule start-up (Angular 2 to 14, still common):

```typescript
// main.ts
platformBrowserDynamic().bootstrapModule(AppModule)
  .catch(err => console.error(err));

// app.module.ts
@NgModule({
  declarations: [AppComponent],               // components that belong to this module
  imports: [BrowserModule, HttpClientModule],
  bootstrap: [AppComponent],                  // the root component to start with
})
export class AppModule {}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | `ng-app` on the page starts the app. Controllers and `$scope` hold data. A digest cycle checks every watcher. | "AngularJS used $scope and a digest loop. Angular 2 was a full rewrite with components and TypeScript." |
| Angular 2 to 8 | Components and NgModules. `bootstrapModule(AppModule)`. The old compiler was called View Engine. | "We bootstrapped an AppModule. Every component had to be declared in a module." |
| Angular 9 to 13 | Ivy becomes the default compiler. AOT is the default for builds. View Engine was removed in Angular 13. | "Ivy gave smaller bundles and better errors." |
| Angular 14 to 16 | Standalone components arrive (preview in 14, stable in 15). `bootstrapApplication` and `provideRouter` arrive. Signals arrive in 16 as a preview. | "We could start an app without any NgModule." |
| Angular 17 to 19 | New projects are standalone. New control flow (`@if`, `@for`) and `@defer`. A faster esbuild-based build. From 19, components are standalone by default. | "New apps have no AppModule. The config lives in app.config.ts." |
| Angular 20 and later | New style guide drops most file suffixes, so `user.component.ts` becomes `user.ts`. Angular 21 makes new apps zoneless. Angular 22 makes OnPush the default change detection. | "Modern Angular is standalone, signal-based and zoneless. Old apps still work and can move step by step." |

## Interview questions

### Q1. How does an Angular app start?

**Say this first:** The browser loads `index.html`, which has the root tag, like `<app-root>`. Then `main.ts` runs and bootstraps the root component. Angular creates the root injector, renders the root component into that tag, and then renders its child components.

<details>
<summary>Deeper answer</summary>

In new apps, `main.ts` calls `bootstrapApplication(App, appConfig)`. The `appConfig` lists app-wide providers, like `provideRouter` and `provideHttpClient`. In older apps, `main.ts` calls `platformBrowserDynamic().bootstrapModule(AppModule)`. The `AppModule` has `bootstrap: [AppComponent]`. In both cases, the CLI has already compiled the templates ahead of time. The `angular.json` file tells the CLI which `main.ts` and `index.html` to use.

</details>

**Follow-ups:**
- What is in `angular.json`?
- What happens if the root selector is not in `index.html`? (Angular throws an error that no element matches the selector.)

**Avoid saying:** "The browser reads the HTML templates directly." The CLI compiles templates into JavaScript first.

### Q2. What is a component?

**Say this first:** A component is a TypeScript class with a template, styles and a selector. The class holds the data and logic. The template shows the data. The selector is the HTML tag where Angular puts the component.

<details>
<summary>Deeper answer</summary>

A component is a directive that has its own template. It is the main building block of an Angular app. Components form a tree, starting from the root component. Good components are small and do one job. A common split is **smart (container) components** that load data, and **dumb (presentational) components** that only show data through inputs and raise events through outputs.

</details>

**Follow-ups:**
- What is the difference between a component and a directive?
- What is view encapsulation?

**Avoid saying:** "A component is just an HTML page." It is a class plus a template, and many components make one page.

### Q3. What is the difference between AOT and JIT compilation?

**Say this first:** JIT (just-in-time) compiles templates in the browser when the app starts. AOT (ahead-of-time) compiles them at build time. AOT is the default since Angular 9. It starts faster, sends a smaller bundle and catches template errors at build time.

<details>
<summary>Deeper answer</summary>

With JIT, the browser must download the Angular compiler too. With AOT, the browser gets ready JavaScript instructions, so there is no compiler download. AOT also blocks some template injection attacks, because templates are not compiled from strings at run time. Old Angular 2 to 8 apps sometimes used JIT for `ng serve` and AOT only for production.

</details>

**Follow-ups:**
- What is Ivy?
- Why did a template error show only in production in old apps? (dev used JIT, prod used AOT)

**Avoid saying:** "AOT means server-side rendering." They are different things.

### Q4. Does Angular use a virtual DOM?

**Say this first:** No. React uses a virtual DOM and compares two trees. Angular compiles each template into instructions that know exactly which DOM nodes depend on which values. During change detection, Angular checks those bindings and updates only the nodes that changed.

<details>
<summary>Deeper answer</summary>

Each template has a creation step and an update step. The creation step builds the DOM once. The update step compares each bound value with its last value. If a value changed, Angular updates that one DOM property. So Angular compares values, not whole DOM trees.

</details>

**Follow-ups:**
- What triggers change detection?
- What is OnPush?

**Avoid saying:** "Angular redraws the whole page on every change." It updates only changed bindings.

### Q5. What is view encapsulation?

**Say this first:** View encapsulation keeps a component's CSS inside that component. The default is `Emulated`. Angular adds unique attributes to the elements and rewrites the CSS selectors, so the styles do not leak to other components.

<details>
<summary>Deeper answer</summary>

There are three options in `ViewEncapsulation`:

- `Emulated` (default): Angular fakes scoping with generated attributes such as `_ngcontent-abc`.
- `ShadowDom`: uses the browser's real Shadow DOM.
- `None`: styles become global and can affect the whole app.

To style a child component from a parent, teams sometimes use `::ng-deep`. It is deprecated, so prefer global styles or CSS variables.

</details>

**Follow-ups:**
- How do you style a third-party component?
- Where do you put global styles? (`styles.css` or the `styles` array in `angular.json`)

**Avoid saying:** "Component styles are always global." Only with `ViewEncapsulation.None` or global style files.

### Q6. What are the main building blocks of Angular?

**Say this first:** Components and templates build the screen. Directives and pipes change how templates behave. Services hold logic and data, and dependency injection shares them. The router handles pages. Older apps also use NgModules to group these.

<details>
<summary>Deeper answer</summary>

Add the tools around them. The Angular CLI creates, builds, serves and tests the app. RxJS handles streams like HTTP calls. Signals handle state in new versions. `HttpClient` calls the .NET API. Forms handle user input with validation.

</details>

**Follow-ups:**
- What is a service, and why not put API calls in a component?
- What is the Angular CLI used for?

**Avoid saying:** "Modules are required in every Angular app." They are optional since Angular 14.

### Q7. What is the difference between AngularJS and Angular?

**Say this first:** AngularJS (1.x) is the old JavaScript framework with controllers, `$scope` and a digest cycle. Angular (2 and later) is a full rewrite in TypeScript. It uses components, a compiler and a faster change detection.

<details>
<summary>Deeper answer</summary>

AngularJS checked every watcher in a loop, again and again, until nothing changed. This got slow on big pages. Angular checks the component tree once per cycle, top to bottom. Angular also has a CLI, AOT compilation, and better mobile performance. AngularJS reached end of support at the end of 2021, so old apps should move.

</details>

**Follow-ups:**
- How would you migrate an AngularJS app? (hybrid app with `ngUpgrade`, or rewrite screen by screen)

**Avoid saying:** "Angular 2 is AngularJS version 2." It is a new framework with a similar name.

## Mistakes in real projects

1. **Too much logic in components.** API calls and business rules sit in the component, so nothing is reusable or testable. Fix: move them into services.
2. **One huge component per page.** A 1,500-line component is hard to change. Fix: split it into small child components with inputs and outputs.
3. **Touching the DOM directly.** Code like `document.getElementById` fights Angular and breaks server-side rendering. Fix: use bindings, or `Renderer2` and template references when you must.
4. **Global CSS by accident.** Setting `ViewEncapsulation.None` on one component breaks styles elsewhere. Fix: keep the default and use global style files on purpose.
5. **Mixed old and new style with no plan.** Half the app uses NgModules and half uses standalone, with no rule. Fix: agree a rule, such as "new code is standalone", and migrate in steps.

## Compare with

| | AngularJS 1.x | Angular (2 and later) | React |
| --- | --- | --- | --- |
| Language | JavaScript | TypeScript | JavaScript or TypeScript |
| Building block | Controller and `$scope` | Component | Function component |
| Updating the screen | Digest cycle with watchers | Compiled templates and change detection | Virtual DOM diff |
| Kind | Framework | Full framework (router, forms, HTTP built in) | Library (you add router and others) |

## Where I used this

- Which Angular version does your current project use? Does it start with `bootstrapModule` or `bootstrapApplication`?
- How is your app split into components? Name one smart and one dumb component.
- Did you ever move logic from a component into a service? Why?
- Did you ever upgrade the Angular version? What broke first?

## Remember this

- `index.html` has `<app-root>`. `main.ts` bootstraps the root component.
- New apps: `bootstrapApplication(App, appConfig)`. Old apps: `bootstrapModule(AppModule)`.
- A component is a class, a template, styles and a selector. The app is a tree of components.
- AOT compiles templates at build time. Ivy is the compiler since Angular 9. No virtual DOM.
- Default view encapsulation is `Emulated`, so component CSS stays inside the component.
