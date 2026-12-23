# Routing and lazy loading

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

An admin portal has a dashboard, orders, customers, reports and settings. Users want to bookmark `/orders/1042` and share it. They want the browser's Back button to work. And they do not want to download the code for Reports when they only open the dashboard.

Without a router, you would show and hide screens with `*ngIf` flags. Bookmarks and Back would not work, and the first load would carry the whole app. The **Angular Router** maps URLs to components. **Lazy loading** downloads each feature only when the user goes there.

## The idea in plain words

Think of a railway station. The board shows platform numbers for each train. You do not walk to every platform to find your train. You read the board, then go straight to the right platform.

- The URL is the train name you ask for.
- The **routes** list is the station board.
- The **router outlet** is the platform where the train stops, the place on the page where the component appears.
- A lazy-loaded feature is a train that comes from the yard only when someone books it.

**Routing** means showing a component based on the URL, without a full page reload. **Lazy loading** means the code for a route is in a separate file, and the browser downloads it only when the route is first visited.

## How it works

1. **You define routes.** Each route has a `path` and a `component`, or a way to load one.
2. **You register them** with `provideRouter(routes)` in standalone apps, or `RouterModule.forRoot(routes)` in NgModule apps.
3. **You place `<router-outlet>` in a template.** The router shows the matched component there.
4. **The user clicks a `routerLink` or types a URL.** The router reads the URL and checks the routes from top to bottom. The first match wins, so order matters.
5. **Guards and resolvers run, if any.** They can stop the navigation or load data first.
6. **The router creates the component in the outlet.** If the route is lazy, the router first downloads its file with a dynamic `import()`.
7. **The browser URL and history update.** Back and Forward work, and no full page reload happens.

```mermaid
flowchart LR
    U[URL /orders/1042] --> M[Match routes top to bottom]
    M --> L{Lazy route?}
    L -->|Yes| D[Download the chunk file]
    L -->|No| G[Run guards and resolvers]
    D --> G
    G --> O[Show component in router-outlet]
```

Words you will hear:

- **Route parameter:** a value inside the path, like `:id` in `orders/:id`.
- **Query parameter:** a value after `?`, like `?page=2&sort=date`.
- **Child routes:** routes inside another route, shown in a nested `<router-outlet>`.
- **Chunk:** a separate JavaScript file the build makes for each lazy route.

## Code you would write at work

**Routes with lazy loading** (Angular 15 and later, standalone):

```typescript
// app.routes.ts
export const routes: Routes = [
  { path: '', redirectTo: 'dashboard', pathMatch: 'full' },     // only the empty URL
  { path: 'dashboard', component: DashboardComponent, title: 'Dashboard' },
  {
    path: 'orders',
    loadChildren: () => import('./orders/orders.routes').then(m => m.ORDER_ROUTES), // lazy feature
  },
  {
    path: 'reports',
    loadComponent: () => import('./reports/reports.component').then(m => m.ReportsComponent), // lazy single page
  },
  { path: '**', component: NotFoundComponent },                  // always last
];
```

```typescript
// orders/orders.routes.ts
export const ORDER_ROUTES: Routes = [
  { path: '', component: OrderListComponent },        // /orders
  { path: ':id', component: OrderDetailsComponent },  // /orders/1042
];
```

**Registering the router with preloading and input binding:**

```typescript
// app.config.ts
export const appConfig: ApplicationConfig = {
  providers: [
    provideRouter(
      routes,
      withComponentInputBinding(),            // route params become component inputs (Angular 16+)
      withPreloading(PreloadAllModules),      // load lazy chunks in the background after start
    ),
  ],
};
```

**Reading a route parameter.** Three ways, newest first:

```typescript
export class OrderDetailsComponent {
  // 1. With withComponentInputBinding (Angular 16+): the input name matches ':id'
  id = input.required<string>();

  // 2. Observable: updates when the id changes but the component stays on screen
  private route = inject(ActivatedRoute);
  id$ = this.route.paramMap.pipe(map(p => p.get('id')));

  // 3. Snapshot: read once; does NOT update for /orders/1 -> /orders/2
  idOnce = this.route.snapshot.paramMap.get('id');
}
```

**Links and code navigation:**

```html
<a routerLink="/orders" [queryParams]="{ page: 2 }" routerLinkActive="active">Orders</a>
<a [routerLink]="['/orders', order.id]">{{ order.number }}</a>
```

```typescript
this.router.navigate(['/orders', id], { queryParams: { tab: 'items' } });
```

**Refresh on a deep link must return `index.html`.** In an ASP.NET Core host (6 and later):

```csharp
// Program.cs, when ASP.NET Core serves the Angular build from wwwroot
app.UseStaticFiles();
app.MapControllers();                 // /api/... still goes to controllers
app.MapFallbackToFile("index.html");  // any other unknown URL returns the Angular app
```

On IIS, add a URL Rewrite rule in `web.config` that sends unknown paths to `/`. On Azure Static Web Apps, set `navigationFallback` in `staticwebapp.config.json` to rewrite to `/index.html`.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | `ngRoute` with `$routeProvider.when(...)`, or the popular `ui-router` with states. URLs used `#!` by default. Lazy loading needed extra libraries. | "In AngularJS we used ui-router with states and nested views." |
| Angular 2 to 7 | `RouterModule.forRoot(routes)` in AppModule. Lazy loading used a string: `loadChildren: './admin/admin.module#AdminModule'`. | "Old code used the string syntax for lazy modules." |
| Angular 8 to 13 | Lazy loading uses dynamic import: `loadChildren: () => import('./admin/admin.module').then(m => m.AdminModule)`. The string syntax is removed later. | "Dynamic import lets the build check the path." |
| Angular 14 to 15 | `loadComponent` for one standalone component. `loadChildren` can load a routes array. Route `title`. `provideRouter` with `withPreloading` and other `withX` features (14.2). Default exports work in `loadComponent` (15). | "Since 14 we lazy load standalone components and route files, with no NgModule." |
| Angular 16 and later | `withComponentInputBinding()` binds params, query params and data to inputs. Functional guards and resolvers are the normal style. | "We read the id as an input. No ActivatedRoute code." |
| Angular 17 and later | `withViewTransitions()` for animated page changes. `@defer` lazy loads parts of one page. | "Routes lazy load pages. `@defer` lazy loads parts of a page." |
| Angular 22 and later | Child routes inherit parent params by default. Set `paramsInheritanceStrategy: 'emptyOnly'` to get the old rule. | "In 22, child routes see parent params without extra config." |

## Interview questions

### Q1. How do you set up routing in an Angular app?

**Say this first:** I define a `Routes` array with a path and component for each page. I register it with `provideRouter(routes)`, or `RouterModule.forRoot(routes)` in older apps. Then I place `<router-outlet>` where pages should appear, and use `routerLink` for links.

<details>
<summary>Deeper answer</summary>

Each route can have `path`, `component` or `loadComponent`, `loadChildren`, `children`, `redirectTo`, `pathMatch`, `canActivate`, `resolve`, `data` and `title`. The router matches top to bottom, and the first match wins. So put specific paths before general ones, and the `'**'` wildcard last. For feature modules in older apps, use `RouterModule.forChild(routes)`.

</details>

**Follow-ups:**
- Why must the wildcard route be last?
- What is the difference between `forRoot` and `forChild`? (`forRoot` also creates the Router service; call it once)

**Avoid saying:** "Use `href` for links." It reloads the whole app; `routerLink` does not.

### Q2. How do you read route parameters? Snapshot or observable?

**Say this first:** I can read `route.snapshot.paramMap.get('id')`, or subscribe to `route.paramMap`. In Angular 16 and later, I use `withComponentInputBinding()` and an input named `id`. The snapshot is a trap when only the id changes, because Angular reuses the component.

<details>
<summary>Deeper answer</summary>

Going from `/orders/1` to `/orders/2` matches the same route. So the router keeps the same component instance and does not call `ngOnInit` again. A snapshot read in `ngOnInit` still says 1. The `paramMap` observable emits 2, and an input binding updates to 2. With a signal input, use `computed` or a resource so the data reloads when `id()` changes. Query params work the same way with `queryParamMap`.

</details>

**Follow-ups:**
- Why does `ngOnInit` not run again for a new id?
- How do you read query parameters?

**Avoid saying:** "The snapshot always has the current value." Not when the component is reused.

### Q3. What is lazy loading, and how do you do it?

**Say this first:** Lazy loading means a feature's code is in a separate chunk file. The browser downloads it only when the user first opens that route. I use `loadChildren` for a feature with many routes, and `loadComponent` for a single page.

<details>
<summary>Deeper answer</summary>

Lazy loading makes the first download smaller, so the app starts faster. The build sees the dynamic `import()` and creates a chunk for it. You can check the chunks in the build output. Keep lazy features separate. If the dashboard imports a component from the reports folder directly, that code goes into the main bundle, and lazy loading gives no gain. In older apps, `loadChildren` loaded an NgModule, which had its own `RouterModule.forChild` routes.

</details>

**Follow-ups:**
- How do you check that lazy loading works? (build output chunks, Network tab)
- What is the difference between lazy routes and `@defer`?

**Avoid saying:** "Lazy loading makes every page faster." The first visit to a lazy page waits for its download, unless you preload.

### Q4. What is the difference between `pathMatch: 'full'` and `'prefix'`?

**Say this first:** `'prefix'` is the default. It matches when the URL starts with the path. `'full'` matches only when the whole remaining URL equals the path. For an empty-path redirect, you must use `'full'`.

<details>
<summary>Deeper answer</summary>

Every URL starts with an empty string. So `{ path: '', redirectTo: 'dashboard' }` with `'prefix'` would match every URL. The router does not allow this and reports an error for an empty-path redirect without `'full'`. With `'full'`, only the exact empty URL redirects.

</details>

**Follow-ups:**
- Where else is `'full'` useful? (an empty-path parent with no children)

**Avoid saying:** "`full` is faster." It is about matching, not speed.

### Q5. What are preloading strategies?

**Say this first:** Preloading downloads lazy chunks in the background after the app starts. So the first load stays small, and later pages open at once. `PreloadAllModules` loads all lazy routes. A custom strategy can preload only some.

<details>
<summary>Deeper answer</summary>

The default is `NoPreloading`. In standalone apps, add `withPreloading(PreloadAllModules)` to `provideRouter`. In NgModule apps, pass `{ preloadingStrategy: PreloadAllModules }` to `forRoot`. For a custom strategy, implement `PreloadingStrategy`. For example, preload routes that have `data: { preload: true }`, and skip them on slow mobile networks. The router does not preload a route that has the older `canLoad` guard.

</details>

**Follow-ups:**
- When would you not preload everything? (big admin-only features, users on slow networks)

**Avoid saying:** "Preloading is the same as eager loading." Eager code is in the main bundle; preloaded code is still a separate chunk.

### Q6. How do child routes work?

**Say this first:** A route can have a `children` array. The parent component has its own `<router-outlet>`, and the child component appears inside it. This is used for layouts, like a settings page with tabs.

<details>
<summary>Deeper answer</summary>

```typescript
{
  path: 'settings',
  component: SettingsLayoutComponent,   // has the tab bar and a <router-outlet>
  children: [
    { path: '', redirectTo: 'profile', pathMatch: 'full' },
    { path: 'profile', component: ProfileComponent },   // /settings/profile
    { path: 'security', component: SecurityComponent }, // /settings/security
  ],
}
```

Can a child route see its parent's params? From Angular 22, yes: they are inherited by default. Before 22, only empty-path children inherited them. You read `route.parent`, or add `withRouterConfig({ paramsInheritanceStrategy: 'always' })`. A guard on the parent with `canActivateChild` protects all children.

</details>

**Follow-ups:**
- What is a named outlet? (a second outlet, like `<router-outlet name="popup">`)
- How do you use a relative link? (`routerLink="../security"`)

**Avoid saying:** "Child routes need a separate module." They are just a `children` array.

### Q7. The app works, but refreshing on /orders/1042 gives a 404. Why?

**Say this first:** On refresh, the browser asks the server for `/orders/1042`. The server has no such file, so it returns 404. The fix is to make the server return `index.html` for unknown paths, so Angular can handle the route.

<details>
<summary>Deeper answer</summary>

Angular uses `PathLocationStrategy` by default, which gives clean URLs. Clean URLs need server help. In ASP.NET Core, use `app.MapFallbackToFile("index.html")` after your API routes. On IIS, add a URL Rewrite rule that rewrites unknown files and folders to `/`. Exclude `/api` so API 404s stay real. On Azure Static Web Apps, use `navigationFallback`. Also check `<base href="/">` in `index.html`. If the app is in a sub-folder, build with `--base-href /myapp/`.

The other option is `HashLocationStrategy` (`withHashLocation()`). URLs look like `/#/orders/1042`. The server always gets `/`, so no rewrite is needed. But the URLs look old, and they are worse for SEO.

</details>

**Follow-ups:**
- Why should the rewrite skip `/api` paths?
- What does `<base href>` do?

**Avoid saying:** "It is an Angular bug; use hash URLs." It is a server setting.

### Q8. What is the difference between `router.navigate` and `router.navigateByUrl`?

**Say this first:** `navigate` takes an array of path parts and options, like `['/orders', id]`. It can be relative to the current route. `navigateByUrl` takes a full URL string or a `UrlTree`, and it is always absolute.

<details>
<summary>Deeper answer</summary>

Use `navigate` when you build a URL from parts and query params: `this.router.navigate(['../list'], { relativeTo: this.route })`. Use `navigateByUrl` when you already have the full URL, like a `returnUrl` after login. Both return a Promise of `true` or `false`, which tells you if the navigation worked. In a guard, return a `UrlTree` from `router.createUrlTree([...])` instead of calling navigate.

</details>

**Follow-ups:**
- How do you keep query params when navigating? (`queryParamsHandling: 'preserve'` or `'merge'`)

**Avoid saying:** "They are the same." Their inputs and relative handling differ.

## Mistakes in real projects

1. **Reading `snapshot` for an id when the component is reused.** The page shows old data. Fix: the `paramMap` observable or input binding.
2. **The wildcard route placed before other routes.** Every URL shows Not Found. Fix: keep `'**'` last.
3. **Importing a lazy feature's file from eager code.** The chunk joins the main bundle. Fix: import only through `loadChildren` or `loadComponent`.
4. **No server fallback.** Refresh on a deep link gives 404 on IIS or Azure. Fix: rewrite unknown paths to `index.html`.
5. **Treating guards as security.** A user can change the browser code. Fix: the .NET API must check the token and the role too.

## Compare with

| | Lazy route (`loadChildren` / `loadComponent`) | `@defer` block | Eager route |
| --- | --- | --- | --- |
| What is lazy | A whole page or feature | A part of one page | Nothing |
| When it loads | On first navigation, or preloaded | On a trigger, like viewport or idle | At app start |
| Angular version | 8+ (dynamic import), 14+ for components | 17+ | All |

## Where I used this

- Which features in your app are lazy loaded? How much smaller did the main bundle get?
- Did you ever hit the refresh 404 on IIS or Azure? What was the fix?
- Did you have a page that showed old data after changing only the id in the URL?
- How did you move from `RouterModule.forRoot` to `provideRouter`, if you did?

## Remember this

- Routes match top to bottom. First match wins. `'**'` goes last.
- Empty-path redirect needs `pathMatch: 'full'`.
- Lazy: `loadChildren` for a feature, `loadComponent` for one page. Preload with `PreloadAllModules`.
- Same route, new id: the component is reused. Use `paramMap` or input binding, not the snapshot.
- Deep link refresh 404: make the server return `index.html` (`MapFallbackToFile`, IIS rewrite, Static Web Apps fallback).
