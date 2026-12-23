# Angular 15

> Type: Guide · Checked on: 2026-12-22

## In one line

Angular 15 made standalone APIs stable, so you can build an app without `NgModule`.

## Release facts

| Item | Value |
|---|---|
| Released | November 2022 |
| Support now | Ended |
| TypeScript | 4.8 (15.0); up to 4.9 in later minors |
| Node.js | 14.20, 16.13 or 18.10 and later |

## What changed that matters

- **Standalone APIs are stable.** Components, directives and pipes can declare their own imports.
- **Router and HTTP setup functions.** You use `provideRouter` and `provideHttpClient`.
- **Functional guards and interceptors.** A plain function replaces a class.
- **Directive composition.** `hostDirectives` adds behaviour from other directives to a component.
- **`NgOptimizedImage` is stable.** It helps images load faster.
- **Angular Material** moved to new Material Design Components styles.

```typescript
// Angular 15 and later: a functional guard
export const authGuard: CanActivateFn = () => {
  const auth = inject(AuthService);
  return auth.isLoggedIn() || inject(Router).createUrlTree(['/login']);
};
```

### Before and after

```typescript
// Before: a module just to start the app
@NgModule({
  declarations: [AppComponent],
  imports: [BrowserModule, HttpClientModule, RouterModule.forRoot(routes)],
  bootstrap: [AppComponent],
})
export class AppModule {}
```

```typescript
// Angular 15 and later
bootstrapApplication(AppComponent, {
  providers: [provideRouter(routes), provideHttpClient()],
});
```

```typescript
// a standalone component lists what its template uses
@Component({
  selector: 'app-user-list',
  standalone: true,           // needed up to version 18
  imports: [NgFor, AsyncPipe, RouterLink],
  templateUrl: './user-list.component.html',
})
export class UserListComponent {}
```

```typescript
// a functional interceptor adds a token
export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const token = inject(AuthService).token();
  return next(token ? req.clone({ setHeaders: { Authorization: `Bearer ${token}` } }) : req);
};
```

### Upgrade points

- Angular Material's new styling can change how screens look. Check custom CSS.
- Old Material components were kept for a while under `legacy` imports.
- Node 14.20 or later was needed.

## What interviewers ask

### Q1. What was the main change in Angular 15?

**Say this first:** Standalone APIs became stable. You can bootstrap a component directly and set up routing and HTTP with provider functions. `NgModule` became optional.

<details>
<summary>Deeper answer</summary>

`bootstrapApplication(AppComponent, { providers: [...] })` starts the app. Lazy routes can use `loadComponent`. See [moving to standalone](../07-angular/moving-from-ngmodules-to-standalone.md).

</details>

**Follow-ups:**
- Do you still need modules for third-party libraries?

**Avoid saying:** "NgModule was removed." It still works.

### Q2. Why use functional guards?

**Say this first:** They need less code. You use `inject()` inside them. You can also combine small functions easily.

<details>
<summary>Deeper answer</summary>

Class guards had to be registered and implement an interface. A function does the same job. See [guards and resolvers](../07-angular/guards-and-resolvers.md).

</details>

**Follow-ups:**
- What can a guard return?

**Avoid saying:** "A guard protects the API." The server must check access itself.

### Q3. What is the directive composition API?

**Say this first:** It lets a component apply other directives to itself through `hostDirectives`. You reuse behaviour without class inheritance.

<details>
<summary>Deeper answer</summary>

A button can reuse a tooltip directive and a disabled-state directive. You can expose some of their inputs and outputs.

</details>

**Follow-ups:**
- How is it different from inheritance?

**Avoid saying:** "It copies the directive's code into the component." It applies real directive instances to the host.

### Q4. How do you lazy load a standalone component?

**Say this first:** I use `loadComponent` in the route. For a group of routes, I use `loadChildren` with a routes file.

<details>
<summary>Deeper answer</summary>

```typescript
{ path: 'reports', loadComponent: () =>
    import('./reports.component').then(m => m.ReportsComponent) }
```

</details>

**Follow-ups:**
- Where do you put providers for one feature?

### Q5. How is a functional interceptor registered?

**Say this first:** With `provideHttpClient(withInterceptors([...]))`. The order in the list is the order they run.

<details>
<summary>Deeper answer</summary>

Responses travel back in the reverse order. Keep one job per interceptor: auth, logging, or errors. See [interceptors](../07-angular/httpclient-and-interceptors.md).

</details>

**Follow-ups:**
- How do you refresh an expired token?

### Q6. What did `NgOptimizedImage` add?

**Say this first:** You use `ngSrc` instead of `src`. It lazy loads by default and warns about common image mistakes.

<details>
<summary>Deeper answer</summary>

Mark the main image with `priority`. Give `width` and `height`, so the page does not jump while loading.

</details>

**Follow-ups:**
- What is Largest Contentful Paint?

### Q7. Do you still need `NgModule` anywhere after 15?

**Say this first:** Not for new code. Old apps and some libraries still use modules, and both styles work together.

<details>
<summary>Deeper answer</summary>

A standalone component can import a whole module. Migrate in small steps with tests.

</details>

**Follow-ups:**
- What is `importProvidersFrom`?

## Common mistakes

- Saying standalone was the default in 15. It became the default in 19.
- Forgetting an import in a standalone component and blaming the router.
- Putting business rules in an interceptor.
- Using a class guard and a function guard style randomly in one code base.
- Treating a route guard as security.

## Remember this

- Standalone APIs are stable in 15.
- `provideRouter` and `provideHttpClient`.
- Functional guards and interceptors.
- `hostDirectives` for reuse.
