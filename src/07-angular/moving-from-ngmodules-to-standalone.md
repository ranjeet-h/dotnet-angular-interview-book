# Moving from NgModules to standalone

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

Your app was built on Angular 8. It has an `AppModule`, a `CoreModule`, a `SharedModule` and 30 feature modules. A new developer adds a component and forgets to declare it. The build fails with "is not a known element". Another developer imports `SharedModule` into a lazy module and pulls 40 unused components into it.

Angular now makes components **standalone** by default. New code, docs and libraries assume it. So teams must move old apps across. Interviewers ask how you would do it safely, without stopping feature work.

## The idea in plain words

Think of tiffin boxes. In the old way, a caterer packs all dishes into one big box per department. To get one dish, you must take the whole box. In the new way, each dish has its own small box with its own label. You pick only the boxes you need.

- The big department box is an **NgModule**.
- The small labelled box is a **standalone component**. It lists what it needs in its own `imports`.

A **standalone component** is a component that does not belong to any NgModule. It imports the other components, directives and pipes it uses by itself. For the concept in detail, see [Standalone components vs NgModules](standalone-components-vs-ngmodules.md). This page is about the move.

## How it works

The safe path has six steps. Commit after each one, so you can go back.

1. **Update Angular first.** You need Angular 15.2 or later for the migration schematic. A **schematic** is a script from Angular that changes your code for you. Newer versions give better results.
2. **Convert declarations.** Run `ng generate @angular/core:standalone` and pick "Convert all components, directives and pipes to standalone". It adds `imports` to each component and moves them out of `declarations`. Build and test.
3. **Remove empty modules.** Run the schematic again and pick "Remove unnecessary NgModule classes". It deletes modules that now do nothing. Build and test.
4. **Switch the bootstrap.** Run it a third time and pick "Bootstrap the project using standalone APIs". It replaces `bootstrapModule(AppModule)` with `bootstrapApplication(AppComponent, ...)`. Build and test.
5. **Clean up by hand.** Change lazy routes to `loadComponent` or route files. Replace `forRoot()` modules with `provide...()` functions. Remove `SharedModule` and `CoreModule`.
6. **Fix the tests.** Move components from `declarations` to `imports` in `TestBed`, and use provider functions there too.

```mermaid
flowchart LR
    A[Update to 15.2 or later] --> B[Schematic mode 1: convert declarations]
    B --> C[Schematic mode 2: remove empty modules]
    C --> D[Schematic mode 3: bootstrapApplication]
    D --> E[Manual: routes, providers, shared modules]
    E --> F[Fix tests, then commit]
```

You do not need to finish in one go. Standalone components can be imported into an NgModule. An NgModule can be imported into a standalone component. So old and new code work together during the move.

## Code you would write at work

**Before: the module bootstrap** (Angular 2 to 14 style):

```typescript
@NgModule({
  declarations: [AppComponent],
  imports: [BrowserModule, HttpClientModule, RouterModule.forRoot(routes)],
  providers: [{ provide: HTTP_INTERCEPTORS, useClass: AuthInterceptor, multi: true }],
  bootstrap: [AppComponent],
})
export class AppModule {}
```

**After: the standalone bootstrap** (Angular 15 and later):

```typescript
// main.ts
bootstrapApplication(AppComponent, appConfig);

// app.config.ts
export const appConfig: ApplicationConfig = {
  providers: [
    provideRouter(routes),
    provideHttpClient(withInterceptors([authInterceptor])), // functional interceptor
    // provideHttpClient(withInterceptorsFromDi()) keeps old class interceptors working
    importProvidersFrom(LegacyChartsModule.forRoot()),       // a library with no provide function yet
  ],
};
```

**Lazy routes, before and after:**

```typescript
// Before: lazy load a whole module
{ path: 'admin', loadChildren: () => import('./admin/admin.module').then(m => m.AdminModule) }

// After: lazy load a routes file, or one component
{ path: 'admin', loadChildren: () => import('./admin/admin.routes').then(m => m.ADMIN_ROUTES) },
{ path: 'profile', loadComponent: () => import('./profile/profile.component').then(m => m.ProfileComponent) },
```

**Replacing SharedModule.** Each component imports only what it uses:

```typescript
@Component({
  selector: 'app-order-list',
  imports: [RouterLink, DatePipe, CurrencyPipe, OrderCardComponent], // no SharedModule
  templateUrl: './order-list.component.html',
})
export class OrderListComponent {}
// Angular 19+: standalone is the default. Angular 15 to 18 need standalone: true.
```

**Tests, after the move:**

```typescript
TestBed.configureTestingModule({
  imports: [OrderListComponent],                         // was: declarations
  providers: [provideHttpClient(), provideHttpClientTesting()],
});
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| Angular 2 to 13 | NgModules only. Every component is declared in exactly one module. | "We had core, shared and feature modules." |
| Angular 14 | Standalone components, directives and pipes arrive as developer preview. | "14 was a preview. We did not use it in production." |
| Angular 15 | Standalone is stable. `bootstrapApplication`, `provideRouter` and `provideHttpClient` are ready. The migration schematic arrives in 15.2. | "From 15.2 there is an official schematic for the move." |
| Angular 16 to 17 | `ng new --standalone` arrives in 16. From 17, `ng new` makes standalone apps by default. | "New apps have no AppModule." |
| Angular 18 | `HttpClientModule` is deprecated. Use `provideHttpClient()`. | "We replaced HttpClientModule with provideHttpClient." |
| Angular 19 and later | `standalone: true` is the default. `ng update` adds `standalone: false` to components still declared in a module. `provideAppInitializer` replaces the `APP_INITIALIZER` token style. | "After 19, a component in a module must say standalone: false." |

NgModules are still supported. Many libraries and hybrid AngularJS apps still use them.

## Interview questions

### Q1. How would you move an existing NgModule app to standalone?

**Say this first:** I update Angular to 15.2 or later, then run the standalone schematic in its three modes, in order. I build, test and commit after each mode. Then I clean up by hand: lazy routes, `forRoot` modules, and the shared modules.

<details>
<summary>Deeper answer</summary>

The three modes are:

1. Convert all components, directives and pipes to standalone.
2. Remove unnecessary NgModule classes.
3. Bootstrap the project using standalone APIs.

You can point the schematic at one folder, so you can move one feature at a time. Run it on a clean git branch. Review the diff, because the schematic sometimes adds more imports than a component needs.

</details>

**Follow-ups:**
- Can you move one feature at a time?
- What does the schematic not do for you?

**Avoid saying:** "Delete all modules and fix the errors." That breaks the app for days.

### Q2. What does the standalone schematic not do?

**Say this first:** It does not change lazy routes from `loadChildren` modules to `loadComponent` or route files. It cannot remove modules that still hold providers or are used by libraries. It does not split a `SharedModule` into what each component really needs. I do those by hand.

<details>
<summary>Deeper answer</summary>

Other manual work:

- Replace `RouterModule.forRoot` and `HttpClientModule` with `provideRouter` and `provideHttpClient`, if the bootstrap step did not.
- Move class interceptors to functional ones, or keep them with `withInterceptorsFromDi()`.
- Replace `CoreModule` singletons with `providedIn: 'root'` services or providers in `app.config.ts`.
- Fix tests that still use `declarations`.
- Check bundle size. Lazy loading should now be finer.

</details>

**Follow-ups:**
- How do you check that lazy loading still works? (the build output lists lazy chunk files)
- What is `importProvidersFrom`?

**Avoid saying:** "The schematic does everything." It does the bulk, not the cleanup.

### Q3. How do you replace modules like RouterModule.forRoot and HttpClientModule?

**Say this first:** Angular gives provider functions for them. `RouterModule.forRoot(routes)` becomes `provideRouter(routes)`. `HttpClientModule` becomes `provideHttpClient()`. `BrowserAnimationsModule` becomes `provideAnimations()` or `provideAnimationsAsync()`. These go into the `providers` array of `app.config.ts`.

<details>
<summary>Deeper answer</summary>

Router features become `with...` functions. `withComponentInputBinding()` and `withPreloading(PreloadAllModules)` are examples. HTTP interceptors work the same way: `withInterceptors([...])` for functional ones and `withInterceptorsFromDi()` for class ones.

Many libraries follow the same pattern, such as NgRx with `provideStore()`. If a library still ships only a module, wrap it with `importProvidersFrom(TheModule.forRoot())`.

For animations, newer versions add native enter and leave animations. Check the docs for your version before adding the animations package.

</details>

**Follow-ups:**
- Where do the providers go in a standalone app? (`app.config.ts`, or a route's `providers`)
- How do you add route-level providers?

**Avoid saying:** "Import `HttpClientModule` into every component." It belongs once, at the root, as `provideHttpClient()`.

### Q4. Can NgModules and standalone components live in the same app?

**Say this first:** Yes. A standalone component can import an NgModule, and an NgModule can import a standalone component. That is what makes a step-by-step move possible. Teams often leave some modules in place for months.

<details>
<summary>Deeper answer</summary>

```typescript
@NgModule({
  declarations: [OldReportComponent],
  imports: [CommonModule, NewChartComponent], // standalone component inside a module
})
export class ReportsModule {}
```

In Angular 19 and later, `OldReportComponent` must have `standalone: false`, because standalone is now the default. `ng update` adds that line for you.

</details>

**Follow-ups:**
- What happens if you forget `standalone: false` in Angular 19+? (a compile error that the component cannot be declared)
- Why keep some modules?

**Avoid saying:** "Mixing them is not allowed." It is supported and common.

### Q5. What happens to SharedModule and CoreModule?

**Say this first:** `SharedModule` goes away. Each component imports only the components, directives and pipes it uses. `CoreModule` goes away too. Its singleton services become `providedIn: 'root'`, and its setup moves to `app.config.ts`.

<details>
<summary>Deeper answer</summary>

`SharedModule` often caused big lazy chunks, because every lazy module imported everything in it. Direct imports let the build tool drop what is not used. If a group of items always goes together, export a constant array:

```typescript
export const FORM_PARTS = [ReactiveFormsModule, FieldErrorComponent, RequiredMarkDirective];
// imports: [FORM_PARTS] works, because imports accepts nested arrays
```

`CoreModule` often had a guard to stop it being imported twice. With `providedIn: 'root'` services, that guard is no longer needed.

</details>

**Follow-ups:**
- Why did `SharedModule` make bundles bigger?
- What is tree shaking? (the build removes code that nothing imports)

**Avoid saying:** "Make one big standalone SharedComponent." That brings back the same problem.

### Q6. How do lazy-loaded routes change?

**Say this first:** Instead of lazy loading a module, you lazy load a routes file with `loadChildren`, or one component with `loadComponent`. Route-level services go into the route's `providers` array. Guards and resolvers are usually functions now.

<details>
<summary>Deeper answer</summary>

```typescript
// admin.routes.ts
export const ADMIN_ROUTES: Routes = [
  {
    path: '',
    providers: [AdminApiService],          // one instance for this lazy area
    canActivate: [() => inject(AuthService).isAdmin()],
    children: [
      { path: 'users', loadComponent: () => import('./users.component').then(m => m.UsersComponent) },
    ],
  },
];
```

Route `providers` create an **environment injector** for that route tree. It behaves like the injector a lazy module used to create.

</details>

**Follow-ups:**
- What is the difference between `loadChildren` and `loadComponent`?
- What is a functional guard?

**Avoid saying:** "Standalone apps cannot lazy load." They lazy load more finely than modules.

### Q7. How do unit tests change after the move?

**Say this first:** In `TestBed`, the component moves from `declarations` to `imports`. Providers use the same functions as the app, like `provideHttpClient()` and `provideHttpClientTesting()`. To replace a child component with a fake, use `TestBed.overrideComponent`.

<details>
<summary>Deeper answer</summary>

A standalone component brings its own imports into the test. So the test may render real child components. That is often fine. If a child is heavy, override the component's imports with a stub:

```typescript
TestBed.overrideComponent(OrderListComponent, {
  remove: { imports: [OrderChartComponent] },
  add: { imports: [FakeOrderChartComponent] },
});
```

</details>

**Follow-ups:**
- What is `provideHttpClientTesting`?
- How do you test a functional guard? (call it inside `TestBed.runInInjectionContext`)

**Avoid saying:** "Tests do not change." Every `declarations` entry for a standalone component breaks.

## Mistakes in real projects

1. **One giant pull request.** Hundreds of files change and nobody can review it. Fix: run one schematic mode per pull request, or one feature folder at a time.
2. **Keeping `SharedModule` as a habit.** Lazy chunks stay big. Fix: import only what each component uses.
3. **`HttpClientModule` imported in a lazy area.** It creates a second `HttpClient`, and root interceptors stop running there. Fix: call `provideHttpClient()` once at the root.
4. **Services in a component's `providers` by mistake.** Each component gets its own copy, so state is not shared. Fix: use `providedIn: 'root'` for app-wide services.
5. **Skipping tests between steps.** A later step hides which change broke the app. Fix: build, test and commit after each mode.

## Compare with

| | NgModule app | Standalone app |
| --- | --- | --- |
| Bootstrap | `platformBrowserDynamic().bootstrapModule(AppModule)` | `bootstrapApplication(AppComponent, appConfig)` |
| App-wide setup | `imports` and `providers` of `AppModule` | `providers` in `app.config.ts` |
| Router | `RouterModule.forRoot(routes)` | `provideRouter(routes)` |
| HTTP | `HttpClientModule` | `provideHttpClient()` |
| Lazy loading | `loadChildren` a module | `loadChildren` a routes file, or `loadComponent` |
| Where a component gets its parts | The module that declares it | Its own `imports` |

## Where I used this

- Which Angular version did your app start on, and does it still have an `AppModule`?
- Did you run the standalone schematic? What did you fix by hand afterwards?
- Did removing `SharedModule` change your bundle sizes?
- How did you split the work so feature delivery did not stop?

## Remember this

- Update to 15.2 or later, then run `ng generate @angular/core:standalone` in three modes, in order.
- Build, test and commit after every mode.
- `forRoot` modules become `provide...()` functions in `app.config.ts`.
- `SharedModule` and `CoreModule` go away. Each component imports what it uses.
- Angular 19+: standalone is the default. Declared components need `standalone: false`.
