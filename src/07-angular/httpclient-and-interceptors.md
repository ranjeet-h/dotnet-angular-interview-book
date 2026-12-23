# HttpClient and interceptors

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

Your Angular app calls a .NET API from 40 places. Every call needs the JWT token in a header. Every call must show a spinner while it runs. Every 500 error must show the same message to the user.

If you write this code in each service, you repeat it 40 times. One day someone forgets the header, and that screen gets 401 errors. **Interceptors** fix this. You write the rule once, and it runs on every request.

## The idea in plain words

Think of the security guard at the gate of a housing society. Every visitor passes the guard, going in and coming out. The guard writes the name in a register, checks the pass and gives a visitor badge. The residents do not do this themselves.

- The visitor is your HTTP request.
- The guard is an interceptor.
- The register and the badge are the log and the token header.
- The guard also sees the visitor leave. An interceptor also sees the response come back.

**HttpClient** is Angular's service for HTTP calls. It returns an observable, which is a stream you subscribe to.

An **interceptor** is a function that sits between your code and the network. It can change every request before it goes out, and every response before your code sees it.

## How it works

1. Your service calls `this.http.get<Order[]>('/api/orders')`. Nothing is sent yet. HttpClient returns a **cold observable**, which means it does nothing until someone subscribes.
2. A component subscribes, often with the `async` pipe. Now Angular builds an `HttpRequest` object.
3. The request passes through each interceptor in the order you listed them. Each one can change it or stop it.
4. The last step is the **backend**, the code that really talks to the browser. In Angular 22, it uses the browser `fetch` API by default. Before 22, the default was `XMLHttpRequest`, and `withFetch()` switched to `fetch`.
5. The response comes back through the same interceptors, in reverse order.
6. Your code gets the JSON body as an object. If the status is 400 or above, it gets an `HttpErrorResponse` in the error callback.

```mermaid
flowchart LR
    S[OrderService.get] --> A[authInterceptor adds token]
    A --> L[loadingInterceptor starts spinner]
    L --> E[errorInterceptor]
    E --> B[Backend: XHR or fetch]
    B --> API[.NET API]
    API -->|response| E
    E -->|maps errors| L
    L -->|stops spinner| A
    A --> S
```

An `HttpRequest` is **immutable**, which means it cannot be changed after it is made. To add a header, you call `req.clone(...)` and pass the new copy on.

## Code you would write at work

**A simple service** (Angular 14 and later, because it uses `inject()`):

```typescript
@Injectable({ providedIn: 'root' })
export class OrderService {
  private http = inject(HttpClient);

  getOrders(page: number) {
    // params are encoded for you: /api/orders?page=2
    return this.http.get<Order[]>('/api/orders', { params: { page } });
  }

  save(order: Order) {
    return this.http.post<Order>('/api/orders', order);
  }
}
```

**A functional auth interceptor** (Angular 15 and later):

```typescript
export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const token = inject(AuthService).token(); // a signal holding the access token

  // Send the token only to our own API, never to third-party URLs
  if (!token || !req.url.startsWith('/api')) {
    return next(req);
  }
  const authReq = req.clone({ setHeaders: { Authorization: `Bearer ${token}` } });
  return next(authReq);
};
```

**Registering interceptors** in a standalone app:

```typescript
// app.config.ts
export const appConfig: ApplicationConfig = {
  providers: [
    provideHttpClient(
      withInterceptors([authInterceptor, loadingInterceptor, errorInterceptor]), // order matters
      withFetch() // Angular 21 and earlier; in Angular 22 fetch is already the default
    ),
  ],
};
```

**An error interceptor** that shows one message and still passes the error on:

```typescript
export const errorInterceptor: HttpInterceptorFn = (req, next) => {
  const toast = inject(ToastService);
  const router = inject(Router);

  return next(req).pipe(
    catchError((err: HttpErrorResponse) => {
      if (err.status === 401) router.navigate(['/login']);
      else if (err.status === 0) toast.show('Network error. Check your connection.');
      else if (err.status >= 500) toast.show('Something went wrong. Please try again.');
      return throwError(() => err); // the calling component can still react
    })
  );
};
```

**A loading spinner** that works when many calls run at once:

```typescript
@Injectable({ providedIn: 'root' })
export class LoadingService {
  private count = signal(0);                       // a counter, not a boolean
  readonly isLoading = computed(() => this.count() > 0);
  start() { this.count.update(c => c + 1); }
  stop() { this.count.update(c => Math.max(0, c - 1)); }
}

export const SKIP_LOADER = new HttpContextToken<boolean>(() => false);

export const loadingInterceptor: HttpInterceptorFn = (req, next) => {
  if (req.context.get(SKIP_LOADER)) return next(req); // background polling opts out
  const loading = inject(LoadingService);
  loading.start();
  return next(req).pipe(finalize(() => loading.stop())); // runs on success, error and cancel
};
```

A call opts out like this: `this.http.get('/api/ping', { context: new HttpContext().set(SKIP_LOADER, true) })`.

**Retry only safe calls** (RxJS 7.3 and later for the `retry` config object):

```typescript
export const retryInterceptor: HttpInterceptorFn = (req, next) => {
  if (req.method !== 'GET') return next(req); // never retry POST: it could create two orders
  return next(req).pipe(
    retry({
      count: 2,
      delay: (err: HttpErrorResponse, attempt) =>
        err.status === 0 || err.status >= 500
          ? timer(attempt * 500)        // wait 500 ms, then 1000 ms
          : throwError(() => err),      // 400, 401, 404: retrying will not help
    })
  );
};
```

**The class-based style** you will see in older apps (Angular 4.3 to 14, still works today):

```typescript
@Injectable()
export class AuthInterceptor implements HttpInterceptor {
  constructor(private auth: AuthService) {}

  intercept(req: HttpRequest<unknown>, next: HttpHandler): Observable<HttpEvent<unknown>> {
    const authReq = req.clone({ setHeaders: { Authorization: `Bearer ${this.auth.token}` } });
    return next.handle(authReq);
  }
}

// app.module.ts: multi: true adds to the list instead of replacing it
providers: [{ provide: HTTP_INTERCEPTORS, useClass: AuthInterceptor, multi: true }]
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | `$http` returns promises. Interceptors are factories added to `$httpProvider.interceptors`, with `request`, `response`, `requestError` and `responseError` functions. | "AngularJS had interceptors too. They worked with promises, not observables." |
| Angular 2 to 4.2 | The old `Http` service from `@angular/http`. You called `res.json()` yourself. There were no interceptors. | "Very old Angular code used `Http`. It had no interceptors." |
| Angular 4.3 to 14 | `HttpClient` from `@angular/common/http`, with `HttpClientModule`. Class-based interceptors with `HTTP_INTERCEPTORS`. `@angular/http` was deprecated in 5 and removed in 8. `HttpContext` came in 12. | "Most apps I worked on used `HttpClientModule` and class interceptors." |
| Angular 15 to 17 | `provideHttpClient()` for standalone apps. Functional interceptors with `withInterceptors()`. `withInterceptorsFromDi()` keeps old class interceptors working. Angular 16 adds `withFetch()`. | "New code uses functional interceptors. They are plain functions that use `inject()`." |
| Angular 18 to 20 | `HttpClientModule` is deprecated. Use `provideHttpClient()`, also in NgModule apps. `httpResource` arrives in 19.2 for reading data as signals. | "We moved from `HttpClientModule` to `provideHttpClient` during an upgrade." |
| Angular 21 | `HttpClient` is provided by default. You still call `provideHttpClient(...)` to add interceptors or `withFetch()`. | "Interceptors work the same way. Only the setup became shorter." |
| Angular 22 and later | `fetch` is the default backend, so `withFetch()` is deprecated. Add `withXhr()` if you need upload progress. | "In 22, `fetch` is the default. For upload progress we switch back to XHR." |

## Interview questions

### Q1. What is HttpClient, and how is it different from fetch?

**Say this first:** HttpClient is Angular's built-in service for HTTP calls. It returns observables, parses JSON for me, supports interceptors and is easy to mock in tests. Plain `fetch` returns a promise and has none of these Angular features.

<details>
<summary>Deeper answer</summary>

With HttpClient I get typed responses, like `get<Order[]>`. I get request cancellation when I unsubscribe, for example with `switchMap`. I get interceptors for tokens and errors, and `HttpTestingController` for unit tests. It also throws an error for 4xx and 5xx statuses. `fetch` only rejects on network failure, so you must check `response.ok` yourself.

Under the hood, HttpClient uses `fetch` or `XMLHttpRequest`. From Angular 16 to 21, you chose `fetch` with `withFetch()`. From Angular 22, `fetch` is the default. You keep the same HttpClient API. One limit: the fetch backend does not report upload progress. For that, use `withXhr()`.

</details>

**Follow-ups:**
- Does `get<Order[]>` check that the server really sent orders? (No. It is only a TypeScript type.)
- How do you download a file? (`responseType: 'blob'`)

**Avoid saying:** "HttpClient is a wrapper over jQuery AJAX." It is not. It uses `fetch` or `XMLHttpRequest`.

### Q2. What is an interceptor, and what have you used it for?

**Say this first:** An interceptor is code that runs for every HTTP request and response. I used them to add the JWT token, show a global spinner, handle 401 and 500 errors in one place and log slow calls.

<details>
<summary>Deeper answer</summary>

Each interceptor gets the request and a `next` function. It can change the request with `clone()` and pass it on. It can also pipe RxJS operators on the response, like `catchError`, `retry` or `finalize`.

Common uses in real projects:
- Add `Authorization: Bearer <token>`.
- Add headers like a correlation id, so the .NET logs can match the call.
- Show and hide a loading spinner.
- Map errors to user messages.
- Retry failed GET calls.
- Redirect to login on 401.

</details>

**Follow-ups:**
- Can an interceptor stop a request? (Yes. Return an observable without calling `next`, for example a cached value.)
- Can an interceptor cache responses? (Yes, for GET calls, with a `Map` in a service.)

**Avoid saying:** "Interceptors run on the server." They run in the browser, inside Angular.

### Q3. How do you add a JWT token to every request?

**Say this first:** I write an auth interceptor. It reads the token from my auth service, clones the request with an `Authorization` header and calls `next`. I add the token only to my own API URLs.

<details>
<summary>Deeper answer</summary>

The code is in "Code you would write at work" above. Two details matter.

First, check the URL. If you add the token to every request, it also goes to third-party services like a maps API. That leaks the user's token.

Second, think about where the token lives. If the .NET API uses an HttpOnly cookie instead, the browser sends it by itself. Then the interceptor only sets `withCredentials: true` for cross-site calls. The page on security in Angular covers where to keep tokens.

</details>

**Follow-ups:**
- What happens when the token expires? (See Q8.)
- How does the .NET API read this header? (JWT bearer authentication middleware with `[Authorize]`.)

**Avoid saying:** "I add the header in every service method." That is the repetition interceptors remove.

### Q4. Why do you call `req.clone()` instead of changing the request?

**Say this first:** `HttpRequest` is immutable. Its properties are read-only. I call `clone()` with the change, like `setHeaders`, and pass the new request to `next`.

<details>
<summary>Deeper answer</summary>

Immutability makes retries safe. When `retry` subscribes again, it sends the same original request. If an interceptor had changed it in place, a retry could get the header twice or get a wrong value.

`clone()` takes options like `setHeaders`, `setParams`, `url`, `body`, `withCredentials` and `context`. `setHeaders` adds or replaces headers. If you pass `headers` instead, you replace the whole header set.

</details>

**Follow-ups:**
- What is the difference between `setHeaders` and `headers` in `clone()`?

**Avoid saying:** "`req.headers.set()` changes the request." It returns a new `HttpHeaders` object. The request stays the same.

### Q5. What is the difference between class-based and functional interceptors?

**Say this first:** Class-based interceptors implement `HttpInterceptor` and are registered with the `HTTP_INTERCEPTORS` token and `multi: true`. Functional interceptors, from Angular 15, are plain functions registered with `withInterceptors()`. They do the same job. Functional ones are shorter and their order is easier to see.

<details>
<summary>Deeper answer</summary>

In a functional interceptor, you get services with `inject()`. You call `next(req)` instead of `next.handle(req)`.

With `HTTP_INTERCEPTORS`, the order is the order of the providers. Providers can sit in many files, so the order is hard to see. With `withInterceptors([a, b, c])`, the order is written in one array.

To keep old class interceptors in a new standalone app, add `withInterceptorsFromDi()` to `provideHttpClient()`. This helps you move one interceptor at a time.

</details>

**Follow-ups:**
- What does `multi: true` do? (It adds one more value to a list for the same token. Without it, the last provider replaces the others.)

**Avoid saying:** "Class-based interceptors stopped working in Angular 15." They still work.

### Q6. In which order do interceptors run?

**Say this first:** Requests go through interceptors in the order I list them. Responses come back in the reverse order. So the first interceptor sees the request first and the response last.

<details>
<summary>Deeper answer</summary>

With `[authInterceptor, loadingInterceptor, errorInterceptor]`:

1. auth adds the token.
2. loading starts the spinner.
3. error passes the request on.
4. The backend sends it.
5. The response reaches error first, then loading, then auth.

So put logging and timing first, to measure the whole trip. Put the auth interceptor before a retry interceptor, so each retry carries the token.

</details>

**Follow-ups:**
- Where would you put a cache interceptor? (Early, so a cache hit skips the others.)

**Avoid saying:** "The order is random." It is fixed and you control it.

### Q7. How do you handle errors in one place but still let a screen show its own message?

**Say this first:** The error interceptor handles common cases, like 401, 0 and 500. Then it rethrows the error with `throwError`. A component can still add `catchError` for its own case, like showing "Order not found" for 404.

<details>
<summary>Deeper answer</summary>

If the interceptor returns `EMPTY` or `of(null)`, the error is swallowed. The calling code then thinks the call worked, which hides bugs. So rethrow by default.

For a 400 from ASP.NET Core, the body is often a `ProblemDetails` object with `title`, `status` and `errors`. A form can read `err.error.errors` and show each message under the right field.

Status `0` means the browser got no HTTP response at all. Common causes are no network, a CORS error or the API being down.

</details>

**Follow-ups:**
- What does status 0 mean?
- How do you show validation errors from the API next to form fields?

**Avoid saying:** "I put try-catch around `this.http.get`." The call is asynchronous, so try-catch does not catch the HTTP error.

### Q8. How do you refresh an expired token in an interceptor?

**Say this first:** When a call gets 401, the interceptor calls the refresh endpoint, gets a new token and retries the original call once. If five calls fail at the same time, they must share one refresh call, not start five.

<details>
<summary>Deeper answer</summary>

A short sketch (Angular 15 and later):

```typescript
export const refreshInterceptor: HttpInterceptorFn = (req, next) => {
  const auth = inject(AuthService);
  return next(addToken(req, auth.token())).pipe(
    catchError((err: HttpErrorResponse) => {
      // do not loop: a failed refresh call must not trigger another refresh
      if (err.status !== 401 || req.url.includes('/auth/refresh')) {
        return throwError(() => err);
      }
      // refresh() returns one shared call, for example with shareReplay(1)
      return auth.refresh().pipe(switchMap(token => next(addToken(req, token))));
    })
  );
};
```

`addToken` is a small helper that clones the request with the header. If the refresh call fails too, log the user out and send them to the login page.

Many teams keep the refresh token in an HttpOnly cookie that only the .NET API can read. The access token stays in memory.

</details>

**Follow-ups:**
- Why must the refresh call be shared?
- Why exclude the refresh URL? (Otherwise a failed refresh causes an endless loop.)

**Avoid saying:** "I refresh the token on a timer every 5 minutes." It is not enough alone. The token can still expire between ticks, and you refresh even when the user is idle.

### Q9. Why did my HTTP call not go out? Or why did it go out twice?

**Say this first:** HttpClient observables are cold. If nobody subscribes, no request is sent. If two places subscribe, two requests are sent.

<details>
<summary>Deeper answer</summary>

A common case is using `orders$ | async` twice in one template. That sends the call two times. Fix it with one `@if (orders$ | async; as orders)` block, a `toSignal()` value, or `shareReplay(1)` in the service.

The other case is a service method that returns the observable, but the component never subscribes. A save button then does nothing, and there is no error.

</details>

**Follow-ups:**
- What is the difference between a cold and a hot observable?
- What does `shareReplay(1)` do?

**Avoid saying:** "HttpClient sends the request when you call `get()`." It sends it on subscribe.

### Q10. How do you test a service or an interceptor that uses HttpClient?

**Say this first:** I use `provideHttpClientTesting()` and `HttpTestingController`. No real request is sent. I check the URL and headers of the request, then return fake data with `flush()`.

<details>
<summary>Deeper answer</summary>

```typescript
TestBed.configureTestingModule({
  providers: [
    provideHttpClient(withInterceptors([authInterceptor])), // must come first
    provideHttpClientTesting(),
  ],
});
const http = TestBed.inject(HttpClient);
const httpMock = TestBed.inject(HttpTestingController);

http.get('/api/orders').subscribe();
const req = httpMock.expectOne('/api/orders');
expect(req.request.headers.has('Authorization')).toBeTrue(); // Jasmine; Jest and Vitest use toBe(true)
req.flush([]);          // send a fake response
httpMock.verify();      // fail if any request was not handled
```

Older apps import `HttpClientTestingModule` instead. To test an error, use `req.flush('error', { status: 500, statusText: 'Server Error' })`.

</details>

**Follow-ups:**
- What does `verify()` check?

**Avoid saying:** "I call the real API in unit tests." That makes tests slow and flaky.

## Mistakes in real projects

1. **Token sent to every URL.** The JWT goes to third-party APIs too. Fix: check `req.url` before adding the header.
2. **Retrying POST calls.** A retry after a timeout can create a second order. Fix: retry only GET, or make the API idempotent with an idempotency key.
3. **Swallowing errors.** The interceptor returns `of(null)`, so screens show empty data and no message. Fix: rethrow with `throwError(() => err)`.
4. **Spinner as a boolean.** Two calls start, one ends, and the spinner hides too early. Fix: use a counter and `finalize`.
5. **`HttpClientModule` imported again in a lazy module.** That module gets a new HttpClient without the root interceptors. Fix: import it once at the root, or use `provideHttpClient()` once in `app.config.ts`.

## Compare with

| | Angular interceptor | .NET `DelegatingHandler` | ASP.NET Core middleware |
| --- | --- | --- | --- |
| Runs where | In the browser | In the .NET app, on outgoing calls | In the .NET API, on incoming requests |
| Wraps | Calls made with Angular HttpClient | Calls made with .NET `HttpClient` | Every request the API receives |
| Typical use | Add token, spinner, show errors | Add API key, retry with Polly | Logging, auth, error handling |
| Order | List order in, reverse order out | Handler chain order | Pipeline order in `Program.cs` |

## Where I used this

- Which interceptors did your app have? What did each one do?
- Did you ever fix a bug where the token was missing, or sent to the wrong URL?
- How did your app handle 401 and token refresh? Did you see many refresh calls at once?
- Did you move from `HttpClientModule` or class interceptors to `provideHttpClient` and functions during an upgrade?

## Remember this

- HttpClient is cold: no subscribe, no request. Two subscribes, two requests.
- Interceptors: list order for requests, reverse order for responses.
- Requests are immutable. Use `req.clone({ setHeaders: ... })`.
- Rethrow errors after handling them. Retry only GET calls.
- New style: `provideHttpClient(withInterceptors([...]))`. Old style: `HTTP_INTERCEPTORS` with `multi: true`.
