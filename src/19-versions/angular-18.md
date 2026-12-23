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

### Code for the other additions

```html
<!-- default content when the parent passes nothing -->
<ng-content select="[title]">Untitled</ng-content>

<!-- 18.1: a local variable in a template -->
@let fullName = user().first + ' ' + user().last;
<h2>{{ fullName }}</h2>
```

```typescript
// redirect computed at run time
{ path: '', redirectTo: () => inject(AuthService).homeUrl(), pathMatch: 'full' }
```

```typescript
provideClientHydration(withEventReplay());   // preview in 18
```

### Upgrade points

- TypeScript 5.4 or later is needed.
- `async` in tests was renamed earlier to `waitForAsync`, so check old specs.
- `ng update` replaces `HttpClientModule` with provider functions.
- Zoneless was experimental, so it was not a reason to upgrade in production.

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

### Q4. What does `@let` solve?

**Say this first:** You can name a value once in the template and reuse it. It cuts repeated calls and `*ngIf; as` tricks.

<details>
<summary>Deeper answer</summary>

The value is read-only in the template. It is visible after the line where you declare it.

</details>

**Follow-ups:**
- How is it different from `computed`?

### Q5. How would you test a component for zoneless readiness?

**Say this first:** I turn on zoneless in a test and check that the screen updates without manual calls.

<details>
<summary>Deeper answer</summary>

Use `await fixture.whenStable()` instead of forcing `detectChanges` everywhere. Hidden dependence on Zone.js then shows up.

</details>

**Follow-ups:**
- What breaks most often?

### Q6. Why did the team move away from Zone.js?

**Say this first:** It patches many browser APIs, adds bundle size and makes stack traces long. It also checks more than needed.

<details>
<summary>Deeper answer</summary>

Signals tell Angular exactly what changed. See [zone and zoneless](../07-angular/change-detection-zone-js-zoneless-onpush.md).

</details>

**Follow-ups:**
- What is `OnPush`?

### Q7. Should new code still use `HttpClientModule`?

**Say this first:** No. It is deprecated from 18. Use `provideHttpClient`.

<details>
<summary>Deeper answer</summary>

Add features as needed, such as `withInterceptors` or `withFetch`. In version 18, `withFetch` was still a choice.

</details>

**Follow-ups:**
- What does `withFetch` change?

### Q8. What is fallback content in `ng-content`?

**Say this first:** Content written between the tags is shown when the parent sends nothing.

<details>
<summary>Deeper answer</summary>

Before, teams checked with `@ContentChild` and an `*ngIf`. This is simpler.

</details>

**Follow-ups:**
- What is content projection?

## Common mistakes

- Calling zoneless stable in 18.
- Believing `OnPush` components are automatically safe without Zone.js.
- Keeping `HttpClientModule` and `provideHttpClient` together.
- Assuming `@let` values can be assigned from an event.
- Saying event replay is the same as hydration.

## Remember this

- Control flow and `@defer` are stable.
- Zoneless is experimental.
- `HttpClientModule` is deprecated.
- `@let` came in 18.1.
