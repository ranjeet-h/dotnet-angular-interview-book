# Micro-frontends with Angular

> Type: A · Level: Senior · Asked in: frontend, full stack, lead · Checked on: 2026-12-23

## Why this exists

A big portal has many teams working on one Angular app. One team's bug blocks everyone's release. The build takes a long time, and every upgrade needs all teams at once. Teams want to ship their own screens on their own schedule.

## The idea in plain words

Think of a food court. Each stall has its own kitchen and staff. The customer sees one hall, with shared tables and one entrance. A stall can change its menu without closing the others.

A **micro-frontend** is a part of the web app that one team builds and deploys alone. A **shell** (also called the host) is the main app that loads these parts.

## How it works

1. The shell loads first. It owns the menu, login and layout.
2. The user opens a route, such as `/payroll`.
3. The shell reads a small manifest that says where the payroll app lives.
4. It downloads that app's code at run time.
5. The payroll routes or component appear inside the shell.
6. Shared libraries, such as Angular and RxJS, load only once when versions match.

```mermaid
flowchart LR
    U[User] --> S[Shell app]
    S --> M[Manifest with URLs]
    S -->|loads at run time| A[Payroll app, team A]
    S -->|loads at run time| B[Leave app, team B]
    A --> API1[Payroll API]
    B --> API2[Leave API]
```

Common ways to join the parts:

- **Module Federation.** A bundler feature that loads code from another build at run time.
- **Native Federation.** The same idea built on browser standards, used with the newer Angular builder.
- **Web Components.** Each part is a custom HTML tag. It works across frameworks.
- **iframes.** Strong isolation, but poor layout, routing and shared login.

## Code you would write at work

This example uses the community package `@angular-architects/native-federation`. Check its docs for the exact setup for your Angular version.

```typescript
// shell: app.routes.ts
import { loadRemoteModule } from '@angular-architects/native-federation';

export const routes: Routes = [
  {
    path: 'payroll',
    // The code comes from another deployment, not from this build
    loadChildren: () =>
      loadRemoteModule('payroll', './routes')
        .then(m => m.PAYROLL_ROUTES)
        // If that team's app is down, keep the shell working
        .catch(() => import('./unavailable.routes').then(m => m.ROUTES))
  }
];
```

Parts should not call each other directly. Use the URL, or a small event contract.

```typescript
// A shared, versioned contract. Both sides depend only on this.
export interface EmployeeSelected {
  version: 1;
  employeeId: number;
}

// Sender
const detail: EmployeeSelected = { version: 1, employeeId: 42 };
window.dispatchEvent(new CustomEvent('employee-selected', { detail }));
```

## Version notes

| Version | How it works there | What to say in the interview |
|---|---|---|
| AngularJS and classic apps | Teams often used iframes or separate pages | "It isolates well but the user experience suffers" |
| Angular with the webpack builder | Module Federation is the usual choice | "The shell and remotes share libraries through webpack" |
| Angular with the newer application builder | Native Federation is a common choice | "It uses ES modules and import maps, so it is not tied to webpack" |

## Interview questions

### Q1. What is a micro-frontend, and when would you use one?

**Say this first:** It is a part of a web app that one team builds and deploys alone. I would use it only when several teams block each other on releases.

<details>
<summary>Deeper answer</summary>

The main gain is team independence, not speed for the user. The cost is more pipelines, version management and harder testing. For one small team, a modular monolith with lazy routes is better.

</details>

**Follow-ups:**
- What would you try before micro-frontends?
- How many teams make it worth it?

**Avoid saying:** "It makes the app faster." It often adds downloads and can make it slower.

### Q2. How is it different from lazy loading?

**Say this first:** Lazy loading splits one build into pieces. Micro-frontends load pieces that were built and deployed separately.

<details>
<summary>Deeper answer</summary>

With lazy loading, one change still needs one release of the whole app. With federation, the payroll team deploys, and the shell picks up the new code.

</details>

**Follow-ups:**
- Can you use both together?

### Q3. How do the parts share libraries?

**Say this first:** Angular and RxJS are marked as shared singletons. The browser then loads one copy, if the versions are compatible.

<details>
<summary>Deeper answer</summary>

Two copies of Angular cause large downloads and broken dependency injection. Teams agree on a version range. A strict check fails early when a remote does not fit.

</details>

**Follow-ups:**
- How do you upgrade Angular across ten remotes?

### Q4. How do the parts talk to each other?

**Say this first:** As little as possible. I pass data through the URL first, then through small versioned events.

<details>
<summary>Deeper answer</summary>

A shared global store couples the teams again. The backend stays the source of truth. Login is owned by the shell, and remotes use the same HTTP interceptor or a shared auth service.

</details>

**Follow-ups:**
- Where do you keep the access token?

### Q5. What happens if one remote is down or broken?

**Say this first:** The shell must keep working. I catch the load error and show a friendly page for that area only.

<details>
<summary>Deeper answer</summary>

Log the failure with the remote's name and version. Keep the previous build on the server, so you can point the manifest back to it.

</details>

**Follow-ups:**
- How do you roll back one remote?

### Q6. How do you keep the same look across teams?

**Say this first:** A shared design system, published as a versioned package. Teams use its components and do not restyle the shell.

<details>
<summary>Deeper answer</summary>

Watch for global CSS from one remote that changes another. Component styles and a naming prefix reduce this.

</details>

### Q7. How do you test and deploy it?

**Say this first:** Each remote has its own tests and pipeline. I also keep a few end-to-end tests of the whole portal.

<details>
<summary>Deeper answer</summary>

Contract tests check the events and exported routes. In Azure, each remote can be its own static site or storage folder behind one CDN. The manifest is set per environment.

</details>

## Mistakes in real projects

- **Splitting too early.** Start with a well divided single app or an Nx monorepo.
- **Splitting by technical layer.** Split by business area, such as payroll and leave.
- **No fallback.** One failed download gives a blank page. Catch load errors.
- **Sharing everything.** A big shared library forces all teams to release together.
- **Different major versions everywhere.** Users download several frameworks. Agree on an upgrade window.

## Compare with

| Topic | Built | Deployed | Best for |
|---|---|---|---|
| Lazy loaded routes | Together | Together | One or two teams |
| Nx monorepo libraries | Together, only what changed | Usually together | Many teams that can release together |
| Micro-frontends | Separately | Separately | Teams that must release alone |

## Where I used this

- Did your project have several teams on one front end? What blocked releases?
- What did you choose: lazy modules, a monorepo, iframes or federation? Why?
- How did you share login and styles?

If you have not used it, say so. Then explain when you would choose it.

## Remember this

- The gain is team independence. The price is complexity.
- Shell plus remotes, split by business area.
- Share Angular once, and agree on versions.
- Communicate through URL and small versioned events.
- Always handle a remote that fails to load.
