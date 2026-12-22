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

## Remember this

- `@if`, `@for`, `@switch` and `@defer` arrive.
- `track` is required in `@for`.
- esbuild and Vite.
- Standalone by default for new apps.
