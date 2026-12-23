# Angular 22

> Type: Guide · Checked on: 2026-12-22

## In one line

Angular 22 made Signal Forms and resources stable, and made `OnPush` the default.

## Release facts

| Item | Value |
|---|---|
| Released | 3 June 2026 |
| Support | Active until June 2027, long-term until June 2028 |
| TypeScript | 6.0 (required) |
| Node.js | 22.22.3, 24.15 or 26 and later |

From version 22, major releases come about once a year.

## What changed that matters

- **`OnPush` is the default.** The old default is now called `Eager`. `ng update` adds `Eager` to components that did not set a strategy.
- **Signal Forms are stable.**
- **`resource`, `rxResource` and `httpResource` are stable.**
- **Angular Aria is stable.**
- **`HttpClient` uses `fetch` by default.** For upload progress, you need `withXhr()`.
- **`@Service()`** is a short form of `@Injectable({ providedIn: 'root' })`. Use `inject()` with it, not constructor injection.
- **Incremental hydration** is the default with server rendering.
- **Stricter templates** are on by default.
- **Router:** child routes now inherit parent parameters by default.
- **Template `?.`** now gives `undefined`, not `null`.

Check the official release notes for the full list.

### Code for the new defaults

```typescript
// OnPush is the default: update state with signals
export class ClockComponent {
  now = signal(new Date());
  constructor() {
    const id = setInterval(() => this.now.set(new Date()), 1000);
    inject(DestroyRef).onDestroy(() => clearInterval(id));
  }
}
```

```typescript
// @Service is short for a root injectable
@Service()
export class CartService {
  private http = inject(HttpClient);
}
```

```typescript
// keep the old XHR backend when you need upload progress
providers: [provideHttpClient(withXhr())]
```

```typescript
// load data when a signal changes
id = input.required<number>();
order = httpResource<Order>(() => `/api/orders/${this.id()}`);
// template: order.isLoading(), order.error(), order.value()
```

### Smaller changes that bite

- `canMatch` guard functions get a third parameter.
- `reportProgress` is deprecated for upload and download specific options.
- `withFetch()` and `withIncrementalHydration()` are deprecated, because they are now the defaults.
- Two components matching one element is now a build error.

## What interviewers ask

### Q1. What does the `OnPush` default change?

**Say this first:** A component updates when its inputs change, a signal it reads changes, or an event fires in it. Changing a plain field from a timer may not show. Signals solve this.

<details>
<summary>Deeper answer</summary>

Migrated apps keep the old behaviour through `ChangeDetectionStrategy.Eager`. You can remove it component by component. See [change detection](../07-angular/change-detection-zone-js-zoneless-onpush.md).

</details>

**Follow-ups:**
- What is `markForCheck()` for?

**Avoid saying:** "OnPush only reacts to inputs." Events, signals and the `async` pipe also count.

### Q2. What should you check before upgrading to 22?

**Say this first:** TypeScript 6 and a supported Node version. Then libraries, upload progress, router parameters and template null checks. I run tests after `ng update`.

<details>
<summary>Deeper answer</summary>

The router change has no automatic migration. Set `paramsInheritanceStrategy` to `'emptyOnly'` to keep the old behaviour.

</details>

**Follow-ups:**
- How do you update your pipeline for the new Node version?

**Avoid saying:** "`ng update` fixes everything." Some changes need manual review.

### Q3. When would you use `httpResource` instead of `HttpClient`?

**Say this first:** For reading data that depends on signals. It reloads when they change and gives loading and error states. For saving data, I still use `HttpClient`.

<details>
<summary>Deeper answer</summary>

`httpResource` is built on `HttpClient`, so interceptors still run.

</details>

**Follow-ups:**
- How do you cancel an old request?

**Avoid saying:** "Use it for POST updates." It is meant for loading data.

### Q4. A screen stopped updating after the upgrade to 22. Where do you look?

**Say this first:** At components that change plain fields in timers or callbacks. `OnPush` is now the default.

<details>
<summary>Deeper answer</summary>

Check that migration added `Eager` to old components. For new ones, use signals or the `async` pipe.

</details>

**Follow-ups:**
- What does `Eager` mean?

### Q5. What can the template `?.` change break?

**Say this first:** It now gives `undefined` rather than `null`. Code that compares with `=== null` can change.

<details>
<summary>Deeper answer</summary>

The update adds a helper around affected expressions to keep the old result. Remove it as you fix each case.

</details>

**Follow-ups:**
- What is the difference between `==` and `===`?

### Q6. How do you handle upload progress in 22?

**Say this first:** Add `withXhr()` to the HTTP provider, because `fetch` does not report upload progress.

<details>
<summary>Deeper answer</summary>

Test large file uploads after the upgrade. Server limits in ASP.NET Core still apply.

</details>

**Follow-ups:**
- How do you set a request size limit on the server?

### Q7. What would you tell a manager about upgrading to 22?

**Say this first:** It is the active release, with support to June 2028. The main work is TypeScript 6, Node and change detection checks.

<details>
<summary>Deeper answer</summary>

Give a staged plan: build agent, libraries, `ng update`, tests, then clean-up of `Eager`.

</details>

**Follow-ups:**
- How would you measure success?

### Q8. What is `injectAsync` for?

**Say this first:** It loads a heavy service only when needed. The code is not in the first download.

<details>
<summary>Deeper answer</summary>

It suits rarely used features such as export to a file. Show a loading state while it loads.

</details>

**Follow-ups:**
- How else can you reduce bundle size?

## Common mistakes

- Saying `OnPush` was already the default before 22.
- Leaving every component on `Eager` forever.
- Upgrading the app but not the Node version in the pipeline.
- Using `httpResource` to send updates.
- Ignoring the router parameter change, which has no automatic migration.

## Remember this

- Released June 2026; needs TypeScript 6.
- `OnPush` default, `Eager` is the old one.
- Signal Forms and resources are stable.
- `fetch` is the default for HTTP.
