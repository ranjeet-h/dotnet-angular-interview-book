# TypeScript: types, interfaces, unions, narrowing

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

Your Angular service calls `/api/orders/5`. The API sometimes returns an order and sometimes returns an error object. The component reads `order.total` and the page crashes with "Cannot read properties of undefined".

In plain JavaScript, nothing warns you before it runs. TypeScript checks the shapes of your data while you write the code. It catches this bug in the editor, not in production.

Every Angular project uses TypeScript. Interviewers check that you know the type system well, not only that you can add `: string` to a variable.

## The idea in plain words

Think of a railway reservation form. Each box says what it accepts: name (text), age (number), berth (Lower, Middle or Upper). The clerk rejects a form with "abc" in the age box before the ticket is printed.

TypeScript is that clerk. It checks your code at **compile time**, before it runs. After the check, it removes all the types and outputs plain JavaScript.

- A **type** describes the shape of a value.
- An **interface** is a named description of an object's shape.
- A **union** (`A | B`) means "one of these".
- **Narrowing** means TypeScript works out the exact type inside an `if` block from your checks.

**TypeScript** is JavaScript plus a type system that runs only at compile time.

## How it works

1. **You write types,** or TypeScript **infers** them. `let count = 5` makes `count` a `number` without you saying so.
2. **The compiler checks** every use against the type. Passing a string where a number is expected is an error.
3. **Typing is structural.** TypeScript compares shapes, not names. Any object with the right properties fits an interface, even if it never says `implements`. C# is different: it is **nominal**, so the names must match.
4. **Unions widen, narrowing shrinks.** A value of type `string | number` could be either. Inside `if (typeof x === 'string')`, TypeScript knows it is a `string`.
5. **Types are erased.** The output JavaScript has no types. So you cannot check an interface at run time with `instanceof`.

The main building blocks:

| Type | Meaning | Example |
| --- | --- | --- |
| `string`, `number`, `boolean` | Basic values | `let name: string = 'Asha'` |
| Literal type | One exact value | `let berth: 'Lower' = 'Lower'` |
| Union | One of several | `'Lower' \| 'Middle' \| 'Upper'` |
| Intersection | All of several | `Person & Employee` |
| `any` | Turns checking off | Avoid it |
| `unknown` | Anything, but you must check before use | Safe input from outside |
| `never` | A value that can never exist | A function that always throws |
| `void` | A function that returns nothing useful | `log(): void` |
| Tuple | A fixed-length array with set types | `[string, number]` |

```mermaid
flowchart TD
    U["value: Order | ApiError"] --> C{"check: 'total' in value"}
    C -->|true| O["value is Order here"]
    C -->|false| E["value is ApiError here"]
```

## Code you would write at work

**Interface and type alias for API data:**

```typescript
// order.model.ts
export interface Order {
  id: number;
  customerName: string;
  total: number;
  status: OrderStatus;
  deliveredOn?: string;          // optional: may be missing
  readonly createdBy: string;    // cannot be changed after creation
}

// A union of string literals: safer than a plain string
export type OrderStatus = 'Pending' | 'Shipped' | 'Delivered' | 'Cancelled';
```

**Narrowing with `typeof`, `in` and `instanceof`:**

```typescript
function formatId(id: string | number): string {
  if (typeof id === 'number') {
    return id.toFixed(0);        // id is number here
  }
  return id.toUpperCase();       // id is string here
}

function show(result: Order | { error: string }): string {
  if ('error' in result) {
    return result.error;         // the error shape
  }
  return `Total: ${result.total}`; // Order
}

function message(err: unknown): string {
  if (err instanceof Error) return err.message; // works for classes, not interfaces
  return String(err);
}
```

**Discriminated union with an exhaustive check.** Each shape has a `kind` field with a literal value:

```typescript
type Payment =
  | { kind: 'card'; last4: string }
  | { kind: 'upi'; upiId: string }
  | { kind: 'cod' };             // cash on delivery

function describe(p: Payment): string {
  switch (p.kind) {
    case 'card': return `Card ending ${p.last4}`;
    case 'upi':  return `UPI ${p.upiId}`;
    case 'cod':  return 'Cash on delivery';
    default: {
      const check: never = p;    // compile error if someone adds a new kind and forgets it here
      return check;
    }
  }
}
```

**A custom type guard** for data from an API:

```typescript
function isOrder(value: unknown): value is Order {
  return typeof value === 'object' && value !== null
    && 'id' in value && 'total' in value;
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | Plain JavaScript (ES5). No compile-time types. Some teams added TypeScript later. | "In AngularJS we found type bugs at run time. Angular made TypeScript the default." |
| TypeScript 2.0 | `strictNullChecks`, the `never` type and discriminated unions arrive. | "With strictNullChecks, null and undefined are not allowed unless the type says so." |
| TypeScript 3.0 | The `unknown` type arrives. | "We use unknown instead of any for data we have not checked yet." |
| TypeScript 4.x | `satisfies` (4.9) checks a value against a type but keeps its exact type. Narrowing also got smarter over the 4.x releases. | "satisfies checks a config object without losing its literal types." |
| Angular 12 and later | New projects use `strict: true` by default. This turns on `strictNullChecks` and other strict checks. | "Our new projects run in strict mode. Old projects often turn it on file by file." |
| TypeScript 5.x | `const` type parameters, and `filter` can narrow arrays by itself (5.5). Recent Angular versions need TypeScript 5. | "Each Angular version supports a set range of TypeScript versions, so we upgrade them together." |
| TypeScript 6 and 7 (2026) | TypeScript 6.0 is the last line of the compiler written in JavaScript. It deprecates several old options. TypeScript 7.0 is a native compiler written in Go, with much faster builds. | "The type rules stay the same. The compiler gets much faster. We upgrade when our Angular version supports it." |

## Interview questions

### Q1. What is the difference between an interface and a type alias?

**Say this first:** Both can describe an object's shape, and for most objects you can use either. An interface can be extended and reopened later, which is called declaration merging. A type alias can also name unions, tuples and other types that an interface cannot.

<details>
<summary>Deeper answer</summary>

```typescript
interface User { name: string }
interface User { age: number }     // merges: User now has name and age

type Id = string | number;          // only a type alias can name a union
type Point = [number, number];      // or a tuple
```

Interfaces use `extends`. Type aliases use `&` (intersection) to combine. Many teams use interfaces for API models and classes to implement, and type aliases for unions. Angular's style guide does not force one. Pick one rule and keep it across the project.

</details>

**Follow-ups:**
- Can a class implement a type alias? (Yes, if the alias is an object type, not a union.)
- What is declaration merging used for? (Adding fields to library types, like `Window`.)

**Avoid saying:** "Interfaces exist at run time." Both are erased.

### Q2. What is the difference between any, unknown and never?

**Say this first:** `any` turns type checking off, so you can do anything with it. `unknown` accepts any value, but you must check its type before you use it. `never` means no value can exist, like the return type of a function that always throws.

<details>
<summary>Deeper answer</summary>

```typescript
let a: any = JSON.parse(text);
a.foo.bar();                 // compiles, may crash at run time

let u: unknown = JSON.parse(text);
// u.foo;                    // compile error: check first
if (typeof u === 'object' && u !== null && 'foo' in u) { /* safe */ }

function fail(msg: string): never { throw new Error(msg); }
```

Use `unknown` for anything from outside: API responses before validation, `catch` errors, and `JSON.parse`. With `useUnknownInCatchVariables` (part of `strict` since TypeScript 4.4), the `err` in `catch (err)` is `unknown`.

</details>

**Follow-ups:**
- Where does `never` help in a switch? (The exhaustive check.)

**Avoid saying:** "unknown and any are the same." unknown forces a check; any skips it.

### Q3. What is type narrowing? Name the ways to do it.

**Say this first:** Narrowing means TypeScript works out a more exact type inside a block, based on a check. The common checks are `typeof`, `instanceof`, `in`, equality checks, truthiness checks, and custom type guards that return `value is Type`.

<details>
<summary>Deeper answer</summary>

- `typeof x === 'string'` for basic types.
- `x instanceof Date` for classes.
- `'total' in x` for object shapes.
- `x.kind === 'card'` for discriminated unions.
- `if (x)` removes `null` and `undefined`, but also removes `0` and `''`. Be careful.
- A type guard: `function isOrder(v: unknown): v is Order`.
- An assertion function: `function assert(v: unknown): asserts v is Order`.

TypeScript tracks these checks through `if`, `switch`, `return` and `throw`. This is called **control flow analysis**.

</details>

**Follow-ups:**
- Why does `instanceof` not work with an interface? (Interfaces do not exist at run time.)
- What happens if your type guard function is wrong? (TypeScript trusts it, so bugs slip through.)

**Avoid saying:** "Narrowing changes the value." It changes only what the compiler knows.

### Q4. What is a discriminated union and why is it useful?

**Say this first:** It is a union of object types that all share one field with a different literal value, like `kind: 'card'` or `kind: 'upi'`. When you check that field, TypeScript knows the exact shape. With a `never` check, the compiler tells you when you forget a case.

<details>
<summary>Deeper answer</summary>

It is great for state in Angular:

```typescript
type LoadState<T> =
  | { status: 'loading' }
  | { status: 'success'; data: T }
  | { status: 'error'; message: string };
```

The template can only read `data` when `status` is `'success'`. This avoids the bug where `loading`, `data` and `error` are three separate fields that disagree. NgRx actions and reducers use the same idea.

</details>

**Follow-ups:**
- How is this like pattern matching in C#? (A C# `switch` expression on types or properties.)

**Avoid saying:** "It is the same as an enum." An enum is a set of values; a discriminated union is a set of shapes.

### Q5. Should you use an enum or a union of string literals?

**Say this first:** Many teams now prefer string literal unions, like `'Pending' | 'Shipped'`. They add no JavaScript code and match JSON from the API directly. Enums are fine too, especially string enums, and they are familiar to C# developers.

<details>
<summary>Deeper answer</summary>

A TypeScript `enum` creates a real JavaScript object at run time. A numeric enum also allows any number, so `status = 99` compiles. A string enum is safer. `const enum` is removed at compile time, but some build setups do not support it well. A literal union has zero run-time cost. You can get a list of values with a `const` array:

```typescript
export const STATUSES = ['Pending', 'Shipped', 'Delivered'] as const;
export type Status = typeof STATUSES[number]; // 'Pending' | 'Shipped' | 'Delivered'
```

</details>

**Follow-ups:**
- What does `as const` do? (Makes values readonly and keeps their literal types.)
- How do you keep C# enums and TypeScript types in sync? (Send enums as strings with `JsonStringEnumConverter`, and generate TypeScript from OpenAPI.)

**Avoid saying:** "Enums are deprecated." They are not, but their trade-offs matter.

### Q6. What does strict mode change in an Angular project?

**Say this first:** `strict: true` in `tsconfig.json` turns on a group of checks. The biggest one is `strictNullChecks`: a `string` can no longer be `null` unless you write `string | null`. It also forbids implicit `any` and makes class fields be initialised.

<details>
<summary>Deeper answer</summary>

Main flags under `strict`:

- `strictNullChecks`: `null` and `undefined` must be in the type.
- `noImplicitAny`: a parameter with no type is an error, not `any`.
- `strictPropertyInitialization`: class fields must get a value in the constructor or have `!` or `?`.
- `strictFunctionTypes` and `useUnknownInCatchVariables`.

Angular also has `strictTemplates` in `angularCompilerOptions`. It type-checks your HTML templates too. Turning strict mode on in an old project shows many errors. Teams fix them module by module.

</details>

**Follow-ups:**
- What does the `!` in `@ViewChild(...) chart!: ElementRef` mean? (Definite assignment: "trust me, it will be set".)
- What is the non-null assertion operator `x!`? (It removes `null` from the type without a check. Use it rarely.)

**Avoid saying:** "Strict mode makes the app run slower." It only changes compile-time checks.

### Q7. What is structural typing? How is it different from C#?

**Say this first:** TypeScript checks whether an object has the right shape, not whether it was declared with that type's name. If it has the properties, it fits. C# uses nominal typing: a class must say it implements an interface.

<details>
<summary>Deeper answer</summary>

```typescript
interface Point { x: number; y: number }
class Pixel { constructor(public x: number, public y: number) {} }

const p: Point = new Pixel(1, 2); // OK: Pixel has x and y, even without "implements Point"
```

One special rule: an object literal with extra properties is an error when you assign it straight to a typed variable. This is the **excess property check**. It catches spelling mistakes like `{ x: 1, yy: 2 }`.

</details>

**Follow-ups:**
- Can two different interfaces with the same fields be swapped? (Yes, in TypeScript.)

**Avoid saying:** "TypeScript types are checked at run time like C#." They are erased.

### Q8. What is the difference between `as`, `satisfies` and a type annotation?

**Say this first:** An annotation, `const x: T = ...`, checks the value and sets its type to `T`. `as T` tells the compiler to trust you, with no real check. `satisfies T` checks the value against `T` but keeps the value's own, more exact type.

<details>
<summary>Deeper answer</summary>

```typescript
type Routes = Record<string, string>;

const a: Routes = { home: '/', orders: '/orders' };
// a.home is string, and a.anything is allowed

const b = { home: '/', orders: '/orders' } satisfies Routes;
// b.home is string, but b.anything is a compile error: the keys are known
```

`as` is a **type assertion**. Use it only when you know more than the compiler, such as with `document.getElementById(...) as HTMLInputElement`. Overusing `as` hides real bugs.

</details>

**Follow-ups:**
- What is `as unknown as T` and why is it a warning sign? (It forces any type onto any value.)

**Avoid saying:** "`as` converts the value." It changes nothing at run time.

### Q9. What is a `.d.ts` declaration file?

**Say this first:** It is a file that holds only types, with no running code. It tells TypeScript the shape of a JavaScript library. Many libraries ship their own, and others come from `@types` packages on npm.

<details>
<summary>Deeper answer</summary>

```typescript
// legacy-chart.d.ts: types for an old script that has none
declare namespace LegacyChart {
  function draw(elementId: string, values: number[]): void;
}
```

With this file, `LegacyChart.draw('sales', [1, 2])` is type checked. The file adds nothing to the built JavaScript. You still have to load the real script.

`declare` means "this exists somewhere else, trust me". If the declaration is wrong, TypeScript cannot know.

</details>

**Follow-ups:**
- What do you do when a library has no types? (Install its `@types` package, or write a small declaration yourself.)

**Avoid saying:** "A `.d.ts` file adds the library." It only describes it.

## Mistakes in real projects

1. **Trusting API data blindly.** `http.get<Order>()` does not check the response. It only tells the compiler what to expect. Fix: validate important responses, and generate models from the API's OpenAPI document.
2. **`any` everywhere.** Errors appear at run time again. Fix: use `unknown` and narrow, and turn on `noImplicitAny`.
3. **Truthiness checks on numbers.** `if (order.discount)` is false when the discount is `0`. Fix: check `!== undefined` or `!= null`.
4. **Overusing `!` and `as`.** They silence the compiler, not the bug. Fix: handle `null` properly or use a type guard.
5. **Date fields typed as `Date`.** JSON has no dates, so the API sends a string. Fix: type it as `string`, or convert it in the service.

## Compare with

| | TypeScript | C# |
| --- | --- | --- |
| When types are checked | Compile time only | Compile time and run time |
| Typing style | Structural (shape) | Nominal (name) |
| Union types | Yes: `A \| B` | Not in older C#. Use a base class, an interface or the `OneOf` library. Check newer C# docs. |
| Null safety | `strictNullChecks` | Nullable reference types (C# 8 and later) |
| Run-time type check | `typeof`, `instanceof` for classes only | `is`, `as`, `GetType()` for any type |

## Where I used this

- Did you move an Angular project to `strict: true`? How many errors did you fix, and how?
- Did you model loading, success and error state as a discriminated union?
- How did you keep TypeScript models in sync with your C# DTOs?
- Did a bug ever come from trusting the type in `http.get<T>()`?

## Remember this

- Types live only at compile time. They are erased in the output JavaScript.
- Interface: object shapes, can merge. Type alias: also unions and tuples.
- `any` turns checks off. `unknown` forces a check. `never` means impossible.
- Narrow with `typeof`, `instanceof`, `in`, a `kind` field, or `value is T` guards.
- Use a `never` check in `switch` so the compiler finds missing cases.
