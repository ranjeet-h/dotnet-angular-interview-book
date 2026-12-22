# Signals vs RxJS

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

Your team starts a new Angular feature. One developer stores the cart in a `BehaviorSubject`. Another stores it in a `signal`. A third mixes both and calls `subscribe` inside an `effect`. Now nobody knows which one is the source of truth.

Interviewers ask "signals or RxJS?" to see if you know what each tool is for. The honest answer is not "signals replace RxJS". Each one solves a different problem, and good apps use both.

## The idea in plain words

Think of a railway station.

- A **signal** is the departure board. It always shows the current value. You can look at it at any time and get an answer at once.
- An **RxJS observable** is the station announcement system. It tells you about events as they happen over time: "train arriving", "train delayed", "train cancelled". If you were not listening, you missed it.

A **signal** is a value holder that tells Angular when its value changes. It always has a current value, and you read it by calling it like a function.

An **observable** is a stream of values that arrive over time. RxJS gives you operators to filter, combine, delay and cancel those values.

## How it works

1. **A signal holds state.** You create it with `signal(0)`. You read it with `count()`. You change it with `set` or `update`. Reading is synchronous, which means you get the value right away.
2. **`computed` derives state.** A `computed` signal works out its value from other signals. It is lazy, which means it recalculates only when someone reads it after a change.
3. **Signals are glitch-free.** A glitch is a moment when a derived value shows a mix of old and new data. Signals never show this, because `computed` recalculates from the latest values when read.
4. **An observable pushes events.** Nothing happens until you `subscribe`. Then values arrive one by one, maybe with errors, and maybe a "complete" at the end.
5. **RxJS operators handle time.** `debounceTime` waits for a pause. `switchMap` cancels an old HTTP call. `retry` tries again. Signals have no built-in tools for time.
6. **Interop functions connect the two.** `toSignal` turns an observable into a signal. `toObservable` turns a signal into an observable. Both live in `@angular/core/rxjs-interop`.

Here is the glitch, shown with RxJS 7.8. We ran this code:

```javascript
const a = new BehaviorSubject(1);
const b = a.pipe(map(x => x * 2));
const c = a.pipe(map(x => x * 3));
combineLatest([b, c]).subscribe(v => console.log(v));
a.next(2);
// Prints: [2,3]  then [4,3]  then [4,6]
// [4,3] is a glitch: new b with old c.
```

The same shape with signals never shows `[4,3]`. A `computed` that reads `b()` and `c()` gives `[4,6]` straight after `a.set(2)`.

```mermaid
flowchart LR
    E[Events over time: clicks, typing, HTTP, WebSocket] --> R[RxJS operators: debounce, switchMap, retry]
    R -->|toSignal| S[Signal: current state]
    S --> C[computed: derived state]
    C --> T[Template reads the value]
    S -->|toObservable| R
```

## Code you would write at work

**State in a service with signals.** This is the modern replacement for a `BehaviorSubject` store:

```typescript
// cart.store.ts (Angular 17+, signal and computed are stable)
@Injectable({ providedIn: 'root' })
export class CartStore {
  private readonly _items = signal<CartItem[]>([]);
  readonly items = this._items.asReadonly();            // components cannot call set()

  readonly total = computed(() =>
    this._items().reduce((sum, i) => sum + i.price * i.qty, 0)); // recalculates only when items change

  add(item: CartItem) {
    this._items.update(list => [...list, item]);       // new array, so the change is detected
  }
}
```

**The same store in the older RxJS style.** You will see this in Angular 2 to 15 code:

```typescript
@Injectable({ providedIn: 'root' })
export class CartStore {
  private readonly _items = new BehaviorSubject<CartItem[]>([]);
  readonly items$ = this._items.asObservable();
  readonly total$ = this.items$.pipe(
    map(list => list.reduce((sum, i) => sum + i.price * i.qty, 0)));

  add(item: CartItem) {
    this._items.next([...this._items.value, item]);
  }
}
```

**RxJS for the events, a signal for the result.** Search needs debounce and cancel, so RxJS does that part:

```typescript
// product-search.component.ts (Angular 17+; toSignal is stable from Angular 20)
export class ProductSearchComponent {
  private http = inject(HttpClient);
  query = signal('');

  results = toSignal(
    toObservable(this.query).pipe(
      debounceTime(300),                 // wait until the user stops typing
      distinctUntilChanged(),
      switchMap(q => this.http.get<Product[]>('/api/products', { params: { q } }))
    ),
    { initialValue: [] as Product[] }    // the signal needs a value before the first response
  );
}
```

`toSignal` subscribes for you. It unsubscribes when the component is destroyed, so you write no cleanup code.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | No signals and no RxJS. `$scope` values with `$watch`, and promises from `$http`. | "AngularJS used watchers and promises. Angular brought RxJS, and later signals." |
| Angular 2 to 15 | RxJS everywhere. `HttpClient`, router events and form `valueChanges` return observables. Shared state lives in a `BehaviorSubject`. The `async` pipe shows values in the template. | "We used services with BehaviorSubject and the async pipe." |
| Angular 16 | `signal`, `computed`, `effect` and the interop functions `toSignal`, `toObservable` and `takeUntilDestroyed` arrive as developer preview. | "Signals and the RxJS bridge came together in 16." |
| Angular 17 to 19 | `signal` and `computed` are stable from 17. Signal inputs and queries follow. `resource` and `rxResource` arrive as experimental in 19. | "We moved local state to signals and kept RxJS for HTTP and events." |
| Angular 20 | `effect` and `toSignal` are stable. Zoneless change detection is stable from 20.2. | "The interop is production-ready, so mixing both is the normal way." |
| Angular 21 and later | New apps are zoneless, so the screen updates from signals, events and the `async` pipe. `HttpClient` still returns observables. Check the official release notes for later changes. | "Signals are the main way to hold state. RxJS is still the tool for streams." |

## Interview questions

### Q1. What is the difference between a signal and an observable?

**Say this first:** A signal always has a current value, and I read it at once by calling it. An observable is a stream of values over time, and I must subscribe to get them. Signals are for state. Observables are for events and async work.

<details>
<summary>Deeper answer</summary>

Point out these differences:

- **Current value.** A signal always has one. A plain observable may have none until something is emitted.
- **Reading.** `count()` is synchronous. An observable needs `subscribe` or the `async` pipe.
- **Cleanup.** A signal needs no unsubscribe. An observable subscription can leak if you forget to end it.
- **Errors and completion.** Observables have an error channel and a "complete" event. Signals have neither.
- **Time.** RxJS has operators for time, like `debounceTime` and `switchMap`. Signals have none.

</details>

**Follow-ups:**
- Is a signal like a `BehaviorSubject`?
- Do signals replace RxJS?

**Avoid saying:** "A signal is just a new name for an observable." They have different shapes and different jobs.

### Q2. Do signals replace RxJS?

**Say this first:** No. Signals replace RxJS for simple state, like a `BehaviorSubject` holding a cart or a selected id. RxJS is still the right tool for event streams, debounce, cancel, retry and WebSockets. `HttpClient` and the router still use observables.

<details>
<summary>Deeper answer</summary>

A good rule is "RxJS at the edges, signals in the middle". Events come in as observables: typing, HTTP responses, WebSocket messages. You shape them with RxJS operators. Then you turn the final result into a signal with `toSignal`. The template and the `computed` values read signals.

For simple loading of data by id, `resource` and `httpResource` can remove some RxJS code. Check the docs for your version to see if they are stable.

</details>

**Follow-ups:**
- Where would you still use RxJS in a new app?
- What is `rxResource`?

**Avoid saying:** "We removed RxJS from the project." HttpClient and the router depend on it.

### Q3. When would you choose a signal, and when an observable?

**Say this first:** I choose a signal for "the value now", like form state, a selected tab or a cart total. I choose an observable for "what happens over time", like typing with debounce, polling, or server messages.

<details>
<summary>Deeper answer</summary>

| Need | Use |
| --- | --- |
| Local component state | `signal` |
| Value derived from other state | `computed` |
| Shared state in a service | `signal` with `asReadonly()` |
| Search with debounce and cancel | RxJS, then `toSignal` |
| Polling every 30 seconds | RxJS `timer` with `switchMap` |
| WebSocket or SignalR messages | Observable |
| Combine several HTTP calls | RxJS `forkJoin` |

</details>

**Follow-ups:**
- How would you poll an API every 30 seconds?
- How would you show a SignalR message stream?

**Avoid saying:** "Always use signals because they are newer." Newer does not mean right for every job.

### Q4. How do toSignal and toObservable work?

**Say this first:** `toSignal` subscribes to an observable and keeps its latest value in a signal. It unsubscribes when the component or service is destroyed. `toObservable` watches a signal with an effect and emits its value as an observable.

<details>
<summary>Deeper answer</summary>

Key details for `toSignal`:

- Call it in an **injection context**, which means a constructor, a field initializer, or code that has an `Injector`.
- Without `initialValue`, the type is `T | undefined`, because there is no value before the first emit.
- Use `{ requireSync: true }` for a `BehaviorSubject`, which emits at once. Then the type is `T`.
- If the observable errors, reading the signal throws that error.

Key details for `toObservable`:

- It emits after the signal settles, not at the moment you call `set`.
- If you call `set(1)`, `set(2)`, `set(3)` in one go, it emits only `3`.

</details>

**Follow-ups:**
- What is an injection context?
- What happens if you call `toSignal` inside a click handler?

**Avoid saying:** "`toObservable` emits every value you set." It emits only the settled value.

### Q5. What is the glitch problem, and do signals have it?

**Say this first:** A glitch is when a derived value briefly shows a mix of old and new data. With RxJS `combineLatest`, two streams from the same source can emit one at a time. So you see one wrong value in between. Signals do not glitch, because `computed` recalculates from the latest values when it is read.

<details>
<summary>Deeper answer</summary>

Use the example from this page. Source `a` changes from 1 to 2. `b` is `a * 2` and `c` is `a * 3`. `combineLatest([b, c])` prints `[4,3]` before `[4,6]`. The `[4,3]` value never really existed.

With signals, `computed(() => [b(), c()])` gives `[4,6]` on the next read. Signals mark things as dirty first, then recalculate only when read. This is called **push-pull**: the change is pushed as a "dirty" mark, and the value is pulled on read.

</details>

**Follow-ups:**
- How would you avoid the glitch in RxJS?
- Why does a lazy `computed` help performance?

**Avoid saying:** "Signals are faster than RxJS." Speed depends on use. The real gain is fewer checks and no glitches.

### Q6. Should you subscribe to an observable inside an effect, or set a signal inside subscribe?

**Say this first:** I avoid both. Subscribing inside an effect creates a new subscription on every run, which leaks. Setting a signal inside `subscribe` works, but `toSignal` is cleaner and cleans up by itself.

<details>
<summary>Deeper answer</summary>

Bad:

```typescript
effect(() => {
  const id = this.userId();
  this.http.get<User>(`/api/users/${id}`)
    .subscribe(u => this.user.set(u)); // old calls are never cancelled
});
```

Better:

```typescript
user = toSignal(
  toObservable(this.userId).pipe(
    switchMap(id => this.http.get<User>(`/api/users/${id}`)) // old call is cancelled
  )
);
```

Or use `rxResource` or `httpResource`, if your version has them.

</details>

**Follow-ups:**
- What are effects for, then? (logging, saving to local storage, talking to non-Angular code)
- What is `takeUntilDestroyed`?

**Avoid saying:** "Effects are the place to load data." Effects are for side effects, not for building state.

### Q7. How do signals change the way change detection works?

**Say this first:** When a template reads a signal, Angular knows that component depends on it. When the signal changes, Angular marks only that component for a check. So with OnPush or zoneless, Angular checks less of the tree.

<details>
<summary>Deeper answer</summary>

With zone.js, Angular checks the app after every browser event, timer or HTTP response. It does not know what changed. With signals, the template becomes a consumer of the signal. A change marks that view as dirty. In a zoneless app, signals, template events and the `async` pipe are the main things that start a check. See [Change detection: zone.js, zoneless, Default (Eager) and OnPush](change-detection-zone-js-zoneless-onpush.md).

</details>

**Follow-ups:**
- Does the `async` pipe work in a zoneless app? (yes, it calls `markForCheck`)
- What breaks when you remove zone.js?

**Avoid saying:** "Signals do not use change detection." They still use it. They only tell Angular where to look.

## Mistakes in real projects

1. **A subscription inside an `effect`.** Each run adds a new subscription and old calls keep running. Fix: use `toSignal` with `switchMap`, or a resource.
2. **Mutating a signal's array in place.** `this.items().push(x)` does not notify anyone, because the array reference did not change. Fix: `update(list => [...list, x])`.
3. **Calling `toSignal` in a click handler.** It throws, because there is no injection context, and each call creates a new subscription. Fix: create it once as a field.
4. **Converting everything both ways.** Signal to observable to signal again for simple state adds noise. Fix: keep simple state as signals and use RxJS only where time matters.
5. **Using `combineLatest` for derived state.** It can glitch and needs cleanup. Fix: use `computed` when all inputs are signals.

## Compare with

| | signal | BehaviorSubject | Observable (HTTP, events) |
| --- | --- | --- | --- |
| Has a current value | Yes, always | Yes, `.value` | No |
| How you read it | `count()` | `subscribe` or `.value` | `subscribe` or `async` pipe |
| Needs unsubscribe | No | Yes | Yes, for long streams |
| Time operators | No | Yes, through `pipe` | Yes |
| Glitch-free derived values | Yes, with `computed` | No | No |
| Best for | State | Older state stores | Events and async work |

## Where I used this

- Did you replace a `BehaviorSubject` store with signals? What became simpler?
- Which features still needed RxJS, like search, polling or SignalR messages?
- Did you use `toSignal` in a component? Did you need `initialValue`?
- Did you ever fix a memory leak from a missing unsubscribe?

## Remember this

- Signal = the value now. Observable = events over time.
- Signals for state and `computed`. RxJS for debounce, cancel, retry and streams.
- Bridge them with `toSignal` and `toObservable` from `@angular/core/rxjs-interop`.
- Never subscribe inside an `effect`. Never push into a signal's array in place.
- Signals do not replace RxJS. `HttpClient` and the router still use observables.
