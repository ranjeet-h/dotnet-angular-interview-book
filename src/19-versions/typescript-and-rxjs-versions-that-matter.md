# TypeScript and RxJS versions that matter

> Type: Guide · Checked on: 2026-12-22

## In one line

Each Angular version allows only certain TypeScript versions, while RxJS 7 works across many Angular versions.

## Release facts

| TypeScript | Year | Feature to remember |
|---|---|---|
| 2.0 | 2016 | `strictNullChecks`, `never` |
| 3.0 | 2018 | `unknown` |
| 3.7 | 2019 | `?.` and `??` |
| 4.1 | 2020 | Template literal types |
| 4.9 | 2022 | `satisfies` |
| 5.0 | 2023 | Standard decorators |
| 5.2 | 2023 | `using` for cleanup |
| 6.0 | March 2026 | `strict` on by default |
| 7.0 | July 2026 | Compiler rewritten in Go, about 10 times faster |

| RxJS | Year | Feature to remember |
|---|---|---|
| 5.5 | 2017 | Pipeable operators |
| 6 | 2018 | New import paths |
| 7 | 2021 | `firstValueFrom`, `lastValueFrom`, smaller size |

| Angular | TypeScript | RxJS |
|---|---|---|
| 17 | 5.2 to 5.4 | 6.5.3 or 7.4 and later |
| 20 | 5.8 to 5.9 | 6.5.3 or 7.4 and later |
| 21 | 5.9 | 6.5.3 or 7.4 and later |
| 22 | 6.0 | 6.5.3 or 7.4 and later |

## What changed that matters

**Angular 22 does not accept TypeScript 7.** It needs 6.0. Do not upgrade TypeScript on your own.

**TypeScript 6.0 changed defaults.** `strict` is on, and `types` is empty unless you list packages. Some old settings are deprecated, such as `baseUrl`.

**RxJS 6** moved operators into `pipe()`:

```typescript
// RxJS 5 style: users$.map(u => u.name)
// RxJS 6 and later
import { map } from 'rxjs/operators';
const names$ = users$.pipe(map(u => u.name));
```

**RxJS 7** lets you import operators straight from `'rxjs'` (7.2 and later). It deprecated `toPromise()`. Newer major versions of RxJS are still pre-releases. Check npm before you plan around them.

### Features in code

```typescript
// 3.7: safe access and fallback
const city = order?.customer?.city ?? 'Unknown';

// 4.9: check a value against a type and keep the narrow type
const routes = { home: '/', orders: '/orders' } satisfies Record<string, string>;

// 5.2: dispose at the end of the block
{
  using handle = openResource();   // object with [Symbol.dispose]
}
```

```typescript
// RxJS 7: import from one place (7.2 and later)
import { debounceTime, filter, switchMap, firstValueFrom } from 'rxjs';
```

### Upgrading safely

- Let `ng update` move TypeScript with Angular.
- Pin versions in `package.json` and commit the lock file.
- For TypeScript 6, fix deprecation warnings before any later move to 7.
- TypeScript 7 is a new native compiler. Its release notes describe using 6.0 beside it for tools that need the old API.

## What interviewers ask

### Q1. What replaced `toPromise()`?

**Say this first:** `firstValueFrom` and `lastValueFrom`. The first takes the first value. The second waits for completion and takes the last value.

<details>
<summary>Deeper answer</summary>

Both reject if the stream completes with no value, unless you pass a `defaultValue`.

```typescript
const user = await firstValueFrom(this.http.get<User>(url));
```

</details>

**Follow-ups:**
- What happens with a stream that never completes?

**Avoid saying:** "`toPromise` and `firstValueFrom` are identical." `toPromise` gave the last value.

### Q2. What is the difference between `any` and `unknown`?

**Say this first:** Both accept any value. With `any` the compiler checks nothing. With `unknown` you must check the type before you use it.

<details>
<summary>Deeper answer</summary>

Use `unknown` for data from outside, such as a caught error or parsed JSON. See [TypeScript narrowing](../08-web-basics/typescript-types-interfaces-unions-narrowing.md).

</details>

**Follow-ups:**
- What is type narrowing?

**Avoid saying:** "`unknown` is the same as `any`." It is the safe version.

### Q3. Why can you not just install the newest TypeScript in an Angular app?

**Say this first:** The Angular compiler works with a fixed range of TypeScript versions. A newer one can break the build. I follow the compatibility table.

<details>
<summary>Deeper answer</summary>

`ng update` moves Angular and TypeScript together.

</details>

**Follow-ups:**
- Where do you find the table? On angular.dev, under version compatibility.

**Avoid saying:** "Newer is always fine."

### Q4. What does `satisfies` do?

**Say this first:** It checks that a value matches a type, without widening it. You keep the exact property names.

<details>
<summary>Deeper answer</summary>

With a type annotation, `routes.hom` would be allowed for a string index type. With `satisfies`, the compiler knows the real keys.

</details>

**Follow-ups:**
- When would you use `as const`?

### Q5. What do TypeScript types not do?

**Say this first:** They do not exist at run time. Bad data from an API still gets in.

<details>
<summary>Deeper answer</summary>

Check outside data at the boundary, by hand or with a validation library. A generic on `http.get<User>` is only a promise.

</details>

**Follow-ups:**
- How would you validate an API response?

### Q6. What changed in TypeScript 6.0 that could break a build?

**Say this first:** `strict` is on by default, `types` is empty unless listed, and some old options are deprecated.

<details>
<summary>Deeper answer</summary>

Projects without explicit settings see new errors. Set the values you want in `tsconfig.json`.

</details>

**Follow-ups:**
- What is included in `strict`?

### Q7. Which RxJS mistake do you see most?

**Say this first:** Nested `subscribe` calls. I use a flattening operator such as `switchMap` instead.

<details>
<summary>Deeper answer</summary>

Pick by behaviour: `switchMap` cancels, `concatMap` queues, `mergeMap` runs together, `exhaustMap` ignores. See [flattening operators](../07-angular/rxjs-flattening-operators.md).

</details>

**Follow-ups:**
- Which one for a save button?

### Q8. Do signals replace RxJS in your app?

**Say this first:** No. I use signals for screen state and RxJS for streams of events over time.

<details>
<summary>Deeper answer</summary>

`toSignal` and `toObservable` join the two. See [signals vs RxJS](../07-angular/signals-vs-rxjs.md).

</details>

**Follow-ups:**
- Where would you keep a debounce?

## Common mistakes

- Installing TypeScript 7 in an Angular project that expects 6.0.
- Saying types protect you from bad server data.
- Using `any` to silence new strict errors.
- Calling `toPromise()` in new code.
- Quoting RxJS 8 as released. Check npm first.

## Remember this

- Angular fixes the TypeScript range.
- RxJS 6 brought `pipe()` imports; 7 brought `firstValueFrom`.
- TypeScript 7 is the Go port.
- Angular 22 uses TypeScript 6.0.
