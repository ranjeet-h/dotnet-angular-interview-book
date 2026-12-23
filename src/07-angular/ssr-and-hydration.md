# SSR and hydration

> Type: A · Level: Mid · Asked in: frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A shopping site is built with Angular. When Google's crawler or a WhatsApp link preview opens a product page, it gets an almost empty HTML file with `<app-root></app-root>`. The product name and price appear only after the JavaScript downloads and runs.

On a slow phone, the user also sees a white screen for 3 or 4 seconds. Sales drop, and the product does not show up well in search. **Server-side rendering** fixes this. The server sends the finished HTML first, and Angular takes over in the browser after that.

## The idea in plain words

Think of a restaurant thali. In one restaurant, the waiter brings an empty plate and the cook arrives at your table to make each dish. You wait a long time with nothing to eat.

In another restaurant, the kitchen fills the thali before it comes out. You can start eating at once. Then the waiter stays near the table to refill and take new orders.

- The ready thali is the HTML the server renders.
- The waiter who stays to serve you is Angular in the browser, after hydration.

**Server-side rendering (SSR)** means Angular runs on a Node.js server and turns a page into full HTML for each request.

**Hydration** means the browser reuses that HTML. Angular attaches event listeners and its own state to the existing DOM, instead of drawing the page again.

## How it works

1. The user opens `/products/42`. The request goes to a Node.js server, usually Express, that runs your Angular app.
2. On the server, Angular runs the route, calls the .NET API and renders the components to an HTML string.
3. The server sends this HTML. The browser shows it at once. The user can read the page, but buttons do not work yet.
4. The browser downloads the JavaScript bundles.
5. Angular starts in the browser and **hydrates** the page. It walks the existing DOM, matches it to the components and attaches event listeners. It does not rebuild the DOM.
6. Now the page is interactive. From here, the app works like a normal single-page app.

```mermaid
sequenceDiagram
    participant B as Browser
    participant N as Node server (Angular SSR)
    participant A as .NET API
    B->>N: GET /products/42
    N->>A: GET /api/products/42
    A-->>N: JSON
    N-->>B: Full HTML + data in a script tag
    B->>B: Show HTML at once
    B->>B: Download JS, hydrate, reuse the data
    Note over B: Page is now interactive
```

There are three ways to render a page:

| Mode | When HTML is made | Good for |
| --- | --- | --- |
| Client-side rendering (CSR) | In the browser, after JS runs | Admin screens behind login |
| Server-side rendering (SSR) | On the server, for each request | Product pages, news, pages with changing data |
| Prerendering, also called static site generation (SSG) | Once, at build time | Home page, about page, blog posts |

**Event replay** records clicks that happen before hydration ends, and replays them after. **Incremental hydration** hydrates parts of the page only when needed, for example when they scroll into view.

## Code you would write at work

**Adding SSR to an app** (Angular 17 and later):

```bash
ng new shop --ssr          # new app with SSR
ng add @angular/ssr        # add SSR to an existing app
```

**Turning on hydration** in the browser config:

```typescript
// app.config.ts (Angular 17 and later)
export const appConfig: ApplicationConfig = {
  providers: [
    provideRouter(routes),
    provideHttpClient(withFetch()),          // Angular 21 and earlier; 22 uses fetch by default
    provideClientHydration(withEventReplay()) // event replay: Angular 18 preview, stable later
  ],
};
```

**Choosing a render mode per route** (Angular 20 and later; Angular 19 had a preview of this):

```typescript
// app.routes.server.ts
export const serverRoutes: ServerRoute[] = [
  { path: '', renderMode: RenderMode.Prerender },             // built once at build time
  { path: 'products/:id', renderMode: RenderMode.Server },    // rendered for each request
  { path: 'account/**', renderMode: RenderMode.Client },      // behind login, no SSR needed
  { path: '**', renderMode: RenderMode.Server },
];
```

**Code that must run only in the browser:**

```typescript
export class RecentlyViewedComponent {
  private platformId = inject(PLATFORM_ID);
  items = signal<string[]>([]);

  constructor() {
    // localStorage does not exist on the Node server
    if (isPlatformBrowser(this.platformId)) {
      this.items.set(JSON.parse(localStorage.getItem('recent') ?? '[]'));
    }

    // afterNextRender runs only in the browser, after the DOM is ready
    afterNextRender(() => this.initChartLibrary());
  }
}
```

**Setting page title and meta tags** for search and link previews:

```typescript
private title = inject(Title);
private meta = inject(Meta);

showProduct(p: Product) {
  this.title.setTitle(`${p.name} | My Shop`);
  this.meta.updateTag({ property: 'og:title', content: p.name }); // used by WhatsApp and LinkedIn previews
  this.meta.updateTag({ name: 'description', content: p.summary });
}
```

**Skipping hydration for one component** that changes the DOM by hand:

```html
<!-- this component and its children are rendered again in the browser, not hydrated -->
<app-legacy-map ngSkipHydration />
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | No built-in SSR. Teams used prerender services that ran a headless browser for crawlers. | "AngularJS had no SSR. SEO needed an outside prerender service." |
| Angular 4 to 15 | **Angular Universal**, with packages like `@nguniversal/express-engine` and `platform-server`. The browser threw away the server HTML and drew the page again. This is called **destructive hydration**, and it caused flicker. | "With Universal, the page flashed when the browser re-rendered it." |
| Angular 16 | Non-destructive hydration arrives as a developer preview with `provideClientHydration()`. The HTTP transfer cache stops duplicate API calls. | "Angular 16 started reusing the server DOM." |
| Angular 17 | Hydration is stable. Universal moves into the CLI as `@angular/ssr`. `ng new --ssr` and build-time prerendering are built in. | "Since 17, SSR is part of the Angular CLI. `@nguniversal` is the old package." |
| Angular 18 to 19 | Event replay arrives as a preview in 18. Angular 19 adds previews of incremental hydration and route-level render modes. | "We can replay early clicks and pick SSR, prerender or client per route." |
| Angular 20 to 21 | Incremental hydration and route-level render modes are stable. Server setup uses `provideServerRendering(withRoutes(serverRoutes))`. | "Hybrid rendering is production-ready." |
| Angular 22 and later | Incremental hydration is the default. Check the official release notes for other SSR changes. | "New SSR apps hydrate parts of the page only when needed." |

## Interview questions

### Q1. What is SSR, and why would you use it?

**Say this first:** SSR means Angular renders the page to HTML on a server for each request. The user sees content fast, and search engines and link previews get real HTML. The cost is a Node.js server to run and more care in code that uses browser objects.

<details>
<summary>Deeper answer</summary>

Main benefits:
- **Faster first view.** The Largest Contentful Paint (LCP) is better, because HTML arrives ready.
- **SEO.** Crawlers read the content without running JavaScript.
- **Link previews.** WhatsApp, LinkedIn and Slack read `og:` meta tags from the HTML. Most of them do not run JavaScript.

Costs:
- You need a Node.js server, not only static files.
- Server CPU goes up with traffic.
- Code must not touch `window`, `document` or `localStorage` on the server.
- Bugs can appear only on the server or only in the browser.

For an internal admin app behind a login, SSR usually brings little value.

</details>

**Follow-ups:**
- When would you not use SSR?
- What is the difference between SSR and prerendering?

**Avoid saying:** "SSR makes the whole app faster." It speeds up the first view. The JavaScript still has to download before buttons work.

### Q2. What is hydration? How is it different from what Angular Universal did before?

**Say this first:** Hydration means Angular in the browser reuses the HTML from the server. It attaches events to the existing DOM instead of drawing it again. Before Angular 16, Universal threw the server HTML away and rendered again, which caused a flicker.

<details>
<summary>Deeper answer</summary>

The old way was **destructive**. The user saw the server page, then a short flash while Angular replaced the DOM. Scroll position and focus could be lost. It also did the rendering work twice.

The new way is **non-destructive**. Angular matches each DOM node to its component. For this to work, the DOM in the browser must match what the server sent. That is why direct DOM changes and invalid HTML cause hydration errors.

You turn it on with `provideClientHydration()` in the browser providers.

</details>

**Follow-ups:**
- What breaks hydration? (See Q6.)
- Which version made hydration stable? (Angular 17.)

**Avoid saying:** "Hydration means loading data from the API." It is about reusing the DOM.

### Q3. Explain CSR, SSR and prerendering. Can one app use all three?

**Say this first:** CSR renders in the browser. SSR renders on the server for each request. Prerendering renders once at build time and serves static HTML. From Angular 19 as a preview, and stable in 20, one app can choose a mode per route in `app.routes.server.ts`.

<details>
<summary>Deeper answer</summary>

A typical shop:
- Home and about pages: **prerender**. They rarely change, and static files are cheap to serve from a CDN.
- Product pages: **SSR**. Price and stock change often.
- Account and admin pages: **client**. They are behind login, so crawlers never see them.

Prerendering a route with a parameter, like `products/:id`, needs a list of ids at build time. Angular uses a `getPrerenderParams` function on the server route for this.

</details>

**Follow-ups:**
- When is prerendering a bad choice? (When data changes every minute, or there are millions of pages.)

**Avoid saying:** "SSR and prerendering are the same." Prerendering happens once, at build time.

### Q4. What problems do you face when code runs on the server?

**Say this first:** On the Node server there is no `window`, `document`, `localStorage` or real DOM. Code that uses them crashes the server render. I guard such code with `isPlatformBrowser`, or move it into `afterNextRender`, which runs only in the browser.

<details>
<summary>Deeper answer</summary>

Common problems:
- Reading `localStorage` for a token in a service constructor.
- Third-party libraries, like chart or map libraries, that touch `window` when imported.
- `setInterval` started at app start. In apps with zone.js, Angular waits for the app to become stable before it sends the HTML. A timer that never stops can delay or block that.
- Relative API URLs. On the server, `/api/products` has no host, so the call must use a full URL or go through the server's proxy.

Use Angular's `DOCUMENT` token instead of the global `document` when you need it in shared code.

</details>

**Follow-ups:**
- What is `PLATFORM_ID`?
- How do you load a library that needs `window`? (Import it inside `afterNextRender`, or use `@defer`.)

**Avoid saying:** "I check `typeof window !== 'undefined'` everywhere." It works, but `isPlatformBrowser` and `afterNextRender` are the Angular way and are easier to test.

### Q5. Why might the API be called twice with SSR, and how do you stop it?

**Say this first:** The server calls the API to render the page. Then the browser starts the app and calls the same API again. Angular's HTTP transfer cache stops this. The server puts the GET responses in the HTML, and the browser reuses them during hydration.

<details>
<summary>Deeper answer</summary>

The transfer cache comes with `provideClientHydration()`, from Angular 16 and later. By default it caches GET and HEAD requests. It skips requests with an `Authorization` header, so private data does not end up in the HTML. You can change this with `withHttpTransferCacheOptions(...)`, or turn it off with `withNoHttpTransferCache()`.

In older Angular Universal apps, teams used `TransferState` by hand. They saved the data with a key on the server and read it in the browser.

</details>

**Follow-ups:**
- Why should user-specific data not go into the transfer cache?

**Avoid saying:** "The duplicate call does no harm." It doubles API load and can make the page flicker when data differs.

### Q6. What is a hydration mismatch, and how do you fix it?

**Say this first:** A mismatch happens when the DOM in the browser does not match the HTML from the server. Angular shows an error with a code like NG0500. Common causes are code that changes the DOM directly, invalid HTML and content that differs between server and browser, like the current time.

<details>
<summary>Deeper answer</summary>

Fixes:
- Do not change the DOM with `innerHTML` or `nativeElement` before hydration. Use Angular bindings.
- Write valid HTML. A `<div>` inside a `<p>`, or a `<table>` without `<tbody>`, is "fixed" by the browser. Then the DOM no longer matches.
- Render the same content on both sides. Show random values or the current time only after hydration.
- For a component you cannot fix yet, add `ngSkipHydration` to its host element. Angular renders that part again in the browser. Treat this as a short-term fix.

</details>

**Follow-ups:**
- What does `ngSkipHydration` cost? (That part is rebuilt in the browser, so you lose the hydration benefit there.)

**Avoid saying:** "Turn off hydration for the whole app." That throws away the benefit for one small bug.

### Q7. What are event replay and incremental hydration?

**Say this first:** Event replay records clicks the user makes before Angular finishes hydrating, and runs them after. Incremental hydration hydrates only some parts of the page at first. Other parts hydrate later, for example when they scroll into view or the user clicks them.

<details>
<summary>Deeper answer</summary>

Without event replay, a quick user can click "Add to cart" before the JavaScript is ready. The click is lost. `withEventReplay()` fixes this. It arrived as a preview in Angular 18.

Incremental hydration uses `@defer` blocks with `hydrate` triggers:

```html
@defer (hydrate on viewport) {
  <app-reviews [productId]="id()" />
}
```

The server renders the reviews as HTML. The browser downloads and hydrates that component's code only when it comes into view. It became stable in Angular 20 and is the default in Angular 22.

</details>

**Follow-ups:**
- How is `hydrate on viewport` different from `on viewport`? (`hydrate` triggers work with server HTML that is already on the page.)

**Avoid saying:** "Incremental hydration loads data lazily." It delays code and hydration, not data.

### Q8. How would you host an Angular SSR app with a .NET API on Azure?

**Say this first:** The SSR part needs Node.js, so it runs separately from the .NET API. I would host it on Azure App Service for Node or on Azure Container Apps. The .NET API runs on its own App Service. Prerendered static pages could also go to Azure Static Web Apps or behind a CDN.

<details>
<summary>Deeper answer</summary>

A simple setup:
- **Node SSR app** on Azure App Service (Linux, Node), built by an Azure DevOps pipeline with `ng build`.
- **.NET API** on another App Service, with SQL Server or Azure SQL behind it.
- **Azure Front Door** in front of both, for caching and one public domain.

The server-side render calls the .NET API with a full URL from configuration. Keep the server-to-API call inside Azure, close to the API, so it is fast.

If the team does not want to run Node, prerender the public pages at build time and serve the rest as a normal client app.

</details>

**Follow-ups:**
- How would you cache SSR pages? (A CDN with a short cache time, for pages that are the same for every user.)

**Avoid saying:** "ASP.NET Core renders the Angular components." It serves files, but Angular SSR runs on Node.js.

## Mistakes in real projects

1. **Using `localStorage` or `window` in constructors.** The server render crashes. Fix: `isPlatformBrowser` or `afterNextRender`.
2. **SSR for pages behind login.** It costs server CPU and brings no SEO value. Fix: use `RenderMode.Client` for those routes.
3. **User data cached in HTML.** A personal response is put into the transfer cache and shared through a CDN. Fix: do not cache requests with auth, and do not CDN-cache personal pages.
4. **jQuery or direct DOM changes.** They break hydration. Fix: use Angular bindings, or `ngSkipHydration` for that component while you fix it.
5. **A timer started at app start.** In zone.js apps, the server waits for the app to become stable, and the response gets slow. Fix: start timers only in the browser.

## Compare with

| | Client-side rendering | SSR | Prerendering (SSG) |
| --- | --- | --- | --- |
| HTML made | In the browser | On the server, per request | At build time |
| First view | Slowest | Fast | Fastest |
| Server needed | Static files only | Node.js server | Static files only |
| Fresh data | Yes | Yes | Only as fresh as the last build |
| SEO | Weak | Good | Good |

## Where I used this

- Did any app you worked on need SEO or link previews? How did it solve that?
- Did you use Angular Universal or `@angular/ssr`? What broke on the server?
- Did you see duplicate API calls or a flicker after load? How did you fix it?
- Which pages would you prerender, server-render or keep client-only in your current app?

## Remember this

- SSR: HTML on the server per request. Prerender: HTML at build time. CSR: HTML in the browser.
- Hydration reuses server HTML. Old Universal destroyed and redrew it.
- No `window` or `localStorage` on the server. Use `isPlatformBrowser` or `afterNextRender`.
- `provideClientHydration()` also stops duplicate GET calls with the transfer cache.
- SSR needs Node.js. On Azure, host it apart from the .NET API.
