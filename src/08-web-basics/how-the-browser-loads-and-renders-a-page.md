# How the browser loads and renders a page

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

Your Angular app shows a white screen for three seconds before anything appears. A product manager asks why. You open DevTools and see one big JavaScript file blocking everything.

Another page jumps and stutters when the user scrolls. The cause is code that reads and changes layout in a loop.

To fix these problems, you must know what the browser does between "user presses Enter" and "pixels on screen". Interviewers ask "what happens when you type a URL?" to see if you know this path end to end.

## The idea in plain words

Think of building a house from a drawing.

1. First you get the drawing (download the HTML).
2. You list every room and wall (build the DOM).
3. You read the paint and furniture notes (build the CSSOM from CSS).
4. You combine them into a plan of what is actually visible (the render tree).
5. You measure where every wall goes (layout).
6. You paint the walls (paint).
7. You stack the floors in the right order (composite).

If the painter must stop and wait for a late note, the work pauses. A blocking script is that late note.

The **critical rendering path** is the set of steps the browser must finish before it can show the first pixels. Making a page fast means making this path short.

## How it works

**Part 1: getting the page.**

1. **URL parse.** The browser reads the scheme (`https`), the host and the path.
2. **Cache check.** If a fresh copy is in the HTTP cache, the browser uses it and skips the network.
3. **DNS lookup.** DNS (Domain Name System) turns `app.example.com` into an IP address.
4. **TCP connection.** The browser opens a connection to that IP, usually on port 443.
5. **TLS handshake.** TLS is the encryption behind HTTPS. The browser checks the server's certificate and agrees on keys.
6. **HTTP request.** The browser sends `GET /` with headers like `Accept`, `Cookie` and `User-Agent`.
7. **Response.** The server (IIS, Kestrel, or Azure App Service) returns status `200` and the HTML.

**Part 2: turning HTML into pixels.**

1. **Parse HTML into the DOM.** The DOM (Document Object Model) is a tree of objects, one for each tag.
2. **Find other files.** A helper called the **preload scanner** looks ahead in the HTML. It starts downloading CSS, scripts and images early.
3. **Parse CSS into the CSSOM.** The CSSOM is a tree of style rules. CSS is **render-blocking**: the browser does not paint until it has the CSS in `<head>`.
4. **Run scripts.** A normal `<script>` tag is **parser-blocking**. The parser stops, downloads the script, runs it, then continues. `defer`, `async` and `type="module"` change this.
5. **Build the render tree.** The browser joins the DOM and CSSOM. It drops hidden things, like `display: none` and `<head>`.
6. **Layout (also called reflow).** The browser works out the size and position of every box.
7. **Paint.** The browser fills in pixels: text, colours, borders, shadows.
8. **Composite.** The browser draws layers in the right order on the screen. The GPU often does this step.

```mermaid
flowchart LR
    A[HTML bytes] --> B[DOM]
    C[CSS bytes] --> D[CSSOM]
    B --> E[Render tree]
    D --> E
    E --> F[Layout]
    F --> G[Paint]
    G --> H[Composite]
    J[JavaScript] -.can change.-> B
    J -.can change.-> D
```

**How script tags differ:**

| Tag | Blocks HTML parsing? | When it runs | Order kept? |
| --- | --- | --- | --- |
| `<script src>` | Yes | As soon as it downloads | Yes |
| `<script defer src>` | No | After HTML is parsed, before `DOMContentLoaded` | Yes |
| `<script async src>` | No while downloading, yes while running | As soon as it downloads | No |
| `<script type="module" src>` | No | Like `defer` by default | Yes |

**Two page events:**

- `DOMContentLoaded` fires when the HTML is parsed and deferred scripts have run. Images may still be loading.
- `load` fires when everything, including images and iframes, has finished.

**What happens after the first paint.** When JavaScript changes the page, the browser may repeat some steps:

- Change `width`, `height`, `top` or add elements: layout, then paint, then composite. This is the most costly.
- Change `color` or `background`: paint, then composite.
- Change `transform` or `opacity`: often composite only. This is the cheapest, so use it for animations.

## Code you would write at work

**An Angular app's `index.html` after a build.** The CLI adds module scripts, which do not block parsing:

```html
<!doctype html>
<html lang="en">
<head>
  <base href="/">
  <link rel="stylesheet" href="styles-ABC123.css">   <!-- render-blocking, so keep it small -->
  <link rel="preconnect" href="https://api.example.com"> <!-- start DNS, TCP and TLS early -->
</head>
<body>
  <app-root></app-root>                               <!-- empty until Angular runs, unless SSR -->
  <script src="main-XYZ789.js" type="module"></script> <!-- deferred by default -->
</body>
</html>
```

**Classic ASP.NET MVC 5 layout.** Scripts go at the end of `<body>` so they do not block the page:

```cshtml
@* _Layout.cshtml, MVC 5 on .NET Framework 4.x *@
<head>
    @Styles.Render("~/Content/css")       @* CSS in head: needed for the first paint *@
</head>
<body>
    @RenderBody()
    @Scripts.Render("~/bundles/jquery")   @* at the end, so HTML shows before scripts run *@
    @RenderSection("scripts", required: false)
</body>
```

**Avoiding layout thrashing.** Reading layout after each write forces the browser to do layout again and again:

```typescript
// Bad: each offsetWidth read forces a new layout, because we just changed styles
items.forEach(el => {
  el.style.width = container.offsetWidth / 2 + 'px';
});

// Good: read once, then write many times
const half = container.offsetWidth / 2;
items.forEach(el => (el.style.width = half + 'px'));
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| Classic MVC 5 and WebForms | The server renders full HTML. Scripts at the bottom of `<body>`. `System.Web.Optimization` bundles and minifies CSS and JS. | "The server sent ready HTML, so first paint was fast. We kept scripts at the bottom." |
| AngularJS 1.x | The page loads, then AngularJS compiles the DOM. Users could see raw `{{ }}` for a moment, so we used `ng-cloak`. | "AngularJS changed the DOM after load. ng-cloak hid the raw template." |
| Angular 2 to 7 | The CLI (webpack) builds bundles. The app renders only in the browser. Angular Universal added server rendering. | "A plain Angular app shows an empty `<app-root>` until JavaScript runs." |
| Angular 8 to 12 | Differential loading: modern browsers got ES2015 module bundles, old browsers got ES5 `nomodule` bundles. | "Differential loading served smaller bundles to modern browsers." |
| Angular 13 and later | IE11 support and differential loading removed. One modern bundle set. | "Since Angular 13 we ship only modern JavaScript." |
| Angular 17 and later | The esbuild-based application builder is the default for new projects. SSR is built into the CLI. Hydration reuses the server HTML instead of rebuilding it. `@defer` loads parts of a template later. | "With SSR and hydration, the user sees content before JavaScript loads. @defer keeps the first bundle small." |

## Interview questions

### Q1. What happens when you type a URL and press Enter?

**Say this first:** The browser finds the server's IP with DNS, opens a TCP connection, and does a TLS handshake for HTTPS. It sends an HTTP request and gets back HTML. Then it builds the DOM and CSSOM, does layout and paint, and shows the page.

<details>
<summary>Deeper answer</summary>

Give the steps in order: URL parse, cache check, DNS, TCP, TLS, request, response. With HTTP/3, QUIC over UDP does the connection and encryption setup together, in place of TCP plus TLS. Then the rendering steps: DOM, CSSOM, render tree, layout, paint, composite. Mention that CSS blocks rendering and normal scripts block parsing.

For a full stack answer, add the server side. On Azure App Service, the request reaches IIS or Kestrel. The .NET pipeline runs and the controller may query SQL Server. Then the response goes back. Interviewers like it when you connect both halves.

</details>

**Follow-ups:**
- What does the preload scanner do?
- Where can caching happen in this path? (Browser cache, CDN, server cache, database cache.)

**Avoid saying:** only "the browser sends a request and shows the page." The question is about the steps.

### Q2. What is the difference between defer and async on a script tag?

**Say this first:** Both download the script without blocking HTML parsing. A `defer` script runs after the HTML is parsed, and deferred scripts keep their order. An `async` script runs as soon as it downloads, in any order.

<details>
<summary>Deeper answer</summary>

Use `defer` for your app code that needs the DOM and depends on other scripts. Use `async` for independent scripts like analytics, which do not depend on anything. Module scripts (`type="module"`) behave like `defer` by default. That is why Angular's built `index.html` does not need `defer`.

</details>

**Follow-ups:**
- Why did old projects put scripts at the bottom of `<body>`? (Before `defer` was common, this stopped scripts from blocking the HTML above them.)

**Avoid saying:** "async and defer are the same." Order and timing differ.

### Q3. What is the critical rendering path?

**Say this first:** It is the set of steps the browser must finish before the first paint. They are DOM, CSSOM, render tree, layout and paint. Anything that blocks these steps, like large CSS or a blocking script, delays what the user sees.

<details>
<summary>Deeper answer</summary>

To shorten it:

- Keep critical CSS small. Angular can inline critical CSS for you in production builds.
- Move scripts off the path with `defer` or `type="module"`.
- Use `preconnect` for the API host and `preload` for the hero image or main font.
- Use server-side rendering so the first HTML already has content.

</details>

**Follow-ups:**
- Is CSS render-blocking or parser-blocking? (Render-blocking. The parser continues, but nothing paints until CSS arrives.)

**Avoid saying:** "Images block rendering." Images load in parallel and do not block the first paint.

### Q4. What is the difference between reflow and repaint?

**Say this first:** Reflow, also called layout, recalculates the size and position of elements. Repaint redraws pixels without changing layout, like a colour change. Reflow is more costly, and it usually causes a repaint too.

<details>
<summary>Deeper answer</summary>

Changing `width`, adding a row to a table, or changing font size causes reflow. Changing `color` or `visibility` causes only a repaint. Changing `transform` or `opacity` can skip both and only composite, so animate with these.

**Layout thrashing** is when code writes a style, then reads a layout value like `offsetHeight`, again and again in a loop. Each read forces a fresh layout. Fix it by reading first, then writing. `requestAnimationFrame` helps you batch visual changes before the next frame.

</details>

**Follow-ups:**
- Why is animating `left` worse than animating `transform`?
- How would you find layout thrashing? (The DevTools Performance panel shows "Forced reflow" warnings.)

**Avoid saying:** "Reflow and repaint are the same thing."

### Q5. What is the difference between DOMContentLoaded and load?

**Say this first:** `DOMContentLoaded` fires when the HTML is parsed and deferred scripts have run. `load` fires later, when all images, styles and iframes have finished too.

<details>
<summary>Deeper answer</summary>

In jQuery, `$(document).ready()` waits for `DOMContentLoaded`. `$(window).on('load')` waits for everything. In Angular you rarely use these events. Angular bootstraps from `main.ts`, and you use lifecycle hooks like `ngOnInit` or `afterNextRender` instead.

</details>

**Follow-ups:**
- When would you need `load`? (When code needs image sizes.)

**Avoid saying:** "DOMContentLoaded waits for images."

### Q6. Why does an Angular app show a blank page at first, and how do you fix it?

**Say this first:** Without SSR, the HTML has only an empty `<app-root>`. The browser must download, parse and run the JavaScript before Angular can render anything. Fix it with smaller bundles, lazy loading, `@defer`, and server-side rendering with hydration.

<details>
<summary>Deeper answer</summary>

Steps a 6-year developer would take:

1. Run a production build and check the bundle sizes. Set `budgets` in `angular.json` so the build warns when a bundle grows.
2. Lazy load feature routes with `loadComponent` or `loadChildren`.
3. Use `@defer` for heavy parts below the fold, like charts.
4. Add SSR with hydration, so the server sends real HTML and Angular reuses it.
5. Serve files from a CDN, such as Azure Front Door, with compression and long cache times for hashed files.

A simple loading message inside `<app-root>` in `index.html` also helps. The user sees it until Angular replaces it.

</details>

**Follow-ups:**
- What is hydration?
- How do you measure the improvement? (Lighthouse, and field data like Largest Contentful Paint.)

**Avoid saying:** "Just buy a faster server." Most of the delay is in the browser.

### Q7. What does the GPU do in rendering, and what is a layer?

**Say this first:** The browser can put some elements on their own layers. The GPU then combines the layers in the composite step. Moving a layer with `transform` does not need new layout or paint, so it is smooth.

<details>
<summary>Deeper answer</summary>

Elements often get their own layer when they use `transform` animations, `will-change`, `position: fixed`, video, or canvas. Too many layers use a lot of memory, so add `will-change` only where you measured a need. The DevTools Layers panel shows them.

</details>

**Follow-ups:**
- What does `will-change: transform` do? (It hints that the element will move, so the browser can prepare a layer.)

**Avoid saying:** "Put `will-change` on everything to make it fast." It wastes memory.

## Mistakes in real projects

1. **A large blocking script in `<head>`.** The page stays white until it loads. Fix: use `defer` or `type="module"`, or move it to the end of `<body>`.
2. **Huge global CSS.** Bootstrap plus several themes in `styles.css` delays first paint. Fix: remove unused CSS and import only the parts you use.
3. **Layout thrashing in loops.** Reading `offsetHeight` after each style change makes scrolling slow. Fix: read once, then write.
4. **Animating `top`, `left` or `width`.** The animation stutters on cheap phones. Fix: animate `transform` and `opacity`.
5. **Images without width and height.** The page jumps when images load. Fix: always set size, or use `NgOptimizedImage`, which asks for it.

## Compare with

| | Client-side rendering (CSR) | Server-side rendering (SSR) | Static generation (prerender) |
| --- | --- | --- | --- |
| First HTML | Empty shell | Full content | Full content |
| When HTML is made | In the browser | On each request, on the server | Once, at build time |
| First paint | Slower | Faster | Fastest |
| Example | Default Angular app | Angular SSR, MVC 5 Razor views | Angular prerendered marketing pages |

## Where I used this

- Did your Angular app have a slow first load? What did you change, and what did the numbers show?
- Did your MVC 5 layout put scripts at the bottom, or use bundling?
- Did you ever fix a stuttering scroll or animation? What was the cause?
- Has your team tried SSR, prerendering or `@defer`?

## Remember this

- Network: DNS, TCP, TLS, HTTP request, response.
- Rendering: DOM, CSSOM, render tree, layout, paint, composite.
- CSS blocks rendering. A normal script blocks parsing. `defer` and module scripts do not.
- Layout is costly. Animate `transform` and `opacity`.
- A plain Angular app is empty until JavaScript runs. SSR, lazy loading and `@defer` help.
