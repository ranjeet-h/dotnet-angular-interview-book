# Lifecycle hooks

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A developer calls the API in the constructor of a component. In the unit test, the constructor runs before the test can set up a fake service, and the test fails. Another developer reads a `@ViewChild` in `ngOnInit` and gets `undefined`. A third forgets to stop a timer, and after users open the page ten times, ten timers are running.

All three bugs come from not knowing **when** Angular does what. Lifecycle hooks are the fixed moments where Angular lets your code run. "Explain the lifecycle hooks in order" is one of the most common Angular questions.

## The idea in plain words

Think of a train journey. The train is built in the factory (constructor). It gets its route and passengers (inputs, `ngOnChanges`). It leaves the station (`ngOnInit`). At every station, the guard checks everything (`ngDoCheck` and the "Checked" hooks). When the coaches are joined and ready (`ngAfterViewInit`), you can walk through them. At the last station, everyone gets off and the train is cleaned (`ngOnDestroy`).

A **lifecycle hook** is a method that Angular calls at a fixed moment in a component's life. Examples are when inputs change, when the view is ready, and when the component is destroyed.

## How it works

Angular calls the hooks in this order. You add a hook by writing the method. Implementing the interface, like `OnInit`, is optional but good practice.

| Order | Hook | When it runs | Typical use |
| --- | --- | --- | --- |
| 0 | `constructor` | When Angular creates the class. Not a hook. | Inject services. Nothing else. |
| 1 | `ngOnChanges` | Before `ngOnInit`, and each time a bound input gets a new value. Only if the component has inputs. | React to input changes with old and new values. |
| 2 | `ngOnInit` | Once, after the first `ngOnChanges`. | Load data. Set up the component. |
| 3 | `ngDoCheck` | On every change detection run. | Custom change checks. Rarely needed. |
| 4 | `ngAfterContentInit` | Once, after projected content (`ng-content`) is ready. | Read `@ContentChild`. |
| 5 | `ngAfterContentChecked` | After every check of projected content. | Rarely needed. |
| 6 | `ngAfterViewInit` | Once, after the component's own view and child views are ready. | Read `@ViewChild`. Start a chart library. |
| 7 | `ngAfterViewChecked` | After every check of the view. | Rarely needed. |
| 8 | `ngOnDestroy` | Once, just before Angular removes the component. | Unsubscribe, clear timers, remove listeners. |

1. **First time:** constructor, then hooks 1 to 7 in order.
2. **Each later change detection run:** `ngOnChanges` (only if inputs changed), `ngDoCheck`, `ngAfterContentChecked`, `ngAfterViewChecked`.
3. **At the end:** `ngOnDestroy`, for example when the user leaves the route or an `@if` becomes false.

With a parent and a child, the parent's `ngOnInit` runs before the child's `ngOnInit`. The child's `ngAfterViewInit` runs before the parent's, because the parent's view is ready only when its children are ready.

```mermaid
flowchart TD
    A[constructor] --> B[ngOnChanges - if inputs]
    B --> C[ngOnInit]
    C --> D[ngDoCheck]
    D --> E[ngAfterContentInit]
    E --> F[ngAfterContentChecked]
    F --> G[ngAfterViewInit]
    G --> H[ngAfterViewChecked]
    H -->|next change detection| B2[ngOnChanges if inputs changed, ngDoCheck, ...Checked hooks]
    H --> Z[ngOnDestroy - when removed]
```

Newer Angular adds tools that replace some hooks:

- **`DestroyRef`** (Angular 16) lets any code register cleanup with `onDestroy()`. `takeUntilDestroyed()` uses it to end RxJS subscriptions.
- **`afterNextRender`** and **`afterEveryRender`** run code after Angular has updated the DOM. They run only in the browser, not during server-side rendering. In Angular 17 to 19, `afterEveryRender` was called `afterRender`.
- **Signals**: `computed` and `effect` often replace `ngOnChanges` and `ngDoCheck`.

## Code you would write at work

The classic pattern (Angular 2 and later):

```typescript
export class OrderPageComponent implements OnInit, AfterViewInit, OnDestroy {
  @Input() customerId!: number;
  @ViewChild('searchBox') searchBox!: ElementRef<HTMLInputElement>;
  list: Order[] = [];
  private sub?: Subscription;

  constructor(private orders: OrderService) {}   // only inject; inputs are not set yet

  ngOnInit() {                                   // inputs are ready here
    this.sub = this.orders.byCustomer(this.customerId).subscribe(list => this.list = list);
  }

  ngAfterViewInit() {
    this.searchBox.nativeElement.focus();        // the element exists only after the view is ready
  }

  ngOnDestroy() {
    this.sub?.unsubscribe();                     // stop the subscription to avoid a leak
  }
}
```

The modern pattern (Angular 17 and later, signals and `inject()`):

```typescript
export class OrderPage {
  private orders = inject(OrderService);
  customerId = input.required<number>();
  searchBox = viewChild.required<ElementRef<HTMLInputElement>>('searchBox');

  // toObservable + switchMap reload the list when the input changes; no ngOnChanges needed
  list = toSignal(
    toObservable(this.customerId).pipe(switchMap(id => this.orders.byCustomer(id))),
    { initialValue: [] }
  );

  constructor() {
    afterNextRender(() => this.searchBox().nativeElement.focus()); // browser only, after first render
    inject(DestroyRef).onDestroy(() => console.log('page closed')); // cleanup without ngOnDestroy
  }
}
```

Reading old and new values in `ngOnChanges`:

```typescript
ngOnChanges(changes: SimpleChanges) {
  const c = changes['customerId'];
  if (c && !c.firstChange && c.previousValue !== c.currentValue) {
    this.reload();                               // skip the first call; ngOnInit already loads
  }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.5 and later | Component hooks: `$onInit`, `$onChanges`, `$doCheck`, `$postLink`, `$onDestroy`. Before 1.5, people used `$scope.$on('$destroy')`. | "AngularJS 1.5 added hooks that map closely to Angular's." |
| Angular 2 to 15 | The eight hooks in this page. Cleanup in `ngOnDestroy`, often with a `destroy$` subject and `takeUntil`. | "We used a destroy$ subject with takeUntil and completed it in ngOnDestroy." |
| Angular 16 | `DestroyRef` and `takeUntilDestroyed()` arrive. `inject()` is common in constructors and field initialisers. | "takeUntilDestroyed removed the destroy$ boilerplate." |
| Angular 17 to 19 | `afterRender` and `afterNextRender` arrive for DOM work after rendering. Signal inputs reduce the need for `ngOnChanges`. | "For DOM work after rendering, and for SSR safety, we use afterNextRender." |
| Angular 20 and later | `afterRender` is renamed `afterEveryRender`. `afterNextRender` and `afterEveryRender` are stable. The classic hooks still work. | "The eight hooks still work. New code leans on signals, DestroyRef and the render hooks." |

## Interview questions

### Q1. Name the lifecycle hooks in order.

**Say this first:** `ngOnChanges`, `ngOnInit`, `ngDoCheck`, `ngAfterContentInit`, `ngAfterContentChecked`, `ngAfterViewInit`, `ngAfterViewChecked`, and `ngOnDestroy`. The constructor runs before all of them, but it is not a hook. The "Init" hooks run once, and the "Checked" hooks run after every change detection.

<details>
<summary>Deeper answer</summary>

`ngOnChanges` runs before `ngOnInit` only when the component has bound inputs. Content hooks come before view hooks, because projected content belongs to the parent and is checked first. A simple way to remember: changes, init, check, content, view, destroy.

</details>

**Follow-ups:**
- Which hooks run only once?
- Which hook runs if the component has no inputs? (all except `ngOnChanges`)

**Avoid saying:** "The constructor is the first lifecycle hook." It is a TypeScript feature, not an Angular hook.

### Q2. What is the difference between the constructor and `ngOnInit`?

**Say this first:** The constructor runs when the class is created. Use it only to inject services. `ngOnInit` runs after Angular sets the inputs for the first time. So load data and set up the component in `ngOnInit`, not in the constructor.

<details>
<summary>Deeper answer</summary>

In the constructor, `@Input` values are still `undefined`. Heavy work in the constructor also makes the class hard to test, because you cannot stop it from running. With signal inputs, reading an input in the constructor throws an error for required inputs. In modern code, the constructor is still where you call `inject()`, `effect()` and `afterNextRender()`, because these need an injection context.

</details>

**Follow-ups:**
- What is an injection context?
- Why does my input show `undefined` in the constructor?

**Avoid saying:** "They are the same; use either." The inputs are not ready in the constructor.

### Q3. When does `ngOnChanges` run, and what does it receive?

**Say this first:** It runs before `ngOnInit` and every time a parent binds a new value to an input. It receives a `SimpleChanges` object. For each changed input, it has `previousValue`, `currentValue` and `firstChange`.

<details>
<summary>Deeper answer</summary>

It checks the reference, not the content. If the parent changes a property inside the same object, `ngOnChanges` does not run. It also does not run when you set the property in code. In tests, `componentRef.setInput()` does trigger it. With signal inputs, use `computed` or `effect` instead.

</details>

**Follow-ups:**
- How do you detect a change inside an object? (pass a new object, or use `ngDoCheck` with a differ)

**Avoid saying:** "It runs whenever anything in the component changes."

### Q4. Why is `@ViewChild` undefined in `ngOnInit`?

**Say this first:** Because the view is not built yet. Angular builds the component's view after `ngOnInit`, so view queries are ready in `ngAfterViewInit`. If the element is always present, not inside `@if`, you can use `{ static: true }` to read it in `ngOnInit`.

<details>
<summary>Deeper answer</summary>

Content queries (`@ContentChild`) follow the same rule with `ngAfterContentInit`. With the signal version, `viewChild()`, you get a signal that is `undefined` at first and gets the value later. Read it in `afterNextRender`, an `effect`, or a template. Use `viewChild.required()` when the element is always there.

</details>

**Follow-ups:**
- What is the difference between `static: true` and `static: false`?

**Avoid saying:** "ViewChild is broken; use `document.querySelector`." That bypasses Angular.

### Q5. Why do I get `ExpressionChangedAfterItHasBeenCheckedError` in `ngAfterViewInit`?

**Say this first:** Because I changed a value that the template already showed, after Angular checked it. In dev mode, Angular checks the view twice to catch this. Changing data in `ngAfterViewInit` or `ngAfterViewChecked` is the usual cause.

<details>
<summary>Deeper answer</summary>

Angular wants data to flow one way: from parent to child, in one pass. If a child's hook changes the parent's data after the parent was checked, the screen would be wrong until the next check. Fixes:

- Move the change earlier, to `ngOnInit`.
- Compute the value instead of setting it late, for example with `computed`.
- Use a signal. In newer versions, a signal change usually schedules another check instead of throwing.
- As a last option, call `changeDetectorRef.detectChanges()` after the change.

This error shows only in dev mode. It tells you about a real bug that would show stale data in production.

</details>

**Follow-ups:**
- Why does it happen only in development?

**Avoid saying:** "Wrap it in `setTimeout` and it is fixed." That hides the design problem and adds an extra check.

### Q6. How do you clean up in a component?

**Say this first:** In `ngOnDestroy`, I unsubscribe, clear timers and remove event listeners I added myself. In Angular 16 and later, I prefer `takeUntilDestroyed()` for subscriptions and `DestroyRef.onDestroy()` for other cleanup. The `async` pipe needs no cleanup, because it unsubscribes by itself.

<details>
<summary>Deeper answer</summary>

```typescript
constructor() {
  interval(5000).pipe(takeUntilDestroyed()).subscribe(() => this.refresh()); // ends with the component
}
```

`HttpClient` calls complete after one response, so a leak is rare. But a slow call can still finish after the user leaves and run old code. Long streams, like `interval`, route params or a store, must always be cleaned up.

</details>

**Follow-ups:**
- Does `ngOnDestroy` run when the user closes the browser tab? (no; the page is gone, not destroyed by Angular)
- Can a service have `ngOnDestroy`? (yes, when its injector is destroyed)

**Avoid saying:** "Angular unsubscribes everything automatically." Only the `async` pipe and `takeUntilDestroyed` do that for you.

### Q7. What are `afterNextRender` and `afterEveryRender`?

**Say this first:** They run code after Angular has updated the DOM. `afterNextRender` runs once, after the next render. `afterEveryRender` runs after every render. They run only in the browser, so they are safe for server-side rendering.

<details>
<summary>Deeper answer</summary>

Use them for DOM work, such as measuring an element, focusing an input, or starting a third-party chart. Before these existed, people used `ngAfterViewInit`, which also runs on the server during SSR. Code like `window.innerWidth` there would crash on the server. Call them in an injection context, like the constructor. In Angular 17 to 19 the every-render version was named `afterRender`.

</details>

**Follow-ups:**
- Why does `window` fail during server-side rendering?

**Avoid saying:** "They are the same as `ngAfterViewInit`." They run only in the browser and are not tied to one component's view.

### Q8. What is `ngDoCheck`, and should I use it?

**Say this first:** `ngDoCheck` runs on every change detection run. You can use it to detect changes Angular does not see, such as a mutated array. Use it rarely, because heavy code there slows the whole app.

<details>
<summary>Deeper answer</summary>

In old code, `ngDoCheck` worked with `KeyValueDiffers` or `IterableDiffers` to find changes inside objects and arrays. Today, immutable updates and signals solve the same problem better. Keep the code inside `ngDoCheck` very small, because it can run many times per second.

</details>

**Follow-ups:**
- What is the difference between `ngDoCheck` and `ngOnChanges`?

**Avoid saying:** "`ngDoCheck` runs only when inputs change." That is `ngOnChanges`.

## Mistakes in real projects

1. **API calls in the constructor.** Inputs are not ready, and tests are harder. Fix: load in `ngOnInit`, or with signals and `toSignal`.
2. **Reading `@ViewChild` in `ngOnInit`.** It is `undefined`. Fix: use `ngAfterViewInit` or `static: true`.
3. **No cleanup for long subscriptions.** Each visit adds one more subscription, and the page gets slow. Fix: `takeUntilDestroyed()`, the `async` pipe, or `ngOnDestroy`.
4. **Changing bound data in `ngAfterViewInit`.** This causes `ExpressionChangedAfterItHasBeenCheckedError`. Fix: set it earlier or compute it.
5. **Heavy code in `ngDoCheck` or `ngAfterViewChecked`.** It runs many times. Fix: move it to an event, a `computed`, or `afterNextRender`.

## Compare with

| | constructor | ngOnInit | ngAfterViewInit | afterNextRender |
| --- | --- | --- | --- | --- |
| Runs | Once, at creation | Once, after first inputs | Once, after the view is ready | Once, after the next DOM update |
| Inputs ready | No | Yes | Yes | Yes |
| View queries ready | No | Only with `static: true` | Yes | Yes |
| Runs on the server (SSR) | Yes | Yes | Yes | No |
| Use for | `inject()`, `effect()` | Load data, setup | Read view children | DOM measure, focus, third-party libraries |

## Where I used this

- Where does your project load data: the constructor or `ngOnInit`? Did that ever cause a bug?
- Did you ever see `ExpressionChangedAfterItHasBeenCheckedError`? What caused it, and how did you fix it?
- How does your team clean up subscriptions: `destroy$`, `takeUntilDestroyed`, or the `async` pipe?
- Did you use a chart or map library? Which hook did you start it in?

## Remember this

- Order: changes, init, do-check, content init and checked, view init and checked, destroy.
- Constructor: inject only. `ngOnInit`: load data. `ngAfterViewInit`: view children are ready.
- `ngOnChanges` runs only for a new input reference.
- Clean up with `takeUntilDestroyed()`, `DestroyRef`, the `async` pipe, or `ngOnDestroy`.
- `afterNextRender` is for DOM work. It runs only in the browser.
