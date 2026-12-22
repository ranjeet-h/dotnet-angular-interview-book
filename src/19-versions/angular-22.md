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

## Remember this

- Released June 2026; needs TypeScript 6.
- `OnPush` default, `Eager` is the old one.
- Signal Forms and resources are stable.
- `fetch` is the default for HTTP.
