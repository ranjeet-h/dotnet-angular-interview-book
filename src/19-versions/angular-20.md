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

### More code

```typescript
// stable effect: side work only
effect(() => localStorage.setItem('theme', this.theme()));
```

```typescript
// 20.2: zoneless is stable
bootstrapApplication(App, {
  providers: [provideZonelessChangeDetection()],
});
```

```bash
# move old structural directives to the new blocks
ng generate @angular/core:control-flow
```

Version 20.2 also added native CSS enter and leave animations with `animate.enter` and `animate.leave`. The old animations package was deprecated in that release.

### Upgrade points

- Node 18 is no longer supported.
- TypeScript 5.8 or later is needed.
- `TestBed.get` was removed, so use `TestBed.inject`.
- Old file names keep working. Only new files use the shorter style.
- Support for version 20 has ended, so move to 21 or 22.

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

### Q4. When should you use `effect`?

**Say this first:** For side work outside Angular state, such as logging, storage or a chart library.

<details>
<summary>Deeper answer</summary>

Do not use it to build one signal from another. Use `computed` or `linkedSignal`. An effect runs later, not at the line that changed the value.

</details>

**Follow-ups:**
- How do you clean up inside an effect?

### Q5. Why are `*ngIf` and `*ngFor` deprecated?

**Say this first:** The built-in blocks do the same work with less code and better type checking.

<details>
<summary>Deeper answer</summary>

`@if` narrows types inside the block. `@for` forces a `track` expression. Structural directives you write yourself still work.

</details>

**Follow-ups:**
- When would you write a structural directive?

### Q6. What changed about file names?

**Say this first:** New projects use `user-profile.ts` instead of `user-profile.component.ts`.

<details>
<summary>Deeper answer</summary>

It is a naming style from the CLI, not a compiler rule. Keep one style in a project and set it in the CLI settings.

</details>

**Follow-ups:**
- Would you rename old files?

### Q7. What replaces `@angular/animations` for simple effects?

**Say this first:** Plain CSS with `animate.enter` and `animate.leave`, from 20.2.

<details>
<summary>Deeper answer</summary>

You write a CSS class with the animation, and Angular adds or removes it at the right time. Old animation code still runs while it is only deprecated.

</details>

**Follow-ups:**
- What does deprecated allow you to do?

### Q8. How would you move a team from Angular 20 to 22?

**Say this first:** One major at a time with `ng update`, with tests after each step. Then zoneless and Signal Forms as separate work.

<details>
<summary>Deeper answer</summary>

Check Node and TypeScript first, since 22 needs TypeScript 6. Check third-party libraries before you start.

</details>

**Follow-ups:**
- What blocks upgrades most often?

## Common mistakes

- Saying zoneless was stable in 20.0. It was stable from 20.2.
- Using `effect` to set other signals.
- Saying deprecated means removed.
- Renaming every file during the upgrade, which hides real changes.
- Staying on 20 and calling it supported.

## Remember this

- `effect`, `linkedSignal`, `toSignal` are stable.
- Old structural directives are deprecated.
- Zoneless is stable from 20.2.
- Shorter file names in new projects.
