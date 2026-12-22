# Angular 18

> Type: Guide · Checked on: 2026-12-22

## In one line

Angular 18 made the new control flow and `@defer` stable, and let you try running without Zone.js.

## Release facts

| Item | Value |
|---|---|
| Released | May 2024 |
| Support now | Ended |
| TypeScript | 5.4 to 5.5, depending on the minor |
| Node.js | 18.19, 20.11 or 22 and later |

## What changed that matters

- **Zoneless (experimental).** You can run without Zone.js, the library that tells Angular when something may have changed.
- **Control flow and `@defer` are stable.**
- **Material 3 is stable.**
- **Default content for `ng-content`.** You can write fallback content inside it.
- **Redirect functions.** `redirectTo` can be a function.
- **Event replay (preview).** Clicks made before hydration are replayed after it.
- **`@let`** arrived in 18.1, for local variables in templates.
- **`HttpClientModule` is deprecated.** Use `provideHttpClient()`.

```typescript
// Angular 18: zoneless was experimental
bootstrapApplication(AppComponent, {
  providers: [provideExperimentalZonelessChangeDetection()],
});
```

Later versions renamed this function, so check the docs for your version.

## What interviewers ask

### Q1. What is zoneless change detection?

**Say this first:** Zone.js patches browser APIs to guess when to check the screen. Without it, Angular updates when signals change or events fire. Apps get smaller and easier to debug.

<details>
<summary>Deeper answer</summary>

Code that changes plain fields inside `setTimeout` may stop updating the view. Use signals or `markForCheck()`. See [change detection](../07-angular/change-detection-zone-js-zoneless-onpush.md).

</details>

**Follow-ups:**
- How would you move an old app?

**Avoid saying:** "Zoneless means no change detection." Detection still runs, but is triggered differently.

### Q2. Why prefer `provideHttpClient` to `HttpClientModule`?

**Say this first:** It fits standalone apps. You add only the features you need, such as interceptors. The module is deprecated.

<details>
<summary>Deeper answer</summary>

```typescript
provideHttpClient(withInterceptors([authInterceptor]))
```

Class-based interceptors still work with `withInterceptorsFromDi()`.

</details>

**Follow-ups:**
- How do functional interceptors work?

**Avoid saying:** "Old interceptors must be rewritten at once." They can keep working.

### Q3. What is event replay?

**Say this first:** With server rendering, a user can click before the code is ready. Event replay records that click and runs it after hydration.

<details>
<summary>Deeper answer</summary>

You turn it on with `withEventReplay()` inside `provideClientHydration()`.

</details>

**Follow-ups:**
- What is incremental hydration?

**Avoid saying:** "It replays user sessions." It only replays events made before the app was ready.

## Remember this

- Control flow and `@defer` are stable.
- Zoneless is experimental.
- `HttpClientModule` is deprecated.
- `@let` came in 18.1.
