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

## Remember this

- Standalone is the default.
- `linkedSignal` and `resource` were experimental here.
- Incremental hydration arrived early.
- Signal inputs and queries became stable.
