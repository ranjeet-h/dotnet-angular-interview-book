# Web performance and Core Web Vitals

> Type: A · Level: Mid · Asked in: frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Users say the dashboard is "slow". That one word can mean three different problems. The main content takes long to appear. Or the page appears but buttons react late. Or the page jumps while it loads and the user clicks the wrong thing.

You cannot fix "slow" until you measure it. Google's **Core Web Vitals** give one number for each of these three problems. They are now the common language for web performance, in interviews and in real projects.

## The idea in plain words

Think of a restaurant visit.

- **LCP (Largest Contentful Paint):** how long until your main dish arrives at the table.
- **INP (Interaction to Next Paint):** when you call the waiter, how long until they respond.
- **CLS (Cumulative Layout Shift):** whether the table moves while you eat, so you spill food.

A fast restaurant is good at all three. A web page must be good at all three too.

**Core Web Vitals** are three metrics that measure loading (LCP), responsiveness (INP) and visual stability (CLS), as real users experience them.

## How it works

**The three metrics and their targets.** Google calls a page "good" when 75% of real visits meet the target. This is called the **75th percentile**.

| Metric | Measures | Good | Poor |
| --- | --- | --- | --- |
| LCP | Time until the largest image or text block in view is painted | 2.5 s or less | More than 4 s |
| INP | Delay from a click, tap or key press until the screen updates | 200 ms or less | More than 500 ms |
| CLS | How much visible content moves without the user asking | 0.1 or less | More than 0.25 |

**Other useful metrics:**

- **TTFB (Time to First Byte):** time until the first byte of the response arrives. Slow server code, slow SQL or no cache shows up here.
- **FCP (First Contentful Paint):** time until anything at all is painted.
- **TBT (Total Blocking Time):** a lab metric. It adds up the main thread time blocked by **long tasks**. A long task is any JavaScript task that runs for more than 50 ms.

**Two kinds of data.**

1. **Lab data** comes from a test on one machine, like Lighthouse in Chrome DevTools. It is repeatable and good for debugging.
2. **Field data** comes from real users on real phones and networks. Google collects it in the Chrome UX Report (CrUX). You can also collect it yourself, for example with the `web-vitals` library or Azure Application Insights.

Lab data tells you why. Field data tells you whether users are really affected.

**How to work on a slow page:**

1. Measure field data first, to find which metric is poor and on which pages.
2. Reproduce it in the lab with Lighthouse or the DevTools Performance panel.
3. Find the cause, fix one thing, and measure again.

```mermaid
flowchart TD
    S[Page feels slow] --> M[Check field data: LCP, INP, CLS]
    M --> L{Which metric is poor?}
    L -->|LCP| L1[Slow server, big bundle, late hero image]
    L -->|INP| I1[Long JavaScript tasks, heavy change detection]
    L -->|CLS| C1[Images without size, late banners, font swap]
    L1 --> F[Fix one thing, measure again]
    I1 --> F
    C1 --> F
```

**Common causes and fixes:**

| Problem | Usual cause | Fix |
| --- | --- | --- |
| Poor LCP | Slow API or SQL query, large JavaScript bundle, hero image found late | Cache on the server, lazy load routes, SSR, preload the hero image, use a CDN |
| Poor INP | Long tasks, too much change detection, big lists | Split work, use `OnPush` or signals, virtual scrolling, move heavy work to a web worker |
| Poor CLS | Images and ads without size, content added above what the user is reading | Set `width` and `height`, reserve space, avoid inserting content above |

## Code you would write at work

**Measure real users with the `web-vitals` library** and send the numbers to your API or to Application Insights:

```typescript
// main.ts (web-vitals v3 or later)
import { onCLS, onINP, onLCP } from 'web-vitals';

function send(metric: { name: string; value: number }) {
  // sendBeacon still works when the user closes the tab
  navigator.sendBeacon('/api/metrics', JSON.stringify(metric));
}

onLCP(send);
onINP(send);
onCLS(send);
```

**Angular: optimise the main image** with `NgOptimizedImage` (stable in Angular 15 and later):

```html
<!-- priority: load this LCP image first. Width and height stop layout shift. -->
<img ngSrc="/assets/banner.webp" width="1200" height="400" priority alt="Sale banner">

<!-- Other images: lazy loaded by default with ngSrc -->
<img ngSrc="/assets/product-1.webp" width="300" height="300" alt="Steel tiffin box">
```

**Angular: keep the first bundle small** with lazy routes, `@defer` and budgets:

```typescript
// app.routes.ts: the reports code downloads only when the user opens /reports
export const routes: Routes = [
  { path: 'reports', loadComponent: () => import('./reports/reports.component').then(m => m.ReportsComponent) },
];
```

```html
<!-- Angular 17+: the chart loads only when it scrolls into view -->
@defer (on viewport) {
  <app-sales-chart />
} @placeholder {
  <div class="chart-space"></div>  <!-- keeps the space so nothing jumps -->
}
```

In `angular.json`, budgets make the build warn or fail when the first bundle grows too big:

```json
"budgets": [
  { "type": "initial", "maximumWarning": "500kB", "maximumError": "1MB" }
]
```

**Server side: compression and caching.** ASP.NET Core:

```csharp
// Program.cs, ASP.NET Core 6+
builder.Services.AddResponseCompression(o => o.EnableForHttps = true); // Brotli and Gzip

var app = builder.Build();
app.UseResponseCompression();
app.UseStaticFiles(new StaticFileOptions
{
    // Angular file names contain a hash, so they can be cached for a long time
    OnPrepareResponse = ctx =>
        ctx.Context.Response.Headers.CacheControl = "public,max-age=31536000,immutable"
});
```

On .NET Framework with IIS, turn on compression in `web.config` with `<urlCompression doStaticCompression="true" doDynamicCompression="true" />`. Do not give `index.html` a long cache time. It must always be fresh, so it can point to the new hashed files.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| Classic MVC 5 and WebForms | Server renders HTML. `System.Web.Optimization` bundles and minifies. IIS compresses and caches static files. WebForms ViewState can make pages very heavy. | "We bundled scripts, turned on IIS compression, and kept ViewState small." |
| AngularJS 1.x | Many watchers made the digest cycle slow. `track by` in `ng-repeat` and one-time binding `::` helped. | "In AngularJS we cut watchers with one-time bindings." |
| Angular 2 to 16 | Lazy loaded modules, `OnPush`, `trackBy` in `*ngFor`, CDK virtual scroll. `NgOptimizedImage` became stable in Angular 15. | "We used lazy modules, OnPush and trackBy." |
| Angular 17 and later | `@defer` blocks, `@for` with a required `track`, the esbuild builder, built-in SSR with hydration. Signals cut change detection work. Newer versions add incremental hydration and zoneless change detection; check the docs for their status in your version. | "We use @defer, SSR with hydration and signals with OnPush." |
| Core Web Vitals | First announced in 2020 with LCP, FID and CLS. In March 2024, INP replaced FID (First Input Delay). | "FID measured only the first input. INP measures all interactions, so it is stricter." |
| ASP.NET Core | Response compression and response caching middleware. ASP.NET Core 9 added `MapStaticAssets`, which compresses and fingerprints static files at build time. | "Core gives compression and caching in middleware. Newer versions also do static asset fingerprinting." |

## Interview questions

### Q1. What are Core Web Vitals?

**Say this first:** They are three metrics from Google that measure real user experience. LCP measures loading, and good is 2.5 seconds or less. INP measures responsiveness, and good is 200 ms or less. CLS measures visual stability, and good is 0.1 or less.

<details>
<summary>Deeper answer</summary>

They are judged at the 75th percentile of real page visits. So 75% of users must get a good result, not only you on a fast laptop. They also affect Google search ranking a little, which is why business teams care.

Mention that INP replaced FID in March 2024. FID measured only the delay before the first input was handled. INP looks at the full time to the next paint, for all interactions on the page.

</details>

**Follow-ups:**
- What is the difference between lab and field data?
- What is TTFB, and what slows it down?

**Avoid saying:** "Lighthouse score 100 means users are happy." Lighthouse is lab data on one machine.

### Q2. How would you improve LCP for an Angular page?

**Say this first:** First I find what the LCP element is and what delays it. Then I fix the biggest delay: a slow API, a big bundle, or a late image. Common fixes are SSR, lazy loading routes, preloading the hero image with `priority`, and a CDN with long cache times.

<details>
<summary>Deeper answer</summary>

Split LCP into parts:

1. **TTFB:** slow server or SQL. Fix with caching (Redis or in-memory), better indexes, or an Azure region close to users.
2. **Resource load delay:** the image is found late, because it is set by JavaScript or CSS. Fix with `NgOptimizedImage` and `priority`, which adds a preload hint.
3. **Resource load time:** the image is too big. Fix with WebP or AVIF, the right size, and a CDN like Azure Front Door.
4. **Render delay:** the page waits for JavaScript to render. Fix with SSR and hydration, smaller bundles and `@defer`.

</details>

**Follow-ups:**
- How do you see the LCP element? (DevTools Performance panel, or Lighthouse shows it.)
- Why should the LCP image not be lazy loaded? (Lazy loading delays it on purpose.)

**Avoid saying:** "I would minify the code." Minification is already done by the build. Find the real bottleneck.

### Q3. How would you fix a poor INP score?

**Say this first:** Poor INP means the main thread is busy when the user clicks. I record the interaction in the DevTools Performance panel and look for long tasks. Then I split the work, reduce change detection, or move heavy work to a web worker.

<details>
<summary>Deeper answer</summary>

Common causes in Angular apps:

- **Large lists.** Rendering 5,000 rows on a filter change. Fix: pagination, CDK virtual scroll, and `track` in `@for`.
- **Too much change detection.** Default change detection checks the whole tree on every event. Fix: `OnPush` and signals.
- **Heavy work in a click handler.** Sorting or parsing large data. Fix: do it on the server, in a web worker, or in smaller chunks.
- **Third-party scripts.** Chat widgets and analytics. Fix: load them later, or remove unused ones.

Give quick visual feedback first, like a spinner, then do the heavy work. INP measures until the next paint, so early feedback helps.

</details>

**Follow-ups:**
- What is a long task? (Any task over 50 ms on the main thread.)
- How does zoneless change detection help? (Angular runs change detection only when signals or events say so.)

**Avoid saying:** "INP is a server problem." It is mostly browser main thread work.

### Q4. What causes layout shift, and how do you prevent it?

**Say this first:** Layout shift happens when content moves after it first appears. Common causes are images without width and height, banners added at the top, and web fonts that change text size. Fix it by reserving space for everything before it loads.

<details>
<summary>Deeper answer</summary>

- Always set `width` and `height` on images, or use CSS `aspect-ratio`. `NgOptimizedImage` warns if they are missing.
- Use a `@placeholder` with a fixed height in `@defer` blocks.
- Show cookie banners and alerts as overlays, not by pushing content down.
- Use `font-display: swap` with a fallback font of similar size, or preload the main font.
- For skeleton loaders, make them the same size as the real content.

Shifts within 500 ms after a user's click do not count, because the user expects a change.

</details>

**Follow-ups:**
- Does a CSS `transform` animation cause layout shift? (No. It moves pixels without changing layout.)

**Avoid saying:** "CLS is measured in seconds." It is a score with no unit.

### Q5. What is the difference between lab data and field data?

**Say this first:** Lab data comes from a controlled test, like Lighthouse on one machine and network. Field data comes from real users, collected by Chrome's CrUX report or your own monitoring. Lab data helps you debug. Field data tells you the real experience.

<details>
<summary>Deeper answer</summary>

They often disagree. Your office laptop on fast Wi-Fi gets a great Lighthouse score. A user on a low-cost phone with a slow mobile network gets a poor LCP. Lighthouse cannot measure INP well, because there are no real clicks. It shows TBT as a stand-in.

For field data in a company app that Google cannot see, like an internal app behind login, add your own monitoring. The Application Insights JavaScript SDK records page views and timings. The `web-vitals` library gives exact Core Web Vitals.

</details>

**Follow-ups:**
- How would you test like a slow user? (DevTools network and CPU throttling.)

**Avoid saying:** "My local test is enough."

### Q6. What would you check first when a page is slow, end to end?

**Say this first:** I check where the time goes: server or browser. The Network tab shows TTFB and download times. If TTFB is high, I look at the API and SQL Server. If TTFB is fine, I look at bundle size, images and long JavaScript tasks.

<details>
<summary>Deeper answer</summary>

A full stack answer, from back to front:

1. **SQL Server:** a slow query in the execution plan, a missing index, or N+1 queries from EF.
2. **API:** no caching, too much data per call, or no pagination. Application Insights shows slow dependencies.
3. **Network:** no compression, no HTTP/2, no CDN, or many small calls instead of one.
4. **Browser:** a big initial bundle, render-blocking CSS, large images, or heavy change detection.

Measure before and after each change. Say the numbers in the interview: "LCP went from 4.2 s to 2.1 s".

</details>

**Follow-ups:**
- What is the N+1 query problem?
- How does HTTP caching help repeat visits?

**Avoid saying:** "I would rewrite it in a faster framework." Measure first.

### Q7. How do you stop the JavaScript bundle from growing over time?

**Say this first:** I set budgets in `angular.json`, so the build warns or fails when the bundle grows. I lazy load feature routes and use `@defer` for heavy parts. I also check new libraries before adding them.

<details>
<summary>Deeper answer</summary>

- Use `source-map-explorer` or the esbuild metafile to see what is inside the bundle.
- Import only what you use. For example, use `lodash-es` and import single functions, not the whole library.
- Watch for big libraries like moment.js. Native `Intl` or a smaller date library often works.
- Run the production build in the Azure DevOps pipeline, so budget errors stop the merge.

</details>

**Follow-ups:**
- What is tree shaking? (Removing code that nothing imports, at build time.)

**Avoid saying:** "Bundle size does not matter with fast internet." Parsing and running JavaScript costs time on slow phones too.

## Mistakes in real projects

1. **Lazy loading the hero image.** `loading="lazy"` on the main banner delays LCP. Fix: use `priority` on the LCP image and lazy load only images below it.
2. **Caching `index.html` for a long time.** Users get the old app after a release. Fix: cache hashed files for a year, but give `index.html` `no-cache`.
3. **Testing only on a fast laptop.** The team never sees the real problem. Fix: use throttling in DevTools and collect field data.
4. **One huge shared module.** Every page loads code for every feature. Fix: lazy load routes and split shared code.
5. **No measurement after the fix.** Nobody knows if it helped. Fix: compare field data from before and after the release.

## Compare with

| | Core Web Vitals | Lighthouse score | Server metrics (Application Insights) |
| --- | --- | --- | --- |
| Data from | Real users (field) | One test run (lab) | Your server and dependencies |
| Measures | Loading, responsiveness, stability | A weighted mix of lab metrics | Request time, failures, SQL calls |
| Good for | Knowing the real user experience | Debugging and quick checks | Finding slow APIs and queries |

## Where I used this

- Did you ever fix a slow page? Which metric was poor, what did you change, and what were the numbers before and after?
- Did your Angular project use budgets, lazy routes or `@defer`?
- Did you find a slow SQL query behind a slow page? How?
- Do you have real user monitoring in Application Insights or a similar tool?

## Remember this

- LCP 2.5 s or less, INP 200 ms or less, CLS 0.1 or less, at the 75th percentile.
- INP replaced FID in March 2024.
- Field data shows the truth. Lab data helps you debug.
- LCP: server speed, bundle size, hero image. INP: long tasks. CLS: reserve space.
- Measure, fix one thing, measure again.
