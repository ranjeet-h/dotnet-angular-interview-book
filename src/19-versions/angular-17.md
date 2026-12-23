# Angular 17

> Type: Guide · Checked on: 2026-12-22

## In one line

Angular 17 added the new template control flow, `@defer` blocks and a faster build system.

## Release facts

| Item | Value |
|---|---|
| Released | November 2023 |
| Support now | Ended |
| TypeScript | 5.2 to 5.4, depending on the minor |
| Node.js | 18.13 or 20.9 and later |

## What changed that matters

- **New control flow (preview).** `@if`, `@for` and `@switch` are built into templates. See [control flow](../07-angular/control-flow-old-and-new-syntax.md).
- **`@defer` (preview).** It loads part of a page later. See [@defer](../07-angular/at-defer.md).
- **New application builder.** New projects build with esbuild and use Vite for the dev server.
- **Standalone by default** in new projects.
- **`signal` and `computed` are stable.**
- **Hydration is stable.**
- **New documentation site,** angular.dev.
- **Later minors** added signal inputs, `model()` and signal queries, first as previews.

```html
<!-- Angular 17 and later -->
@for (order of orders(); track order.id) {
  <app-order-row [order]="order" />
} @empty {
  <p>No orders yet.</p>
}
```

### More examples

```html
@if (user(); as u) {
  <h2>{{ u.name }}</h2>
} @else {
  <p>Please sign in.</p>
}

@switch (order.status) {
  @case ('Paid') { <span>Paid</span> }
  @case ('New') { <span>Waiting</span> }
  @default { <span>Unknown</span> }
}

@defer (on viewport) {
  <app-sales-chart />
} @placeholder {
  <div class="chart-box">Chart</div>
} @loading (minimum 300ms) {
  <p>Loading...</p>
} @error {
  <p>Could not load the chart.</p>
}
```

```bash
# converts old templates to the new control flow
ng generate @angular/core:control-flow
```

### Upgrade points

- Node 16 support ended, so update build agents to 18.13 or later.
- Moving to the new builder can break custom webpack settings.
- Output folder layout changes with the application builder. Check deployment scripts, for example in Azure DevOps.

## What interviewers ask

### Q1. Why is the new control flow better than `*ngFor`?

**Say this first:** It needs no imports and reads like normal code. `track` is required, which avoids a common performance bug. It also has a built-in `@empty` block.

<details>
<summary>Deeper answer</summary>

`track` tells Angular which item is which. It can then move DOM nodes instead of rebuilding them. A migration command converts old templates.

</details>

**Follow-ups:**
- What should you track by?

**Avoid saying:** "Track by `$index` is always fine." With reordering or deletes, use a stable id.

### Q2. What does `@defer` do?

**Say this first:** It splits a part of the template into its own download. The code loads on a trigger, such as when the block enters the screen.

<details>
<summary>Deeper answer</summary>

Triggers include `on idle`, `on viewport`, `on interaction`, `on timer` and `when`. You can show `@placeholder`, `@loading` and `@error` blocks.

</details>

**Follow-ups:**
- How is it different from lazy routes?

**Avoid saying:** "It defers API calls." It defers the code and rendering of that block.

### Q3. What changed in the build?

**Say this first:** The new builder uses esbuild. Builds are much faster. The dev server uses Vite.

<details>
<summary>Deeper answer</summary>

Old apps used a webpack-based builder. `ng update` offers a move, but custom webpack config needs extra work.

</details>

**Follow-ups:**
- What are build budgets?

**Avoid saying:** "We now write Vite config by hand." The Angular CLI manages it.

### Q4. What should you track in `@for`?

**Say this first:** A stable unique value, such as `order.id`. Then Angular moves rows instead of rebuilding them.

<details>
<summary>Deeper answer</summary>

`track $index` is fine only for a list that never reorders or removes items. Duplicate keys cause errors and odd updates.

</details>

**Follow-ups:**
- What does `$index` give you?

### Q5. When would `@defer` not help?

**Say this first:** When the content is needed at first paint, or the same code is already imported elsewhere.

<details>
<summary>Deeper answer</summary>

Deferred parts must be standalone, and not referenced outside the block. Otherwise they stay in the main bundle.

</details>

**Follow-ups:**
- How would you confirm the split?

### Q6. What changed for the deployment pipeline?

**Say this first:** The new builder writes the browser files into a `browser` folder under the output path.

<details>
<summary>Deeper answer</summary>

A release that copies the old folder publishes an empty site. Update the artifact path and test it in staging.

</details>

**Follow-ups:**
- How do you set up an environment-specific build?

### Q7. Can old and new control flow live together?

**Say this first:** Yes, in one app and even one template. I still convert file by file to keep it tidy.

<details>
<summary>Deeper answer</summary>

Run the migration, review the diff and run tests. Check places with custom `*` directives, which do not change.

</details>

**Follow-ups:**
- Which directives stay as they are?

## Common mistakes

- Saying the new control flow was stable in 17. It became stable in 18.
- Leaving `track $index` on a list the user can sort.
- Deferring the main heading or image, which hurts first paint.
- Forgetting to update the release folder after the builder change.
- Using `@defer` to hide data the user must not see.

## Remember this

- `@if`, `@for`, `@switch` and `@defer` arrive.
- `track` is required in `@for`.
- esbuild and Vite.
- Standalone by default for new apps.
