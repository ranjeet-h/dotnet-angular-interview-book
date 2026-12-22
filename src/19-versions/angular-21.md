# Angular 21

> Type: Guide · Checked on: 2026-12-22

## In one line

Angular 21 made new apps zoneless by default and previewed Signal Forms.

## Release facts

| Item | Value |
|---|---|
| Released | 19 November 2025 |
| Support now | Long-term support until June 2027 |
| TypeScript | 5.9 |
| Node.js | 20.19, 22.12 or 24 and later |

## What changed that matters

- **Zoneless by default.** New apps do not include Zone.js. Old apps keep it until you move.
- **Signal Forms (experimental).** Forms built on signals. See [Signal Forms](../07-angular/signal-forms.md).
- **Angular Aria (developer preview).** Unstyled building blocks that handle accessibility.
- **Vitest** is the default test runner for new projects. Karma projects can keep running.
- **More AI tooling** through the Angular CLI MCP server.

Check the official release notes for the full list.

## What interviewers ask

### Q1. What changes for an existing app when you upgrade to 21?

**Say this first:** Zoneless is the default only for new apps. My old app can keep Zone.js. I would upgrade first and move to zoneless as a separate task.

<details>
<summary>Deeper answer</summary>

Splitting the two keeps problems easy to find. Run tests after each step.

</details>

**Follow-ups:**
- Which code breaks without Zone.js?

**Avoid saying:** "Upgrading removes Zone.js on its own." Check your configuration.

### Q2. Would you use Signal Forms in production on version 21?

**Say this first:** Not for a critical form, because it was experimental in 21. I would use reactive forms. Signal Forms became stable in 22.

<details>
<summary>Deeper answer</summary>

Experimental APIs can change between minor versions. Try them on a small internal screen first.

</details>

**Follow-ups:**
- What do experimental and developer preview mean?

**Avoid saying:** "Reactive forms are removed." They are not.

### Q3. Why did the team pick Vitest?

**Say this first:** Karma is old and deprecated. Vitest is fast and modern. It also works well with the newer build tools.

<details>
<summary>Deeper answer</summary>

Tests that use `fakeAsync` need care, because `fakeAsync` depends on Zone.js. See [change detection](../07-angular/change-detection-zone-js-zoneless-onpush.md).

</details>

**Follow-ups:**
- How would you move from Jasmine?

**Avoid saying:** "Jasmine tests run in Vitest with no changes." Some helpers and mocks differ.

## Remember this

- Released November 2025.
- New apps are zoneless.
- Signal Forms were experimental.
- Vitest is the default for new projects.
