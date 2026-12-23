# Subjects: Subject, BehaviorSubject, ReplaySubject and AsyncSubject

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A header shows the logged-in user's name. The login page sets the user in a service. But the header was created before login, and later a new page also needs the name. With a plain `Subject`, the new page shows nothing, because it subscribed after the value was sent.

Another app shares a cart count between components. Any component can call `next()` on the service's subject, and nobody knows who changed it. Both problems come from picking the wrong subject, or exposing it the wrong way.

## The idea in plain words

Think of a WhatsApp group.

- A **Subject** is a normal group. You see only messages sent after you join.
- A **BehaviorSubject** is a group with a pinned message. When you join, you see the latest pinned message first, then new ones. It always has a current value.
- A **ReplaySubject** is a group that shows you the last few messages when you join, for example the last 5.
- An **AsyncSubject** is a group where only the final message counts. You get it when the admin closes the group.

A **Subject** is an object that is both an observable and an observer. You can subscribe to it, and you can push values into it with `next()`. All subscribers share the same values, so a subject is **hot** and **multicast** (one value goes to many listeners).

## How it works

1. You create a subject: `const s = new Subject<number>()`.
2. Subscribers call `s.subscribe(...)`. The subject keeps a list of them.
3. You call `s.next(1)`. The subject sends `1` to every subscriber in the list, at once and in order.
4. You call `s.complete()` or `s.error(e)`. Every subscriber is told. After that, `next()` does nothing.
5. Each subject type differs only in what a **late** subscriber receives.

We ran these with RxJS 7.8. The table shows the real results:

| Code | A late subscriber gets |
| --- | --- |
| `Subject`: `next(1)`, then B subscribes, then `next(2)` | Only `2` |
| `BehaviorSubject(0)`: `next(1)`, then B subscribes, then `next(2)` | `1`, then `2` |
| `ReplaySubject(2)`: `next(1)`, `next(2)`, `next(3)`, then B subscribes | `2` and `3` |
| `AsyncSubject`: `next(1)`, `next(2)`, `complete()`, then B subscribes | `2`, then complete |

After `complete()`, the types differ again:

| Subject type | Late subscriber after `complete()` |
| --- | --- |
| `Subject` | Only the complete signal |
| `BehaviorSubject` | Only the complete signal, not the last value |
| `ReplaySubject` | The buffered values, then complete |
| `AsyncSubject` | The last value, then complete |

```mermaid
flowchart LR
    S[Your code calls next] --> Subj[Subject]
    Subj --> A[Subscriber A]
    Subj --> B[Subscriber B]
    Subj --> C[Subscriber C]
```

## Code you would write at work

**State in a service, before signals.** Keep the subject private and expose only an observable:

```typescript
// Angular 2+ with RxJS 6 or 7
@Injectable({ providedIn: 'root' })
export class CartService {
  private readonly items = new BehaviorSubject<CartItem[]>([]);  // private: only this service writes
  readonly items$ = this.items.asObservable();                   // read-only view for components
  readonly count$ = this.items$.pipe(map(list => list.length));

  add(item: CartItem) {
    this.items.next([...this.items.value, item]);   // new array, so OnPush components update
  }
}
```

**The same state with signals** (Angular 17 and later):

```typescript
@Injectable({ providedIn: 'root' })
export class CartStore {
  private readonly _items = signal<CartItem[]>([]);
  readonly items = this._items.asReadonly();
  readonly count = computed(() => this._items().length);

  add(item: CartItem) { this._items.update(list => [...list, item]); }
}
```

**A Subject for events, not state.** A click stream into `exhaustMap`:

```typescript
private save$ = new Subject<void>();          // an event has no "current value", so a plain Subject fits

constructor() {
  this.save$.pipe(
    exhaustMap(() => this.http.post('/api/orders', this.form.getRawValue()).pipe( // ignore double clicks
      catchError(() => EMPTY),   // catch inside, or one failed save ends the whole stream
    )),
    takeUntilDestroyed(),                                                     // Angular 16+
  ).subscribe();
}

onSave() { this.save$.next(); }
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | No subjects. Components share data with services and `$rootScope.$broadcast` / `$on` events. | "We used `$broadcast` for events. In Angular, a Subject in a service does this job." |
| Angular 2 to 15, RxJS 5 and 6 | `BehaviorSubject` in a service is the standard way to share state. `EventEmitter` extends `Subject`. | "Our services held a private BehaviorSubject and exposed `asObservable()`." |
| RxJS 7 (Angular 13+ default) | Same four types. `next()` needs a value unless the type is `void`. `multicast` and `publish` operators are deprecated; use `share` or `connectable`. | "Subjects did not change much. The old multicast operators were replaced by `share`." |
| Angular 16 and later | Signals arrive. A signal in a service can replace a `BehaviorSubject` for state. `toSignal` and `toObservable` connect the two. | "For state, I now use signals. I keep Subjects for event streams that need RxJS operators." |
| Angular 17.3 and later | `output()` replaces `@Output()` with `EventEmitter` in components. It is not an RxJS Subject. | "Outputs no longer need RxJS. `outputFromObservable` connects an observable to an output." |

## Interview questions

### Q1. What is a Subject, and how is it different from an Observable?

**Say this first:** A Subject is both an observable and an observer. You can subscribe to it, and you can push values into it with `next()`. A normal observable is cold and gives each subscriber its own run. A subject is hot and shares the same values with all subscribers.

<details>
<summary>Deeper answer</summary>

A plain `Observable` gets its values from the function you pass to its constructor. Outside code cannot push into it. A `Subject` has `next`, `error` and `complete` methods, so any code with a reference can push values.

Because it keeps a list of subscribers and sends each value to all of them, a subject is **multicast**. A cold observable is **unicast**: one run per subscriber.

This is also how `share` and `shareReplay` work inside. They put a subject between the source and the subscribers.

</details>

**Follow-ups:**
- What does multicast mean?
- Is `EventEmitter` a subject? (Yes. In Angular, `EventEmitter` extends `Subject`.)

**Avoid saying:** "A Subject is just an observable." The key difference is that you can push values into it.

### Q2. What is the difference between Subject, BehaviorSubject, ReplaySubject and AsyncSubject?

**Say this first:** They differ in what a late subscriber gets. Subject gives only future values. BehaviorSubject needs a start value and gives the current value at once. ReplaySubject replays the last n values. AsyncSubject gives only the last value, and only after complete.

<details>
<summary>Deeper answer</summary>

Use cases:

- **Subject:** events with no current value, like "save clicked" or "refresh now".
- **BehaviorSubject:** state that always has a value, like the current user, a filter or a cart. It also has `.value` (or `getValue()`) to read the current value without subscribing.
- **ReplaySubject:** when late subscribers need recent history, like the last 10 log lines. `new ReplaySubject(10, 60000)` keeps up to 10 values from the last 60 seconds.
- **AsyncSubject:** rare. A result that is final, like a one-time calculation. It acts like a promise.

</details>

**Follow-ups:**
- What is `ReplaySubject(1)` compared with `BehaviorSubject`? (Same replay of one value, but no start value and no `.value`.)
- Which one would you use for the logged-in user?

**Avoid saying:** "BehaviorSubject replays all old values." It keeps only the latest one.

### Q3. Why do we expose `asObservable()` instead of the subject itself?

**Say this first:** So only the service can push values. Components get a read-only observable and cannot call `next()`. This keeps all state changes in one place, which makes bugs easy to find.

<details>
<summary>Deeper answer</summary>

If a component holds the subject, it can call `next()`, `error()` or `complete()`. One careless `complete()` would stop the stream for the whole app. With `asObservable()`, components can only subscribe. The service offers methods like `add(item)` that are the only way to change state.

The signal version of the same idea is `asReadonly()`.

</details>

**Follow-ups:**
- What happens if a component calls `complete()` on a shared subject?
- How do you do the same with signals?

**Avoid saying:** "It is only for TypeScript types." It is about who is allowed to change the state.

### Q4. What happens if you call `next()` after `complete()`?

**Say this first:** Nothing. Once a subject completes or errors, it is closed, and later `next()` calls are ignored. A new subscriber gets the complete signal at once. A ReplaySubject first replays its buffer, and an AsyncSubject gives its last value.

<details>
<summary>Deeper answer</summary>

We ran this with RxJS 7.8: a `Subject` gets `next(1)`, `complete()`, then `next(2)`. A later subscriber receives only `complete`. A `BehaviorSubject(5)` that completes gives a late subscriber only `complete`, not `5`.

If a `BehaviorSubject` errors, `getValue()` throws that error. So do not complete or error a subject that holds app state. Keep it open for the whole life of the app.

</details>

**Follow-ups:**
- Can you reuse a completed subject? (No. Create a new one.)
- When should a service subject complete? (Rarely. Maybe in `ngOnDestroy` of a component-level service.)

**Avoid saying:** "A completed subject restarts on the next `next()`." It does not.

### Q5. BehaviorSubject or signal for shared state in a new Angular app?

**Say this first:** For state, I use a signal in a service in Angular 17 and later. It always has a value, `computed` gives derived values, and the template updates without `async` pipes. I keep a BehaviorSubject when the state feeds RxJS pipelines with `debounceTime` or `switchMap`, or the codebase is older.

<details>
<summary>Deeper answer</summary>

A `BehaviorSubject` and a signal both hold a current value and notify on change. Differences:

- A signal is synchronous and works with change detection directly. There is no subscription to clean up.
- A BehaviorSubject is an observable, so it works with all RxJS operators and time-based logic.
- `toSignal(subject$)` and `toObservable(signal)` connect them when you need both.

In an interview, say you pick by job. Signals for state on screen. RxJS for events and async flows over time.

</details>

**Follow-ups:**
- How do you turn a signal into an observable? (`toObservable`, which needs an injection context.)
- What does `toSignal` do when the component is destroyed? (It unsubscribes.)

**Avoid saying:** "Signals replace RxJS completely." HTTP, WebSockets and debounced input still use RxJS.

### Q6. Why should you not use `EventEmitter` in a service?

**Say this first:** `EventEmitter` is meant for component `@Output()` only. Angular does not promise it will keep behaving like a Subject. In a service, use a `Subject` or a signal instead.

<details>
<summary>Deeper answer</summary>

Today `EventEmitter` extends `Subject`, so it works in a service. But the Angular docs describe it only for outputs. In Angular 17.3 and later, `output()` does not use RxJS at all. A service should use the tool made for the job: a `Subject` for events, a `BehaviorSubject` or a signal for state.

</details>

**Follow-ups:**
- What is `output()`?
- How do you send an event from a service to many components? (A `Subject` exposed with `asObservable()`.)

**Avoid saying:** "EventEmitter is faster." There is no speed difference. It is about the intended use.

### Q7. How do two unrelated components share data with a subject?

**Say this first:** Put a private `BehaviorSubject` in a root service, with a public `asObservable()`. One component calls a service method that calls `next()`. The other component shows the value with the `async` pipe, or with `toSignal`.

<details>
<summary>Deeper answer</summary>

"Unrelated" means they have no parent-child link, so inputs and outputs do not work. A shared service is the usual answer. Use `providedIn: 'root'` for app-wide state. Provide it in a route or a component to limit who shares it.

Watch two things. First, send new objects or arrays with `next()`, not changed ones, so OnPush components update. Second, unsubscribe, or use the `async` pipe or `toSignal`, which do it for you.

</details>

**Follow-ups:**
- When would you use NgRx instead?
- How would you write the same with signals?

**Avoid saying:** "Use `localStorage` to share data between components." That is for keeping data across reloads, not for live sharing.

## Mistakes in real projects

1. **A public subject in a service.** Any component can push values or complete it. Fix: keep it private and expose `asObservable()`.
2. **A plain Subject for state.** Components that subscribe late see nothing. Fix: use `BehaviorSubject` or a signal.
3. **`next()` with the same changed array.** OnPush components and pure pipes do not update. Fix: `next([...this.items.value, item])`.
4. **Reading `.value` everywhere instead of subscribing.** The code does not react to later changes. Fix: use `.value` only inside the service to build the next value.
5. **Not unsubscribing from a service subject.** The service lives forever, so the component's subscription keeps the component in memory. Fix: the `async` pipe, `toSignal` or `takeUntilDestroyed()`.

## Compare with

| | Subject | BehaviorSubject | ReplaySubject(n) | Signal |
| --- | --- | --- | --- | --- |
| Start value | No | Yes, required | No | Yes, required |
| Late subscriber gets | Nothing old | Current value | Last n values | Current value on read |
| Read current value | No | `.value` | No | `count()` |
| Works with RxJS operators | Yes | Yes | Yes | Through `toObservable` |
| Needs unsubscribe | Yes | Yes | Yes | No |
| Best for | Events | State (older code) | Recent history | State (Angular 17+) |

## Where I used this

- Which service in your project holds shared state? Is it a `BehaviorSubject` or a signal?
- Did you ever see a component miss a value because it subscribed late? How did you fix it?
- Did you use a `Subject` to trigger a refresh or a save stream?
- Did you move any `BehaviorSubject` state to signals? What got simpler?

## Remember this

- Subject = only future values. BehaviorSubject = current value plus future. ReplaySubject(n) = last n plus future. AsyncSubject = last value after complete.
- Keep subjects private; expose `asObservable()`.
- Subjects are hot and multicast.
- A completed subject stays closed. Do not complete app-state subjects.
- In new code, use signals for state and Subjects for events.
