# Observable vs Promise, and hot vs cold observables

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A developer shows a user profile with two `async` pipes. The Network tab shows two identical API calls. Another developer turns an HTTP call into a promise to use `await`, and now the search box cannot cancel old requests. A third adds a search filter, but it gets "old" values from before it subscribed.

All three bugs come from one gap. People treat an observable like a promise. They are different tools, and observables come in two kinds: hot and cold.

## The idea in plain words

A **promise** is like a courier parcel with a tracking number. The parcel is already on its way when you get the number. One parcel comes, once. You cannot ask it to turn back.

An **observable** is like a newspaper subscription. Nothing is delivered until you subscribe. Then papers may come every day. You can stop the subscription at any time.

A **cold observable** is like a recorded lecture on YouTube. Each viewer who presses play gets the lecture from the start, just for them. A **hot observable** is like a live cricket broadcast. It runs whether you watch or not. If you join late, you miss the overs already bowled.

So: a **Promise** is one future value, started at once. An **Observable** is a lazy stream of zero, one or many values over time, which you can cancel.

## How it works

**Promise vs observable**

1. **Start time.** A promise runs its work as soon as you create it. This is called **eager**. An observable runs only when someone subscribes. This is called **lazy**.
2. **Number of values.** A promise gives one value or one error. An observable can give many values, then complete or error.
3. **Cancel.** You cannot cancel a promise. You can unsubscribe from an observable, and its cleanup code runs. For `HttpClient`, that aborts the request.
4. **Timing.** A promise's `.then` always runs later, as a **microtask** (a small job the browser runs right after the current code finishes). An observable can emit at once, in the same call, like `of(1)` does.
5. **Sharing.** Many `.then` calls on one promise share one result. Many subscribers to a cold observable each start the work again.
6. **Operators.** Observables have operators like `map`, `debounceTime` and `switchMap` for building pipelines. Promises have only `then`, `catch` and `finally`.

We ran this with RxJS 7.8 to show the start time and timing difference:

```typescript
const p = new Promise(res => { console.log('promise body runs'); res(1); });
const o = new Observable(sub => { console.log('observable body runs'); sub.next(1); sub.complete(); });
console.log('after create');
o.subscribe(v => console.log('obs value', v));
p.then(v => console.log('promise value', v));
console.log('end of script');
// promise body runs, after create, observable body runs, obs value 1, end of script, promise value 1
```

**Cold vs hot**

7. **Cold:** each subscriber gets its own producer. The **producer** is the thing that makes values, like an HTTP request or a timer. `HttpClient`, `of`, `from`, `interval` and `timer` are cold.
8. **Hot:** the producer exists outside the subscription, and subscribers share it. A `Subject`, DOM events from `fromEvent`, and router events behave as hot. Late subscribers miss earlier values.
9. **Making cold become shared:** `share()` and `shareReplay()` put a `Subject` between the source and the subscribers. Now many subscribers share one producer. `shareReplay(1)` also gives the last value to late subscribers. People call this **warm**.

```mermaid
flowchart LR
    subgraph Cold["Cold: HttpClient.get"]
      A1[Subscriber A] --> R1[Request 1]
      B1[Subscriber B] --> R2[Request 2]
    end
    subgraph Shared["After shareReplay(1)"]
      A2[Subscriber A] --> S[Shared subject]
      B2[Subscriber B] --> S
      S --> R3[One request]
    end
```

`fromEvent` is a special case. Each subscriber adds its own event listener. But the clicks happen in the browser anyway, whether anyone listens. So people call it hot.

## Code you would write at work

**Get a promise from an observable when you need `await`** (RxJS 7 and later):

```typescript
// RxJS 7+: toPromise() is deprecated; use firstValueFrom or lastValueFrom
async save(order: Order): Promise<void> {
  const saved = await firstValueFrom(this.http.post<Order>('/api/orders', order));
  this.toast.show(`Order ${saved.id} saved`);
}
```

**Share one HTTP result with many components** (RxJS 6.4 and later for the config object):

```typescript
@Injectable({ providedIn: 'root' })
export class CountryService {
  private http = inject(HttpClient);

  // Cold source made shared: one request, and late subscribers get the cached list
  readonly countries$ = this.http.get<Country[]>('/api/countries').pipe(
    shareReplay({ bufferSize: 1, refCount: false }) // keep the cache even when no one listens
  );
}
```

**Turn a promise-based API into an observable**, so it can be cancelled with `switchMap`:

```typescript
// defer runs the promise function only on subscribe, so it stays lazy
const user$ = defer(() => fetch('/api/me').then(r => r.json()));
```

`from(promise)` also works, but the promise has already started when you call it. `defer` waits for the subscription.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | `$http` and `$q` return promises. There is no RxJS by default. You cannot cancel a call except with a `timeout` promise. | "AngularJS was promise-based. Angular moved to observables so calls can be cancelled and combined." |
| Angular 2 to 5, RxJS 5 | `HttpClient` (from Angular 4.3) returns cold observables. Operators are chained as methods. `toPromise()` is common. | "HttpClient has been cold since it came in." |
| Angular 6 to 12, RxJS 6 | Pipeable operators in `pipe()`. `shareReplay` takes a config object from RxJS 6.4. | "We used `shareReplay` in services to cache lookups." |
| RxJS 7 (default for new Angular projects from Angular 13) | `toPromise()` is deprecated. `firstValueFrom` and `lastValueFrom` replace it. `share()` takes a config object. Operators can be imported from `rxjs` (7.2+). | "I use `firstValueFrom` when I need `await`." |
| Angular 16 and later | `toSignal` turns an observable into a signal and subscribes once. `toObservable` goes the other way. | "For template state, `toSignal` avoids many `async` pipes on a cold source." |
| Angular 19 and later | `resource` and `httpResource` load data with signals. Check the docs for your version for their status. | "Resources give loading state for free. Observables are still the tool for streams over time." |

## Interview questions

### Q1. What is the difference between an Observable and a Promise?

**Say this first:** A promise is eager and gives one value. You cannot cancel it. An observable is lazy, can give many values over time, and can be cancelled by unsubscribing. Observables also have operators like `map`, `debounceTime` and `switchMap`.

<details>
<summary>Deeper answer</summary>

Give the four main points: start time, number of values, cancel, and operators.

- A promise starts its work when created. An observable starts on `subscribe`.
- A promise resolves once. An observable can emit many times, like key presses or WebSocket messages.
- `unsubscribe()` runs the observable's cleanup. With `HttpClient`, this aborts the browser request.
- A promise's `then` always runs as a microtask. An observable can emit at once, during `subscribe`.

Then give an example. "For a search box I need cancel and debounce, so I use an observable. For a one-time save inside an async function, a promise from `firstValueFrom` is fine."

</details>

**Follow-ups:**
- Can an observable be synchronous? (Yes. `of(1, 2, 3)` emits all values during `subscribe`.)
- Which one does `HttpClient` return, and why?

**Avoid saying:** "Observables are just promises with more features." They are lazy and cancellable, which changes how you design code.

### Q2. What are hot and cold observables?

**Say this first:** A cold observable starts a new producer for each subscriber, so each one gets its own data. `HttpClient` is cold: two subscribers mean two requests. A hot observable shares one producer that runs anyway, like a `Subject` or DOM events, so late subscribers miss earlier values.

<details>
<summary>Deeper answer</summary>

The question is where the producer is created. If it is created inside the subscribe function, the observable is cold. If it exists outside and the observable only listens, it is hot.

Cold: `of`, `from`, `interval`, `timer`, `HttpClient`. Each subscriber gets the full sequence from the start.

Hot: `Subject`, `BehaviorSubject`, router events, `fromEvent` in practice. Subscribers share values as they happen.

You make a cold observable shared with `share` or `shareReplay`. This is sometimes called warm.

</details>

**Follow-ups:**
- Is `interval(1000)` hot or cold? (Cold. Each subscriber gets its own timer, starting from 0.)
- How do you make a cold observable hot?

**Avoid saying:** "Hot means fast and cold means slow." The words are about who owns the producer.

### Q3. Why does my component make two HTTP calls for one `http.get`?

**Say this first:** Because `http.get` is cold, and two subscriptions start two requests. Two `async` pipes on the same observable is the usual cause. Subscribe once with `@if (user$ | async; as user)` or `toSignal`, or share it with `shareReplay`.

<details>
<summary>Deeper answer</summary>

Each `async` pipe calls `subscribe`. Each `subscribe` on an `HttpClient` observable sends a new request. Fixes, from simplest:

1. Subscribe once in the template: `@if (user$ | async; as user)`, or `@let user = user$ | async;` in Angular 18.1+.
2. Turn it into a signal once: `user = toSignal(this.http.get<User>(url))`.
3. If many components need it, share it in a service with `shareReplay({ bufferSize: 1, refCount: true })`.

</details>

**Follow-ups:**
- Can an interceptor send a request twice? (Yes. `retry` in an interceptor subscribes again after an error, which sends the request again.)
- How do you see this in the browser? (Network tab, two identical rows.)

**Avoid saying:** "Angular has a bug." This is how cold observables work.

### Q4. What is the difference between `share` and `shareReplay`?

**Say this first:** Both make many subscribers share one subscription to the source. `share` does not replay: a late subscriber gets only future values. `shareReplay(n)` stores the last n values and gives them to late subscribers. That is why `shareReplay(1)` is used to cache an HTTP result.

<details>
<summary>Deeper answer</summary>

We ran this with RxJS 7.8 on a fake HTTP call that completes after 50 ms:

- With `shareReplay({ bufferSize: 1, refCount: true })`, two early subscribers share one call. A subscriber that comes 200 ms later gets the cached value. There is no new call.
- With `share()`, two early subscribers also share one call. But the source completed, and `share` resets on complete. So the late subscriber starts a **new** call.

About `refCount`: with `refCount: true`, the shared subscription to the source is dropped when the last subscriber leaves. With `refCount: false` (the default), the source subscription stays alive. For HTTP calls that complete, either is fine. For a never-ending source like `interval`, `refCount: false` keeps it running forever, which is a leak.

</details>

**Follow-ups:**
- How do you clear a `shareReplay` cache? (Rebuild the observable, or use a refresh `Subject` with `switchMap` before `shareReplay`.)
- What does `refCount` do?

**Avoid saying:** "`shareReplay` makes the HTTP call faster." It avoids repeat calls. It does not speed up one call.

### Q5. When would you convert an observable to a promise?

**Say this first:** When the code is a one-time action in an `async` function, like save, then show a message. In RxJS 7, use `firstValueFrom` or `lastValueFrom`, because `toPromise()` is deprecated. I keep observables for search, polling and anything I need to cancel or combine.

<details>
<summary>Deeper answer</summary>

`firstValueFrom` resolves with the first value and then unsubscribes. `lastValueFrom` waits for the source to complete and resolves with the last value. For `HttpClient`, both give the response.

Two traps. First, `lastValueFrom` on a source that never completes never resolves. Second, both reject with `EmptyError` if the source completes with no value. You can pass `{ defaultValue: x }` to avoid that.

`toPromise()` resolved with `undefined` when there was no value, which hid bugs. That is one reason it was deprecated.

</details>

**Follow-ups:**
- What happens with `firstValueFrom` on a `BehaviorSubject`? (It resolves with the current value at once.)
- Can you cancel the promise later? (No. That is the trade-off.)

**Avoid saying:** "Always use `async`/`await` with HTTP, it is cleaner." You lose cancel, debounce and retry pipelines.

### Q6. Is an observable synchronous or asynchronous?

**Say this first:** It can be either. It depends on the source. `of(1, 2, 3)` emits all values inside `subscribe`, synchronously. `HttpClient`, `timer` and DOM events emit later, asynchronously. A promise is always asynchronous.

<details>
<summary>Deeper answer</summary>

We ran this order test with RxJS 7.8:

```typescript
console.log('1 start');
of('of value').subscribe(v => console.log('2', v));
Promise.resolve('promise value').then(v => console.log('4', v));
setTimeout(() => console.log('5 timeout'), 0);
console.log('3 end');
// 1 start, 2 of value, 3 end, 4 promise value, 5 timeout
```

The `of` value prints before `3 end`. The promise prints after the current code, as a microtask. The timeout prints last, as a **macrotask** (a job from the browser's main task queue).

</details>

**Follow-ups:**
- Why does this matter in Angular? (A sync emission inside `ngOnInit` sets state before the first render.)
- What is the difference between a microtask and a macrotask?

**Avoid saying:** "Observables are always async." `of` and `BehaviorSubject` emit synchronously.

### Q7. How do you make a promise-based library work with `switchMap`?

**Say this first:** Wrap it in `defer(() => libraryCall())`. `defer` keeps it lazy, so the call starts only when `switchMap` subscribes. `from(promise)` also works, but the promise has already started when you create it.

<details>
<summary>Deeper answer</summary>

`switchMap` accepts a promise directly too: `switchMap(term => api.search(term))`. That works, but the promise cannot be cancelled. `switchMap` will ignore its late result, but the work still finishes. For real cancel with `fetch`, pass an `AbortController` signal and abort it in the observable's teardown function.

</details>

**Follow-ups:**
- What does `defer` do?
- How do you cancel a `fetch` call?

**Avoid saying:** "`from(promise)` makes the promise lazy." It does not. The promise already started.

## Mistakes in real projects

1. **Two `async` pipes on one HTTP observable.** Two requests go out. Fix: subscribe once with `@if ... as`, `@let` or `toSignal`, or use `shareReplay`.
2. **`shareReplay(1)` on a never-ending source with the default `refCount: false`.** The source keeps running after every component is gone. Fix: `shareReplay({ bufferSize: 1, refCount: true })`.
3. **Using `toPromise()` in new code.** It is deprecated and hides empty results. Fix: `firstValueFrom` or `lastValueFrom`.
4. **Converting search calls to promises.** Stale results come back out of order. Fix: keep the observable and use `switchMap`.
5. **Expecting a `Subject` to replay old values.** Late subscribers see nothing. Fix: use `BehaviorSubject` or `ReplaySubject`, or `shareReplay(1)`.

## Compare with

| | Promise | Cold observable | Hot observable |
| --- | --- | --- | --- |
| Starts work | When created | On each subscribe | Already running |
| Values | One | Zero to many | Zero to many |
| Shared between consumers | Yes, one result | No, each gets its own run | Yes, live values |
| Late consumer gets | The same result | A full new run | Only future values |
| Cancel | No | Yes, unsubscribe | Yes, unsubscribe (the source keeps running) |
| Examples | `fetch`, `$http`, `firstValueFrom` | `HttpClient`, `of`, `interval` | `Subject`, router events, `fromEvent` |

## Where I used this

- Did you ever see duplicate API calls in the Network tab? What caused them, and how did you fix them?
- Did you cache lookup data, like countries or departments, with `shareReplay` in a service?
- Did you move old AngularJS `$http` promise code to Angular observables? What changed?
- Where did you choose `firstValueFrom` with `await`, and why was it safe there?

## Remember this

- Promise: eager, one value, no cancel, always async.
- Observable: lazy, many values, cancellable, can be sync or async.
- Cold = a new producer per subscriber (`HttpClient`). Hot = one shared producer (`Subject`).
- `shareReplay({ bufferSize: 1, refCount: true })` to share and cache one result.
- RxJS 7: `firstValueFrom` and `lastValueFrom` replace `toPromise()`.
