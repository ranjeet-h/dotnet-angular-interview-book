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

## Remember this

- Standalone APIs are stable in 15.
- `provideRouter` and `provideHttpClient`.
- Functional guards and interceptors.
- `hostDirectives` for reuse.
