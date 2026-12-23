# Cheat sheet: JavaScript and TypeScript

> Type: Guide · Checked on: 2026-12-22

## Variables

| Keyword | Scope | Can reassign | Before its line |
| --- | --- | --- | --- |
| `var` | Function | Yes | `undefined` |
| `let` | Block | Yes | Error |
| `const` | Block | No | Error |

`const` stops reassignment. It does not freeze an object.

## Core ideas

- A closure is a function that remembers variables from where it was made.
- `this` depends on how a function is called.
- Arrow functions take `this` from the code around them.
- `===` compares without type conversion. Use it by default.
- Falsy values: `false`, `0`, `-0`, `0n`, `""`, `null`, `undefined`, `NaN`.
- `??` falls back only on `null` or `undefined`. `||` falls back on any falsy value.
- Spread makes a shallow copy. `structuredClone` makes a deep copy of plain data.

## Event loop

Current code runs first. Then all microtasks. Then one task.

```js
console.log(1);
setTimeout(() => console.log(2));
Promise.resolve().then(() => console.log(3));
console.log(4);
// prints 1, 4, 3, 2
```

## Promises

| Method | Result |
| --- | --- |
| `all` | All succeed, or the first failure |
| `allSettled` | Every outcome |
| `race` | First to finish, success or failure |
| `any` | First success |

## TypeScript

| Point | Remember |
| --- | --- |
| `interface` and `type` | Both describe shapes. Only `type` can name a union. |
| `any` | Turns checks off. |
| `unknown` | Safe. Check it before use. |
| `never` | A value that cannot exist. |
| Narrowing | `typeof`, `in`, `instanceof` or a tag field. |

Utility types: `Partial`, `Required`, `Readonly`, `Pick`, `Omit`, `Record`, `ReturnType`.

Types vanish when the code is built. Validate API data at run time.

## Objects and arrays

```js
const next = { ...claim, status: 'Paid' };          // shallow copy
const open = claims.filter(c => c.status === 'Open');
const total = claims.reduce((sum, c) => sum + c.amount, 0);
```

| Method | Changes the original |
| --- | --- |
| `map`, `filter`, `slice`, `concat` | No |
| `push`, `splice`, `sort`, `reverse` | Yes |

## `this` in four cases

| Call | `this` is |
| --- | --- |
| `obj.run()` | `obj` |
| `run()` in strict mode | `undefined` |
| `new Run()` | The new object |
| `run.call(x)` or `bind(x)` | `x` |

## Common output traps

- `typeof null` is `"object"`.
- `0.1 + 0.2 === 0.3` is `false`.
- `[1, 10, 2].sort()` gives `[1, 10, 2]`, because it sorts as text.
- A `var` in a loop is shared by all callbacks. `let` gives one per turn.
- `async` functions always return a promise.

## Timing helpers

| Tool | Meaning |
| --- | --- |
| Debounce | Run after the calls stop for a while |
| Throttle | Run at most once per time window |

## TypeScript extras

```ts
type Result<T> = { ok: true; value: T } | { ok: false; error: string };

function show<T>(r: Result<T>) {
  return r.ok ? String(r.value) : r.error; // narrowed by the tag
}

const config = { port: 4200 } satisfies Record<string, number>; // TS 4.9+
```

- `readonly` stops writes at compile time only.
- A generic keeps the type: `function first<T>(a: T[]): T | undefined`.
- Turn on `strict` in `tsconfig.json`.
- `keyof T` is the union of property names.
- Prefer a union of strings to an `enum` for simple cases.

## Ten-second answers

| Question | Answer |
| --- | --- |
| What is hoisting? | Declarations are set up before the code runs. |
| Prototype? | An object that another object inherits from. |
| `call`, `apply`, `bind`? | Call now with a list or an array, or make a bound function. |
| `async` error handling? | `try` and `catch` around `await`. |
| Shallow or deep copy? | Shallow copies the top level only. |
| Module or script? | Modules have their own scope and use `import`. |
| What is a type guard? | A check that narrows a type. |
| `interface` merging? | Two interfaces with one name merge. |
| `strictNullChecks`? | `null` must be in the type to be allowed. |
| Tuple? | A fixed-length array with a type per position. |

See [the event loop](../08-web-basics/javascript-event-loop-promises-async-and-await.md).
