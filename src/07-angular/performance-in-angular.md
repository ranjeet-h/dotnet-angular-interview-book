# Performance in Angular

> Type: A · Level: Mid · Asked in: frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

The orders screen shows 2,000 rows. Typing in the filter box feels slow. Scrolling stutters. The first load takes 8 seconds on a mobile phone, because the app downloads 4 MB of JavaScript.

Users do not care which framework you used. They feel the delay. Interviewers ask about performance to see if you can find the real cause and fix it, not only list tricks.

## The idea in plain words

Think of a toll plaza on a highway. Traffic gets slow for three reasons:

- Too few lanes are open, so cars wait. In Angular, too much JavaScript must download before the page works.
- The staff check every car in every lane again and again, even cars that already paid. In Angular, change detection checks components that did not change.
- Trucks with heavy loads block a lane. In Angular, heavy work runs on the main thread and freezes the screen.

The fix is different for each cause. So you first find which one you have.

**Performance work** in Angular has three parts. Make the first load small. Make updates check less. Keep heavy work off the main thread.

## How it works

1. **Measure first.** Use Chrome DevTools: the Lighthouse panel for load speed, the Performance panel for slow clicks and the Network panel for big files. Use the Angular DevTools extension to see which components change detection checks, and how long each takes.
2. **Make the first load small.**
   - **Lazy load routes**, so each page's code downloads only when the user opens it.
   - Use **`@defer`** for heavy parts of a page, like a chart.
   - Remove large libraries, or import only the parts you use.
   - Set **budgets** in `angular.json`, so the build warns or fails when a bundle grows too big.
3. **Make updates check less.**
   - Use **OnPush** change detection. Angular then checks a component only when its inputs change, an event fires inside it, or a signal it reads changes.
   - Use **signals**, so Angular knows exactly what changed.
   - Use `track` in `@for` (or `trackBy` in `*ngFor`), so Angular reuses DOM rows instead of rebuilding them.
   - Use **pure pipes** or `computed` instead of calling methods in templates.
4. **Keep heavy work off the screen.**
   - Show long lists with **virtual scrolling** or server-side paging.
   - Debounce fast events like typing.
   - Move heavy calculations to a Web Worker.
5. **Measure again.** Compare the numbers before and after. Without numbers, you cannot prove the fix worked.

Google's **Core Web Vitals** are three numbers that measure real user experience:

| Metric | What it measures | Good value |
| --- | --- | --- |
| LCP (Largest Contentful Paint) | How fast the main content appears | 2.5 seconds or less |
| INP (Interaction to Next Paint) | How fast the page reacts to a click or key | 200 ms or less |
| CLS (Cumulative Layout Shift) | How much the page jumps while loading | 0.1 or less |

## Code you would write at work

**OnPush with signals** (Angular 17 and later):

```typescript
@Component({
  selector: 'app-order-row',
  changeDetection: ChangeDetectionStrategy.OnPush, // the default from Angular 22
  template: `<span>{{ order().id }}</span> <span>{{ total() | currency: 'INR' }}</span>`,
})
export class OrderRowComponent {
  order = input.required<Order>();
  total = computed(() => this.order().lines.reduce((s, l) => s + l.price * l.qty, 0)); // cached
}
```

**track in `@for`** (Angular 17 and later), and the older `trackBy`:

```html
<!-- new syntax: track is required -->
@for (order of orders(); track order.id) {
  <app-order-row [order]="order" />
}

<!-- old syntax: trackBy is optional, but without it a new array rebuilds every row -->
<app-order-row *ngFor="let order of orders; trackBy: trackById" [order]="order"></app-order-row>
```

`trackById(index: number, order: Order) { return order.id; }` goes in the component class.

**Lazy routes and preloading:**

```typescript
export const routes: Routes = [
  { path: 'orders', loadComponent: () => import('./orders/orders.component').then(m => m.OrdersComponent) },
  { path: 'admin', loadChildren: () => import('./admin/admin.routes').then(m => m.ADMIN_ROUTES) },
];

// app.config.ts: download other lazy routes in the background after the first page loads
provideRouter(routes, withPreloading(PreloadAllModules))
```

**Budgets in `angular.json`:**

```json
"budgets": [
  { "type": "initial", "maximumWarning": "500kB", "maximumError": "1MB" },
  { "type": "anyComponentStyle", "maximumWarning": "4kB", "maximumError": "8kB" }
]
```

**Virtual scrolling** with the Angular CDK, for a long list:

```html
<!-- only the rows on screen exist in the DOM; itemSize is the row height in pixels -->
<cdk-virtual-scroll-viewport itemSize="48" style="height: 600px">
  <div *cdkVirtualFor="let order of orders; trackBy: trackById">{{ order.id }}</div>
</cdk-virtual-scroll-viewport>
```

**Optimized images** (Angular 15 and later):

```html
<!-- ngSrc lazy-loads by default and warns about missing sizes; priority marks the LCP image -->
<img ngSrc="/assets/banner.webp" width="1200" height="400" priority alt="Diwali sale banner" />
```

**Work that should not trigger change detection** (zone.js apps):

```typescript
private zone = inject(NgZone);

ngOnInit() {
  this.zone.runOutsideAngular(() => {
    // mousemove fires many times a second; do not run change detection each time
    window.addEventListener('mousemove', e => this.trackPointer(e));
  });
}
```

**Finding what makes the bundle big:**

```bash
ng build --source-map
npx source-map-explorer "dist/my-app/browser/*.js"   # older builders write to dist/my-app/
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | The digest cycle checks every watcher, many times. Fewer watchers means faster. Use one-time binding `{{ ::name }}`, `track by` in `ng-repeat` and less `$scope.$watch`. | "In AngularJS, I reduced watchers with one-time binding and `track by`." |
| Angular 2 to 8 | View Engine compiler. OnPush, `trackBy`, lazy `loadChildren` and AOT builds are the main tools. | "OnPush, trackBy and lazy modules were the standard fixes." |
| Angular 9 to 13 | Ivy becomes the default in 9, with smaller bundles and better tree-shaking. AOT is the default. `ng build` uses the production setup by default from 12. View Engine is removed in 13. | "Ivy made bundles smaller. AOT is the normal build." |
| Angular 14 to 16 | Standalone components make lazy loading single components easy with `loadComponent`. `NgOptimizedImage` is stable in 15. Signals arrive in 16. | "We lazy load single components now, not only modules." |
| Angular 17 | `@defer` blocks. Built-in `@for` with required `track`. The esbuild-based application builder is the default for new projects, with much faster builds. | "Angular 17 made `@defer` and track part of the template." |
| Angular 18 to 21 | Zoneless change detection: experimental in 18, stable in 20.2, default for new apps in 21. Incremental hydration is stable in 20. | "Zoneless apps skip zone.js, so they run fewer checks and ship less code." |
| Angular 22 and later | OnPush is the default strategy for new components. The old Default strategy is called `Eager`. | "OnPush is now the default, so new components get its speed without extra code." |

## Interview questions

### Q1. An Angular screen is slow. How do you find the cause?

**Say this first:** I measure before I change anything. I check if the problem is the first load, a slow click or slow scrolling. Then I use Lighthouse, the Chrome Performance panel and Angular DevTools to find the exact cause.

<details>
<summary>Deeper answer</summary>

My steps:
1. **Slow first load:** check the Network panel for large JavaScript files and slow API calls. Check bundle sizes with `source-map-explorer`.
2. **Slow click or typing:** record in the Performance panel. Look for long tasks over 50 ms. Use the Angular DevTools profiler to see how many change detection cycles run and which components take longest.
3. **Slow API:** the problem may be the .NET API or a SQL query, not Angular. Check the response time in the Network panel first.

Then I fix the biggest cause and measure again.

</details>

**Follow-ups:**
- What is a long task? (Any work on the main thread longer than 50 ms. It blocks clicks and typing.)
- What are Core Web Vitals?

**Avoid saying:** "I would add OnPush everywhere." It may help, but you must first know where the time goes.

### Q2. What is OnPush change detection, and how does it help?

**Say this first:** With OnPush, Angular skips a component unless something tells it to check. That can be a new input reference, an event inside it, an `async` pipe value or a signal it reads. Other components are skipped. On a big screen, this saves a lot of work.

<details>
<summary>Deeper answer</summary>

With the old Default strategy, every change detection cycle checks every component. A mouse click anywhere re-checks the whole tree.

OnPush needs immutable data. If the parent changes `order.status` in place, the child is not checked, because the reference is the same. Pass a new object instead: `{ ...order, status: 'Paid' }`.

Signals work well with OnPush. When a signal that a template reads changes, Angular marks that component for check. From Angular 22, OnPush is the default for new components. The page on change detection covers this in detail.

</details>

**Follow-ups:**
- What does `markForCheck()` do?
- Why does OnPush need immutable data?

**Avoid saying:** "OnPush stops change detection." It runs it less often, only when needed.

### Q3. Why do `track` and `trackBy` matter?

**Say this first:** They tell Angular how to know each item in a list, usually by id. When the list changes, Angular reuses the DOM rows for items it already knows. Without them, a new array from the API makes Angular destroy and rebuild every row.

<details>
<summary>Deeper answer</summary>

Rebuilding the DOM is slow. It also loses state inside the rows, like focus, text a user typed or an open dropdown.

In `*ngFor`, `trackBy` is optional, so many old apps miss it. In `@for`, `track` is required. Use a stable unique id. `track $index` is allowed, but it does not help when items are added, removed or reordered.

</details>

**Follow-ups:**
- When is `track $index` acceptable? (For a static list that never reorders.)

**Avoid saying:** "trackBy makes the API call faster." It only affects how the DOM is updated.

### Q4. How do you reduce the bundle size?

**Say this first:** I lazy load routes and heavy components, so the first page downloads only what it needs. I check which libraries are big with a bundle analyzer and replace or trim them. I also set budgets in `angular.json` so the build warns when size grows.

<details>
<summary>Deeper answer</summary>

Common wins:
- Lazy routes with `loadComponent` and `loadChildren`.
- `@defer` for charts, editors and maps.
- Replace `moment` with a smaller date library or the built-in `Intl` API.
- Import single functions, like `import debounce from 'lodash-es/debounce'`, instead of all of lodash.
- Remove unused Angular Material modules or components.
- Check that a shared component did not pull a big library into the main bundle.

Production builds already use AOT, minification and tree-shaking. **Tree-shaking** means the build removes code that nothing imports.

On the server side, the .NET API or Azure should send files with Brotli or gzip compression. A CDN like Azure Front Door can serve them from a city near the user.

</details>

**Follow-ups:**
- What is the difference between the initial bundle and lazy chunks?
- What is tree-shaking, and what can stop it from working?

**Avoid saying:** "We use `ng build --prod`." That flag is from old versions. Since Angular 12, `ng build` uses production settings by default.

### Q5. What is lazy loading, and what are preloading strategies?

**Say this first:** Lazy loading means a route's code downloads only when the user opens that route. Preloading downloads lazy routes in the background after the first page is ready. Then the next page opens fast, but the first load stays small.

<details>
<summary>Deeper answer</summary>

`PreloadAllModules` preloads every lazy route. `NoPreloading` is the default. For big apps, you can write a custom strategy. For example, preload only routes marked with `data: { preload: true }`.

Guards matter here. A `canMatch` guard can stop a route's code from loading at all, for example for admin pages when the user is not an admin. Remember that this is only a user experience step. The .NET API must still check permissions.

</details>

**Follow-ups:**
- How would you preload only some routes?
- What is the difference between lazy routes and `@defer`? (A route is a whole page. `@defer` is part of a page.)

**Avoid saying:** "Lazy loading makes the whole app smaller." The total size is the same. The first download gets smaller.

### Q6. Why should you avoid calling methods in templates?

**Say this first:** A method in a template, like `{{ getTotal() }}`, runs on every change detection cycle for that component. If it loops over a big list, it runs again and again. A pure pipe or a `computed` signal runs only when its input changes.

<details>
<summary>Deeper answer</summary>

A **pure pipe** runs again only when its input reference changes. A `computed` signal caches its value and recalculates only when a signal it reads changes.

A tiny method that returns a field is fine. The problem is heavy work, like filtering, sorting or formatting a list, inside a method.

</details>

**Follow-ups:**
- What is the difference between a pure and an impure pipe?
- Why is the built-in `async` pipe impure?

**Avoid saying:** "Angular calls template methods only once." It calls them on every check.

### Q7. How do you show 10,000 rows without freezing the browser?

**Say this first:** I do not put 10,000 rows in the DOM. I use server-side paging, so the .NET API returns one page at a time. If the user must scroll through all rows, I use CDK virtual scrolling, which renders only the rows on screen.

<details>
<summary>Deeper answer</summary>

Server-side paging is often the best answer. SQL Server returns one page with `OFFSET ... FETCH NEXT ... ROWS ONLY`. Angular Material's paginator sends the page number to the API.

Virtual scrolling with `cdk-virtual-scroll-viewport` keeps about 20 to 30 row elements and reuses them while you scroll. It works best when all rows have the same height.

Infinite scroll is another option. It loads the next page when the user reaches the end of the list.

</details>

**Follow-ups:**
- What are the limits of virtual scrolling? (Fixed row height works best. Browser find with Ctrl+F does not see rows off screen.)

**Avoid saying:** "I load all rows and filter them in the browser." It is slow for large data and wastes network.

### Q8. What does `runOutsideAngular` do, and do you still need it?

**Say this first:** In apps with zone.js, every browser event starts change detection. `NgZone.runOutsideAngular` runs code without that. I use it for fast events like `mousemove`, scroll handlers or third-party charts. In zoneless apps, it is mostly not needed.

<details>
<summary>Deeper answer</summary>

zone.js patches browser APIs like `setTimeout` and `addEventListener`. After each callback, Angular runs change detection. For an event that fires 60 times a second, that is 60 checks a second.

Inside `runOutsideAngular`, if you must update the screen, go back with `zone.run(() => ...)`, or set a signal.

In a zoneless app, Angular does not watch every event. It checks only when signals, template events, the `async` pipe or `markForCheck()` tell it to.

</details>

**Follow-ups:**
- What is zone.js?
- How does a zoneless app know when to update the screen?

**Avoid saying:** "runOutsideAngular makes code run faster." The code runs at the same speed. It only skips change detection.

### Q9. How do you find and fix memory leaks in Angular?

**Say this first:** Most leaks come from subscriptions that never end, timers and event listeners on `window`. I use the `async` pipe or `takeUntilDestroyed()` and clean up in `ngOnDestroy`. To find leaks, I take heap snapshots in Chrome DevTools before and after opening a screen many times.

<details>
<summary>Deeper answer</summary>

HTTP calls complete by themselves, so they rarely leak. Long-lived streams leak, like `interval`, a store selector, `valueChanges` or router events.

To find them: open and close the same screen 10 times. Take a heap snapshot. Search for the component name. If you see 10 instances, they were not released.

</details>

**Follow-ups:**
- Do you need to unsubscribe from `http.get()`? (Usually no. It completes after one response.)

**Avoid saying:** "Angular cleans up all subscriptions." It cleans up only what the `async` pipe and `takeUntilDestroyed()` manage.

## Mistakes in real projects

1. **Guessing instead of measuring.** The team adds OnPush everywhere, but the slow part was a 4-second API call. Fix: measure first, in both Angular and the .NET API.
2. **No `trackBy` on large lists.** Every refresh rebuilds every row. Fix: add `trackBy`, or move to `@for` with `track item.id`.
3. **Heavy methods in templates.** A `getFilteredOrders()` call runs on every check. Fix: use `computed` or a pure pipe.
4. **One giant main bundle.** All pages load at start because a shared module imports everything. Fix: lazy routes and budgets in the build.
5. **Rendering thousands of rows.** Fix: server-side paging or virtual scrolling.

## Compare with

| | Lazy routes | `@defer` | Virtual scrolling |
| --- | --- | --- | --- |
| What it delays | A whole page's code | Part of a page | DOM rows off screen |
| Helps with | First load size | First load size and work | Scrolling long lists |
| Angular version | 2 and later | 17 and later | CDK, Angular 7 and later |

## Where I used this

- Which slow screen did you fix? What did you measure, and what was the cause?
- Did you reduce a bundle size? From how much to how much?
- Did you add OnPush, `trackBy` or virtual scrolling? What changed for users?
- Did you ever find that the real problem was the .NET API or a SQL query, not Angular?

## Remember this

- Measure first: Lighthouse, Performance panel, Angular DevTools.
- First load: lazy routes, `@defer`, smaller libraries, budgets.
- Updates: OnPush, signals, `track`, pure pipes, `computed`.
- Long lists: server paging or CDK virtual scrolling.
- Core Web Vitals: LCP 2.5 s, INP 200 ms, CLS 0.1.
