# Angular CLI, builds, environments and proxy config

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

You start the Angular app on `http://localhost:4200` and the .NET API on `https://localhost:7001`. The first API call fails with a CORS error. You add CORS in the API, and now login cookies do not work.

Later the app goes to test, UAT and production on Azure. Each one has a different API URL. The team builds the app three times, and one day the production build points to the test API. All of these are CLI, build and config problems. Interviewers ask about them because every Angular developer meets them in the first week.

## The idea in plain words

Think of a dabbawala route. The same tiffin box travels from home to the office every day. The box does not change. Only the address label changes for each customer. A good system writes the address on a label, not into the box itself.

- The tiffin box is your built Angular app: HTML, JS and CSS.
- The address label is configuration, like the API URL.
- Building a new box for each customer is building once per environment. It works, but it is slow and risky.

The **Angular CLI** (command line interface) is the `ng` tool. It creates projects, generates code, runs the dev server, builds, tests and upgrades.

A **build** turns your TypeScript, templates and styles into small JavaScript, CSS and HTML files that a browser can run.

A **proxy** in the dev server forwards calls like `/api/...` from `localhost:4200` to your .NET API. The browser sees only one origin, so there is no CORS problem.

## How it works

1. **`angular.json`** is the CLI's settings file. For each project, it has **targets** like `build`, `serve` and `test`. Each target names a **builder**, the tool that does the work, and its options.
2. Each target can have **configurations**, like `production` and `development`. `ng build` uses the default one, which is `production` in new projects since Angular 12. `ng serve` uses `development`.
3. **Environments.** `src/environments/environment.ts` holds values like `apiUrl`. The production configuration has a `fileReplacements` entry. It swaps in `environment.prod.ts` at build time.
4. **The build.** The CLI compiles templates ahead of time (AOT) and bundles the code. It removes unused code (tree-shaking) and minifies the rest. It adds a hash to each file name, like `main-ABC123.js`. The hash changes when the content changes, so browsers do not use an old cached file.
5. **The dev server.** `ng serve` builds in memory, watches files and reloads the browser when you save. With a `proxyConfig`, it forwards matching paths to another server.
6. **Output.** The files go to `dist/<project>/`. The newer application builder puts the browser files in `dist/<project>/browser/`.

```mermaid
flowchart LR
    B[Browser at localhost:4200] -->|/main.js, /index.html| D[ng serve]
    B -->|/api/orders| D
    D -->|forwards /api/*| API[.NET API at localhost:7001]
    API --> DB[(SQL Server)]
```

## Code you would write at work

**Common commands:**

```bash
ng new shop --routing --style=scss     # standalone components are the default from Angular 17
ng generate component orders/order-list
ng generate service core/order-api
ng serve --open                         # dev server on http://localhost:4200
ng build                                # production build by default (Angular 12 and later)
ng test
ng update @angular/core @angular/cli    # upgrade with code migrations
ng add @angular/material                # install a library and run its setup
```

**A proxy file for the .NET API** (`proxy.conf.json` next to `angular.json`):

```json
{
  "/api": {
    "target": "https://localhost:7001",
    "secure": false,
    "changeOrigin": true,
    "logLevel": "debug"
  }
}
```

- `"/api"` forwards every path that starts with `/api`.
- `"secure": false` accepts the ASP.NET Core development certificate. Node does not trust it the way Windows does.
- `"changeOrigin": true` sets the `Host` header to the target, which some servers need.

Use it with `ng serve --proxy-config proxy.conf.json`, or set it once in `angular.json`:

```json
"serve": {
  "builder": "@angular/build:dev-server",
  "options": { "proxyConfig": "proxy.conf.json" }
}
```

Older projects use `@angular-devkit/build-angular:dev-server` as the builder name. The proxy option is the same.

**Environment files and file replacement:**

```typescript
// src/environments/environment.ts (used by ng serve)
export const environment = { production: false, apiUrl: '/api' };

// src/environments/environment.prod.ts
export const environment = { production: true, apiUrl: 'https://api.myshop.in/api' };
```

```json
"configurations": {
  "production": {
    "fileReplacements": [
      { "replace": "src/environments/environment.ts", "with": "src/environments/environment.prod.ts" }
    ]
  }
}
```

From Angular 15, `ng new` does not create these files. Run `ng generate environments` to add them.

**Build once, deploy many: load settings at startup** (Angular 19 and later):

```typescript
// app.config.ts: read /config.json before the app starts
provideAppInitializer(() => {
  const config = inject(AppConfigService);
  return fetch('/config.json')            // the release pipeline writes this file per environment
    .then(r => r.json())
    .then(c => config.set(c));
}),
```

Before Angular 19, the same thing used the `APP_INITIALIZER` token with a factory function.

**An Azure DevOps pipeline** that builds once and publishes the files:

```yaml
trigger: [ main ]
pool: { vmImage: ubuntu-latest }
steps:
  - task: NodeTool@0
    inputs: { versionSpec: '22.x' }   # pick a Node version your Angular version supports
  - script: npm ci                    # exact versions from package-lock.json
  - script: npx ng build --configuration production
  - task: PublishPipelineArtifact@1
    inputs: { targetPath: 'dist/shop/browser', artifact: 'web' }
```

The release stage then deploys the same `web` artifact to each environment. It writes that environment's `config.json` during the deploy.

**Serving Angular from ASP.NET Core** (same origin, so no CORS):

```csharp
// Program.cs (ASP.NET Core 6 and later); Angular files copied into wwwroot
app.UseStaticFiles();
app.MapControllers();
app.MapFallbackToFile("index.html"); // deep links like /orders/42 return the Angular app
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | No official CLI. Teams used Grunt, Gulp, Bower and later webpack, with their own scripts. | "AngularJS builds were custom scripts, different in every project." |
| Angular 2 to 11 | The CLI with the webpack-based `browser` builder. `ng build --prod` makes a production build. `environment.ts` and `environment.prod.ts` come with every new project. TSLint is the linter. | "We used `ng build --prod` and environment files." |
| Angular 12 to 14 | Production is the default for `ng build`. `--prod` is deprecated, and later removed. Strict mode is the default for new projects. TSLint is replaced by angular-eslint. Protractor is no longer set up for end-to-end tests. | "Since 12, `ng build` is a production build. We lint with ESLint." |
| Angular 15 to 16 | New projects have no environment files. `ng generate environments` adds them. An esbuild-based builder appears as a preview. | "Angular 15 nudged teams toward runtime config instead of many builds." |
| Angular 17 to 18 | The esbuild-based **application builder** with a Vite dev server is the default for new projects. Builds are much faster. Output moves to `dist/<project>/browser`. Angular 18 adds the `@angular/build` package, and `ng update` offers a migration to the new builder. | "We moved to the application builder. Build times dropped a lot. Note the new output folder." |
| Angular 19 to 20 | `provideAppInitializer` replaces the `APP_INITIALIZER` token. The webpack builders still work but get no new features. | "For startup config we use `provideAppInitializer`." |
| Angular 21 and later | New projects use Vitest as the default unit test runner instead of Karma. Check the official release notes for your version. | "New projects test with Vitest. Older projects may still use Karma with Jasmine." |

## Interview questions

### Q1. What is `angular.json`, and what does it hold?

**Say this first:** It is the workspace settings file for the Angular CLI. For each project, it lists targets like build, serve and test. Each target has a builder, options and configurations, like production and development. It is where we set output paths, file replacements, budgets, styles, assets and the proxy file.

<details>
<summary>Deeper answer</summary>

A workspace can hold many projects, like an app and a library. `ng build my-lib` builds just that project.

Important options under `build`:
- `outputPath`: where files go.
- `assets`: files copied as they are, like icons and `config.json`.
- `styles` and `scripts`: global CSS and old non-module scripts.
- `budgets`: size limits that warn or fail the build.
- `fileReplacements`: swap files per configuration.

</details>

**Follow-ups:**
- What is a builder?
- Where do you add a global stylesheet? (In `styles` in `angular.json`, or import it in `styles.scss`.)

**Avoid saying:** "`angular.json` holds npm packages." That is `package.json`.

### Q2. How do environment files work, and what is their weakness?

**Say this first:** `environment.ts` holds settings like the API URL. In the production configuration, `fileReplacements` swaps it for `environment.prod.ts` at build time. The weakness is that the values are baked into the JavaScript. So I need a new build for every environment.

<details>
<summary>Deeper answer</summary>

If we have dev, test, UAT and production, we build four times. The build that went to UAT is not the exact build that goes to production. That breaks the idea of "test what you ship".

Two common fixes:
- **Runtime config:** build once. Load `config.json` at startup with `provideAppInitializer`. The Azure DevOps release writes a different `config.json` per stage.
- **Relative URLs:** if Angular and the API share one domain, the API URL is `/api` everywhere. Azure Front Door or the ASP.NET Core host routes it.

Never put secrets in environment files. The browser can read them.

</details>

**Follow-ups:**
- Why did Angular 15 stop creating environment files in new projects?
- What can go in `config.json`, and what must not? (URLs and feature flags: yes. Secrets: never.)

**Avoid saying:** "Environment files are read at runtime." They are replaced at build time.

### Q3. How do you call a local .NET API from `ng serve` without CORS errors?

**Say this first:** I use the dev server proxy. In `proxy.conf.json`, I forward `/api` to the .NET API's URL, with `secure: false` for the dev certificate. Angular code calls relative URLs like `/api/orders`. The browser talks only to `localhost:4200`, so there is no cross-origin call.

<details>
<summary>Deeper answer</summary>

This also helps with cookie login. Cookies set by the API come back on the same origin as the app, so SameSite rules do not block them.

The other option is CORS in the API: `builder.Services.AddCors(...)` with `WithOrigins("http://localhost:4200")`. That works too. But you then need different URLs in dev and production. Cookies also need `AllowCredentials()` and `withCredentials: true`.

The Visual Studio template "Angular and ASP.NET Core" sets up a proxy for you. Its proxy file finds the API's local address for you.

</details>

**Follow-ups:**
- Is the proxy used in production? (No. It exists only in `ng serve`.)
- What does `changeOrigin` do?

**Avoid saying:** "I turn off CORS in Chrome with a flag." That hides the problem and is unsafe.

### Q4. What is the difference between the old webpack builder and the new application builder?

**Say this first:** The old `browser` builder used webpack. The application builder, the default since Angular 17, uses esbuild for building and Vite for the dev server. It is much faster. It also handles SSR and prerendering in the same builder.

<details>
<summary>Deeper answer</summary>

Things that change when you move:
- Output goes to `dist/<project>/browser`, so deployment paths must change.
- Custom webpack configs, used with `@angular-builders/custom-webpack`, do not work. You need another way to do what they did.
- Some option names change, like `main` becoming `browser`.

`ng update` offers a migration that changes `angular.json` for you. Then check the deploy pipeline for the new output path.

</details>

**Follow-ups:**
- What broke when you moved builders?
- Why is esbuild faster? (It is written in Go and runs work in parallel.)

**Avoid saying:** "Angular removed webpack completely." The webpack builders still exist for older projects.

### Q5. Why do deep links return 404 after deployment, and how do you fix it?

**Say this first:** The Angular router handles URLs like `/orders/42` in the browser. But when the user refreshes, the browser asks the server for `/orders/42`, and there is no such file. The fix is a fallback rule. Any unknown path that is not a file or an API call returns `index.html`.

<details>
<summary>Deeper answer</summary>

Where to set the fallback:
- **ASP.NET Core:** `app.MapFallbackToFile("index.html")`.
- **IIS:** a URL Rewrite rule in `web.config` that sends non-file requests to `/index.html`.
- **Azure Static Web Apps:** a `navigationFallback` setting in `staticwebapp.config.json`.
- **Azure App Service on Linux with Node:** a small server, or a startup command that serves `index.html` for unknown paths.

Also set the right `base href` when the app is not at the site root, for example `ng build --base-href /shop/`.

The old fix was `useHash: true` in the router, which makes URLs like `/#/orders/42`. It works without server changes, but the URLs look old and SSR cannot use them.

</details>

**Follow-ups:**
- What is `base href` for?

**Avoid saying:** "It is a bug in Angular routing." It is a server setting.

### Q6. How do you build and deploy an Angular app with Azure DevOps?

**Say this first:** The build pipeline installs Node, runs `npm ci`, lint, tests and `ng build`, then publishes the `dist` folder as an artifact. The release stages deploy that same artifact to each environment, like Azure Static Web Apps, App Service or the `wwwroot` of the .NET API.

<details>
<summary>Deeper answer</summary>

Good practices:
- Use `npm ci`, not `npm install`. It installs the exact versions from `package-lock.json`, and fails if the lock file is out of date.
- Cache the npm folder with the `Cache@2` task, to save time.
- Run tests in headless mode so they work on the build agent.
- Fail the build on budget errors.
- Build once. Use runtime config per stage.
- Set long cache headers for hashed files like `main-ABC123.js`. Set no-cache for `index.html`, so users get new releases.

If Angular is served by the .NET API, one pipeline can build both. It copies the Angular `dist/.../browser` files into the API's `wwwroot` before publishing.

</details>

**Follow-ups:**
- Why should `index.html` not be cached for long?
- How would you run only the projects that changed in a monorepo? (Nx affected commands.)

**Avoid saying:** "We build on the developer's machine and copy the files to the server." It cannot be repeated or audited.

### Q7. What is AOT, and why is it the default?

**Say this first:** AOT, ahead-of-time compilation, turns templates into JavaScript during the build. JIT, just-in-time, did it in the browser at startup. AOT gives faster startup, smaller bundles and template errors at build time. It is the default for builds since Angular 9.

<details>
<summary>Deeper answer</summary>

With JIT, the browser had to download the Angular compiler and compile every template before showing the page. With AOT, the compiler does not ship at all.

AOT also improves security. Templates are fixed at build time, so user input cannot become template code.

Template type checking happens at build time too. With `strictTemplates`, a typo like `{{ order.totl }}` fails the build.

</details>

**Follow-ups:**
- What is `strictTemplates`?

**Avoid saying:** "AOT is only for production." `ng serve` also uses AOT since Angular 9.

### Q8. Which CLI commands do you use every week, and what does `ng update` do?

**Say this first:** I use `ng serve`, `ng generate` for components and services, `ng build`, `ng test` and `ng lint`. `ng update` upgrades Angular packages and runs migrations. **Migrations** are scripts that change your code for breaking changes, like renamed APIs.

<details>
<summary>Deeper answer</summary>

`ng generate` uses **schematics**: templates that create or change files. Libraries ship their own, like `ng add @angular/material` or NgRx's generators.

For upgrades, go one major version at a time: 16 to 17, then 17 to 18. The Angular update guide on angular.dev lists the steps for each jump. Run `ng update` without arguments first. It shows which packages can be updated.

</details>

**Follow-ups:**
- Why update one major version at a time?
- What is a schematic?

**Avoid saying:** "I change the versions in `package.json` by hand." You miss the code migrations.

### Q9. What are bundle budgets, and what do you do when a build fails on one?

**Say this first:** A budget is a size limit in `angular.json`. The build warns or fails when a bundle grows past it. When it fails, I find what grew, then lazy load it or remove it. I raise the limit only with a clear reason.

<details>
<summary>Deeper answer</summary>

```json
"budgets": [
  { "type": "initial", "maximumWarning": "500kB", "maximumError": "1MB" },
  { "type": "anyComponentStyle", "maximumWarning": "4kB", "maximumError": "8kB" }
]
```

`initial` is what the browser loads before the app starts. To find the cause, build with `ng build --stats-json`. Then open the stats file in a bundle analyzer. Common causes are a whole library imported for one function, or a page that should be lazy loaded.

</details>

**Follow-ups:**
- How do you lazy load a route or part of a page?
- Why does a large initial bundle hurt users on mobile networks?

**Avoid saying:** "I just raise the budget." That hides a real slowdown.

## Mistakes in real projects

1. **A new build for every environment.** UAT tests a different build than production gets. Fix: build once, and load `config.json` at startup.
2. **Hard-coded `https://localhost:7001` in services.** It breaks everywhere except the developer's machine. Fix: relative `/api` URLs plus a proxy in dev.
3. **No fallback for deep links.** Refreshing a page gives 404. Fix: fallback to `index.html` on the server.
4. **`npm install` on the build agent.** Versions drift between builds. Fix: `npm ci` with a committed lock file.
5. **Wrong output path after the builder change.** The pipeline deploys an empty folder. Fix: point to `dist/<project>/browser` with the application builder.

## Compare with

| | Dev server proxy | CORS on the API | Same-origin hosting |
| --- | --- | --- | --- |
| Where | `ng serve` only | The .NET API | Production setup |
| How | Forwards `/api` to the API | `AddCors` with allowed origins | Angular in `wwwroot`, or Azure Front Door routes `/api` |
| Cookies | Work easily | Need `AllowCredentials` and `withCredentials` | Work easily |
| Used in production | No | Yes, when app and API are on different domains | Yes |

## Where I used this

- How did your team run Angular and the .NET API together on your machine? Proxy or CORS?
- How did your app get the API URL in each environment? Did it ever point to the wrong one?
- What did your build and release pipeline look like in Azure DevOps?
- Did you move to the application builder or upgrade Angular with `ng update`? What broke?

## Remember this

- `angular.json`: targets, builders, configurations. `ng build` is production by default since 12.
- Environment files are replaced at build time. For build once, deploy many, load `config.json` at startup.
- Proxy `/api` to the .NET API in dev. Use `secure: false` for the dev certificate.
- Application builder (esbuild and Vite) is the default since 17. Output goes to `dist/<project>/browser`.
- Deep links need a server fallback to `index.html`.
