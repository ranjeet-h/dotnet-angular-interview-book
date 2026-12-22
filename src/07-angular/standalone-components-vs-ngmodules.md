# Standalone components vs NgModules

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

You add a new `DatePickerComponent` to an old Angular app. You use it in a template, and the build fails with "'app-date-picker' is not a known element". The reason: you declared it in `SharedModule`, but the page lives in `OrdersModule`, which does not import `SharedModule`. You spend an hour reading module files to find the missing import.

NgModules made every component depend on a module file far away. **Standalone components** remove that layer. Each component lists what it uses, right in its own file. Most interviews now ask how the two work and how you would move an old app.

## The idea in plain words

Think of a society gym. In the old way, you join through a family membership card (the NgModule). Your access depends on what the card covers, not on you. In the new way, each person has their own pass (standalone) that lists exactly which rooms they can use.

An **NgModule** is a class with `@NgModule` that groups components, directives and pipes, and says what they can use. A **standalone component** is a component that does not belong to any NgModule. It imports what its template needs by itself.

## How it works

**The NgModule way**

1. You **declare** a component in exactly one NgModule, in its `declarations` array.
2. The module **imports** other modules, like `CommonModule` or `FormsModule`. All declared components can use what the module imports.
3. The module **exports** components that other modules may use.
4. **Providers** in the module register services.
5. The app starts with `bootstrapModule(AppModule)`. Lazy routes use `loadChildren` to load a feature module.

**The standalone way**

1. The component has its own `imports` array. It lists the components, directives and pipes its template uses.
2. Since Angular 19, `standalone: true` is the default, so you do not write it. Before Angular 19, you wrote `standalone: true` yourself.
3. The app starts with `bootstrapApplication(App, appConfig)`. App-wide services go into `appConfig.providers`, using functions like `provideRouter` and `provideHttpClient`.
4. Lazy routes use `loadComponent` for one component, or `loadChildren` that returns a list of routes.
5. A route can have its own `providers`. This replaces the old trick of a lazy module with its own providers.

```mermaid
flowchart LR
    subgraph Old[NgModule way]
        M[OrdersModule] -->|declares| C1[OrderList]
        M -->|imports| S[SharedModule]
        S -->|exports| D[DatePicker]
    end
    subgraph New[Standalone way]
        C2[OrderList] -->|imports| D2[DatePicker]
        C2 -->|imports| P[DatePipe]
    end
```

The two can live together:

- A standalone component can import an NgModule, such as `MatTableModule` from an older library.
- An NgModule can import a standalone component in its `imports` array (not in `declarations`).
- `importProvidersFrom(SomeModule)` pulls the providers out of an old module into `bootstrapApplication`.

## Code you would write at work

A standalone component (Angular 19 and later, where standalone is the default):

```typescript
@Component({
  selector: 'app-order-list',
  imports: [DatePipe, RouterLink, OrderStatusBadge], // only what this template uses
  template: `
    @for (order of orders(); track order.id) {
      <a [routerLink]="['/orders', order.id]">{{ order.date | date }}</a>
      <app-order-status-badge [status]="order.status" />
    }
  `,
})
export class OrderList {
  orders = input.required<Order[]>();
}
```

App start-up and lazy routes without any module:

```typescript
// app.config.ts
export const appConfig: ApplicationConfig = {
  providers: [
    provideRouter(routes),
    provideHttpClient(withInterceptors([authInterceptor])), // functional interceptor
    importProvidersFrom(LegacyReportsModule),              // bridge for an old module's services
  ],
};

// app.routes.ts
export const routes: Routes = [
  { path: 'orders', loadComponent: () => import('./orders/order-page').then(m => m.OrderPage) },
  {
    path: 'admin',
    loadChildren: () => import('./admin/admin.routes').then(m => m.ADMIN_ROUTES), // a lazy list of routes
    providers: [AdminService],                                                   // only for this part of the app
  },
];
```

The same feature in the NgModule way (Angular 2 to 18, still in many projects):

```typescript
@NgModule({
  declarations: [OrderListComponent],      // owned by this module only
  imports: [CommonModule, RouterModule.forChild(routes), SharedModule],
  exports: [OrderListComponent],           // let other modules use it
})
export class OrdersModule {}

// app-routing.module.ts
{ path: 'orders', loadChildren: () => import('./orders/orders.module').then(m => m.OrdersModule) }
```

Moving an app to standalone, with the official schematic (Angular 15.2 and later):

```bash
ng generate @angular/core:standalone   # run it three times, picking one mode each time:
# 1. convert components, directives and pipes to standalone
# 2. remove NgModules that are no longer needed
# 3. switch to bootstrapApplication
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | `angular.module('app', [])` groups controllers and services. It is a different idea from NgModule. | "AngularJS modules were containers for registration, not compile scopes." |
| Angular 2 to 13 | NgModules are required. Every component is declared in one module. Feature, shared and core modules are the common pattern. | "We had a CoreModule for singletons and a SharedModule for common components." |
| Angular 14 | Standalone components, directives and pipes arrive as a developer preview. | "Angular 14 added standalone as a preview." |
| Angular 15 to 16 | Standalone is stable. `bootstrapApplication`, `provideRouter`, `provideHttpClient` and functional guards and interceptors are ready. The migration schematic arrives in 15.2. | "From 15 we could build a whole app without modules." |
| Angular 17 to 18 | `ng new` creates standalone apps by default. | "New projects have no AppModule." |
| Angular 19 and later | `standalone: true` is the default for components, directives and pipes. A component declared in an NgModule must set `standalone: false`. NgModules still work. | "Standalone is the default. NgModules are still supported, mainly for old code and libraries." |

## Interview questions

### Q1. What is a standalone component?

**Say this first:** A standalone component does not need to be declared in an NgModule. It lists its own dependencies in its `imports` array. Since Angular 19, components are standalone by default.

<details>
<summary>Deeper answer</summary>

Before standalone, the NgModule decided what a template could use. This made it hard to see a component's real dependencies. With standalone, the component file tells the whole story. Standalone also makes lazy loading of one component easy, with `loadComponent`. It also helps tree shaking, because the build knows exactly what each component uses. **Tree shaking** means the build removes code that nothing uses.

</details>

**Follow-ups:**
- Can a standalone component use an NgModule? (yes, add the module to `imports`)
- What does `standalone: false` mean in Angular 19 and later?

**Avoid saying:** "Standalone components cannot use services." They use DI like any other component.

### Q2. What are the parts of an NgModule?

**Say this first:** `declarations` lists the components, directives and pipes the module owns. `imports` brings in other modules. `exports` makes things usable by other modules. `providers` registers services. `bootstrap` names the root component, only in the root module.

<details>
<summary>Deeper answer</summary>

A component can be declared in only one module. If two modules need it, you put it in a shared module and export it. Old apps also used `entryComponents` for dialogs and dynamic components. Ivy made `entryComponents` unnecessary, and it was later removed. `forRoot()` and `forChild()` are static methods that return a module with or without providers. `RouterModule.forRoot(routes)` in the root and `forChild(routes)` in features is the common example.

</details>

**Follow-ups:**
- Why should a SharedModule not have providers? (each lazy module that imports it would get its own copy of the service)
- What is a CoreModule?

**Avoid saying:** "You can declare a component in two modules." Angular gives a compile error.

### Q3. How do you register app-wide services without an AppModule?

**Say this first:** Use `providedIn: 'root'` in the service's `@Injectable`, which is the usual way. For framework features, use provider functions in `appConfig.providers`, like `provideRouter(routes)` and `provideHttpClient()`. For an old module, use `importProvidersFrom(SomeModule)`.

<details>
<summary>Deeper answer</summary>

`providedIn: 'root'` creates one shared instance and lets the build drop the service if nothing uses it. Route-level `providers` create services for one lazy part of the app. That was the main reason people used lazy feature modules for providers. Angular 22 also adds a shorter `@Service()` decorator for root services. Check the docs for your version before you use it.

</details>

**Follow-ups:**
- What is the difference between `providedIn: 'root'` and listing the service in `providers`?
- What is an environment injector?

**Avoid saying:** "Without modules, every service is a new instance." `providedIn: 'root'` still gives one shared instance.

### Q4. How would you move a large NgModule app to standalone?

**Say this first:** Step by step, not in one big change. Run the official schematic, `ng generate @angular/core:standalone`, in three passes. First convert the components, then remove unused modules, then switch to `bootstrapApplication`. Test after each pass.

<details>
<summary>Deeper answer</summary>

Start with leaf components, such as shared buttons and pipes, because nothing depends on them. Then convert feature areas one at a time. Keep old modules that third-party libraries need, and import them where used. Change lazy routes from `loadChildren` with a module to `loadComponent` or a routes file. Replace `HttpClientModule` with `provideHttpClient`, and class interceptors with functional ones when you are ready. Run the unit tests and a smoke test of the main pages after every step.

</details>

**Follow-ups:**
- What breaks most often? (missing imports in a component, providers that were in a module)
- Do you have to convert everything? (no, both can live together)

**Avoid saying:** "We must rewrite the app." The schematic does most of the work, and both styles work side by side.

### Q5. Are NgModules deprecated?

**Say this first:** No. NgModules are still supported in Angular 22. Standalone is the default and the recommended style for new code. Many libraries and older apps still use NgModules, so you must know both.

<details>
<summary>Deeper answer</summary>

Angular has deprecated other old things, like `*ngIf` in Angular 20. NgModules are not on that list as of Angular 22. In an interview, say: "We write new code as standalone. We keep modules where a library or old code needs them, and we migrate in steps." Check the official docs for the newest status.

</details>

**Follow-ups:**
- What would you still use an NgModule for? (grouping a set of exports in a library, old third-party code)

**Avoid saying:** "NgModules were removed." They still work.

### Q6. How does lazy loading change with standalone?

**Say this first:** With modules, you lazy load a whole feature module with `loadChildren`. With standalone, you lazy load one component with `loadComponent`, or a list of routes with `loadChildren`. You can add `providers` on the route for services that only that area needs.

<details>
<summary>Deeper answer</summary>

```typescript
{ path: 'reports', loadComponent: () => import('./reports/reports-page').then(m => m.ReportsPage) }
```

The router downloads that file only when the user opens the route. With standalone, you can also lazy load part of a page with `@defer`. That was hard with modules.

</details>

**Follow-ups:**
- What is a preloading strategy? (`withPreloading(PreloadAllModules)` loads lazy routes in the background)

**Avoid saying:** "Lazy loading needs a module." Not since Angular 14.

## Mistakes in real projects

1. **"Not a known element" after a move.** The component is standalone, but the parent template does not import it. Fix: add it to the parent's `imports`.
2. **Services in a SharedModule's providers.** Each lazy module that imports it gets a separate instance, so state is lost between pages. Fix: use `providedIn: 'root'`.
3. **Importing `CommonModule` everywhere out of habit.** It pulls in more than you need. Fix: import only `DatePipe`, `NgClass` and so on, or use `@if` and `@for`, which need no import.
4. **A big-bang migration.** Converting 300 components in one pull request is hard to review and test. Fix: migrate in passes, one area at a time.
5. **Forgetting `standalone: false` after upgrading to 19.** The `ng update` migration adds it for declared components. Hand-written new components in a module need it too. Fix: let the migration run, and set it when you add a component to a module.

## Compare with

| | NgModule | Standalone |
| --- | --- | --- |
| Where dependencies are listed | In the module's `imports` | In the component's own `imports` |
| How the app starts | `bootstrapModule(AppModule)` | `bootstrapApplication(App, appConfig)` |
| Lazy loading | A feature module with `loadChildren` | `loadComponent` or a routes file |
| App-wide providers | `providers` in AppModule, `forRoot()` | `providedIn: 'root'`, `provideX()` functions |
| Default since | Angular 2 | Angular 19 (preview in 14, stable in 15) |

## Where I used this

- Does your project use NgModules, standalone, or both? Who decided the rule for new code?
- Did you ever hit "is not a known element"? What was missing?
- Did you lazy load a feature? Did you use a module or `loadComponent`?
- If you migrated, which pass was hardest, and how did you test it?

## Remember this

- Standalone means the component imports what it uses. Default since Angular 19.
- NgModule has declarations, imports, exports, providers and bootstrap.
- Both can live together. NgModules are not deprecated as of Angular 22.
- Migrate with `ng generate @angular/core:standalone`, in three passes.
- `loadComponent` lazy loads one component. Route `providers` scope services to one area.
