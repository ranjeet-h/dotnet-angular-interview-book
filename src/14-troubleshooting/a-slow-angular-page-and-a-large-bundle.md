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

### A worked example

These are example numbers. The first screen takes 6 seconds on a normal mobile network.

| Finding | Size or time | Fix |
|---|---|---|
| Initial bundle | 2.4 MB | Lazy load routes |
| A chart library in the main bundle | 700 KB | `@defer` the chart |
| A full date library for one format call | 200 KB | Use `DatePipe` |
| API call made after the page renders | 1.2 s | Start it in the route resolver or cache it |

Fix the largest items first, then measure again on the same network setting.

### Budgets that stop it coming back

```json
"budgets": [
  { "type": "initial", "maximumWarning": "500kB", "maximumError": "1MB" },
  { "type": "anyComponentStyle", "maximumWarning": "4kB", "maximumError": "8kB" }
]
```

This goes under the production configuration in `angular.json`. The build in Azure DevOps then fails when a change crosses the error limit.

### Preload and images

```typescript
// Lazy routes load quietly after the first screen is ready.
bootstrapApplication(AppComponent, {
  providers: [provideRouter(routes, withPreloading(PreloadAllModules))],
});
```

```html
<!-- Angular 15 and later. Set the size, so the page does not jump. -->
<img ngSrc="assets/banner.jpg" width="1200" height="400" priority />
```

Use `priority` only for the main image seen first.

### A component that does too much work

```typescript
@Component({
  selector: 'app-order-list',
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './order-list.component.html',
})
export class OrderListComponent {
  orders = signal<Order[]>([]);

  // computed runs again only when orders changes, not on every check.
  total = computed(() => this.orders().reduce((sum, o) => sum + o.amount, 0));

  add(order: Order) {
    // A new array, so OnPush and signals notice the change.
    this.orders.update(list => [...list, order]);
  }
}
```

```html
<cdk-virtual-scroll-viewport itemSize="48" class="list">
  <div *cdkVirtualFor="let order of orders(); trackBy: trackById">{{ order.name }}</div>
</cdk-virtual-scroll-viewport>
```

The viewport needs a fixed height in CSS. Only the visible rows exist in the DOM.

### Leaks also make a page slow

A page that gets slower the longer it is used often leaks subscriptions.

```typescript
private destroyRef = inject(DestroyRef);

ngOnInit() {
  interval(5000)
    .pipe(takeUntilDestroyed(this.destroyRef))   // Angular 16 and later
    .subscribe(() => this.refresh());
}
```

Before Angular 16, use `takeUntil` with a subject that fires in `ngOnDestroy`.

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

## Interview questions

### Q1. The page takes 8 seconds to open. What do you do first?

**Say this first:** I open the network and performance tabs with a slow network setting. I check if the time is download, script or API.

<details>
<summary>Deeper answer</summary>

Then I look at the bundle stats for big libraries. I fix the biggest cost and measure again.

</details>

**Follow-ups:**
- Which tool shows what is inside the bundle?
- What changes if only one page is slow?

### Q2. What does lazy loading do?

**Say this first:** It splits the code, so a route's code downloads only when the user goes there.

<details>
<summary>Deeper answer</summary>

`loadComponent` or `loadChildren` creates a separate chunk. A normal import of the same component elsewhere pulls it back into the main bundle.

</details>

**Follow-ups:**
- What is preloading?

### Q3. How is `@defer` different from lazy routes?

**Say this first:** A lazy route splits by page. `@defer` splits part of a template, such as a chart below the fold.

<details>
<summary>Deeper answer</summary>

It has triggers such as `on viewport`, `on idle` and `on interaction`. Add a placeholder with the same size, so the layout does not move. It needs Angular 17 or later.

</details>

**Follow-ups:**
- What must be true for the deferred component to be split out?

### Q4. When does `OnPush` check a component?

**Say this first:** When an input reference changes, an event fires in it, a signal it reads changes, or it is marked.

<details>
<summary>Deeper answer</summary>

Changing an array with `push` keeps the same reference, so the view may not update. The `async` pipe marks the view for you. From Angular 22, `OnPush` is the default for components that set no strategy.

</details>

**Follow-ups:**
- What does `markForCheck` do?

**Avoid saying:** "OnPush makes everything fast." It helps only when checking is the cost.

### Q5. Why is a method call in a template a problem?

**Say this first:** Angular runs it on every check. A slow method then runs many times a second.

<details>
<summary>Deeper answer</summary>

Use a `computed` signal or a pure pipe. Both reuse the result when the input did not change.

</details>

**Follow-ups:**
- What is a pure pipe?

### Q6. What are Core Web Vitals?

**Say this first:** Three user measures: loading (LCP), response to input (INP) and layout shift (CLS).

<details>
<summary>Deeper answer</summary>

Common "good" targets are LCP within 2.5 seconds, INP within 200 ms and CLS within 0.1. Measure with real user data when you can.

</details>

**Follow-ups:**
- What causes layout shift?

### Q7. Would server-side rendering fix a slow page?

**Say this first:** It can show content sooner. It does not reduce the JavaScript the page still needs.

<details>
<summary>Deeper answer</summary>

It adds a server to run and code that must work without `window`. For an internal admin app it is often not worth it.

</details>

**Follow-ups:**
- What is hydration?

### Q8. The page is fine at first and gets slower after an hour of use. Why?

**Say this first:** Something piles up: subscriptions, timers, event listeners or an ever-growing list.

<details>
<summary>Deeper answer</summary>

I take two heap snapshots in Chrome DevTools, before and after moving between screens. I look for detached DOM nodes and components that should be gone. The fix is to clean up when the component is destroyed. The `async` pipe does this for you.

</details>

**Follow-ups:**
- Which subscriptions complete by themselves?

### Q9. An old AngularJS screen with 3,000 rows is slow. What would you do?

**Say this first:** Page the data first, then cut watchers with one-time binding and `track by`.

<details>
<summary>Deeper answer</summary>

Each binding adds a watcher, and every digest checks them all. Ten bindings on 3,000 rows is 30,000 watchers. Show 50 rows at a time. Move that screen to Angular when the migration plan reaches it.

</details>

**Follow-ups:**
- What starts a digest cycle?

## Common mistakes

- Measuring the development build. Always measure the production build.
- Putting a heavy library in a shared module that every page imports.
- Loading thousands of rows without paging or virtual scroll.
- Using `track $index` on a list that reorders.
- Importing whole icon or utility libraries for one item.

## Remember this

- Loading slow and running slow need different fixes.
- Measure with the network tab and Angular DevTools.
- Lazy load routes and defer heavy parts.
- Use `track` and avoid method calls in templates.
- Set bundle budgets.
