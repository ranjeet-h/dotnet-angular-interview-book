# Testing Angular components, services and HTTP calls

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

An order page has a Cancel button. A developer renames a field from `canCancel` to `isCancellable` in the API model. They forget one template. Now the button never shows. All tests are green, because they only check that the component "should create".

A useful test acts like a user. It gives the component an order, looks for the button and clicks it. It also checks the HTTP call without a real server. This page shows how to write such tests.

## The idea in plain words

Think of a driving test on a closed practice track.

- The **car** is your component or service. It is the real one.
- The **track** is TestBed. It gives the car a small, safe world.
- The **cones and dummy signals** are fake services. You control them.
- The **examiner** watches what the car does. The examiner does not open the engine.

A good Angular test uses the real component with fake outside parts. It checks what the user sees or what goes out to the server.

A **component test** creates a component with its template and checks its behaviour. A **fixture** is the test wrapper around that component. It gives you the component, its HTML and control over rendering.

## How it works

A component test has five steps.

1. **Set up.** Tell TestBed which fakes to use in `providers`.
2. **Create.** Call `TestBed.createComponent(OrderCard)`. You get a fixture.
3. **Give inputs.** Call `fixture.componentRef.setInput('order', order)`.
4. **Render.** Call `await fixture.whenStable()` or `fixture.detectChanges()`. Until then, the HTML is not up to date.
5. **Act and check.** Click a button, render again, and check the text or the output.

An HTTP test replaces the network. Angular gives you a class called `HttpTestingController`. It catches each request and lets you send back any answer.

```mermaid
sequenceDiagram
    participant T as Test
    participant S as OrderApi service
    participant H as HttpClient
    participant C as HttpTestingController
    T->>S: getOrders('open')
    S->>H: GET /api/orders?status=open
    H->>C: request is caught, no network
    T->>C: expectOne(url)
    T->>C: flush(fake data)
    C-->>S: fake response
    S-->>T: orders
    T->>C: verify() - no extra requests
```

### detectChanges or whenStable?

**Change detection** is the step where Angular updates the HTML from your data.

- `fixture.detectChanges()` updates the HTML now. Older tests use it everywhere.
- `await fixture.whenStable()` waits until Angular has no more work. The Angular docs prefer it for zoneless apps. It is closer to how the real app works.

In zone-based tests, call `fixture.detectChanges()` first. Automatic detection is off there by default.

## Code you would write at work

The examples are for Angular 19 and later, where components are standalone by default. They use signal inputs and outputs. The checks work in both Jasmine and Vitest.

**The component:**

```typescript
// order-card.ts
@Component({
  selector: 'app-order-card',
  template: `
    <h3>{{ order().title }}</h3>
    @if (order().canCancel) {
      <button type="button" (click)="cancelled.emit(order().id)">Cancel</button>
    }
  `,
})
export class OrderCard {
  readonly order = input.required<Order>();
  readonly cancelled = output<number>();
}
```

**The component test:**

```typescript
// order-card.spec.ts
async function render(order: Order) {
  const fixture = TestBed.createComponent(OrderCard);
  fixture.componentRef.setInput('order', order); // set required inputs before the first render
  fixture.detectChanges();
  await fixture.whenStable();
  return { fixture, html: fixture.nativeElement as HTMLElement };
}

describe('OrderCard', () => {
  it('sends the order id when Cancel is clicked', async () => {
    const { fixture, html } = await render({ id: 7, title: 'Books', canCancel: true });
    let cancelledId: number | undefined;
    fixture.componentInstance.cancelled.subscribe(id => (cancelledId = id));

    html.querySelector('button')!.click(); // act like the user, do not call emit yourself

    expect(cancelledId).toBe(7);
  });

  it('hides Cancel when the order cannot be cancelled', async () => {
    const { html } = await render({ id: 7, title: 'Books', canCancel: false });

    expect(html.querySelector('button')).toBeNull();
  });
});
```

**The HTTP service and its test:**

```typescript
// order-api.ts
@Injectable({ providedIn: 'root' })
export class OrderApi {
  private readonly http = inject(HttpClient);

  getOrders(status: string): Observable<Order[]> {
    return this.http.get<Order[]>('/api/orders', { params: { status } });
  }
}

// order-api.spec.ts
describe('OrderApi', () => {
  let api: OrderApi;
  let httpTesting: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()], // this order matters
    });
    api = TestBed.inject(OrderApi);
    httpTesting = TestBed.inject(HttpTestingController);
  });

  afterEach(() => httpTesting.verify()); // fails if a request was not expected

  it('asks for orders with the given status', async () => {
    const result = firstValueFrom(api.getOrders('open')); // subscribes, so the request starts

    const req = httpTesting.expectOne('/api/orders?status=open');
    expect(req.request.method).toBe('GET');
    req.flush([{ id: 1, title: 'Books', canCancel: true }]); // the fake answer

    expect((await result).length).toBe(1);
  });

  it('passes a server error to the caller', () => {
    let status = 0;
    api.getOrders('open').subscribe({ error: (e: HttpErrorResponse) => (status = e.status) });

    httpTesting.expectOne('/api/orders?status=open')
      .flush('Failed', { status: 500, statusText: 'Server Error' });

    expect(status).toBe(500);
  });
});
```

**A page component with a fake service.** The page test does not repeat the HTTP test:

```typescript
it('shows a message when loading fails', async () => {
  const fakeApi = { getOrders: () => throwError(() => new Error('offline')) };
  TestBed.configureTestingModule({
    providers: [{ provide: OrderApi, useValue: fakeApi }],
  });
  const fixture = TestBed.createComponent(OrdersPage);
  fixture.detectChanges();
  await fixture.whenStable();

  const alert = (fixture.nativeElement as HTMLElement).querySelector('[role="alert"]');
  expect(alert?.textContent).toContain('Could not load orders');
});
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | `angular-mocks` with `$httpBackend.expectGET(...)` and `$httpBackend.flush()`. Controllers are created with `$controller`. | "`$httpBackend` did the same job that `HttpTestingController` does now." |
| Angular 4.3 to 14 | `HttpClientTestingModule` in `imports`. Components go in `declarations`. | "In our module-based app, we imported `HttpClientTestingModule`." |
| Angular 14.1 and later | `componentRef.setInput()` sets inputs the right way, also for OnPush and signal inputs. | "I use `setInput`, because it also marks an OnPush component for checking." |
| Angular 15 and later | `provideHttpClient()` and `provideHttpClientTesting()` in `providers`. Standalone components need no `declarations`. The old module was deprecated later. | "New tests use provider functions." |
| Angular 21 and later | New apps are zoneless and use Vitest. Tests use `await fixture.whenStable()`. `fakeAsync` needs zone.js. | "In zoneless tests, I wait for `whenStable` and use Vitest fake timers." |

## Interview questions

### Q1. How do you test an Angular component?

**Say this first:** I create it with TestBed and replace its services with fakes. I set the inputs and render it. Then I act like a user, for example click a button, and I check the HTML or the output.

<details>
<summary>Deeper answer</summary>

There are three levels:

1. **Class only.** Test methods without the template. It is fast, but it misses template bugs.
2. **With the template.** This is the normal choice. It checks bindings, conditions and events.
3. **With real child components.** It is closer to the real page, but it needs more setup.

I choose level 2 for most components. I find elements by role, label or a `data-testid` attribute. CSS class names change often, so I avoid them.

</details>

**Follow-ups:**
- What is the difference between `nativeElement` and `debugElement`?
- How do you test a component with an OnPush strategy?

**Avoid saying:** "I check that the component is truthy." That is the test that the CLI writes for you.

### Q2. What does fixture.detectChanges() do, and when do you call it?

**Say this first:** It runs change detection, so the HTML shows the latest data. The first call also runs `ngOnInit`. I call it after I create the component and after I change data. In zoneless tests, I prefer `await fixture.whenStable()`.

<details>
<summary>Deeper answer</summary>

`createComponent` creates the class. In a zone-based test, `ngOnInit` has not run yet. This gives you time to set inputs and fakes.

A common bug is to click a button and check the text at once. The data changed, but the HTML did not. Render again before you check.

You can also turn on `fixture.autoDetectChanges()`. Then Angular renders by itself, as in the real app. In zoneless tests, this is the default.

</details>

**Follow-ups:**
- What is the `ExpressionChangedAfterItHasBeenChecked` error?
- Why does a test with OnPush show old data?

**Avoid saying:** "I call it many times until the test passes." You should know which change needs it.

### Q3. How do you test a service that makes HTTP calls?

**Say this first:** I use `provideHttpClientTesting` and `HttpTestingController`. I call the service, expect one request, check its URL and method, and send a fake response with `flush`. At the end, `verify` checks that there were no extra calls.

<details>
<summary>Deeper answer</summary>

Points that interviewers like:

- An `HttpClient` Observable is **cold**. No request starts until you subscribe. If you forget to subscribe, `expectOne` fails with "found none".
- `expectOne` fails for zero matches and also for two or more.
- `expectNone(url)` checks that no call was made.
- `match(...)` returns all matching requests.
- `req.flush(body, { status, statusText })` sends an HTTP error.
- `req.error(new ProgressEvent('error'))` acts like a lost network.

</details>

**Follow-ups:**
- Why must `provideHttpClientTesting` come after `provideHttpClient`? (it replaces the backend that the first one sets)
- How do you check the request body? (`req.request.body`)

**Avoid saying:** "I call the real API from the unit test." That is slow, and it fails when the server is down.

### Q4. How do you test an HTTP interceptor?

**Say this first:** I register the interceptor in `provideHttpClient`, make any request, and look at the caught request. For an auth interceptor, I check the `Authorization` header.

<details>
<summary>Deeper answer</summary>

```typescript
it('adds the token to API calls', () => {
  TestBed.configureTestingModule({
    providers: [
      provideHttpClient(withInterceptors([authInterceptor])),
      provideHttpClientTesting(),
      { provide: AuthService, useValue: { token: () => 'abc' } }, // no real login
    ],
  });

  TestBed.inject(HttpClient).get('/api/orders').subscribe();

  const req = TestBed.inject(HttpTestingController).expectOne('/api/orders');
  expect(req.request.headers.get('Authorization')).toBe('Bearer abc');
  req.flush([]);
});
```

Also test the other side. A call to another website must **not** carry the token. That is a security check.

See [HttpClient and interceptors](../07-angular/httpclient-and-interceptors.md) for the interceptor itself.

</details>

**Follow-ups:**
- How do you test a token refresh after a 401? (flush 401, expect the refresh call, then expect the retry)
- How do you test an old class-based interceptor? (`withInterceptorsFromDi()` and `HTTP_INTERCEPTORS`)

**Avoid saying:** "I call the interceptor function and mock everything." It works, but the real pipeline gives a better test.

### Q5. How do you test inputs and outputs?

**Say this first:** I set inputs with `fixture.componentRef.setInput`. For outputs, I subscribe to the output, click the button and check the value I received.

<details>
<summary>Deeper answer</summary>

Why not set the field directly? A signal input is read-only, so you cannot assign it. For old `@Input()` fields, a direct change does not call `ngOnChanges`. It also does not mark an OnPush component as changed. `setInput` handles all of this.

Another way is a **test host**. It is a small component that uses yours in its template:

```typescript
@Component({
  imports: [OrderCard],
  template: `<app-order-card [order]="order" (cancelled)="lastId = $event" />`,
})
class TestHost {
  order = { id: 7, title: 'Books', canCancel: true };
  lastId = 0;
}
```

Use a host to test projected content or a directive.

</details>

**Follow-ups:**
- How do you test a directive? (use it in a host component)
- How do you test `ng-content`?

**Avoid saying:** "I set `component.order = ...` always." It fails for signal inputs.

### Q6. How do you handle child components in a test?

**Say this first:** If the child is simple, I use the real one. If it is heavy or makes its own calls, I replace it with a small fake that has the same selector.

<details>
<summary>Deeper answer</summary>

For a standalone component:

```typescript
@Component({ selector: 'app-sales-chart', template: '' })
class FakeSalesChart { readonly data = input<number[]>([]); } // same selector and input

TestBed.overrideComponent(DashboardPage, {
  remove: { imports: [SalesChart] },
  add: { imports: [FakeSalesChart] },
});
```

Another way is `NO_ERRORS_SCHEMA`. It tells Angular to ignore unknown tags. Be careful, because it also hides real spelling mistakes in the template.

This is often called a **shallow test**: the parent is real and the children are fake.

</details>

**Follow-ups:**
- What does `NO_ERRORS_SCHEMA` hide?
- What are component harnesses? (Angular CDK helpers that drive a Material component without knowing its HTML)

**Avoid saying:** "I always use `NO_ERRORS_SCHEMA`." It makes the tests blind to template errors.

### Q7. How do you test routing and guards?

**Say this first:** For a guard, I run it inside `TestBed.runInInjectionContext` with a fake auth service. For a routed page, I use `provideRouter` with `RouterTestingHarness` and check the final URL.

<details>
<summary>Deeper answer</summary>

```typescript
it('sends a guest to the login page', async () => {
  TestBed.configureTestingModule({
    providers: [
      provideRouter([
        { path: 'orders', component: OrdersPage, canActivate: [authGuard] },
        { path: 'login', component: LoginPage },
      ]),
      { provide: AuthService, useValue: { isLoggedIn: () => false } },
    ],
  });
  const harness = await RouterTestingHarness.create();

  await harness.navigateByUrl('/orders');

  expect(TestBed.inject(Router).url).toBe('/login'); // the guard returned a UrlTree
});
```

`RouterTestingHarness` came in Angular 15.2. Older tests use `RouterTestingModule`, which is now deprecated.

</details>

**Follow-ups:**
- How do you fake a route parameter? (provide `ActivatedRoute`, or navigate to the real URL)
- How do you test a resolver?

**Avoid saying:** "Guards cannot be unit tested." They are plain functions.

### Q8. How do you test a component that uses signals?

**Say this first:** A signal is easy to test. I call it and check the value. For the template, I change the signal, wait for `fixture.whenStable`, and check the HTML.

<details>
<summary>Deeper answer</summary>

- **`computed`:** set the source signal and read the computed one. It updates when you read it. No rendering is needed.
- **`effect`:** it runs later, not at once. Render the fixture, or call `TestBed.tick()` in Angular 20 and later. Then check the result.
- **`httpResource`:** it uses `HttpClient`, so `HttpTestingController` works. The request starts from an effect. So run the effects first, then call `expectOne`, `flush` and wait for `whenStable`.

```typescript
it('updates the total', () => {
  const cart = TestBed.inject(CartStore);

  cart.items.set([{ price: 100, qty: 2 }]);

  expect(cart.total()).toBe(200); // computed signal, read directly
});
```

</details>

**Follow-ups:**
- Why does an effect not run right after `set`?
- How do you test an RxJS stream with timing? (fake timers, or the RxJS `TestScheduler`)

**Avoid saying:** "Signals need special mocks." You can use the real signal.

### Q9. How do you test a reactive form?

**Say this first:** I set values on the form and check `valid` and the errors. Then I test the template: type an invalid value, and check that the message shows and that submit does not call the service.

<details>
<summary>Deeper answer</summary>

```typescript
const box = html.querySelector<HTMLInputElement>('input[type="email"]')!;
box.value = 'not-an-email';
box.dispatchEvent(new Event('input')); // Angular listens to this event
box.dispatchEvent(new Event('blur'));  // marks the field as touched
fixture.detectChanges();

expect(html.textContent).toContain('Enter a valid email');
```

Setting `value` alone does nothing. Angular updates the form only when the `input` event comes.

A custom validator is a plain function. Test it alone with `new FormControl('text')`.

</details>

**Follow-ups:**
- How do you test an async validator? (fake timers plus `HttpTestingController`)
- How is a template-driven form different? (it sets up later, so wait for `whenStable`)

**Avoid saying:** "I test only the form model." The message in the template can still be broken.

## Mistakes in real projects

1. **No `httpTesting.verify()`.** The component calls the API twice, and no test sees it. Fix: call `verify` in `afterEach`.
2. **Checking the HTML before rendering.** The test sees old text. Fix: render again after each change.
3. **Real services in a component test.** One change in a service breaks 30 tests. Fix: provide a fake for services that call outside.
4. **Tests tied to HTML details.** A test looks for `div > div > .btn-2`. A small redesign breaks it. Fix: find elements by role, label or `data-testid`.
5. **A fake that does not match the real service.** The method was renamed, but the fake still has the old name. Fix: type the fake, for example with `Pick<OrderApi, 'getOrders'>`.

## Compare with

| | Class-only test | Component test with template | End-to-end test |
| --- | --- | --- | --- |
| What runs | Only the TypeScript class | Component and its HTML | Real app, API and browser |
| Speed | Fastest | Fast | Slow |
| Finds template bugs | No | Yes | Yes |
| Network | None | Faked | Real, or partly faked |
| Good for | Hard logic | Most components | A few key journeys |

See also [Angular unit tests: Jasmine, Karma and Vitest](angular-unit-tests-jasmine-karma-and-vitest.md) for the tools, and [End-to-end tests: Playwright, Cypress, Selenium](end-to-end-tests-playwright-cypress-selenium.md).

## Where I used this

- Pick one component you own. Which user action would you test first?
- How did your project fake HTTP calls: `HttpTestingController`, `$httpBackend` or a fake service?
- Did a test ever fail only on the build server? What was the cause?
- Which tests did you delete because they broke on every small change?

## Remember this

- Real component, fake outside parts. Act like a user and check what shows.
- Create, set inputs, render, act, render again, check.
- `HttpTestingController`: `expectOne`, `flush`, `verify`.
- `provideHttpClient()` first, then `provideHttpClientTesting()`.
- Zoneless tests: prefer `await fixture.whenStable()`.
