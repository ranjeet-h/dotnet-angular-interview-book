# A slow Angular page and a large bundle

> Type: D · Level: Senior · Asked in: frontend, full stack · Checked on: 2026-12-22

A **bundle** is the JavaScript file the browser downloads for your app. Interviewers ask, "The page is slow. How do you fix it?"

## Ask first

- Is it slow to load the first time, or slow while you use it?
- Which page is slow? On which device and network?
- Did it start after a release or a new library?
- Is the time spent downloading, running JavaScript, or waiting for the API?

## The key decision

**Split the problem into loading and running.** A large bundle makes loading slow. Too much change detection or too many DOM elements make running slow.

**Change detection** is how Angular finds what changed and updates the screen.

## Big picture diagram

```mermaid
flowchart TD
    A[Page is slow] --> B{First load or in use?}
    B -->|First load| C[Check network tab and bundle size]
    C --> D[Lazy load routes, @defer, remove heavy libraries]
    B -->|In use| E[Record in Angular DevTools profiler]
    E --> F[OnPush, signals, track in lists, virtual scroll]
    B -->|Waiting on API| G[Fix the API or cache the data]
```

## Choices and trade-offs

| Fix | Helps | Trade-off |
|---|---|---|
| Lazy loading routes | First load | A small wait on first visit to a page |
| `@defer` (Angular 17+) | First load | Needs a good placeholder |
| `OnPush` change detection | Running | You must update data the right way |
| `track` in `@for` | Running | Needs a stable key |
| Virtual scroll (CDK) | Very long lists | Browser find does not see hidden rows |
| Server-side rendering | First paint | More server work and setup |

## Deep dive

### Measure the bundle

```text
ng build --stats-json
```

Open the stats file in an analyzer tool to see which libraries are largest. Also set **budgets** in `angular.json`, so the build warns or fails when size grows.

### Load less first

```typescript
// Angular 15 and later: load the reports code only when visited.
export const routes: Routes = [
  {
    path: 'reports',
    loadComponent: () => import('./reports.component').then(m => m.ReportsComponent),
  },
];
```

```html
<!-- Angular 17 and later: load the chart only when it scrolls into view. -->
@defer (on viewport) {
  <app-sales-chart />
} @placeholder {
  <p>Loading chart…</p>
}
```

### Do less work while running

```html
<!-- track keeps existing rows, so Angular does not rebuild the list. -->
@for (order of orders(); track order.id) {
  <app-order-row [order]="order" />
}
```

In older versions, use `*ngFor` with `trackBy`. Avoid method calls in templates, because they run on every check. Use a `pipe` or a `computed` signal.

See [Performance in Angular](../07-angular/performance-in-angular.md), [@defer](../07-angular/at-defer.md) and [Change detection](../07-angular/change-detection-zone-js-zoneless-onpush.md).

### On AngularJS

Too many watchers slow the digest cycle. Use one-time binding (`::`) and `track by` in `ng-repeat`.

### Likely follow-up questions

- **"Why did importing one function grow the bundle?"** Some libraries cannot be tree-shaken. **Tree shaking** removes unused code.
- **"What do Core Web Vitals measure?"** Loading (LCP), response to input (INP) and layout shifting (CLS).
- **"Would you turn on compression?"** Yes. Gzip or Brotli on the server shrinks the download.

## What can fail

- Testing only on a fast laptop and office network.
- Lazy loading a route, but importing its component elsewhere, so it stays in the main bundle.
- Using `OnPush` and then changing an array in place. The screen does not update.

## Good vs average answer

| Average answer | Good answer |
|---|---|
| "I will use lazy loading." | "I first check if it is load time or run time." |
| "I will use OnPush everywhere." | "I profile and fix the components that cost most." |
| Stops at the change | Sets a size budget to stop it returning |

## Remember this

- Loading slow and running slow need different fixes.
- Measure with the network tab and Angular DevTools.
- Lazy load routes and defer heavy parts.
- Use `track` and avoid method calls in templates.
- Set bundle budgets.
