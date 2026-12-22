# Unsubscribing and memory leaks in Angular

> Type: A · Level: Mid · Asked in: frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A support agent keeps the app open all day. They open and close the order details page 200 times. By evening the tab uses 1.5 GB of memory, and every click is slow. The console shows the same log line 200 times for one event.

The cause: the details page subscribed to a timer and a service stream, and never unsubscribed. Each closed page stayed alive in memory, still listening. This is the most common performance bug in long-running Angular apps, and interviewers ask about it in almost every round.

## The idea in plain words

Think of a newspaper subscription. You move to a new flat, but you forget to cancel the paper. The vendor keeps delivering to the old flat. The papers pile up at a door nobody opens.

A **subscription** is that standing order. When a component is destroyed but its subscription is still active, the source keeps calling the component's code. The component cannot be removed from memory. This is a **memory leak**: memory that is held but no longer useful.

**Unsubscribing** means telling the source to stop sending. Then the browser's **garbage collector** can free the component. The garbage collector is the part of the JavaScript engine that frees memory nobody uses.

## How it works

1. When you call `subscribe`, the source stores a reference to your callback. Your callback uses `this`, so the source now holds your component.
2. When Angular destroys the component, it removes it from the DOM. But if the source still holds the callback, the component object stays in memory.
3. Whether this leaks depends on how long the source lives:
   - **The source completes by itself.** `HttpClient` calls, `of`, `timer(1000)`. After complete, RxJS removes the subscriber. No leak.
   - **The source dies with the component.** For example, a `FormControl` created inside the component. Both are freed together. No leak, in most cases.
   - **The source lives longer than the component.** `interval`, a root service's `BehaviorSubject`, `fromEvent(window, ...)`, WebSocket streams, NgRx store selectors. These leak if you do not unsubscribe.
4. When you unsubscribe, RxJS removes your callback and runs the source's cleanup, like `clearInterval` or `removeEventListener`.

```mermaid
flowchart LR
    S[Root service subject - lives forever] -->|holds callback| C1[Destroyed component 1]
    S -->|holds callback| C2[Destroyed component 2]
    S -->|holds callback| C3[Live component]
```

Even an HTTP call can cause a bug. If the user leaves the page before the response comes, the callback still runs on a destroyed component. Unsubscribing on destroy also cancels the request.

## Code you would write at work

**Best: let Angular subscribe for you.** The `async` pipe and `toSignal` unsubscribe when the component is destroyed:

```typescript
// Angular 16+: toSignal subscribes now and unsubscribes on destroy
@Component({ selector: 'app-live-price', template: `<p>{{ price() }}</p>` })
export class LivePriceComponent {
  price = toSignal(inject(PriceService).price$, { initialValue: 0 });
}
```

**When you must subscribe in code, use `takeUntilDestroyed()`** (Angular 16 and later):

```typescript
export class DashboardComponent {
  private refresh = inject(RefreshService);

  constructor() {
    this.refresh.tick$.pipe(
      switchMap(() => this.api.loadStats()),
      takeUntilDestroyed(),                 // last in the pipe; works here because we are in the constructor
    ).subscribe(stats => this.stats.set(stats));
  }
}
```

Outside the constructor, `takeUntilDestroyed` needs a `DestroyRef`. Inject it once with `private destroyRef = inject(DestroyRef)`. Then pass it in: `takeUntilDestroyed(this.destroyRef)`.

**The classic way, for Angular 2 to 15:** a `destroy$` subject with `takeUntil`:

```typescript
export class OrderDetailsComponent implements OnInit, OnDestroy {
  private destroy$ = new Subject<void>();

  ngOnInit() {
    interval(5000).pipe(
      switchMap(() => this.api.getStatus(this.orderId)),
      takeUntil(this.destroy$),            // always the last operator
    ).subscribe(s => (this.status = s));
  }

  ngOnDestroy() {
    this.destroy$.next();                  // tells every takeUntil to stop
    this.destroy$.complete();
  }
}
```

**Cleaning up things that are not observables**, with `DestroyRef.onDestroy`:

```typescript
constructor() {
  const id = setInterval(() => this.clock.set(new Date()), 1000);
  inject(DestroyRef).onDestroy(() => clearInterval(id));   // timers and listeners leak too
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | `$scope.$on('$destroy', fn)` for cleanup. `$watch` and `$on` return a function that removes them. Call `$interval.cancel` and `$timeout.cancel`. | "In AngularJS we called the deregister function in `$destroy`." |
| Angular 2 to 15 | `ngOnDestroy` with `unsubscribe()`, a `Subscription` you `add` to, or a `destroy$` subject with `takeUntil`. The `async` pipe unsubscribes for you. | "We used `takeUntil(this.destroy$)` as the last operator, and the async pipe where we could." |
| Angular 16 | `DestroyRef` and `takeUntilDestroyed()` arrive in `@angular/core/rxjs-interop` (developer preview at first). `toSignal` arrives too. | "takeUntilDestroyed removed the destroy$ boilerplate." |
| Angular 17 to 19 | Same tools. Signals and `toSignal` mean fewer manual subscriptions. | "Most template data comes through `toSignal`, so we rarely subscribe by hand." |
| Angular 20 and later | `toSignal` is stable. Check the docs for your version for the status of `takeUntilDestroyed`. | "My default is: async pipe or `toSignal` first, `takeUntilDestroyed` second." |

## Interview questions

### Q1. Why do we need to unsubscribe in Angular?

**Say this first:** Because a subscription keeps the callback, and so the component, alive. If the source lives longer than the component, like a service subject or an `interval`, the destroyed component stays in memory and keeps running code. That is a memory leak and can cause bugs.

<details>
<summary>Deeper answer</summary>

Two kinds of harm come from a missing unsubscribe:

1. **Memory.** Each destroyed component stays in memory. Open and close a page 100 times and you have 100 copies.
2. **Behaviour.** The old callbacks still run. You see duplicate API calls, duplicate toasts, or errors from code that touches a destroyed view.

The rule depends on the source. A source that completes by itself, like an HTTP call, cleans up after complete. A source that lives as long as the component, like its own form, is freed with it. A source that lives longer must be unsubscribed.

</details>

**Follow-ups:**
- Which sources do not need an unsubscribe?
- How would you prove a leak in the browser?

**Avoid saying:** "You must unsubscribe from everything, or Angular crashes." Some sources complete by themselves. Be precise about why.

### Q2. Do you need to unsubscribe from `HttpClient` calls?

**Say this first:** Usually not for memory. An HTTP observable emits once and completes, and RxJS then removes the subscriber. But if the user leaves before the response comes, the callback still runs on a destroyed component. So I still use `takeUntilDestroyed`, the `async` pipe or `toSignal`, which also cancels the request.

<details>
<summary>Deeper answer</summary>

A completed observable closes its subscription. So the long-term leak does not happen. The short-term problem does. A slow report call returns after the user went to another page. The callback sets state, shows a toast or navigates, on a page the user left.

Unsubscribing early tells `HttpClient` to abort the request. The browser shows it as cancelled in the Network tab. The server may still finish the work, so this matters for reads more than writes.

</details>

**Follow-ups:**
- What happens on the server when the browser cancels a request? (ASP.NET Core sets `HttpContext.RequestAborted`. Pass that `CancellationToken` to EF Core so the query stops.)
- Does `switchMap` cancel HTTP calls? (Yes, it unsubscribes from the old one.)

**Avoid saying:** "HTTP calls always leak if you do not unsubscribe." They complete. The risk is the callback running late.

### Q3. What are the ways to unsubscribe in Angular?

**Say this first:** First, avoid manual subscriptions: use the `async` pipe or `toSignal`. When I must subscribe, I use `takeUntilDestroyed()` in Angular 16 and later. In older code I use a `destroy$` subject with `takeUntil`, or call `unsubscribe()` in `ngOnDestroy`.

<details>
<summary>Deeper answer</summary>

All the ways, from best to most manual:

1. **`async` pipe** in the template. It unsubscribes when the view is destroyed.
2. **`toSignal(obs$)`** (Angular 16+). It unsubscribes when its injection context is destroyed.
3. **`takeUntilDestroyed()`** (Angular 16+). Put it last in the pipe. In the constructor it finds the `DestroyRef` itself. Elsewhere, pass one in.
4. **`takeUntil(this.destroy$)`** plus `destroy$.next()` and `complete()` in `ngOnDestroy`.
5. **A `Subscription` holder:** `this.subs.add(obs.subscribe(...))`, then `this.subs.unsubscribe()` in `ngOnDestroy`.
6. **`take(1)` or `first()`** when you only need one value.

</details>

**Follow-ups:**
- Which do you prefer, and why?
- What is `DestroyRef`?

**Avoid saying:** "Only `ngOnDestroy` with `unsubscribe()` is correct." Newer tools are safer because you cannot forget them.

### Q4. Why must `takeUntil` be the last operator in the pipe?

**Say this first:** Because `takeUntil` only stops what comes before it. If a `switchMap` comes after it, the inner observable keeps running after destroy. So it leaks even though you wrote `takeUntil`.

<details>
<summary>Deeper answer</summary>

We ran this with RxJS 7.8. Two pipes used the same `destroy$`, each with a `switchMap` to an `interval`:

- `takeUntil(destroy$)` **before** `switchMap`: after `destroy$` emitted, the inner `interval` was never cleaned up. Its `finalize` never ran.
- `takeUntil(destroy$)` **after** `switchMap`: the inner `interval` was cleaned up at once. Its `finalize` ran.

The reason: `takeUntil` completes the stream at its own position. A completed outer stream does not stop an inner observable that `switchMap` already started. The same rule applies to `takeUntilDestroyed()`. There is an ESLint rule for this: `rxjs/no-unsafe-takeuntil` in the `eslint-plugin-rxjs` package.

</details>

**Follow-ups:**
- Are there operators that may come after `takeUntil`? (Ones that do not start new subscriptions are safer, but the simplest rule is "last".)
- How would you catch this in code review?

**Avoid saying:** "The position of `takeUntil` does not matter." It is a classic leak.

### Q5. How does `takeUntilDestroyed` work, and where can you use it?

**Say this first:** It is an operator from `@angular/core/rxjs-interop`, added in Angular 16. It completes the stream when the component, directive or service is destroyed. Without arguments, it must run in an injection context, such as the constructor or a field initialiser. Elsewhere, pass it a `DestroyRef`.

<details>
<summary>Deeper answer</summary>

Inside, it calls `inject(DestroyRef)` and registers `onDestroy`. When Angular destroys the owner, it completes the stream.

If you call it in `ngOnInit` without an argument, Angular throws an error, because `inject` does not work there. Fix:

```typescript
private destroyRef = inject(DestroyRef);

ngOnInit() {
  this.store.user$.pipe(takeUntilDestroyed(this.destroyRef)).subscribe(u => this.user = u);
}
```

In a root service, `DestroyRef` is tied to the application. So it fires only when the app is destroyed.

</details>

**Follow-ups:**
- What is an injection context?
- What else can `DestroyRef.onDestroy` clean up? (Timers, `IntersectionObserver`, third-party chart objects.)

**Avoid saying:** "`takeUntilDestroyed` works anywhere with no arguments." It needs an injection context or a `DestroyRef`.

### Q6. How do you find a memory leak in an Angular app?

**Say this first:** I use Chrome DevTools. In the Memory tab I take a heap snapshot, open and close the page several times, and take another. If the component count grows, or I see detached DOM nodes, something still holds it. Then I search the code for subscribe calls with no cleanup.

<details>
<summary>Deeper answer</summary>

Steps that work in practice:

1. Open the page once to warm up. Go back. Take heap snapshot 1.
2. Open and close the page 5 to 10 times. Click the bin icon to force garbage collection. Take snapshot 2.
3. Compare the two. Filter by your component class name, like `OrderDetailsComponent`. If the count grew by 5 to 10, they leak.
4. Click one object and read **Retainers**. It shows the chain that holds it, often a `Subscriber` from a service subject or an `interval`.
5. Also search for "Detached" in the snapshot. Detached DOM nodes are removed from the page but still in memory.

In code review, look for `.subscribe(` with no `takeUntilDestroyed`, `takeUntil` or `async` pipe. Look for `addEventListener` and `setInterval` with no cleanup.

</details>

**Follow-ups:**
- What is a detached DOM node?
- How do you find leaks in the .NET API too? (See [Memory leaks in .NET](../02-dotnet-runtime/memory-leaks-in-dotnet-and-how-to-find-them.md).)

**Avoid saying:** "I restart the app." That hides the leak; it does not find it.

### Q7. Do you need to unsubscribe from `ActivatedRoute` observables, form `valueChanges` or `@Output`?

**Say this first:** For `ActivatedRoute` params, the router cleans them up when the component is destroyed. For a form the component owns, the form and the subscription are freed together. Template output bindings are cleaned by Angular. I still add `takeUntilDestroyed`, because it costs nothing and protects against changes later.

<details>
<summary>Deeper answer</summary>

The rule is "who lives longer". The Angular docs have said the router manages its own observables and cleans them up on destroy. A `FormControl` created inside the component dies with it.

But a form passed in from a parent, or a form in a root service, lives longer. Then a subscription to its `valueChanges` keeps the child alive. A short, uniform rule in the team, "every manual subscribe has `takeUntilDestroyed`", is easier than checking each case.

</details>

**Follow-ups:**
- When does a form `valueChanges` subscription leak?
- What about `router.events`? (The router lives for the whole app, so unsubscribe.)

**Avoid saying:** "You never need to unsubscribe from Angular's own observables." `router.events` and shared forms still need it.

### Q8. Is it a problem to call `subscribe` inside another `subscribe`?

**Say this first:** Yes. The inner subscription is not cleaned up when the outer one ends, and you lose cancellation. It is easy to leak and hard to read. Use a flattening operator like `switchMap` instead, with one subscription at the end.

<details>
<summary>Deeper answer</summary>

```typescript
// Bad: a new inner subscription on every route change, none of them cleaned up
this.route.paramMap.subscribe(p => {
  this.api.getOrder(p.get('id')!).subscribe(o => (this.order = o));
});

// Good: one subscription; switchMap cancels the old call
this.route.paramMap.pipe(
  switchMap(p => this.api.getOrder(p.get('id')!)),
  takeUntilDestroyed(),
).subscribe(o => (this.order = o));
```

</details>

**Follow-ups:**
- Which flattening operator would you choose here, and why?
- How would you write this with `toSignal`?

**Avoid saying:** "Nested subscribe is fine if each one unsubscribes." It is still hard to manage and loses `switchMap`'s cancel.

## Mistakes in real projects

1. **`takeUntil` before `switchMap`.** The inner stream keeps running. Fix: put `takeUntil` or `takeUntilDestroyed` last.
2. **`destroy$.next()` without `complete()`, or forgetting `ngOnDestroy` itself.** Some streams are not stopped. Fix: use `takeUntilDestroyed()`, which cannot be forgotten.
3. **Subscribing to a root service subject in a component with no cleanup.** Each visit adds a listener. Fix: `toSignal`, the `async` pipe or `takeUntilDestroyed`.
4. **`setInterval`, `addEventListener` or a chart library object with no cleanup.** These leak without RxJS. Fix: clean them up in `DestroyRef.onDestroy` or `ngOnDestroy`.
5. **`shareReplay(1)` on a never-ending source with `refCount: false`.** The source runs forever. Fix: `shareReplay({ bufferSize: 1, refCount: true })`.

## Compare with

| Way | Angular version | Unsubscribes by itself | Notes |
| --- | --- | --- | --- |
| `async` pipe | All | Yes | Best for templates |
| `toSignal` | 16+ | Yes | Best for template state in new code |
| `takeUntilDestroyed()` | 16+ | Yes | Needs an injection context or `DestroyRef` |
| `takeUntil(destroy$)` | All | No, you emit `destroy$` | Must be last in the pipe |
| `Subscription.unsubscribe()` | All | No | Easy to forget |
| `take(1)` / `first()` | All | Yes, after one value | Only for one-value needs |

## Where I used this

- Did you ever find a memory leak in a long-running screen? How did you find it, and what was holding it?
- Does your team have a rule for manual subscriptions? Which tool does it use?
- Did you move `destroy$` code to `takeUntilDestroyed` during an Angular upgrade?
- Did you have duplicate API calls or toasts that came from a missing unsubscribe?

## Remember this

- A leak happens when the source lives longer than the component.
- First choice: `async` pipe or `toSignal`. Second: `takeUntilDestroyed()`.
- `takeUntil` and `takeUntilDestroyed` go last in the pipe.
- HTTP calls complete by themselves, but cleanup still cancels late callbacks.
- Find leaks with Chrome heap snapshots: open and close the page, then compare.
