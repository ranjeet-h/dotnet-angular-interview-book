# Angular 19

> Type: Guide · Checked on: 2026-12-22

## In one line

Angular 19 made standalone the default and added `linkedSignal`, `resource` and incremental hydration as early features.

## Release facts

| Item | Value |
|---|---|
| Released | November 2024 |
| Support now | Ended |
| TypeScript | 5.5 to 5.8, depending on the minor |
| Node.js | 18.19.1, 20.11.1 or 22 and later |

## What changed that matters

- **Standalone by default.** You no longer write `standalone: true`. An old module-based component says `standalone: false`. `ng update` adds that for you.
- **`linkedSignal` (experimental).** A writable value that resets when its source changes.
- **`resource` (experimental).** Loads async data and gives you signals. See [resource and httpResource](../07-angular/resource-and-httpresource.md).
- **Incremental hydration (early).** Parts of a server page become interactive only when needed.
- **Render mode per route (early).** You choose server, client or build-time rendering for each route.
- **Signal inputs and queries are stable.**

```typescript
// Angular 19 and later: input() replaces @Input()
export class UserCardComponent {
  userId = input.required<number>();
  label = computed(() => `User ${this.userId()}`);
}
```

### More code

```typescript
// a selection that resets when the list changes
options = input.required<string[]>();
selected = linkedSignal(() => this.options()[0]);

choose(value: string) {
  this.selected.set(value);       // allowed, unlike computed
}
```

```typescript
// two-way binding with model()
quantity = model(1);
// parent: <app-stepper [(quantity)]="count" />
```

```typescript
// experimental in 19: load data from a signal
userId = input.required<number>();
user = resource({
  params: () => this.userId(),                    // older releases used request
  loader: ({ params, abortSignal }) =>
    fetch(`/api/users/${params}`, { signal: abortSignal }).then(r => r.json()),
});
```

The option names of `resource` changed between releases, so check your version's docs.

### Upgrade points

- `ng update` adds `standalone: false` where needed. Review that diff.
- TypeScript 5.5 or later is needed.
- Experimental APIs can change in a minor release, so do not build core screens on them.
- Signal migration schematics convert inputs and queries. Read the result, because some cases need manual work.

## What interviewers ask

### Q1. What does "standalone by default" mean for an old project?

**Say this first:** Components are treated as standalone unless they say `standalone: false`. The update command adds that flag to module-based ones. So the app keeps working.

<details>
<summary>Deeper answer</summary>

You can then migrate module by module with the standalone schematic. See [moving to standalone](../07-angular/moving-from-ngmodules-to-standalone.md).

</details>

**Follow-ups:**
- Can standalone and module code mix?

**Avoid saying:** "All modules were deleted." Modules still work.

### Q2. When would you use `linkedSignal`?

**Say this first:** When a value has a default from another signal but the user can change it. For example, the selected item resets when the list changes.

<details>
<summary>Deeper answer</summary>

A `computed` is read-only. A `linkedSignal` can be set, and it recalculates when its source changes.

</details>

**Follow-ups:**
- Why not use `effect` for this?

**Avoid saying:** "Use `effect` to copy values between signals." That causes extra updates and confusing flows.

### Q3. What are signal inputs?

**Say this first:** An input made with `input()` is a signal. You can use it in `computed` and it updates by itself. `input.required` must be set by the parent.

<details>
<summary>Deeper answer</summary>

It replaces much of the work done in `ngOnChanges`. A migration command converts old `@Input()` fields.

</details>

**Follow-ups:**
- How do you write back to a parent? Use `model()` or `output()`.

**Avoid saying:** "You can set an input signal inside the child." It is read-only there.

### Q4. What is `model()`?

**Say this first:** A writable signal input for two-way binding. The child can set it and the parent hears about it.

<details>
<summary>Deeper answer</summary>

Angular creates a matching `valueChange` style output, so `[( )]` works. Use a plain `input` when the child should only read.

</details>

**Follow-ups:**
- When is two-way binding a bad idea?

### Q5. What is incremental hydration?

**Say this first:** The server renders the whole page. Parts stay inactive until a trigger, then they become interactive.

<details>
<summary>Deeper answer</summary>

It uses `@defer` with `hydrate on` triggers. It was an early feature in 19 and became stable in 20.

</details>

**Follow-ups:**
- How does it differ from plain `@defer`?

### Q6. What is render mode per route?

**Say this first:** Each route can be rendered on the server, in the browser, or at build time.

<details>
<summary>Deeper answer</summary>

A product page suits server rendering. A signed-in dashboard can be client only. A help page can be built ahead.

</details>

**Follow-ups:**
- What can you not use on the server?

### Q7. Would you use `resource` for saving data?

**Say this first:** No. It is for reading. A change should go through a service method with `HttpClient`.

<details>
<summary>Deeper answer</summary>

A resource may reload and cancel requests when inputs change. That is wrong for an update that must happen once.

</details>

**Follow-ups:**
- How would you refresh after saving?

### Q8. What is a safe migration path to signal inputs?

**Say this first:** Run the schematic on one folder, read the diff, run tests, then move to the next.

<details>
<summary>Deeper answer</summary>

Code that writes to an input inside the child will not compile. Move that value to a `linkedSignal` or a local signal.

</details>

**Follow-ups:**
- What happens to `ngOnChanges`?

## Common mistakes

- Saying `resource` was stable in 19.
- Writing to an `input` signal inside the child.
- Treating `linkedSignal` as `computed`.
- Migrating every file at once and reviewing nothing.
- Confusing server rendering with build-time rendering.

## Remember this

- Standalone is the default.
- `linkedSignal` and `resource` were experimental here.
- Incremental hydration arrived early.
- Signal inputs and queries became stable.
