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

### Signals in a few lines

```typescript
// Angular 16 preview, stable later
quantity = signal(1);
price = signal(250);
total = computed(() => this.quantity() * this.price());

add() {
  this.quantity.update(q => q + 1);   // total recalculates when read
}
```

```typescript
// required input and route parameter as input
@Input({ required: true }) orderId!: string;
```

```typescript
bootstrapApplication(AppComponent, {
  providers: [provideRouter(routes, withComponentInputBinding())],
});
```

```typescript
// Angular 16: keep the server HTML
providers: [provideClientHydration()]
```

### Upgrade points

- TypeScript 4.9.3 or later is needed.
- The `ngcc` compatibility compiler was removed, so very old libraries stop working.
- `ng update` handles most changes. Check libraries first.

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

### Q4. What is `computed`, and when does it run?

**Say this first:** It derives a value from other signals. It runs when someone reads it and a source has changed.

<details>
<summary>Deeper answer</summary>

It is cached between reads. Keep it pure: no HTTP calls and no writing to other signals.

</details>

**Follow-ups:**
- How is it different from a method in a template?

### Q5. What does `withComponentInputBinding` save you?

**Say this first:** Route parameters arrive as component inputs. I no longer subscribe to `ActivatedRoute` for simple cases.

<details>
<summary>Deeper answer</summary>

Query parameters and route data can bind too. The input name must match the parameter name.

</details>

**Follow-ups:**
- What if the parameter changes while the component stays?

### Q6. Why did the removal of `ngcc` matter?

**Say this first:** Libraries built only for the old View Engine no longer work. You must update or replace them.

<details>
<summary>Deeper answer</summary>

This is often what blocks an upgrade. Check each third-party package before you start.

</details>

**Follow-ups:**
- What would you do with an abandoned library?

### Q7. What can break SSR when you turn hydration on?

**Say this first:** Code that changes the DOM by hand, or invalid HTML that the browser rewrites.

<details>
<summary>Deeper answer</summary>

Then the server and browser trees differ. `ngSkipHydration` can skip one component while you fix it.

</details>

**Follow-ups:**
- Where would you not use `window` in SSR code?

### Q8. Should a team on 16 move now?

**Say this first:** Yes. Version 16 gets no support. I would plan a step by step upgrade.

<details>
<summary>Deeper answer</summary>

Go one major at a time: 17, 18 and onwards. Change the control flow and signals later, as separate tasks.

</details>

**Follow-ups:**
- How long would you estimate?

## Common mistakes

- Calling signals stable in 16. They were a preview.
- Using `effect` to copy one signal into another.
- Calling `takeUntilDestroyed()` in `ngOnInit` without a `DestroyRef`.
- Changing the DOM with `document` calls in a server-rendered app.
- Saying hydration makes the server render. SSR does that.

## Remember this

- Signals arrive as a preview.
- Non-destructive hydration arrives as a preview.
- `takeUntilDestroyed` for cleanup.
- Required inputs and route inputs.
