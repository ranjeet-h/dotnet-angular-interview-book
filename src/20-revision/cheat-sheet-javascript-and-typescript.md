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

See [the event loop](../08-web-basics/javascript-event-loop-promises-async-and-await.md).
