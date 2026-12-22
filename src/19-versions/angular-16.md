# Angular 16

> Type: Guide · Checked on: 2026-12-22

## In one line

Angular 16 introduced signals as a preview and made server-side rendering keep the server's HTML.

## Release facts

| Item | Value |
|---|---|
| Released | May 2023 |
| Support now | Ended |
| TypeScript | 4.9.3 up to below 5.2 |
| Node.js | 16.14 or 18.10 and later |

## What changed that matters

- **Signals (developer preview).** A signal is a value that tells Angular when it changes. See [signals](../07-angular/signals.md).
- **Hydration (developer preview).** The browser reuses the server's HTML instead of drawing it again.
- **`DestroyRef` and `takeUntilDestroyed`.** Cleanup of subscriptions became easier.
- **Required inputs.** `@Input({ required: true })` fails the build if a parent forgets it.
- **Route params as inputs.** `withComponentInputBinding()` passes them to the component.

```typescript
// Angular 16 and later
export class OrderListComponent {
  private destroyRef = inject(DestroyRef);

  ngOnInit() {
    // unsubscribes when the component is destroyed
    this.orders$.pipe(takeUntilDestroyed(this.destroyRef)).subscribe();
  }
}
```

## What interviewers ask

### Q1. What are signals, and why did Angular add them?

**Say this first:** A signal holds a value and tracks who reads it. When it changes, Angular knows what to update. This allows finer updates than checking the whole tree.

<details>
<summary>Deeper answer</summary>

You use `signal()`, `computed()` and `effect()`. In version 16 they were a preview. `signal` and `computed` became stable in 17.

</details>

**Follow-ups:**
- How is a signal different from an Observable?

**Avoid saying:** "Signals replace RxJS." They solve different problems. See [signals vs RxJS](../07-angular/signals-vs-rxjs.md).

### Q2. What is hydration?

**Say this first:** The server sends ready HTML. Hydration makes Angular attach to that HTML and add event handlers. It avoids a flicker and repeat work.

<details>
<summary>Deeper answer</summary>

Before this, Angular destroyed the server HTML and built it again. See [SSR and hydration](../07-angular/ssr-and-hydration.md).

</details>

**Follow-ups:**
- What can cause a hydration mismatch?

**Avoid saying:** "SSR and hydration are the same thing." SSR makes the HTML; hydration makes it interactive.

### Q3. How do you stop memory leaks from subscriptions now?

**Say this first:** I use the `async` pipe first. Where I subscribe in code, I use `takeUntilDestroyed`. It replaces the manual `destroy$` subject.

<details>
<summary>Deeper answer</summary>

Without a `DestroyRef` argument, `takeUntilDestroyed()` must run in a constructor or field initializer. See [unsubscribing](../07-angular/unsubscribing-and-memory-leaks.md).

</details>

**Follow-ups:**
- Do HTTP calls need unsubscribing?

**Avoid saying:** "Angular unsubscribes everything for you." It only does so for the `async` pipe and a few cases.

## Remember this

- Signals arrive as a preview.
- Non-destructive hydration arrives as a preview.
- `takeUntilDestroyed` for cleanup.
- Required inputs and route inputs.
