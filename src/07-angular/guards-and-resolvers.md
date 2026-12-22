# Guards and resolvers: class-based and functional

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A user who is not logged in types `/admin/users` in the browser. The admin page opens and shows empty tables and error pop-ups. Another user edits a long form, clicks a menu link by mistake, and loses 10 minutes of work. A third user opens an order page and sees a blank screen for a second, then the data jumps in.

**Guards** decide if a navigation may happen. **Resolvers** load data before a page opens. They let you handle login checks, unsaved changes and "data first" pages in one place, not in every component.

## The idea in plain words

Think of a toll plaza on a highway. Before your car goes on, the booth checks your FASTag. If the tag is valid, the gate opens. If not, you are sent to the cash lane. On the way out of a city, a check post may ask, "Are you sure you have everything?"

- The toll booth before the road is **`canActivate`**.
- Being sent to the cash lane is a **redirect**, returned as a `UrlTree`.
- The check post when you leave is **`canDeactivate`**.
- A **resolver** is like collecting your ticket before you board, so you have it when you sit down.

A **route guard** is a function that the router calls before it enters or leaves a route. It returns `true` to allow, `false` to block, or a redirect. A **resolver** is a function that loads data the router waits for before it shows the page.

## How it works

1. **The user starts a navigation.** They click a link, type a URL, or code calls `router.navigate`.
2. **`canMatch` runs while the router matches routes.** If it returns `false`, the router skips this route and tries the next one. A lazy route's code is not downloaded.
3. **`canDeactivate` runs for the route the user is leaving.** It can stop the user from leaving, for example when a form has unsaved changes.
4. **`canActivateChild` and `canActivate` run** for the new route, from the parent route down to the child.
5. **If any guard returns `false`, the navigation stops.** If a guard returns a `UrlTree`, the router cancels this navigation and goes to that URL instead.
6. **Resolvers run after all guards pass.** The router waits until each resolver gives a value.
7. **The component is created.** It reads the resolved data from the route.

```mermaid
flowchart TD
    N[Navigation starts] --> CM{canMatch}
    CM -->|false| Next[Try the next route]
    CM -->|true| CD{canDeactivate on the old route}
    CD -->|false| Stop[Stay on the current page]
    CD -->|true| CA{canActivateChild and canActivate}
    CA -->|UrlTree| R[Redirect, for example to /login]
    CA -->|false| Stop
    CA -->|true| Res[Run resolvers]
    Res --> Show[Create the component]
```

A guard can return any of these:

- `true` or `false`
- a `UrlTree`, made with `router.createUrlTree([...])`, to redirect
- a `RedirectCommand`, which is a redirect with navigation options (Angular 18 and later)
- an `Observable` or a `Promise` of one of the above

The guard types you should know:

| Guard | When it runs | Typical use |
| --- | --- | --- |
| `canActivate` | Before entering a route | Login check, role check |
| `canActivateChild` | Before entering any child route | Protect all pages under `/admin` |
| `canDeactivate` | Before leaving a route | "You have unsaved changes" |
| `canMatch` | While matching the route | Role-based lazy loading; same URL, different page per role |
| `canLoad` (old) | Before loading a lazy module | Replaced by `canMatch` |

## Code you would write at work

**A functional auth guard** (Angular 14.2 and later):

```typescript
// auth.guard.ts
import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';

export const authGuard: CanActivateFn = (route, state) => {
  const auth = inject(AuthService);
  const router = inject(Router);

  if (auth.isLoggedIn()) return true;
  // Return a UrlTree, not router.navigate(), so the router handles the redirect cleanly
  return router.createUrlTree(['/login'], { queryParams: { returnUrl: state.url } });
};
```

**A role guard with a parameter.** A function that returns a guard:

```typescript
export const roleGuard = (role: string): CanMatchFn => () =>
  inject(AuthService).hasRole(role); // false: router tries the next route; chunk not downloaded

// app.routes.ts
{
  path: 'admin',
  canMatch: [roleGuard('Admin')],
  loadChildren: () => import('./admin/admin.routes').then(m => m.ADMIN_ROUTES),
},
```

**An unsaved-changes guard:**

```typescript
export interface HasUnsavedChanges { hasUnsavedChanges(): boolean; }

export const unsavedChangesGuard: CanDeactivateFn<HasUnsavedChanges> = component =>
  component.hasUnsavedChanges() ? confirm('You have unsaved changes. Leave this page?') : true;

// { path: 'orders/:id/edit', component: OrderEditComponent, canDeactivate: [unsavedChangesGuard] }
```

**A resolver that loads an order before the page opens:**

```typescript
export const orderResolver: ResolveFn<Order> = route => {
  const id = Number(route.paramMap.get('id'));
  return inject(OrderService).getById(id); // the router waits for this observable
};

// { path: 'orders/:id', component: OrderDetailsComponent, resolve: { order: orderResolver } }

export class OrderDetailsComponent {
  order = input.required<Order>(); // the input name matches the resolve key (withComponentInputBinding)
}
```

**The class-based style in older code:**

```typescript
@Injectable({ providedIn: 'root' })
export class AuthGuard implements CanActivate {
  constructor(private auth: AuthService, private router: Router) {}

  canActivate(route: ActivatedRouteSnapshot, state: RouterStateSnapshot): boolean | UrlTree {
    return this.auth.isLoggedIn() ? true : this.router.createUrlTree(['/login']);
  }
}
// { path: 'admin', canActivate: [AuthGuard], ... }
// Use it from functional code with mapToCanActivate([AuthGuard]) (Angular 15.2 and later)
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | No guards. With `ngRoute`, you listen to `$routeChangeStart` and cancel. With `ui-router`, you use `resolve` on states and transition hooks. | "In AngularJS we checked login in route change events and used ui-router resolve for data." |
| Angular 2 to 14.1 | Class-based guards: a service that implements `CanActivate`, `CanDeactivate`, `CanLoad`, `Resolve` and so on. Angular 14.1 adds `CanMatch`. | "Guards were injectable classes registered in the route config." |
| Angular 14.2 to 15 | Functional guards and resolvers: `CanActivateFn`, `ResolveFn`, with `inject()` inside. Angular 15.1 marks `CanLoad` as deprecated in favour of `CanMatch`. Angular 15.2 adds helpers like `mapToCanActivate` for class guards. | "Since 15 the docs recommend functional guards. They are shorter and easy to compose." |
| Angular 16 and later | `withComponentInputBinding()` passes resolved data to component inputs. | "The component gets resolved data as an input, with no ActivatedRoute code." |
| Angular 18 and later | Guards and resolvers can return a `RedirectCommand`. Check the docs for your version for newer options. | "A guard can redirect and also pass navigation options, like skipLocationChange." |

## Interview questions

### Q1. What are route guards, and which types are there?

**Say this first:** A route guard is a function the router calls before it enters or leaves a route. It returns true to allow, false to block, or a UrlTree to redirect. The types are `canActivate`, `canActivateChild`, `canDeactivate`, `canMatch`, and the old `canLoad`.

<details>
<summary>Deeper answer</summary>

`canActivate` protects one route. `canActivateChild` protects all its children. `canDeactivate` runs when leaving, often for unsaved forms. `canMatch` runs during matching. If it fails, the router tries the next route with the same path, and a lazy chunk is not downloaded. `canLoad` did a similar job for lazy modules, but `canMatch` replaced it. Resolvers are not guards, but they run in the same pipeline, after the guards.

</details>

**Follow-ups:**
- In which order do guards run?
- Can a guard return an observable? (yes, and the router waits for the first value)

**Avoid saying:** "Guards secure the app." They only control the UI. The API must also check.

### Q2. What is the difference between functional and class-based guards?

**Say this first:** A class-based guard is an injectable class that implements an interface like `CanActivate`. A functional guard is a plain function, like `CanActivateFn`, that uses `inject()` for services. Functional guards are shorter and the style the docs recommend since Angular 15.

<details>
<summary>Deeper answer</summary>

Functional guards need no class, no constructor and no `providedIn`. You can make a guard with a parameter by writing a function that returns a guard, like `roleGuard('Admin')`. Class guards are still common in older apps. You do not need to rewrite them at once. `mapToCanActivate([AuthGuard])` lets you use a class guard where a function is expected. Testing a functional guard needs `TestBed.runInInjectionContext`, because of `inject()`.

</details>

**Follow-ups:**
- How do you unit test a functional guard?
- How do you pass a role to a guard?

**Avoid saying:** "Class-based guards no longer work." They still work in current versions.

### Q3. Why return a UrlTree instead of calling `router.navigate()` inside a guard?

**Say this first:** If the guard calls `navigate` and returns false, two navigations compete. A UrlTree tells the router to cancel this navigation and start the redirect itself. So the redirect is clean and in the right order.

<details>
<summary>Deeper answer</summary>

When several guards run, the router picks the redirect from the guard with the highest priority. That works only if guards return a UrlTree. With `navigate` inside a guard, the order of redirects can be wrong, and the browser history can get an extra entry. Since Angular 18, `RedirectCommand` also lets you pass options like `skipLocationChange`.

</details>

**Follow-ups:**
- How do you send the user back to the page they wanted after login? (`returnUrl` query param, then `navigateByUrl`)

**Avoid saying:** "Both are the same." The UrlTree is the supported way to redirect from a guard.

### Q4. What is the difference between canActivate and canMatch?

**Say this first:** `canActivate` runs after the route is matched. If it fails, the navigation stops. `canMatch` runs during matching. If it fails, the router skips the route and tries the next one, and a lazy route's code is not downloaded.

<details>
<summary>Deeper answer</summary>

`canMatch` lets two routes share the same path. For example, `/dashboard` can load `AdminDashboard` for admins and `UserDashboard` for others:

```typescript
// Both files use "export default", so loadComponent needs no .then() (Angular 15+)
{ path: 'dashboard', canMatch: [roleGuard('Admin')], loadComponent: () => import('./admin-dashboard.component') },
{ path: 'dashboard', loadComponent: () => import('./user-dashboard.component') }, // used when the guard says false
```

Normal users never download the admin chunk. That is better for bundle size. It is not security, because the files are still on the server.

</details>

**Follow-ups:**
- What happened to `canLoad`? (deprecated in 15.1; use `canMatch`)

**Avoid saying:** "canMatch is the same as canActivate with a new name."

### Q5. How do you warn the user about unsaved changes?

**Say this first:** I add a `canDeactivate` guard to the edit route. It asks the component if the form is dirty. If it is, the guard shows a confirm dialog and returns the answer.

<details>
<summary>Deeper answer</summary>

Make the guard generic with an interface, like `HasUnsavedChanges`, so many pages can use it. For reactive forms, the component returns `this.form.dirty`. After a successful save, call `markAsPristine()` so the guard lets the user leave. A guard does not run when the user closes the tab or refreshes. For that, also listen to the browser's `beforeunload` event. A custom dialog, like Angular Material's, returns an observable, and the guard can return it.

</details>

**Follow-ups:**
- What about browser refresh or tab close?
- How do you show a Material dialog from the guard?

**Avoid saying:** "`canDeactivate` also covers closing the tab." It only covers router navigation.

### Q6. What is a resolver, and when would you not use one?

**Say this first:** A resolver loads data before the router shows the page. The router waits for it, so the component starts with data. I avoid it for slow APIs, because the user sees no change until the data arrives.

<details>
<summary>Deeper answer</summary>

Resolvers are good for small, fast data, and for pages that make no sense without it. The page also gets one clean place to handle "record not found": the resolver can redirect. For slow data, it is often better to open the page at once with a skeleton screen. Then load the data in the component, for example with `httpResource`. If the resolver's observable completes without a value, the navigation is cancelled. If it throws, the navigation fails, so add `catchError` and redirect to an error page.

</details>

**Follow-ups:**
- How does the component read resolved data? (`route.data`, or an input with `withComponentInputBinding`)
- When do resolvers run again? (`runGuardsAndResolvers`; by default when path params change)

**Avoid saying:** "Resolvers make the page load faster." They only move the wait to before the page opens.

### Q7. Is a route guard enough to secure an admin page?

**Say this first:** No. Guards run in the browser, and a user can change browser code or call the API directly. The .NET API must check the token and the role on every request, for example with `[Authorize(Roles = "Admin")]`.

<details>
<summary>Deeper answer</summary>

The guard is for user experience. It hides pages the user cannot use and redirects to login. The real security is on the server. The API validates the JWT and checks roles or policies. The Angular code for admin pages is also downloadable by anyone, so never put secrets in it.

</details>

**Follow-ups:**
- Where do you keep the JWT in the browser?
- What happens when the token expires during a session? (an interceptor gets 401, refreshes or sends the user to login)

**Avoid saying:** "With canMatch, normal users cannot get the admin code." The chunk is still public on the server.

## Mistakes in real projects

1. **Calling `router.navigate` inside a guard and returning `false`.** Redirects compete. Fix: return `router.createUrlTree(...)`.
2. **A slow resolver on a big page.** The app looks frozen after a click. Fix: open the page with a skeleton and load data in the component.
3. **No error handling in a resolver.** The navigation fails silently. Fix: `catchError` and redirect to a Not Found or error page.
4. **Forgetting `markAsPristine()` after save.** The unsaved-changes guard still asks. Fix: mark the form pristine on success.
5. **Relying only on guards for security.** Fix: `[Authorize]` and policy checks in the ASP.NET Core API.

## Compare with

| | Guard | Resolver | Interceptor |
| --- | --- | --- | --- |
| Runs on | Router navigation | Router navigation, after guards | Every HTTP request |
| Returns | Allow, block or redirect | Data for the page | The changed request or response |
| Typical use | Login, roles, unsaved changes | Load a record before the page opens | Add the token, handle 401 |

## Where I used this

- Which guards does your app have? Login, roles, unsaved changes?
- Did you move class guards to functional guards? What did you change in the tests?
- Did a resolver ever make a page feel slow? What did you do?
- How does your Angular role check match the roles in your .NET API?

## Remember this

- Guards: `canMatch` (while matching), `canDeactivate` (leaving), `canActivateChild` and `canActivate` (entering). Resolvers run last.
- Return `true`, `false` or a `UrlTree` to redirect. Do not call `navigate` inside a guard.
- Functional guards (`CanActivateFn`) with `inject()` are the modern style. Class guards still work.
- `canMatch` false: try the next route, and the lazy chunk is not downloaded.
- Guards are UX. The API must enforce security.
