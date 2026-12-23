# Angular 21

> Type: Guide · Checked on: 2026-12-22

## In one line

Angular 21 made new apps zoneless by default and previewed Signal Forms.

## Release facts

| Item | Value |
|---|---|
| Released | 19 November 2025 |
| Support now | Long-term support until June 2027 |
| TypeScript | 5.9 |
| Node.js | 20.19, 22.12 or 24 and later |

## What changed that matters

- **Zoneless by default.** New apps do not include Zone.js. Old apps keep it until you move.
- **Signal Forms (experimental).** Forms built on signals. See [Signal Forms](../07-angular/signal-forms.md).
- **Angular Aria (developer preview).** Unstyled building blocks that handle accessibility.
- **Vitest** is the default test runner for new projects. Karma projects can keep running.
- **More AI tooling** through the Angular CLI MCP server.

Check the official release notes for the full list.

### Code for the main changes

```typescript
// Signal Forms, experimental in 21
import { form, required, FormField } from '@angular/forms/signals';

model = signal({ email: '' });
login = form(this.model, p => {
  required(p.email, { message: 'Email is required' });
});
// template: <input type="email" [formField]="login.email" />
```

Early 21 releases named the directive `Field`, bound with `[field]`. Check your minor version.

```typescript
// HttpClient is available without setup in 21.
// You still call provideHttpClient to add features.
providers: [provideHttpClient(withInterceptors([authInterceptor]))]
```

```typescript
// Vitest style test
it('adds tax', () => {
  expect(addTax(100)).toBe(118);
});
```

### Upgrade points

- TypeScript 5.9 is required.
- An app that relies on Zone.js must list `provideZoneChangeDetection()`. Check that `ng update` added it.
- `HttpClient` is now provided by default, so call `provideHttpClient` only to add features.
- `SimpleChanges` in `ngOnChanges` can now be typed with your component.
- Keep Zone.js for now if your app depends on it.
- Test runner changes are for new projects. Move old tests in a separate task.
- Long-term support for 21 ends in June 2027.

## What interviewers ask

### Q1. What changes for an existing app when you upgrade to 21?

**Say this first:** Zoneless is the default only for new apps. My old app can keep Zone.js. I would upgrade first and move to zoneless as a separate task.

<details>
<summary>Deeper answer</summary>

Splitting the two keeps problems easy to find. Run tests after each step.

</details>

**Follow-ups:**
- Which code breaks without Zone.js?

**Avoid saying:** "Upgrading removes Zone.js on its own." Check your configuration.

### Q2. Would you use Signal Forms in production on version 21?

**Say this first:** Not for a critical form, because it was experimental in 21. I would use reactive forms. Signal Forms became stable in 22.

<details>
<summary>Deeper answer</summary>

Experimental APIs can change between minor versions. Try them on a small internal screen first.

</details>

**Follow-ups:**
- What do experimental and developer preview mean?

**Avoid saying:** "Reactive forms are removed." They are not.

### Q3. Why did the team pick Vitest?

**Say this first:** Karma is old and deprecated. Vitest is fast and modern. It also works well with the newer build tools.

<details>
<summary>Deeper answer</summary>

Tests that use `fakeAsync` need care, because `fakeAsync` depends on Zone.js. See [change detection](../07-angular/change-detection-zone-js-zoneless-onpush.md).

</details>

**Follow-ups:**
- How would you move from Jasmine?

**Avoid saying:** "Jasmine tests run in Vitest with no changes." Some helpers and mocks differ.

### Q4. What is Angular Aria?

**Say this first:** It gives behaviour and accessibility for common widgets, without styling. You add your own design.

<details>
<summary>Deeper answer</summary>

It handles keyboard support and ARIA attributes, for things such as menus and tabs. It was a preview in 21 and stable in 22.

</details>

**Follow-ups:**
- How is it different from Angular Material?

### Q5. How would you check that a zoneless app updates the screen?

**Say this first:** I look for plain fields changed in timers, sockets or third-party callbacks. I turn those into signals.

<details>
<summary>Deeper answer</summary>

Test the screens that use real-time data, because they fail first. `markForCheck()` is a short-term fix.

</details>

**Follow-ups:**
- What about SignalR callbacks?

### Q6. What happens to tests that use `fakeAsync`?

**Say this first:** `fakeAsync` needs Zone.js. With Vitest I use its fake timers, or a supported patch.

<details>
<summary>Deeper answer</summary>

```typescript
vi.useFakeTimers();
component.startSearch();
await vi.advanceTimersByTimeAsync(300);
```

</details>

**Follow-ups:**
- How do you test a debounce?

### Q7. Why keep reactive forms for now?

**Say this first:** They are stable and well known. A new API that was experimental needs care.

<details>
<summary>Deeper answer</summary>

On 22, Signal Forms are stable, so the choice changes. Move new screens first and leave working forms alone.

</details>

**Follow-ups:**
- Can the two styles sit in one app?

### Q8. What should you say about AI tooling in the CLI?

**Say this first:** The CLI offers an MCP server that AI assistants can call. It gives them Angular docs and project help.

<details>
<summary>Deeper answer</summary>

Review generated code like any other code. Never paste secrets or client data into a tool.

</details>

**Follow-ups:**
- How do you check AI-written Angular code?

## Common mistakes

- Saying 21 made Signal Forms stable.
- Saying old apps become zoneless on upgrade.
- Mixing `[field]` examples with `[formField]` code.
- Moving to Vitest and Angular 21 in the same pull request.
- Forgetting that third-party libraries may still expect Zone.js.

## Remember this

- Released November 2025.
- New apps are zoneless.
- Signal Forms were experimental.
- Vitest is the default for new projects.
