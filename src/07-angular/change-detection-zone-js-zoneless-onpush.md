# Change detection: zone.js, zoneless, Default (Eager) and OnPush

> Type: A · Level: Senior · Asked in: frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A dashboard has 200 rows and a clock that ticks every second. Users say typing in the search box feels slow. The profiler shows Angular checking all 200 rows on every key press and every clock tick, even though the rows did not change.

On another page, a value changes inside a `setTimeout`, but the screen does not update. A developer adds `detectChanges()` everywhere until it works. Both problems come from not knowing how Angular decides when and what to re-check. Senior interviews almost always go deep here.

## The idea in plain words

Think of a society security guard with a register of flats. In the old way, every time any bell rings anywhere, the guard walks to every flat and checks it (Default, now called Eager). It is safe but tiring.

With OnPush, the guard only visits a flat when that flat calls him, or gets a new delivery. With zoneless, nobody watches all the bells. Each flat presses its own buzzer when something changes (signals and events tell Angular).

**Change detection** is how Angular finds which data changed and updates the matching parts of the DOM. It checks the component tree from the top.

## How it works

**Step 1. Something tells Angular "check now".**

1. **With zone.js** (the classic way), zone.js patches browser async APIs: events, `setTimeout`, promises and XHR. When any of these finish, Angular's `NgZone` knows. Then it calls `ApplicationRef.tick()` to check the app.
2. **Zoneless** (Angular 18 preview, stable from Angular 20.2), there is no zone.js. Angular schedules a check only when it is told. These things tell it:
   - a signal read in a template changes,
   - a template or host event handler runs,
   - the `async` pipe gets a value,
   - your code calls `markForCheck()` or `setInput()`.

**Step 2. Angular walks the component tree, top to bottom.**

3. For each component, it compares every template binding with its last value. If a value changed, it updates that DOM node.
4. **Default (Eager) strategy:** the component is checked on every tick.
5. **OnPush strategy:** the component and its children are skipped, unless the component is marked dirty. A component is marked dirty when:
   - an input gets a new reference from the parent template,
   - an event handler in its template (or a child's) runs,
   - the `async` pipe in its template gets a new value (it calls `markForCheck()`),
   - a signal read in its template changes,
   - your code calls `markForCheck()`.
6. In dev mode, Angular runs a second check. If a value changed between the two checks, it throws `ExpressionChangedAfterItHasBeenCheckedError`.

```mermaid
flowchart TD
    T[Trigger: event, signal, async pipe, zone.js task] --> S[Angular schedules a tick]
    S --> R[Root component checked]
    R --> A[Eager child: always checked]
    R --> B{OnPush child: marked dirty?}
    B -->|Yes| B1[Checked]
    B -->|No| B2[Skipped with its children]
```

Signals made OnPush better. From Angular 17, when a signal in an OnPush component changes, Angular can refresh only that component. It does not have to re-check its OnPush parents.

**Angular 22 changed the default.** New components are OnPush unless you say otherwise. The old `Default` strategy is now called `ChangeDetectionStrategy.Eager`. When you run `ng update` to 22, a migration adds `Eager` to components that had no strategy, so old apps keep working the same way.

## Code you would write at work

An OnPush component with signals (Angular 17 and later):

```typescript
@Component({
  selector: 'app-order-row',
  changeDetection: ChangeDetectionStrategy.OnPush, // the default from Angular 22; write it for older versions
  template: `{{ order().id }} - {{ status() }}`,
})
export class OrderRow {
  order = input.required<Order>();
  status = signal('New');

  markShipped() { this.status.set('Shipped'); }  // signal change marks this component dirty
}
```

An OnPush component that subscribes in code, without signals (Angular 16 and later, because of `takeUntilDestroyed`):

```typescript
export class PriceTickerComponent implements OnInit {
  price = 0;
  private feed = inject(PriceFeedService);
  private cdr = inject(ChangeDetectorRef);
  private destroyRef = inject(DestroyRef);

  ngOnInit() {
    this.feed.prices$.pipe(takeUntilDestroyed(this.destroyRef)).subscribe(p => {
      this.price = p;
      this.cdr.markForCheck();                   // OnPush: tell Angular this component needs a check
    });
  }
}
```

Turning on zoneless (Angular 20 and later; new apps are zoneless from Angular 21):

```typescript
// app.config.ts
export const appConfig: ApplicationConfig = {
  providers: [
    provideZonelessChangeDetection(),            // Angular 18 and 19 used provideExperimentalZonelessChangeDetection()
    provideRouter(routes),
  ],
};
// Also remove "zone.js" from "polyfills" in angular.json, so it is not downloaded.
```

Keeping a zone-based app (Angular 21 and later need this line when you still use zone.js):

```typescript
providers: [provideZoneChangeDetection({ eventCoalescing: true })] // group events into fewer checks
```

Running busy code without triggering checks, in a zone-based app:

```typescript
constructor(private zone: NgZone) {
  this.zone.runOutsideAngular(() => {
    window.addEventListener('scroll', this.onScroll); // scroll fires often; no check for each one
  });
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | The digest cycle. Every `$watch` is checked in a loop until nothing changes, up to 10 times. Code outside Angular needs `$scope.$apply()`. | "AngularJS dirty-checked all watchers again and again. Angular checks the tree once, top down." |
| Angular 2 to 15 | zone.js triggers `tick()`. Strategies are `Default` and `OnPush`. `ChangeDetectorRef` has `markForCheck`, `detectChanges`, `detach` and `reattach`. | "We used OnPush with immutable data and the async pipe for performance." |
| Angular 16 to 17 | Signals arrive (preview in 16, stable in 17). From 17, a signal change can refresh one OnPush component without its parents. | "Signals tell Angular exactly which component changed." |
| Angular 18 to 19 | Zoneless is experimental with `provideExperimentalZonelessChangeDetection()`. | "We tried zoneless in a preview." |
| Angular 20 | The provider is renamed `provideZonelessChangeDetection()`. Zoneless becomes stable in 20.2. | "Zoneless is production-ready from 20.2." |
| Angular 21 | New apps are zoneless by default. Apps that still use zone.js add `provideZoneChangeDetection()`. | "New apps do not ship zone.js." |
| Angular 22 and later | OnPush is the default strategy. `Default` is renamed `Eager`. `ng update` adds `Eager` to components without a strategy. | "OnPush is the default now. Old components keep Eager after the migration." |

## Interview questions

### Q1. How does change detection work in Angular?

**Say this first:** Something tells Angular to check, such as an event or a signal change. Then Angular walks the component tree from the root. For each component, it compares template bindings with their old values and updates only the DOM nodes that changed. OnPush components are skipped unless they are marked dirty.

<details>
<summary>Deeper answer</summary>

In zone-based apps, zone.js patches async browser APIs. When an async task ends, Angular runs `ApplicationRef.tick()`. In zoneless apps, signals, template events, the `async` pipe and `markForCheck()` schedule the tick. The data flows one way, from parent to child, in one pass. Dev mode adds a second pass to catch values that changed during the check.

</details>

**Follow-ups:**
- What does zone.js patch?
- Why does Angular check twice in dev mode?

**Avoid saying:** "Angular uses a virtual DOM diff." It compares binding values, not DOM trees.

### Q2. What is OnPush, and when is an OnPush component checked?

**Say this first:** OnPush tells Angular to skip the component and its children unless it is marked dirty. An input with a new reference marks it dirty. So does an event in its template, or a new value in the `async` pipe or a template signal. You can also call `markForCheck()`.

<details>
<summary>Deeper answer</summary>

OnPush depends on immutable data. If the parent does `order.status = 'Paid'`, the input reference is the same, so the child is not checked. The parent must pass `{ ...order, status: 'Paid' }`. Also, a plain field changed inside a `setTimeout` or a manual `subscribe` does not mark the component. You need `markForCheck()` or a signal. Since Angular 22, OnPush is the default for components that do not set a strategy.

</details>

**Follow-ups:**
- Why did my OnPush child not update after I pushed an item into an array?
- What happens to children of an OnPush component?

**Avoid saying:** "OnPush components never update unless inputs change." Events, the async pipe, signals and `markForCheck` also mark them.

### Q3. What is the difference between `markForCheck()` and `detectChanges()`?

**Say this first:** `markForCheck()` marks the component and its ancestors as dirty, so they are checked in the next tick. It does not run a check now. `detectChanges()` checks this component and its children right now, at once.

<details>
<summary>Deeper answer</summary>

Use `markForCheck()` for OnPush components that change data from a subscription. It is cheap and works with the normal flow. Use `detectChanges()` rarely, for example in tests or after `detach()`. `detach()` removes a component from automatic checks. You then call `detectChanges()` when you want, which suits very busy widgets like a live price board. `reattach()` adds it back.

</details>

**Follow-ups:**
- When would you use `detach()`?
- What does `ApplicationRef.tick()` do?

**Avoid saying:** "They do the same thing." One schedules, the other runs now.

### Q4. What is zone.js, and why is Angular moving away from it?

**Say this first:** zone.js patches browser async APIs, like events, timers and promises. It tells Angular when async work ends, so Angular can check the app. Angular is moving away from it for four reasons. It adds bundle size and runs checks that are not needed. It makes stack traces harder to read. It also cannot patch native `async`/`await`.

<details>
<summary>Deeper answer</summary>

zone.js cannot patch native `async`/`await`, so the CLI turns it into older code when zone.js is used. With zoneless, Angular checks only when signals, events or the `async` pipe say so. This gives fewer checks and a smaller bundle. Zoneless has been stable since Angular 20.2, and new apps are zoneless since Angular 21.

</details>

**Follow-ups:**
- What breaks when you remove zone.js? (code that changes plain fields in `setTimeout`, promises or third-party callbacks)
- What is `NgZone.runOutsideAngular`?

**Avoid saying:** "Zoneless means there is no change detection." Change detection still runs; only the trigger changes.

### Q5. How do you move an app to zoneless?

**Say this first:** First make components work with OnPush, because OnPush-ready code usually works zoneless. Move state to signals or the `async` pipe. Replace manual `subscribe` that sets fields with `toSignal` or add `markForCheck()`. Then add `provideZonelessChangeDetection()` and remove zone.js from the polyfills.

<details>
<summary>Deeper answer</summary>

Check these places:

- Code that uses `NgZone.onStable`, `onMicrotaskEmpty` or `isStable` needs a new approach, such as `afterNextRender`.
- Third-party libraries that change data in their own callbacks need `markForCheck()` or a signal.
- Server-side rendering needs to know when the app is ready. Use `PendingTasks` for work that must finish before the page is sent.
- Tests that used `fakeAsync` with zone.js may need changes.

Turn it on in one app or one module of a monorepo first, and test the main screens.

</details>

**Follow-ups:**
- How do you find components that are not OnPush-ready? (turn on OnPush and watch for screens that stop updating)

**Avoid saying:** "Just remove zone.js and it works." Plain field changes in async callbacks will stop updating the screen.

### Q6. What causes `ExpressionChangedAfterItHasBeenCheckedError`?

**Say this first:** A value used in a template changed after Angular checked it, in the same check. In dev mode, Angular checks twice and sees the difference. Common causes are changing parent data from a child's `ngAfterViewInit`, or a getter that returns a new value every time.

<details>
<summary>Deeper answer</summary>

A getter like `get now() { return new Date(); }` returns a different value on each check, so it always throws. Fix the data flow, don't hide it. Set the value earlier, compute it with `computed`, or use a signal. `setTimeout` or `detectChanges()` can hide the error, but they add extra checks. The error shows only in dev mode, but the stale screen is a real bug in production.

One trap: an OnPush view that is not marked dirty is not re-checked. So in OnPush code the same mistake can give no error, and the screen just stays old.

</details>

**Follow-ups:**
- Why does it not show in production?

**Avoid saying:** "It is an Angular bug." It points to a real data-flow problem.

### Q7. How would you make a slow page faster from the change detection side?

**Say this first:** Use OnPush or zoneless, so Angular checks less. Use signals and `computed` instead of methods in templates. Use `track` in `@for` so Angular does not rebuild rows. Run busy events like scroll outside Angular, and use pure pipes for formatting.

<details>
<summary>Deeper answer</summary>

Measure first, with Angular DevTools. Its profiler shows how long each check takes and which components were checked. Then:

- Split the big component, so a change only re-checks a small part.
- Turn on `eventCoalescing` in zone apps, to merge events into fewer checks.
- Use virtual scrolling (`cdk-virtual-scroll-viewport`) for long lists.
- Use `@defer` to delay heavy parts of the page.

</details>

**Follow-ups:**
- What is `trackBy` or `track`, and why does it help?
- How do you profile change detection?

**Avoid saying:** "Call `detectChanges()` more often." That makes it slower.

### Q8. What changed with OnPush in Angular 22?

**Say this first:** OnPush became the default strategy. The old `Default` strategy is now called `Eager`. When you upgrade with `ng update`, a migration adds `ChangeDetectionStrategy.Eager` to components that had no strategy, so their behaviour does not change.

<details>
<summary>Deeper answer</summary>

This matters for new code. A new component without a strategy is OnPush, so changing a plain field in a `subscribe` will not update the screen. Use signals or the `async` pipe. Over time, teams can remove `Eager` from components one by one after testing them. Check the official release notes for the full list of Angular 22 changes.

</details>

**Follow-ups:**
- How would you plan removing Eager across a large app?

**Avoid saying:** "Angular 22 removed the Default strategy." It was renamed to `Eager` and still works.

## Mistakes in real projects

1. **Mutating inputs with OnPush.** `items.push(x)` keeps the same array, so the child does not update. Fix: `items = [...items, x]`, or use signals.
2. **`detectChanges()` everywhere.** It hides data-flow bugs and slows the app. Fix: use `markForCheck()`, signals or the `async` pipe.
3. **Plain field changes in async callbacks after going zoneless.** The screen stops updating. Fix: store the value in a signal, or use `toSignal`.
4. **Getters that build new objects for the template.** Every check sees a new value, so dev mode throws and OnPush children re-render. Fix: compute once with `computed`.
5. **A third-party widget firing many events.** Each event runs a full check. Fix: run it inside `runOutsideAngular`, and re-enter with `zone.run()` only when data changes.

## Compare with

| | Eager (old Default) | OnPush | Zoneless |
| --- | --- | --- | --- |
| What it controls | Which components are checked | Which components are checked | What starts a check |
| Checked when | Every tick | Only when marked dirty | Ticks start only from signals, events, async pipe, markForCheck |
| Needs immutable data or signals | No | Yes | Yes |
| Default in | Angular 2 to 21 | Angular 22 and later | New apps from Angular 21 |

Note that OnPush and zoneless answer different questions. OnPush decides **which** components to check. Zoneless decides **when** a check starts. Most modern apps use both.

## Where I used this

- Does your app use OnPush? Did you ever hit a screen that did not update, and what was the fix?
- Did you profile a slow page with Angular DevTools? What did you find?
- Did you use `runOutsideAngular` for a chart, map or scroll handler?
- Has your team tried zoneless? What broke first?

## Remember this

- A trigger starts a check. Angular walks the tree top down and updates changed bindings.
- OnPush is checked only when marked dirty: new input reference, template event, async pipe, signal, `markForCheck()`.
- `markForCheck()` schedules. `detectChanges()` runs now.
- Zoneless is stable from Angular 20.2 and the default for new apps from 21.
- Angular 22: OnPush is the default, and the old Default is called `Eager`.
