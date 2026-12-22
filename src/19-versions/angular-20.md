# Angular 20

> Type: Guide · Checked on: 2026-12-22

## In one line

Angular 20 made more signal tools stable and moved zoneless close to ready.

## Release facts

| Item | Value |
|---|---|
| Released | May 2025 |
| Support now | Ended (long-term support ran to late 2026) |
| TypeScript | 5.8 to below 6.0 |
| Node.js | 20.19, 22.12 or 24 and later |

## What changed that matters

- **Stable:** `effect`, `linkedSignal` and `toSignal`.
- **Stable:** incremental hydration and render mode per route.
- **Zoneless:** a developer preview in 20.0, stable from 20.2.
- **Experimental:** `resource`, `httpResource` and Vitest support.
- **Deprecated:** `*ngIf`, `*ngFor` and `*ngSwitch`. Use `@if`, `@for` and `@switch`.
- **New file names.** New projects create `user-profile.ts`, without the `.component` part.
- **Template hot reload** is on by default.

```typescript
// Angular 20: toSignal turns an Observable into a signal
users = toSignal(this.http.get<User[]>('/api/users'), { initialValue: [] });
```

## What interviewers ask

### Q1. Are `*ngIf` and `*ngFor` still usable?

**Say this first:** Yes, they work, but they are deprecated from Angular 20. New code should use `@if` and `@for`. A migration command converts old templates.

<details>
<summary>Deeper answer</summary>

Deprecated means it will be removed in a future version. See [control flow](../07-angular/control-flow-old-and-new-syntax.md).

</details>

**Follow-ups:**
- What must `@for` always have?

**Avoid saying:** "They stop working in 20." Deprecated is not removed.

### Q2. What is `toSignal`?

**Say this first:** It reads an Observable as a signal. It subscribes for you and unsubscribes when the component is destroyed.

<details>
<summary>Deeper answer</summary>

Give an `initialValue`, or handle `undefined`. Call it once, in a field or constructor. Do not call it inside a method that runs many times.

</details>

**Follow-ups:**
- What is `toObservable`?

**Avoid saying:** "Call `toSignal` in the template." Each call makes a new subscription.

### Q3. Is zoneless ready for production?

**Say this first:** It became stable in 20.2 and is the default in 21. I would move an app after checking libraries and code that depends on Zone.js.

<details>
<summary>Deeper answer</summary>

Look for code that changes plain fields in timers or callbacks. See [moving to zoneless](../07-angular/moving-from-zone-js-to-zoneless.md).

</details>

**Follow-ups:**
- How do you test a zoneless component?

**Avoid saying:** "Just delete zone.js from `package.json`." Some screens may stop updating.

## Remember this

- `effect`, `linkedSignal`, `toSignal` are stable.
- Old structural directives are deprecated.
- Zoneless is stable from 20.2.
- Shorter file names in new projects.
