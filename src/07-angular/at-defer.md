# @defer: lazy loading parts of a page

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A product page loads in 4 seconds. The profiler shows why. The page bundle includes a chart library, a reviews widget and a map, all at the bottom of the page. Most users never scroll that far, but every user downloads that code before the page becomes usable.

Lazy routes help only at the page level. Before Angular 17, lazy loading one part of a page needed a lot of code with dynamic imports and `ViewContainerRef`. The `@defer` block does it in a few lines of template. Interviewers ask about it in performance questions and "what is new in Angular 17" questions.

## The idea in plain words

Think of a thali in a restaurant. The waiter brings rice and dal first, so you can start eating. Sweets come only when you finish the main course, or when you ask. The empty bowl on the plate shows where the sweet will go.

- The rice and dal are the main page.
- The sweet is the deferred content.
- The empty bowl is the `@placeholder`.
- "When you finish" or "when you ask" is the **trigger**.

**`@defer`** is a template block that delays loading and showing its content until a trigger fires. Angular puts the components inside it in a separate JavaScript file, called a **chunk**, and downloads that file only when needed.

## How it works

1. **The build splits the code.** Standalone components, directives and pipes used only inside a `@defer` block go into a separate chunk. A **chunk** is a separate JavaScript file that the browser loads later.
2. **The page renders without them.** Angular shows the `@placeholder` block, or nothing if there is none.
3. **A trigger fires.** The default trigger is `on idle`, which means "when the browser is not busy".
4. **Angular downloads the chunk.** While it downloads, Angular shows the `@loading` block.
5. **Angular renders the main content.** If the download fails, Angular shows the `@error` block.

The triggers:

| Trigger | Loads when |
| --- | --- |
| `on idle` (default) | The browser is idle (`requestIdleCallback`). |
| `on viewport` | The placeholder, or a named element, scrolls into view. |
| `on interaction` | The user clicks or presses a key on the placeholder or a named element. |
| `on hover` | The mouse goes over the placeholder or a named element. |
| `on immediate` | Right after the page renders, without waiting. |
| `on timer(2s)` | After the given time. |
| `when condition` | A condition in the class becomes true. Once loaded, it stays loaded. |

You can add **prefetch**. `@defer (on interaction; prefetch on idle)` downloads the code when the browser is idle, but shows it only on click. So the click feels instant.

The sub-blocks have timing options:

- `@placeholder (minimum 500ms)` shows the placeholder for at least 500 ms, to stop flicker.
- `@loading (after 100ms; minimum 1s)` shows the loading block only if loading takes more than 100 ms, and then for at least 1 second.

```mermaid
flowchart LR
    P[Page renders with @placeholder] --> T{Trigger fires?}
    T -->|Yes| L[Show @loading, download chunk]
    L -->|Success| M[Render main content]
    L -->|Fails| E[Show @error]
```

**What is not lazy.** Code is split only if the deferred things are standalone and are not used anywhere else in the same component file. If you also use the component outside the block, or in a `@ViewChild` query, it stays in the main bundle. The block still delays rendering, but not the download.

**With server-side rendering (SSR).** On the server, Angular renders the `@placeholder`, not the main content. With **incremental hydration** (stable in Angular 20, default in Angular 22), you can use `hydrate` triggers. Then the server renders the real content, and the browser makes it interactive only when the trigger fires. **Hydration** means the browser reuses the HTML from the server and attaches Angular to it, instead of drawing the page again.

## Code you would write at work

A heavy chart that loads when the user scrolls to it (Angular 17 and later):

```html
@defer (on viewport; prefetch on idle) {
  <app-sales-chart [data]="sales()" />          <!-- standalone, used only here, so it is lazy -->
} @placeholder (minimum 300ms) {
  <div class="chart-box">Sales chart</div>      <!-- one root element: viewport needs it -->
} @loading (after 100ms; minimum 500ms) {
  <app-spinner />
} @error {
  <p>Could not load the chart. Please refresh.</p>
}
```

Load a reviews widget only when the user clicks a button somewhere else:

```html
<button #showReviews type="button">Show reviews</button>

@defer (on interaction(showReviews)) {           <!-- the trigger is a named element -->
  <app-reviews [productId]="productId()" />
} @placeholder {
  <p>Click "Show reviews" to see what buyers say.</p>
}
```

Load based on a condition, such as a user role:

```html
@defer (when isAdmin()) {                        <!-- stays loaded once true -->
  <app-admin-tools />
}
```

The old way, before `@defer` (Angular 9 to 16):

```typescript
async loadChart() {
  const { SalesChartComponent } = await import('./sales-chart.component'); // separate chunk
  const ref = this.container.createComponent(SalesChartComponent);         // container is a ViewContainerRef
  ref.setInput('data', this.sales);
}
```

Testing a deferred block (Angular 17 and later):

```typescript
TestBed.configureTestingModule({ deferBlockBehavior: DeferBlockBehavior.Manual });
const fixture = TestBed.createComponent(ProductPage);
const [chartBlock] = await fixture.getDeferBlocks();
await chartBlock.render(DeferBlockState.Complete);   // show the main content in the test
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | No built-in lazy loading. Teams used third-party loaders such as ocLazyLoad. | "AngularJS loaded almost everything up front." |
| Angular 2 to 16 | Lazy routes with `loadChildren` (and `loadComponent` from 14). Parts of a page needed a dynamic `import()` plus `ViewContainerRef.createComponent`. | "We lazy loaded routes, and for a widget we used dynamic import with ViewContainerRef." |
| Angular 17 | `@defer` arrives as a developer preview, with all triggers, `prefetch` and the sub-blocks. | "Angular 17 made lazy loading part of a page a template feature." |
| Angular 18 to 19 | `@defer` is stable. Incremental hydration with `hydrate` triggers arrives as a preview in 19. | "@defer is stable and works with SSR." |
| Angular 20 to 21 | Incremental hydration is stable. Angular 21 lets `on viewport` take options like `rootMargin`. | "We can hydrate parts of a server page only when needed." |
| Angular 22 and later | Incremental hydration is the default. `on idle` accepts a timeout, like `on idle(500ms)`. | "Check the release notes for new trigger options." |

## Interview questions

### Q1. What is `@defer`, and why would you use it?

**Say this first:** `@defer` is a template block that lazy loads part of a page. Angular moves the components inside it into a separate chunk and downloads it only when a trigger fires, like scrolling into view. It makes the first load smaller and faster.

<details>
<summary>Deeper answer</summary>

Use it for heavy parts that are not needed at once: charts, maps, rich text editors, comments, and anything below the fold. "Below the fold" means the part of the page you see only after scrolling. It helps Core Web Vitals such as Largest Contentful Paint, because less JavaScript runs at the start. Lazy routes split by page. `@defer` splits inside a page.

</details>

**Follow-ups:**
- What is the default trigger?
- How is it different from a lazy route?

**Avoid saying:** "`@defer` delays the API call." It delays the component code and rendering. The API call starts when the component starts.

### Q2. What triggers does `@defer` support?

**Say this first:** `on idle`, which is the default, `on viewport`, `on interaction`, `on hover`, `on immediate` and `on timer`. There is also `when` with a condition. You can add `prefetch` with its own trigger, to download early and show later.

<details>
<summary>Deeper answer</summary>

`on viewport`, `on interaction` and `on hover` watch the placeholder by default. You can also name another element with a template reference, like `on interaction(showReviews)`. You can combine triggers with a semicolon, like `on viewport; on timer(5s)`. The block loads on whichever fires first. A `when` condition loads once and does not unload if the condition becomes false.

</details>

**Follow-ups:**
- What does `prefetch on idle` do?
- Why does `on viewport` need a placeholder?

**Avoid saying:** "`@defer` only works on scroll."

### Q3. What are `@placeholder`, `@loading` and `@error`?

**Say this first:** `@placeholder` shows before the trigger fires. `@loading` shows while the chunk downloads. `@error` shows if the download fails. All three are optional.

<details>
<summary>Deeper answer</summary>

`@placeholder (minimum 500ms)` keeps the placeholder for a minimum time, so the screen does not flicker. `@loading (after 100ms; minimum 1s)` waits 100 ms before showing, so fast loads show no spinner. Once shown, it stays at least 1 second. The components used in these sub-blocks are loaded eagerly, so keep them light. For `on viewport` without a named element, the placeholder must have one root element to watch.

</details>

**Follow-ups:**
- Why use `after` on `@loading`?

**Avoid saying:** "`@loading` shows while the component's API data loads." It shows only while the code chunk downloads.

### Q4. When does `@defer` not reduce the bundle size?

**Say this first:** When the deferred component is also used outside the block in the same file, or a view query points to it. Also when it is not standalone. Then the code stays in the main bundle. The block still delays rendering, but not the download.

<details>
<summary>Deeper answer</summary>

Check the build output. The CLI lists lazy chunks after `ng build`. If no new chunk appears, something still imports the component eagerly. A common cause is an NgModule-declared component, or a shared barrel file that imports it elsewhere. Move it to standalone, and use it only inside the block.

</details>

**Follow-ups:**
- How do you check which chunks the build created?

**Avoid saying:** "Everything inside `@defer` is always lazy."

### Q5. How does `@defer` work with server-side rendering?

**Say this first:** On the server, Angular does not trigger `@defer` blocks. It renders the `@placeholder`. In the browser, the normal triggers then load the main content. With incremental hydration, you use `hydrate` triggers, so the server renders the real content and the browser hydrates it later.

<details>
<summary>Deeper answer</summary>

Incremental hydration looks like this:

```html
@defer (hydrate on viewport) {
  <app-reviews />
}
```

The user sees the full HTML from the server at once. The component's JavaScript loads and becomes interactive only when it scrolls into view. This helps both SEO and first load time. Incremental hydration became stable in Angular 20 and is the default in Angular 22.

</details>

**Follow-ups:**
- What is hydration?
- What happens if a user clicks a not-yet-hydrated button? (Angular can replay the event after hydration)

**Avoid saying:** "SSR shows the deferred content by default." Without hydrate triggers, the server shows the placeholder.

### Q6. How did you lazy load part of a page before Angular 17?

**Say this first:** With a dynamic `import()` of the component, then `ViewContainerRef.createComponent()` to put it on the page. Or by splitting the part into its own lazy route. It worked, but you wrote the loading, error and timing logic yourself.

<details>
<summary>Deeper answer</summary>

Before Ivy (Angular 8 and earlier), you also needed `ComponentFactoryResolver` and an NgModule for the lazy component. Ivy let `createComponent` take the component class directly. `ngComponentOutlet` was another option, but it still needed the class loaded first. `@defer` replaces all of this with a template block.

</details>

**Follow-ups:**
- What is `ViewContainerRef`?

**Avoid saying:** "It was not possible before Angular 17."

### Q7. How do you test a component with `@defer`?

**Say this first:** Set `deferBlockBehavior: DeferBlockBehavior.Manual` in `TestBed`. Then get the blocks with `fixture.getDeferBlocks()` and call `render()` with the state you want, such as `DeferBlockState.Complete` or `DeferBlockState.Placeholder`.

<details>
<summary>Deeper answer</summary>

With `Manual`, you control each state, so you can test the placeholder, loading and error views too. The other option, `Playthrough`, lets blocks move through their states as they would in the app. Without these steps, your test may only see the placeholder and miss the real content.

</details>

**Follow-ups:**
- How do you test the `@error` block?

**Avoid saying:** "Deferred blocks cannot be unit tested."

## Mistakes in real projects

1. **Deferring the main content.** Deferring the hero image or the first table makes the page feel slower, and it can hurt Largest Contentful Paint. Fix: defer only what is below the fold or opened by the user.
2. **Using the component outside the block too.** Nothing gets split. Fix: use it only inside `@defer`, and check the build for a new chunk.
3. **A placeholder with no fixed size.** When the content loads, the page jumps. This is called layout shift. Fix: give the placeholder the same height as the final content.
4. **A heavy `@loading` or `@placeholder`.** Their components load eagerly, so the saving is lost. Fix: keep them as plain HTML or a tiny spinner.
5. **Forgetting that the data also loads late.** The deferred component starts its API call only after its code loads, so the user waits twice. Fix: start the data call in the parent, or prefetch the code early.

## Compare with

| | `@defer` | Lazy route (`loadComponent`, `loadChildren`) | Dynamic `import()` + `ViewContainerRef` |
| --- | --- | --- | --- |
| Splits by | Part of a page | Whole page | Anything you code |
| Trigger | Template triggers (viewport, idle, click) | URL change | Your own code |
| Loading and error UI | Built-in blocks | You build it | You build it |
| Version | Angular 17 and later | Angular 2 and later (`loadComponent` from 14) | Angular 9 and later in its simple form |

## Where I used this

- Which part of your app is heavy but not needed at first, like a chart, map or editor?
- Did you measure the bundle before and after lazy loading? What changed?
- Did you ever see layout shift when a part loaded late? How did you fix it?
- Does your app use SSR? Did you try `hydrate` triggers?

## Remember this

- `@defer` lazy loads part of a page. Default trigger: `on idle`.
- Triggers: idle, viewport, interaction, hover, immediate, timer, and `when`. Add `prefetch` to download early.
- Sub-blocks: `@placeholder`, `@loading`, `@error`. Use `minimum` and `after` to stop flicker.
- Only standalone things used only inside the block get split into a chunk.
- On the server, `@defer` shows the placeholder. `hydrate` triggers render the real content.
