# resource and httpResource

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A user details page gets a user id from the route. It must load the user from the API, show a spinner, show an error with a Retry button, and load again when the id changes. With RxJS, you write `switchMap`, `catchError`, a loading flag, an error flag and an unsubscribe. That is a lot of code for "load this data".

Every team wrote this same code again and again, often with small bugs. A common bug is an old response that arrives late and shows the wrong user. Angular 19 added **resources** to do this job in one place, with signals.

## The idea in plain words

Think of a dabbawala route. Each morning, the dabbawala picks up the tiffin from the home address written on the card. If your family changes the address, the next pickup goes to the new home. While the tiffin is on the way, its status is "in transit". When it arrives, its status is "delivered". If the train is cancelled, the status is "failed".

- The address card is the **params** signal, such as the user id.
- The trip to fetch the tiffin is the **loader**.
- The tiffin is the **value**.
- "In transit", "delivered" and "failed" are the **status** signals.

A **resource** is a signal-based object that loads async data from signal inputs. It gives you `value()`, `status()`, `error()` and `isLoading()` as signals. It loads again when the inputs change. **`httpResource`** is a resource that uses `HttpClient` to make a GET request.

## How it works

1. **You give the resource a params function.** It reads signals, like `this.userId()`. Angular tracks these signals.
2. **The resource calls the loader.** The loader gets the params and an **`abortSignal`**. An abort signal is a browser object that can cancel a `fetch` call.
3. **The status changes to `loading`.** `isLoading()` becomes `true`.
4. **The loader finishes.** On success, `value()` holds the data and the status becomes `resolved`. On failure, `error()` holds the error and the status becomes `error`.
5. **A signal in params changes.** The resource cancels the running load through the abort signal and starts a new one. So an old, slow response can never overwrite the new one.
6. **You call `reload()`.** The resource loads again with the same params. The status is `reloading`, and the old value stays visible.
7. **Params returns `undefined`.** The resource does not load. The status is `idle`.

```mermaid
stateDiagram-v2
    [*] --> idle: params is undefined
    idle --> loading: params has a value
    loading --> resolved: loader succeeds
    loading --> error: loader fails
    resolved --> loading: params change
    resolved --> reloading: reload()
    reloading --> resolved: loader succeeds
    error --> loading: params change
    resolved --> local: value.set() or update()
```

There are three kinds of resource:

| Function | Loader returns | Import from | Use it when |
| --- | --- | --- | --- |
| `resource` | a Promise | `@angular/core` | you use `fetch` or any promise-based code |
| `rxResource` | an Observable | `@angular/core/rxjs-interop` | you already have a service that returns observables |
| `httpResource` | (no loader, you give a URL) | `@angular/common/http` | a plain GET through `HttpClient` and its interceptors |

## Code you would write at work

**httpResource for a details page** (Angular 19.2 and later; experimental when added):

```typescript
// user-details.component.ts
import { Component, input } from '@angular/core';
import { httpResource } from '@angular/common/http';

@Component({
  selector: 'app-user-details',
  template: `
    @if (user.isLoading()) {
      <p>Loading...</p>
    } @else if (user.error()) {
      <p>Could not load the user.</p>
      <button (click)="user.reload()">Retry</button>
    } @else if (user.hasValue()) {
      <h2>{{ user.value().name }}</h2>
    }
  `,
})
export class UserDetailsComponent {
  id = input.required<number>(); // from the route, with withComponentInputBinding()
  // A new request runs each time id() changes. The old one is cancelled.
  user = httpResource<User>(() => `/api/users/${this.id()}`);
}
```

**httpResource with query params, and skipping the call:**

```typescript
term = signal('');
products = httpResource<Product[]>(
  () => {
    const q = this.term().trim();
    if (q.length < 2) return undefined;      // undefined = do not call the API yet
    return { url: '/api/products', params: { q } };
  },
  { defaultValue: [] }                       // value() is [] instead of undefined
);
```

**resource with fetch** (Angular 20 and later names: `params` and `loader`):

```typescript
import { resource } from '@angular/core';

orderId = input.required<number>();
order = resource({
  params: () => ({ id: this.orderId() }),
  loader: async ({ params, abortSignal }) => {
    const res = await fetch(`/api/orders/${params.id}`, { signal: abortSignal }); // cancel on change
    if (!res.ok) throw new Error(`HTTP ${res.status}`);                           // goes to error()
    return (await res.json()) as Order;
  },
});
```

**rxResource with an existing service** (Angular 20 and later name: `stream`):

```typescript
import { rxResource } from '@angular/core/rxjs-interop';

private orderService = inject(OrderService);
orderId = input.required<number>();
order = rxResource({
  params: () => this.orderId(),
  stream: ({ params: id }) => this.orderService.getById(id), // returns Observable<Order>
});
```

**Saving is not a resource job.** Use `HttpClient` directly, then reload:

```typescript
save(changes: Partial<User>) {
  this.http.put(`/api/users/${this.id()}`, changes).subscribe(() => this.user.reload());
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | `$http` returns promises. You set `$scope.loading` flags by hand. Late responses can overwrite new ones. | "We tracked loading flags and request ids by hand." |
| Angular 2 to 15 | `HttpClient` returns observables. You use `switchMap`, `catchError` and the `async` pipe. | "We built load, loading and error state with RxJS." |
| Angular 16 to 18 | Same RxJS code, often turned into signals with `toSignal`. No resource API. | "We used `toSignal` on a `switchMap` stream." |
| Angular 19 | `resource` and `rxResource` arrive as experimental. The options are called `request` and `loader`. `status()` returns a `ResourceStatus` enum. Angular 19.2 adds `httpResource`. | "Resources came in 19 as experimental." |
| Angular 20 | `request` is renamed to `params`. `rxResource` uses `stream` instead of `loader`. `status()` returns a string such as `'loading'` or `'resolved'`. | "If you see `request` and `loader` in old code, that is the Angular 19 shape." |
| Angular 21 and later | Same idea. Check the docs for your version to see if the API is stable yet, and for any renamed options. | "I check the status of the API in the docs before I use it in production code." |

## Interview questions

### Q1. What is a resource in Angular?

**Say this first:** A resource loads async data based on signals. You give it a params function and a loader. It gives back signals like `value()`, `isLoading()` and `error()`. When the params change, it cancels the old load and starts a new one.

<details>
<summary>Deeper answer</summary>

A resource joins two worlds. Signals are synchronous, but API calls are async. The resource runs the async work and puts the result into signals that templates can read. It also handles the parts we used to write by hand: loading state, error state, cancelling old requests, and reload. The value is writable. You can call `value.set()` for an optimistic update, and the status becomes `local`.

</details>

**Follow-ups:**
- What are the possible status values? (`idle`, `loading`, `reloading`, `resolved`, `error`, `local`)
- What is `hasValue()` for?

**Avoid saying:** "A resource is a new way to make POST calls." It is for reading data.

### Q2. What is the difference between resource, rxResource and httpResource?

**Say this first:** `resource` takes a loader that returns a Promise, so it fits `fetch`. `rxResource` takes a stream that returns an Observable, so it fits our existing services. `httpResource` needs only a URL or request object and uses `HttpClient`, so interceptors run.

<details>
<summary>Deeper answer</summary>

For most Angular apps that call a .NET Web API, `httpResource` is the shortest. It goes through `HttpClient`, so the auth token interceptor, the error interceptor and `HttpTestingController` all work. It also has extra signals: `headers()`, `statusCode()` and `progress()`. Use `httpResource.text()` or `httpResource.blob()` when the response is not JSON. Use `rxResource` when the logic already lives in a service method that returns an observable.

</details>

**Follow-ups:**
- Does `httpResource` need `provideHttpClient()`? (yes, it uses `HttpClient`)
- How do you check the response shape at run time? (the `parse` option, for example with a Zod schema)

**Avoid saying:** "`httpResource` skips interceptors because it is a new API." It uses `HttpClient`, so interceptors run.

### Q3. How does a resource avoid showing stale data?

**Say this first:** When a signal in params changes, the resource aborts the running load and starts a new one. Only the newest result is stored. This works like `switchMap` in RxJS.

<details>
<summary>Deeper answer</summary>

For `resource`, the loader gets an `abortSignal`. Pass it to `fetch` so the browser really cancels the request. If you ignore it, the old request still runs, but the resource ignores its result. For `rxResource` and `httpResource`, Angular unsubscribes from the old observable, so `HttpClient` cancels the browser request. You can see "cancelled" in the Network tab.

</details>

**Follow-ups:**
- What happens if you do not pass `abortSignal` to `fetch`?
- How would you add a debounce for a search box? (debounce the term in RxJS or with a timer before it reaches the resource)

**Avoid saying:** "Resources queue every request in order." They cancel the old one.

### Q4. How do you show loading, error and data in the template?

**Say this first:** Use `@if` with the resource signals. Check `isLoading()` for a spinner, `error()` for an error message and a Retry button, and `hasValue()` before reading `value()`.

<details>
<summary>Deeper answer</summary>

`isLoading()` is true for both `loading` and `reloading`. During `reloading`, the old value is still there. So you can keep showing it with a small spinner, which looks better than an empty page. Check `hasValue()` before `value()`. In some versions, reading `value()` in the error state throws an error. `reload()` runs the loader again with the same params. It is good for a Retry button or after a save.

</details>

**Follow-ups:**
- What is the difference between `loading` and `reloading`?
- How would you show a skeleton instead of a spinner?

**Avoid saying:** "Check `value() === undefined` to know if it is loading." The value is also `undefined` when idle or on error.

### Q5. Why should you not use httpResource for POST, PUT or DELETE?

**Say this first:** A resource runs again whenever its signals change, and it cancels old requests. That is right for reading. For a save, it could send the request again or cancel a save the server already did. So call `HttpClient` directly for writes.

<details>
<summary>Deeper answer</summary>

A write should run once, when the user clicks Save. It should not run because some signal changed. After the save, call `reload()` on the resource that shows the data. You can also call `value.update()` for an optimistic update, and roll back if the save fails. For a submit button, use `exhaustMap` or disable the button to stop double clicks. The page on switchMap vs mergeMap vs concatMap vs exhaustMap covers this: [flattening operators](rxjs-flattening-operators.md).

</details>

**Follow-ups:**
- What is an optimistic update?
- How do you stop a double submit?

**Avoid saying:** "httpResource is a full replacement for HttpClient." It replaces only the "load data" pattern.

### Q6. How do you stop a resource from loading until it has the inputs it needs?

**Say this first:** Return `undefined` from the params function, or from the `httpResource` URL function. Then the resource does not call the loader, and its status is `idle`.

<details>
<summary>Deeper answer</summary>

For example, a search should not call the API for an empty box. So return `undefined` when the term is shorter than two letters. A details page should not call the API before the id arrives. Use the `defaultValue` option to get `[]` instead of `undefined` while idle. Then the template can loop over the list without extra checks.

</details>

**Follow-ups:**
- What does `defaultValue` do?
- What status does an idle resource have? (`idle`)

**Avoid saying:** "Throw an error to stop the load." That puts the resource in the error state.

### Q7. Resource vs `toSignal` with `switchMap`: which would you use?

**Say this first:** For a simple "load data for the current id" case, I use a resource. It gives loading, error and reload for free. For complex streams with debounce, retry with delay, or combining many sources, I keep RxJS and use `toSignal` at the end.

<details>
<summary>Deeper answer</summary>

The RxJS version needs `switchMap`, `catchError`, a loading flag, an error flag and `toSignal`. The resource does all of that in a few lines. But RxJS has many time operators that resources do not have. In a real app, both styles live side by side. Also check the API status for your Angular version. If the team does not allow experimental APIs in production, stay with RxJS for now.

</details>

**Follow-ups:**
- What does "experimental" mean in Angular? (the API can change in any release)
- How do you test a component that uses `httpResource`? (`provideHttpClientTesting` and `HttpTestingController`)

**Avoid saying:** "Resources make RxJS useless." They cover one common pattern.

## Mistakes in real projects

1. **Using a resource for a save.** The request runs again when a signal changes. Fix: call `HttpClient` on click, then `reload()`.
2. **Reading `value()` without checking state.** The template breaks on error. Fix: check `error()` and `hasValue()` first.
3. **Ignoring `abortSignal` in a `fetch` loader.** Old requests keep running and waste server work. Fix: pass `{ signal: abortSignal }` to `fetch`.
4. **Calling the API with an empty id.** You get `/api/users/undefined`. Fix: return `undefined` from params until the id is ready.
5. **Copying Angular 19 examples into newer code.** The option names changed in Angular 20. Fix: use `params`, and `stream` for `rxResource`.

## Compare with

| | `httpResource` | `HttpClient` with `subscribe` | `toSignal` with `switchMap` |
| --- | --- | --- | --- |
| Loading and error state | Built in | You write flags | You write flags |
| Cancels old requests | Yes | No, unless you use `switchMap` | Yes |
| Good for writes | No | Yes | No |
| Status | Newer API, check your version | Stable for years | Stable since Angular 20 |

## Where I used this

- Which page in your app loads data for an id from the route? How much code would a resource remove?
- Did you ever see an old response show the wrong record? How did you fix it?
- Does your team allow experimental Angular APIs in production? Why or why not?
- How did you show loading and error states before resources?

## Remember this

- Resource = load async data from signals. It gives `value()`, `status()`, `error()`, `isLoading()`, `reload()`.
- Params change: the old load is cancelled. Params is `undefined`: nothing loads.
- `resource` uses a Promise, `rxResource` an Observable, `httpResource` a URL through `HttpClient`.
- Use resources to read. Use `HttpClient` directly to save.
- Angular 19 used `request` and `loader`. Angular 20 uses `params`, and `stream` for `rxResource`.
