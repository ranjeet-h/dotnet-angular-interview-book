# Angular 2 to 14

> Type: Guide · Checked on: 2026-12-22

## In one line

These versions built the base: the CLI, lazy loading, the Ivy compiler, typed forms and the first standalone components.

## Release facts

| Version | Year | One thing to remember |
|---|---|---|
| 2 | 2016 | The rewrite |
| 4 | 2017 | Smaller code; `*ngIf` with `else` |
| 5 | 2017 | Better build optimiser |
| 6 | 2018 | `ng update`, `ng add`, `providedIn: 'root'` |
| 7 | 2018 | CLI prompts, budgets |
| 8 | 2019 | Dynamic `import()` for lazy routes; Ivy preview |
| 9 | 2020 | Ivy is the default compiler |
| 10 | 2020 | Stricter project option |
| 11 | 2020 | Faster builds |
| 12 | 2021 | `??` in templates; View Engine deprecated |
| 13 | 2021 | View Engine removed; IE11 dropped |
| 14 | 2022 | Standalone preview, typed forms, `inject()` |

All of these versions are out of support now.

## What changed that matters

**Ivy (version 9).** Ivy is the current compiler and runtime. It gives smaller builds, clearer errors and faster rebuilds. View Engine was the old one.

**Lazy loading (version 8).** The route now uses a normal JavaScript import:

```typescript
// Angular 8 and later
{ path: 'admin', loadChildren: () => import('./admin/admin.module').then(m => m.AdminModule) }
```

**Tree-shakable services (version 6).** `providedIn: 'root'` lets the build drop unused services.

**Typed forms (version 14).** `FormGroup` and `FormControl` now know their value types.

**Standalone (version 14).** Components could work without an `NgModule`, as a preview. See [standalone vs NgModules](../07-angular/standalone-components-vs-ngmodules.md).

### Code by era

```typescript
// Angular 4: else branch in a template
// <div *ngIf="user; else loading">{{ user.name }}</div>
// <ng-template #loading>Loading...</ng-template>

// Angular 6: a service registers itself
@Injectable({ providedIn: 'root' })
export class CartService {}

// Angular 14: typed form
const form = new FormGroup({
  email: new FormControl('', { nonNullable: true }),
  age: new FormControl<number | null>(null),
});
const email: string = form.getRawValue().email;

// Angular 14: inject() in a field
export class OrdersComponent {
  private orders = inject(OrderService);
}
```

### RxJS changed along the way

- Angular 5 to 6 moved to pipeable operators: `source.pipe(map(...))`.
- RxJS 6 changed import paths, and `ng update` helped with the move.

### Upgrade points that still show up in old projects

| Old thing | Newer replacement |
| --- | --- |
| `HttpModule` and `Http` | `HttpClient` |
| `entryComponents` | Not needed with Ivy |
| `ngcc` step | Gone in later versions |
| `TSLint` | ESLint |
| Protractor | Cypress, Playwright or others |

## What interviewers ask

### Q1. What is Ivy?

**Say this first:** Ivy is Angular's compiler and rendering engine. It became the default in Angular 9. It made bundles smaller and debugging easier.

<details>
<summary>Deeper answer</summary>

Ivy compiles each component on its own. Unused features can be removed from the build. Old libraries once needed a tool called `ngcc`, which later versions removed.

</details>

**Follow-ups:**
- What is AOT compilation?

**Avoid saying:** "Ivy is a UI library." It is the compiler and renderer.

### Q2. How do you upgrade an old Angular app?

**Say this first:** I upgrade one major version at a time with `ng update`. I commit after each step and run tests. I check the update guide for manual changes.

<details>
<summary>Deeper answer</summary>

Upgrade Node and TypeScript as each version asks. Check third-party libraries first, because they often block the move. See [upgrading with ng update](../07-angular/upgrading-angular-with-ng-update.md).

</details>

**Follow-ups:**
- What if a library has no newer version?

**Avoid saying:** "I change the version numbers in `package.json`." That skips the automatic code migrations.

### Q3. What did typed forms give you?

**Say this first:** The compiler checks the shape of form values. A wrong field name or type fails at build time, not at run time.

<details>
<summary>Deeper answer</summary>

`ng update` could switch old code to `UntypedFormControl`. You then move to typed controls step by step.

</details>

**Follow-ups:**
- Why can a typed value still be `null`?

**Avoid saying:** "Typed forms validate user input." They check types in code, not what the user types.

### Q4. What did `providedIn: 'root'` change?

**Say this first:** The service registers itself, so no module list is needed. An unused service can be removed from the build.

<details>
<summary>Deeper answer</summary>

It is one instance for the whole app. A lazy feature that needs its own copy can provide it in the route or component.

</details>

**Follow-ups:**
- What is an injector hierarchy?

### Q5. What did AOT change for you?

**Say this first:** Templates compile at build time. Errors appear in the build, and the browser does less work.

<details>
<summary>Deeper answer</summary>

The compiler is not shipped to the browser, so the bundle is smaller. From version 9, AOT is the normal mode in development too.

</details>

**Follow-ups:**
- What is JIT compilation?

### Q6. What is lazy loading, and how do you check it works?

**Say this first:** A feature's code downloads only when its route is opened. I check the network tab for a new file.

<details>
<summary>Deeper answer</summary>

It fails if the main bundle imports something from the lazy feature. Then the code is pulled into the first download.

</details>

**Follow-ups:**
- What is preloading?

### Q7. What did version 14 add that changed daily code?

**Say this first:** Typed reactive forms, `inject()` for dependencies and the first standalone components.

<details>
<summary>Deeper answer</summary>

`inject()` must run in an injection context, such as a field initializer or constructor. Calling it in a click handler fails.

</details>

**Follow-ups:**
- Why is `inject()` useful in a base class?

### Q8. You inherit an Angular 8 app. What is your first week?

**Say this first:** I run it, read `package.json`, check tests and list old libraries. Then I plan the upgrade one major at a time.

<details>
<summary>Deeper answer</summary>

Do not change code style and versions together. Agree a test for each important screen first.

</details>

**Follow-ups:**
- What if the business will not pay for an upgrade?

## Common mistakes

- Saying `ViewEngine` and Ivy are both current.
- Saying standalone was stable in 14. It was a preview.
- Running `ng update` across several major versions at once.
- Using `any` to avoid typed form errors during an upgrade, and leaving it there.
- Thinking lazy loading works without checking the built files.

## Remember this

- 2 is the rewrite; there is no 3.
- 8: dynamic import for lazy routes.
- 9: Ivy by default.
- 13: View Engine and IE11 gone.
- 14: typed forms, `inject()`, standalone preview.
