# switchMap vs mergeMap vs concatMap vs exhaustMap

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A user types "lap" in a search box. The app calls the API for "l", then "la", then "lap". The answer for "la" is slow and comes back last. Now the screen shows results for "la", not "lap". The user sees the wrong list.

Another user double-clicks "Pay". The app sends two payment calls. The customer is charged twice.

Both bugs come from one question. **A new value arrives while an old HTTP call is still running. What should happen to the old call?** These four operators are four answers to that question.

## The idea in plain words

Think of a railway ticket counter with one clerk. People keep arriving. The clerk can follow one of four rules:

| Rule at the counter | Operator |
| --- | --- |
| Serve everyone, one by one, in order. Nobody waits less. | `concatMap` |
| Open many counters. Serve everyone at the same time. | `mergeMap` |
| When a new person comes, stop serving the current one and serve the new one. | `switchMap` |
| While serving someone, ignore everyone who arrives. Take the next person only when free. | `exhaustMap` |

All four take each value from an outer stream (clicks, key presses, route changes) and turn it into an inner stream (usually an HTTP call). Then they **flatten** the results into one stream. That is why they are called **flattening operators** or **higher-order mapping operators**.

## How it works

Take one example. The user clicks three times, at 0 ms, 100 ms and 200 ms. Each click starts an API call that takes 250 ms.

1. **concatMap** waits for call 1 to finish before it starts call 2. Calls run one after another.
2. **mergeMap** starts every call at once. Results come back in whatever order the calls finish.
3. **switchMap** cancels (unsubscribes from) the running call when a new click comes. Only the last call finishes.
4. **exhaustMap** ignores clicks that come while a call is running. Only the first call runs.

We ran this exact example with RxJS 7.8. These are the real results:

| Operator | Results, with the time each arrived |
| --- | --- |
| `concatMap` | result 1 at 250 ms, result 2 at 500 ms, result 3 at 750 ms |
| `mergeMap` | result 1 at 250 ms, result 2 at 350 ms, result 3 at 450 ms |
| `switchMap` | result 3 at 450 ms |
| `exhaustMap` | result 1 at 250 ms |

```mermaid
flowchart TD
    Q{New value arrives while a call is running}
    Q -->|Wait for it, keep order| C[concatMap]
    Q -->|Run both at once| M[mergeMap]
    Q -->|Cancel the old one| S[switchMap]
    Q -->|Ignore the new one| E[exhaustMap]
```

With `HttpClient`, "cancel" is real. When `switchMap` unsubscribes, Angular aborts the browser request. You can see it as "cancelled" in the Network tab.

## Code you would write at work

**switchMap for search.** Only the latest search term matters:

```typescript
// product-search.component.ts (Angular 17+ standalone, RxJS 7)
searchControl = new FormControl('', { nonNullable: true });

results$ = this.searchControl.valueChanges.pipe(
  debounceTime(300),            // wait until the user stops typing
  distinctUntilChanged(),       // skip if the text did not change
  switchMap(term =>             // cancel the old request when a new term comes
    this.http.get<Product[]>('/api/products', { params: { q: term } })
  )
);
```

**exhaustMap for a submit button.** Ignore extra clicks while saving:

```typescript
private save$ = new Subject<void>();

constructor() {
  this.save$.pipe(
    exhaustMap(() => this.http.post('/api/payments', this.form.value)), // double-click sends one call
    takeUntilDestroyed()                                                  // stop when the component is destroyed
  ).subscribe(() => this.router.navigate(['/thank-you']));
}

onPay() { this.save$.next(); }
```

**concatMap when order matters.** Save each change in the same order the user made it:

```typescript
this.changes$.pipe(
  concatMap(change => this.http.put(`/api/notes/${change.id}`, change)) // second save waits for the first
).subscribe();
```

**mergeMap when calls are independent.** Upload many files at once, at most 3 at a time:

```typescript
from(files).pipe(
  mergeMap(file => this.uploadService.upload(file), 3) // second argument limits parallel calls
).subscribe(result => this.done.push(result));
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | No RxJS. `$http` returns promises. To ignore stale results you compare a request counter yourself. | "In AngularJS we tracked the latest request id by hand. RxJS switchMap does this for us." |
| RxJS 5.4 and earlier (Angular 2 to 5) | Same operators, but used as methods: `obs.switchMap(...)`. `mergeMap` was also called `flatMap`. | "Old code chains operators as methods. Since RxJS 5.5 we use `pipe()`." |
| RxJS 5.5 and 6 (Angular 5 to 12) | Pipeable operators: `obs.pipe(switchMap(...))`, imported from `rxjs/operators`. | "We import operators and use them inside `pipe`." |
| RxJS 7 (Angular 12 and later) | Same behaviour. Operators can be imported from `rxjs` directly. `flatMap` is deprecated in favour of `mergeMap`. | "Behaviour has not changed since RxJS 5. Only the import style did." |
| Angular 16 and later | Signals arrive. `toSignal(results$)` turns the result stream into a signal. `httpResource` and `rxResource` (stable in Angular 22) can replace simple switchMap searches. | "For a simple 'load data for the current id' case, a resource also drops stale requests. For debounced search, switchMap is still common." |

## Interview questions

### Q1. What is the difference between switchMap, mergeMap, concatMap and exhaustMap?

**Say this first:** All four turn each value into an inner observable, like an HTTP call. They differ in what they do when a new value comes while a call is still running. concatMap waits, mergeMap runs both, switchMap cancels the old one, and exhaustMap ignores the new one.

<details>
<summary>Deeper answer</summary>

Give the timing example: three clicks at 0, 100 and 200 ms, and each call takes 250 ms. concatMap gives three results at 250, 500 and 750 ms. mergeMap gives three results at 250, 350 and 450 ms. switchMap gives only result 3, at 450 ms. exhaustMap gives only result 1, at 250 ms. Then give one real use for each: queued saves, parallel uploads, search, and a submit button.

</details>

**Follow-ups:**
- Which one would you use for a search box?
- Which one for a login button?

**Avoid saying:** "They are all the same, just different names." The cancel and ignore behaviour is the whole point.

### Q2. Why is switchMap the usual choice for search?

**Say this first:** Because only the latest search term matters. switchMap cancels the old HTTP call when a new term arrives, so an old, slow response can never overwrite the new results.

<details>
<summary>Deeper answer</summary>

Without switchMap, if you use mergeMap, the responses can arrive out of order. The response for "la" might arrive after the response for "lap" and replace it. switchMap unsubscribes from the old inner observable. For `HttpClient` that aborts the request, which also saves server work. Pair it with `debounceTime` and `distinctUntilChanged` so you do not call the API on every key press.

</details>

**Follow-ups:**
- What does `debounceTime(300)` do?
- How would you show a loading spinner with this?

**Avoid saying:** "switchMap makes the request faster." It does not change speed; it drops stale requests.

### Q3. When is switchMap the wrong choice?

**Say this first:** When every request must finish, like saving data or making a payment. If the user clicks twice, switchMap can cancel the first save in the browser. The server may still have saved it, so the app no longer knows what happened.

<details>
<summary>Deeper answer</summary>

Cancelling an HTTP call on the client does not undo work the server already did. For writes, use concatMap (keep every write, in order) or exhaustMap (ignore extra clicks). Also make the API **idempotent** where you can, so a repeated request does no harm.

</details>

**Follow-ups:**
- What does idempotent mean?
- How else can you stop double submits? (disable the button, exhaustMap, an idempotency key on the server)

**Avoid saying:** "switchMap is always best because it cancels." Cancelling writes is risky.

### Q4. How do you limit how many requests mergeMap runs at once?

**Say this first:** mergeMap takes a second argument called concurrency. `mergeMap(fn, 3)` runs at most three inner observables at a time. The rest wait in a queue.

<details>
<summary>Deeper answer</summary>

With concurrency 1, mergeMap behaves like concatMap. This is useful for bulk uploads or calling an API that has a rate limit. Without the limit, 500 files would start 500 requests at once, and the browser and server would struggle.

</details>

**Follow-ups:**
- What is `forkJoin`, and how is it different? (waits for all to complete, emits once)
- What happens to the other uploads if one fails? (the stream errors unless you catch it inside the inner observable)

**Avoid saying:** "You cannot control mergeMap's parallel calls."

### Q5. What happens to the outer stream if one inner HTTP call fails?

**Say this first:** The error travels to the outer stream and the whole stream stops. After that, new clicks or key presses do nothing. To keep it alive, catch the error inside the inner observable.

<details>
<summary>Deeper answer</summary>

```typescript
switchMap(term =>
  this.http.get<Product[]>('/api/products', { params: { q: term } }).pipe(
    catchError(() => of([] as Product[])) // inner stream recovers; outer stream keeps working
  )
)
```

If you put `catchError` after `switchMap` instead, the outer stream has already ended. The search box stops working after the first error.

</details>

**Follow-ups:**
- Where would you add `retry`?
- How do you show the error message to the user?

**Avoid saying:** "HttpClient errors are handled automatically." Only if an interceptor or catchError handles them.

### Q6. What is the difference between mergeMap and flatMap?

**Say this first:** They are the same operator. `flatMap` was another name for `mergeMap`. RxJS 7 deprecated `flatMap`, so use `mergeMap`.

**Follow-ups:**
- What does "higher-order observable" mean? (an observable that emits observables)

**Avoid saying:** "flatMap flattens arrays." That is the JavaScript array method, not RxJS.

## Mistakes in real projects

1. **mergeMap for search.** Old responses overwrite new ones. Fix: use switchMap.
2. **switchMap for save or delete.** A quick second click cancels the first call in the browser, but the server may already have done it. Fix: use concatMap or exhaustMap and disable the button.
3. **catchError outside the flattening operator.** One failed call kills the search box. Fix: catch inside the inner observable.
4. **Nested subscribe.** Calling `subscribe` inside another `subscribe` loses cancellation and leaks memory. Fix: use one of these operators instead.
5. **No unsubscribe for long-lived streams.** Fix: use the `async` pipe or `takeUntilDestroyed()`.

## Compare with

| | switchMap | forkJoin | combineLatest |
| --- | --- | --- | --- |
| Input | One stream of values | A fixed list of observables | Several streams |
| When it emits | For each inner result (latest only) | Once, when all complete | Every time any stream emits, after each has emitted once |
| Typical use | Search, route params | Load several API calls for one page | Filters that depend on several inputs |

## Where I used this

- Did your app have a search or filter box? Which operator did it use, and did you ever see stale results?
- Did you ever fix a double-submit bug? How?
- Did you have bulk uploads or bulk API calls? Did you limit how many ran at once?
- Did you replace any of these with signals or `httpResource` in a newer Angular version?

## Remember this

- concatMap = queue, in order. mergeMap = all at once. switchMap = cancel old. exhaustMap = ignore new.
- Search: switchMap with debounceTime and distinctUntilChanged.
- Submit or pay: exhaustMap (or concatMap) plus a disabled button. Not switchMap.
- Catch errors inside the inner observable, or the stream dies.
- `mergeMap(fn, 3)` limits parallel calls to 3.
