# Other RxJS operators interviewers ask

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A dashboard must load the user, their orders and their settings. One developer nests three `subscribe` calls. The page loads slowly, because each call waits for the one before it. Another developer uses `combineLatest` with HTTP calls and wonders why it sometimes never emits. A third adds `debounceTime` to a "Save" button, and the save happens late.

RxJS has more than 100 operators. You use about 20 of them every week. Interviewers ask about those 20, and about the pairs that look alike but behave differently.

## The idea in plain words

Think of a water purifier with filters in a row. Water comes in at one end. Each filter does one job: remove sand, remove smell, add minerals. Clean water comes out at the other end.

An **operator** is one filter. It takes an observable and returns a new observable. `pipe()` puts the filters in a row. The source is not changed. Each value flows through the filters, one by one.

Operators fall into a few groups:

- **Change each value:** `map`, `tap`, `scan`.
- **Let some values through:** `filter`, `distinctUntilChanged`, `take`, `debounceTime`.
- **Combine streams:** `combineLatest`, `forkJoin`, `zip`, `withLatestFrom`, `merge`, `concat`.
- **Handle errors and the end:** `catchError`, `retry`, `finalize`.
- **Flatten:** `switchMap`, `mergeMap`, `concatMap`, `exhaustMap`. These have [their own page](rxjs-flattening-operators.md).

## How it works

1. Values flow through `pipe(op1, op2, op3)` from left to right.
2. Each operator subscribes to the one before it when someone subscribes at the end. Nothing runs before that.
3. A value can be changed (`map`), dropped (`filter`), delayed (`debounceTime`) or turned into many values.
4. An error skips the normal operators and goes to the next `catchError`. If there is none, the subscriber's `error` callback gets it, and the stream ends.
5. Complete also flows down the chain. Operators like `forkJoin`, `reduce` and `last` wait for complete before they emit.

**Timing operators side by side.** We ran this with RxJS 7.8. Values `a`, `b`, `c` come at 0, 100 and 200 ms, then `d` at 600 ms. Each operator uses 150 ms.

| Operator | What came out, and when | Rule |
| --- | --- | --- |
| `debounceTime(150)` | `c` at 350 ms, `d` at 750 ms | Wait for 150 ms of silence, then send the last value. |
| `throttleTime(150)` | `a` at 0 ms, `c` at 200 ms, `d` at 600 ms | Send the first value, then ignore others for 150 ms. |
| `auditTime(150)` | `b` at 150 ms, `c` at 350 ms, `d` at 750 ms | On a value, wait 150 ms, then send the latest value. |

**Combining operators side by side.** Two subjects, A and B. The calls run in this order: A sends `a1`, A sends `a2`, B sends `b1`, A sends `a3`, B sends `b2`.

| Operator | What came out |
| --- | --- |
| `combineLatest([A, B])` | `[a2, b1]`, `[a3, b1]`, `[a3, b2]` |
| `zip(A, B)` | `[a1, b1]`, `[a2, b2]` |
| `A.pipe(withLatestFrom(B))` | `[a3, b1]` |
| `forkJoin([A, B])` | Nothing until both complete. Then one array with the last value of each. |

## Code you would write at work

**Load three independent API calls at once with `forkJoin`.** Each `HttpClient` call completes, so `forkJoin` emits once:

```typescript
// RxJS 6.5+ accepts an object, so the result has names instead of array positions
forkJoin({
  user: this.http.get<User>('/api/me'),
  orders: this.http.get<Order[]>('/api/orders?top=5'),
  settings: this.http.get<Settings>('/api/settings'),
}).subscribe(({ user, orders, settings }) => this.render(user, orders, settings));
```

**Filters that depend on several inputs, with `combineLatest`:**

```typescript
results$ = combineLatest([
  this.search.valueChanges.pipe(startWith(''), debounceTime(300)),
  this.statusFilter.valueChanges.pipe(startWith('all')),   // startWith: emit once at the start
]).pipe(
  switchMap(([q, status]) => this.api.find(q, status)),     // a new call when either changes
);
```

**Running total with `scan`, and side effects with `tap`:**

```typescript
cartTotal$ = this.itemAdded$.pipe(
  scan((total, item) => total + item.price, 0),   // like reduce, but emits every step
  tap(total => console.log('total now', total)),  // debug only: tap must not change the value
);
```

**Retry with a delay, and always stop the spinner** (RxJS 7.3+ for the `delay` option):

```typescript
this.loading = true;
this.http.get<Report>('/api/reports/today').pipe(
  retry({ count: 2, delay: 1000 }),             // 1 call + 2 retries, 1 second apart
  catchError(() => of(null)),                   // give a safe value instead of an error
  finalize(() => (this.loading = false)),       // runs on success, error or unsubscribe
).subscribe(report => (this.report = report));
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | No RxJS. `$q.all([...])` does what `forkJoin` does for promises. `ng-model-options` has `debounce`. | "`$q.all` is the promise version of `forkJoin`." |
| RxJS 5.4 and earlier | Operators are methods: `obs.map(...).filter(...)`. Some names differ: `do` (now `tap`), `catch` (now `catchError`), `finally` (now `finalize`). | "Old code used `do`, `catch` and `finally`. RxJS 5.5 renamed them for `pipe`." |
| RxJS 5.5 and 6 | `pipe()` with operators from `rxjs/operators`. `forkJoin` takes an object from RxJS 6.5. | "We import operators from `rxjs/operators` and use `pipe`." |
| RxJS 7.0 to 7.8 | `combineLatest(a, b)` with separate arguments is deprecated; pass an array. `retryWhen` is deprecated; use `retry({ delay })` from 7.3. Operators can be imported from `rxjs` from 7.2. `combineLatestWith`, `mergeWith` and `zipWith` arrive. | "In RxJS 7, I pass an array to `combineLatest` and use `retry` with a config object." |
| Angular 16 and later | Signals often replace simple `map` and `combineLatest` chains with `computed`. | "For state on the screen I use `computed`. For time and HTTP, I still use operators." |

## Interview questions

### Q1. What is the difference between `debounceTime`, `throttleTime` and `auditTime`?

**Say this first:** `debounceTime` waits until the values stop, then sends the last one. It suits a search box. `throttleTime` sends the first value, then ignores others for a time. It suits scroll or resize. `auditTime` waits for a time after a value, then sends the latest one.

<details>
<summary>Deeper answer</summary>

Use the timing table above. Values come at 0, 100, 200 and 600 ms, with a 150 ms window:

- `debounceTime(150)` gives `c` at 350 and `d` at 750. Nothing comes out while values keep arriving.
- `throttleTime(150)` gives `a` at 0, `c` at 200 and `d` at 600. You get a quick first reply.
- `auditTime(150)` gives `b` at 150, `c` at 350 and `d` at 750. You get regular updates with the latest value.

A long burst of typing with `debounceTime` sends nothing until the user pauses. That is right for search, but wrong for a "save" or "pay" button. For a button, use `exhaustMap` or disable the button.

</details>

**Follow-ups:**
- Which one would you use for window resize? (`throttleTime` or `auditTime`.)
- What is `sampleTime`? (It sends the latest value on a fixed clock, like every 1 second.)

**Avoid saying:** "debounce and throttle are the same, just different speeds." Debounce waits for silence; throttle limits the rate.

### Q2. What is the difference between `forkJoin`, `combineLatest`, `zip` and `withLatestFrom`?

**Say this first:** `forkJoin` waits for all sources to complete and emits once, like `Promise.all`. `combineLatest` emits the latest of each source every time any one emits, after each has emitted once. `zip` pairs values by position. `withLatestFrom` emits only when the main source emits, adding the latest value of the others.

<details>
<summary>Deeper answer</summary>

Use cases:

- `forkJoin`: several HTTP calls for one page, which all complete.
- `combineLatest`: filters, when the result depends on the latest value of each input.
- `zip`: rare. Pairing two streams where item 1 belongs with item 1.
- `withLatestFrom`: on a "Save" click, take the latest form value. The form changes alone do not trigger a save.

With the run in the table: `combineLatest` gave `[a2, b1]`, `[a3, b1]`, `[a3, b2]`. `zip` gave `[a1, b1]` and `[a2, b2]`. `withLatestFrom` gave `[a3, b1]`, because `a1` and `a2` came before B had any value.

</details>

**Follow-ups:**
- What is the promise version of `forkJoin`? (`Promise.all`.)
- How do you make `combineLatest` emit at once? (`startWith` on each source.)

**Avoid saying:** "`combineLatest` and `forkJoin` are the same." One emits many times, the other once at the end.

### Q3. Why does my `forkJoin` never emit?

**Say this first:** Because one of the sources never completes. `forkJoin` waits for every source to complete. HTTP calls complete, but a `BehaviorSubject`, a form's `valueChanges`, a store selector or an `interval` do not.

<details>
<summary>Deeper answer</summary>

We ran `forkJoin([of(1), new BehaviorSubject(9)])` with RxJS 7.8. It never emitted.

Fix: add `take(1)` or `first()` to the source that never completes. For example, `forkJoin([user$.pipe(take(1)), http$])`. Or use `combineLatest` if you really want updates.

A second trap: if a source completes with **no** value, like `EMPTY`, `forkJoin` completes without emitting anything. So the `next` callback never runs.

If one source errors, `forkJoin` errors at once, and the other results are lost. Put `catchError` on each source if you want partial results.

</details>

**Follow-ups:**
- What happens to the other calls when one fails?
- How would you get partial results?

**Avoid saying:** "forkJoin is slow." It is waiting for a complete that never comes.

### Q4. What is the difference between `map` and `tap`?

**Say this first:** `map` changes each value and passes the new value on. `tap` runs a side effect, like logging, and passes the same value on. Whatever `tap` returns is ignored.

<details>
<summary>Deeper answer</summary>

Use `map` to shape data: `map(r => r.items)`. Use `tap` for logging, setting a loading flag, or saving to a cache.

Do not put important logic in `tap` that changes shared state, if you can avoid it. It hides work inside a stream and is hard to test. Never use `tap` to call `subscribe` on another observable. That is a nested subscription. Use a flattening operator instead.

`tap` can also take an object: `tap({ next, error, complete })`. In RxJS 7.3 and later, it also accepts `subscribe`, `unsubscribe` and `finalize` callbacks.

</details>

**Follow-ups:**
- Where would you set a loading flag back to false? (`finalize`, so it runs on error too.)
- What happens if you return a value from `tap`?

**Avoid saying:** "`tap` is the same as `subscribe`." `tap` does nothing until someone subscribes.

### Q5. What is the difference between `scan` and `reduce`?

**Say this first:** Both keep a running value, called an accumulator. `scan` emits the accumulator after every value. `reduce` emits only once, the final value, when the source completes.

<details>
<summary>Deeper answer</summary>

We ran `of(1, 2, 3)` with both, starting at 0. `scan` gave 1, 3, 6. `reduce` gave only 6.

`scan` is how you build state over time with RxJS, like a running cart total or a simple store: `actions$.pipe(scan(reducer, initialState))`. This is the idea behind NgRx.

`reduce` never emits on a source that never completes, like click events.

</details>

**Follow-ups:**
- How is `scan` related to NgRx reducers?
- What does `reduce` emit on an empty source with a seed? (The seed.)

**Avoid saying:** "`reduce` works on click streams." Clicks never complete, so it never emits.

### Q6. What is the difference between `take(1)`, `first()` and `takeUntil()`?

**Say this first:** `take(1)` takes one value and completes. `first()` does the same, but throws an `EmptyError` if the source completes with no value. `takeUntil(notifier$)` passes values until the notifier emits, then completes. It is used to unsubscribe on destroy.

<details>
<summary>Deeper answer</summary>

We ran both on `EMPTY` with RxJS 7.8. `take(1)` completed with no value. `first()` raised `EmptyError`. Use `first()` when "no value" is a real bug. Use `take(1)` when no value is fine.

`first(predicate)` takes the first value that matches, like `first(u => u.isLoaded)`.

`takeWhile(fn)` passes values while `fn` is true. It completes on the first false value, and drops it. `takeWhile(fn, true)` also sends that last value. We ran `of(1, 2, 3, 1)` with `takeWhile(v => v < 3)` and got 1, 2. With `true`, we got 1, 2, 3.

</details>

**Follow-ups:**
- Where should `takeUntil` go in the pipe? (Last, after flattening operators. See [Unsubscribing and memory leaks](unsubscribing-and-memory-leaks.md).)
- What is `skip(n)`? (It drops the first n values.)

**Avoid saying:** "`take(1)` unsubscribes from HTTP calls." HTTP calls already complete after one value; `take(1)` matters for streams that do not complete.

### Q7. How do you handle errors: `catchError`, `retry` and `finalize`?

**Say this first:** `catchError` catches an error and returns a new observable, like a safe default. `retry(n)` subscribes to the source again up to n times before giving up. `finalize` runs code when the stream ends in any way: complete, error or unsubscribe.

<details>
<summary>Deeper answer</summary>

`retry(2)` means two **extra** tries, so three calls in total. We ran a source that failed twice then worked: tries 1, 2 and 3 ran, and the third gave `ok`. A source that always failed gave up after the third try.

`catchError` must return an observable. Return `of(defaultValue)` to recover, `EMPTY` to end quietly, or `throwError(() => err)` to pass the error on after logging it.

Where you put `catchError` matters. Inside `switchMap`, it saves the outer stream. Outside, the outer stream ends after the first error.

Only retry calls that are safe to repeat, like `GET`. Retrying a `POST` can create two orders.

</details>

**Follow-ups:**
- What replaced `retryWhen`? (`retry({ count, delay })` in RxJS 7.3+.)
- Where do you handle HTTP errors for the whole app? (An `HttpInterceptor`.)

**Avoid saying:** "`retry(3)` makes three calls." It makes up to four: the first call plus three retries.

### Q8. What does `distinctUntilChanged` do with objects?

**Say this first:** It drops a value if it equals the previous value. By default it compares with `===`. So two different objects with the same contents both pass. Give it a compare function, like `distinctUntilChanged((a, b) => a.id === b.id)`.

<details>
<summary>Deeper answer</summary>

We ran `of(1, 1, 2, 2, 1, 3)` and got 1, 2, 1, 3. It only compares with the **previous** value, not all old values. So the second `1` passes, because the value before it was `2`.

For objects, `distinctUntilChanged((p, c) => p.id === c.id)` skipped the second `{ id: 1 }`. There is also `distinctUntilKeyChanged('id')` for one key.

If you need "never seen before", use `distinct()`. Be careful: it keeps every value in memory.

</details>

**Follow-ups:**
- Why put `distinctUntilChanged` after `debounceTime` in search?
- What is the difference between `distinct` and `distinctUntilChanged`?

**Avoid saying:** "It removes all duplicates." It only removes values equal to the one just before.

### Q9. What is the difference between `merge` and `concat`?

**Say this first:** `merge` subscribes to all sources at once and passes values as they come. `concat` subscribes to one source at a time, in order. The next source starts only after the one before completes.

<details>
<summary>Deeper answer</summary>

Use `merge` to listen to many event streams as one, like clicks from two buttons. Use `concat` for ordered steps, like "show cached data, then fresh data": `concat(cache$, http$)`.

If the first source in `concat` never completes, the later ones never start.

`startWith(x)` is a short way to write `concat(of(x), source$)`.

</details>

**Follow-ups:**
- How is `concat` related to `concatMap`?
- What is `race`? (It uses the first source to emit and drops the others.)

**Avoid saying:** "`merge` keeps the order." It does not; values come in the order they happen.

## Mistakes in real projects

1. **`forkJoin` with a source that never completes.** It never emits. Fix: add `take(1)`, or use `combineLatest`.
2. **`debounceTime` on a submit button.** The save waits, and fast clicks still send late. Fix: `exhaustMap` and a disabled button.
3. **`catchError` at the end of a long-lived stream.** One error ends the stream for good. Fix: catch inside `switchMap`, on the inner HTTP call.
4. **`combineLatest` that never emits.** One source has not emitted yet. Fix: `startWith` on sources that need a first value.
5. **`retry` on `POST` calls.** A timeout and a retry can create the same order twice. Fix: retry only safe calls, or send an idempotency key the server checks.

## Compare with

| Need | Use | Not |
| --- | --- | --- |
| Several HTTP calls, results once | `forkJoin` | `combineLatest` |
| Latest of several changing inputs | `combineLatest` | `forkJoin` |
| Take form value on a click | `withLatestFrom` | `combineLatest` |
| Search box | `debounceTime` then `switchMap` | `throttleTime` |
| Scroll or resize | `throttleTime` or `auditTime` | `debounceTime` |
| Running total that updates | `scan` | `reduce` |
| Clean up on any end | `finalize` | the `complete` callback alone |

## Where I used this

- Which page in your app loads several API calls at once? Did you use `forkJoin`?
- Where did you combine filters with `combineLatest`? Did you need `startWith`?
- Did you add `retry` to any call? How many times, and was it a safe call?
- Did you fix a bug where a stream stopped working after one error?

## Remember this

- `forkJoin` = all complete, emit once. `combineLatest` = latest of each, every time.
- `debounceTime` waits for silence. `throttleTime` takes the first and blocks for a while.
- `scan` emits every step. `reduce` emits once at the end.
- `retry(n)` = 1 call + n retries. Retry only safe calls.
- `finalize` runs on complete, error and unsubscribe.
