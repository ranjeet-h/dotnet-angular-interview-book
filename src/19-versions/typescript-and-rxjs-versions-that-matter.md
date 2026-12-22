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

## Remember this

- Angular fixes the TypeScript range.
- RxJS 6 brought `pipe()` imports; 7 brought `firstValueFrom`.
- TypeScript 7 is the Go port.
- Angular 22 uses TypeScript 6.0.
