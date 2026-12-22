# TypeScript: generics, utility types, decorators

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

Your Angular app has twenty API calls. Every response comes in the same wrapper: `{ data, totalCount, errors }`. Without generics, you write twenty almost-same interfaces, or you use `any` and lose all checks.

Next, the "Edit order" form sends only the changed fields. Writing a second `OrderUpdate` interface by hand means two copies to keep in sync. Utility types build it from `Order` for you.

And every Angular class starts with `@Component` or `@Injectable`. Interviewers ask what those `@` lines really are. These three topics come up together in most Angular interviews.

## The idea in plain words

Think of a tiffin box with a label slot. The box is the same every day. Only the label changes: "dal", "rice", "roti". You do not buy a new box for each food.

- A **generic** is that box. `ApiResponse<T>` is one shape, and `T` is the label slot. `ApiResponse<Order>` and `ApiResponse<Customer>` reuse it.
- A **utility type** is a ready-made tool that makes a new type from an old one. `Partial<Order>` makes every field of `Order` optional.
- A **decorator** is a sticker you put on a class or method. The sticker is a function. It runs when the class is defined and can add data or change behaviour.

**Generics** let you write a type or function once and use it with many types, while keeping full type checks.

## How it works

**Generics**

1. You add a **type parameter** in angle brackets: `function first<T>(items: T[]): T | undefined`.
2. When you call it, TypeScript **infers** `T` from the argument. `first([1, 2])` makes `T` a `number`.
3. A **constraint** limits what `T` can be: `<T extends { id: number }>` means "any type with a number `id`".
4. `keyof T` gives the union of `T`'s property names. `T[K]` gives the type of property `K`.
5. Generics are **erased** at compile time. Unlike C#, you cannot read `T` at run time.

**Utility types** are built into TypeScript. They use **mapped types** (loop over keys) and **conditional types** (`A extends B ? X : Y`).

| Utility type | What it makes | Example use |
| --- | --- | --- |
| `Partial<T>` | All fields optional | PATCH request body |
| `Required<T>` | All fields required | Settings after defaults are filled |
| `Readonly<T>` | All fields readonly | State you must not change |
| `Pick<T, K>` | Only the listed keys | A list row with id and name only |
| `Omit<T, K>` | All keys except the listed ones | Create request without `id` |
| `Record<K, V>` | An object with keys `K` and values `V` | Lookup map by status |
| `Exclude<U, X>` | Union `U` without `X` | Statuses except 'Cancelled' |
| `Extract<U, X>` | Only members of `U` that fit `X` | Only card payments |
| `NonNullable<T>` | `T` without `null` and `undefined` | After a null check |
| `ReturnType<F>` | The return type of function `F` | Type of a factory's result |
| `Parameters<F>` | A tuple of `F`'s parameter types | Wrapping a function |
| `Awaited<T>` | The value inside a Promise | Result of an async function |

**Decorators**

1. A decorator is a function written with `@` before a class, method, property, accessor or parameter.
2. It runs **once, when the class is defined**, not every time you create an object.
3. It can store extra data about the class (metadata) or replace a method with a wrapped one.
4. Angular's decorators (`@Component`, `@Injectable`, `@Input`) mainly tell the **Angular compiler** about your class. The compiler reads them at build time and generates the code that creates components.

```mermaid
flowchart LR
    A["@Component({...}) class OrderList"] --> B[Angular compiler reads it at build time]
    B --> C[Generates factory and template code]
    C --> D[Runtime creates the component]
```

## Code you would write at work

**A generic API response and service method:**

```typescript
// api-response.ts
export interface ApiResponse<T> {
  data: T;
  totalCount: number;
  errors: string[];
}

// order.service.ts (Angular 14+ for inject())
@Injectable({ providedIn: 'root' })
export class OrderService {
  private http = inject(HttpClient);

  getOrders(page: number) {
    // T is Order[], so subscribers get full types
    return this.http.get<ApiResponse<Order[]>>('/api/orders', { params: { page } });
  }
}
```

**A generic function with a constraint and `keyof`:**

```typescript
// Works for any list of objects; key must be a real property name
function sortBy<T, K extends keyof T>(items: T[], key: K): T[] {
  return [...items].sort((a, b) => (a[key] < b[key] ? -1 : a[key] > b[key] ? 1 : 0));
}

sortBy(orders, 'total');      // OK
// sortBy(orders, 'totl');    // compile error: spelling mistake caught
```

**Utility types for request bodies:**

```typescript
type CreateOrderRequest = Omit<Order, 'id' | 'createdBy'>;   // server sets these
type UpdateOrderRequest = Partial<CreateOrderRequest>;       // PATCH sends only changed fields
type OrderRow = Pick<Order, 'id' | 'customerName' | 'total'>;
const statusColour: Record<OrderStatus, string> = {         // compile error if a status is missing
  Pending: 'grey', Shipped: 'blue', Delivered: 'green', Cancelled: 'red',
};
```

**A method decorator, TypeScript 5 standard style:**

```typescript
// Logs every call. Runs once per method when the class is defined.
function logCall<This, Args extends unknown[], R>(
  method: (this: This, ...args: Args) => R,
  context: ClassMethodDecoratorContext<This, (this: This, ...args: Args) => R>
) {
  return function (this: This, ...args: Args): R {
    console.log(`Calling ${String(context.name)}`);
    return method.call(this, ...args);
  };
}

class ReportService {
  @logCall
  build(month: string) { return `Report for ${month}`; }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | Plain JavaScript. No generics or decorators. DI used string names: `['$http', function ($http) {...}]`. | "AngularJS used string arrays for DI. Angular uses types and decorators." |
| TypeScript 2.x | Generics, `keyof`, mapped types, `Partial`, `Readonly`, `Pick` and `Record` (2.1). Conditional types and `ReturnType` (2.8). | "Most utility types have existed since TypeScript 2." |
| TypeScript 3.x and 4.x | `Omit` (3.5). Template literal types (4.1). `Awaited` (4.5). | "Template literal types let us build string types like `` `on${string}` ``." |
| TypeScript before 5.0 | Only the old **experimental** decorators, turned on with `experimentalDecorators` in tsconfig. They support parameter decorators. | "Angular was built on the experimental decorator proposal." |
| TypeScript 5.0 and later | **Standard** decorators (the JavaScript proposal) work without a flag. They do not support parameter decorators. Old experimental decorators still work with the flag. | "There are two decorator styles. Angular's own decorators are handled by the Angular compiler." |
| Angular 14 and later | The `inject()` function can replace constructor parameter injection. | "We use `inject()`, so we need fewer constructor parameters." |
| Angular 17 and later | Signal functions `input()`, `output()`, `model()`, `viewChild()` and `contentChild()` arrive as alternatives to `@Input`, `@Output`, `@ViewChild` and `@ContentChild`. Check the docs for when each became stable. | "New code uses `input()` and `output()`. Decorators still work and are common in older code." |

## Interview questions

### Q1. What are generics in TypeScript and why use them?

**Say this first:** Generics let you write one function, class or interface that works with many types, while keeping type checks. For example, `ApiResponse<T>` works for orders and customers. Angular's `http.get<T>()` uses a generic so the result has the right type.

<details>
<summary>Deeper answer</summary>

Without generics you choose between copy-paste and `any`. With `any`, you lose checks and editor help. With generics, TypeScript infers `T` from the call:

```typescript
function first<T>(items: T[]): T | undefined { return items[0]; }
const n = first([1, 2, 3]);    // n is number | undefined
const s = first(['a', 'b']);   // s is string | undefined
```

Other examples in Angular: `Observable<T>`, `EventEmitter<T>`, `signal<T>()`, `FormControl<T>` and `InjectionToken<T>`.

</details>

**Follow-ups:**
- What is a generic constraint? (`T extends Something` limits `T`.)
- Can you give a generic a default? (Yes: `<T = string>`.)

**Avoid saying:** "Generics are the same as `any`." Generics keep type information; `any` throws it away.

### Q2. How are TypeScript generics different from C# generics?

**Say this first:** TypeScript generics exist only at compile time and are erased. You cannot write `typeof T` or `new T()` at run time. C# generics are kept at run time, so C# can use `typeof(T)`, `new T()` and reflection.

<details>
<summary>Deeper answer</summary>

This is why `http.get<Order>()` cannot check the JSON. At run time there is no `Order` to check against. If you need a real check, pass a value, like a class or a validation function:

```typescript
function create<T>(ctor: new () => T): T { return new ctor(); } // pass the class itself
```

C# constraints like `where T : class, new()` also have no exact match. TypeScript constraints are about shape: `T extends { id: number }`.

</details>

**Follow-ups:**
- Does `http.get<Order>()` validate the response? (No. It is only a type hint.)

**Avoid saying:** "TypeScript checks generic types at run time."

### Q3. Explain Partial, Pick, Omit and Record with real examples.

**Say this first:** `Partial<T>` makes all fields optional, which fits a PATCH body. `Pick<T, K>` keeps only some fields, like a list row. `Omit<T, K>` removes fields, like `id` from a create request. `Record<K, V>` is an object with known keys, like a colour for each status.

<details>
<summary>Deeper answer</summary>

These avoid duplicate interfaces. When someone adds a field to `Order`, the derived types update by themselves.

`Record<OrderStatus, string>` is stronger than a plain object. If someone adds `'Returned'` to `OrderStatus`, the compiler shows an error until the map has a colour for it.

`Omit` and `Pick` work on the keys. `Exclude` and `Extract` work on union members. Interviewers sometimes mix them up to test you.

</details>

**Follow-ups:**
- What is the difference between `Omit` and `Exclude`? (`Omit` removes object keys; `Exclude` removes union members.)
- How would you make only one field optional? (`Omit<T, 'x'> & Partial<Pick<T, 'x'>>`.)

**Avoid saying:** "`Readonly<T>` freezes the object." It is compile time only. Use `Object.freeze` to stop changes at run time.

### Q4. How would you write Partial yourself?

**Say this first:** With a mapped type: `type MyPartial<T> = { [K in keyof T]?: T[K] }`. It loops over every key of `T`, keeps the value type `T[K]`, and adds `?` to make it optional.

<details>
<summary>Deeper answer</summary>

```typescript
type MyPartial<T>  = { [K in keyof T]?: T[K] };
type MyReadonly<T> = { readonly [K in keyof T]: T[K] };
type MyRequired<T> = { [K in keyof T]-?: T[K] };   // -? removes the optional mark
```

A **conditional type** picks a type based on a check. `infer` captures part of a type:

```typescript
type ElementOf<T> = T extends (infer E)[] ? E : never;
type X = ElementOf<string[]>;  // string
```

Senior interviews may ask you to write `ReturnType` with `infer`.

</details>

**Follow-ups:**
- Write `ReturnType` yourself. (`type R<F> = F extends (...args: any[]) => infer X ? X : never`.)

**Avoid saying:** "Utility types are a library." They are built into TypeScript.

### Q5. What is a decorator? What does @Component actually do?

**Say this first:** A decorator is a function you attach to a class or member with `@`. It runs once, when the class is defined. `@Component` gives Angular the selector, template and styles. The Angular compiler reads it at build time and generates the code that creates and renders the component.

<details>
<summary>Deeper answer</summary>

With ahead-of-time (AOT) compilation, the default since Angular 9 (Ivy), the compiler turns `@Component` metadata into static fields on the class. At run time, Angular uses those fields, not the decorator. This is why AOT builds are fast and catch template errors early.

Angular's main decorators:

- Class: `@Component`, `@Directive`, `@Pipe`, `@Injectable`, `@NgModule`.
- Property: `@Input`, `@Output`, `@ViewChild`, `@ContentChild`, `@HostBinding`.
- Method: `@HostListener`.
- Parameter: `@Inject`, `@Optional`, `@Self`, `@SkipSelf`, `@Host`.

</details>

**Follow-ups:**
- What is the difference between AOT and JIT compilation?
- Why might `@Input()` be replaced by `input()` in new code? (Signal inputs work with signals and change detection more directly.)

**Avoid saying:** "Decorators are the same as C# attributes." C# attributes are passive metadata. A TypeScript decorator is a function that runs and can change the class.

### Q6. What are the two kinds of decorators in TypeScript?

**Say this first:** The older **experimental** decorators need `experimentalDecorators` in tsconfig, and they support parameter decorators. TypeScript 5.0 added **standard** decorators, which follow the JavaScript proposal and need no flag. Standard decorators have a different signature and do not support parameter decorators.

<details>
<summary>Deeper answer</summary>

An experimental method decorator gets `(target, propertyKey, descriptor)`. A standard one gets `(method, context)`, and `context` has the name, kind and helper functions.

```typescript
// Experimental style (needs "experimentalDecorators": true)
function logOld(target: object, key: string, descriptor: PropertyDescriptor) {
  const original = descriptor.value;
  descriptor.value = function (...args: unknown[]) {
    console.log(`Calling ${key}`);
    return original.apply(this, args);  // keep the right "this"
  };
}
```

Angular's own decorators are handled by the Angular compiler, so you do not need to choose for them. You choose only when you write your own decorators.

</details>

**Follow-ups:**
- What is `reflect-metadata`? (A library that the experimental style used to store type data. Old Angular JIT setups and some libraries needed it.)

**Avoid saying:** "Decorators run every time you create an object." They run once per class definition.

### Q7. When would you write your own decorator?

**Say this first:** Rarely in Angular apps. Good cases are small cross-cutting jobs, like logging method calls, timing, or caching a method's result. For most needs, Angular has better tools: interceptors, guards, services and pipes.

<details>
<summary>Deeper answer</summary>

Custom decorators hide behaviour. A new developer reads `@Cache()` and cannot see what it does without opening it. They are also harder to test. In an interview, show that you know how to write one, and also when not to. For HTTP logging or retry, an `HttpInterceptor` is clearer and easier to test.

</details>

**Follow-ups:**
- How is this like an action filter in ASP.NET? (Both wrap a method call with extra behaviour.)

**Avoid saying:** "I would use decorators for everything." Simple code is easier to maintain.

### Q8. What does keyof do? What about typeof in a type position?

**Say this first:** `keyof T` gives a union of `T`'s property names, like `'id' | 'total'`. In a type position, `typeof x` gives the type of a value `x`. Together, `keyof typeof config` gives the keys of a config object.

<details>
<summary>Deeper answer</summary>

```typescript
const config = { apiUrl: '/api', pageSize: 20 };
type Config = typeof config;      // { apiUrl: string; pageSize: number }
type ConfigKey = keyof Config;    // 'apiUrl' | 'pageSize'
```

Indexed access, `T[K]`, gives a property's type: `Config['pageSize']` is `number`. These three tools are the base of every utility type.

</details>

**Follow-ups:**
- What is the difference between `typeof` in JavaScript and in a TypeScript type? (In JavaScript it returns a string at run time. In a type, it gives a compile-time type.)

**Avoid saying:** "keyof returns an array of keys." It is a type, not a value. Use `Object.keys` for the array.

## Mistakes in real projects

1. **Generic in name only.** `get<T>(): Observable<T>` with no real check feels safe but is not. Fix: validate important responses, or generate clients from OpenAPI.
2. **Hand-written duplicate interfaces.** `Order`, `OrderDto` and `OrderForm` drift apart. Fix: build them with `Omit`, `Pick` and `Partial`.
3. **Mixing decorator styles.** A library expects experimental decorators, but the tsconfig flag is off. Errors look confusing. Fix: check the library docs and the `experimentalDecorators` flag.
4. **Over-clever types.** Deep conditional types that nobody can read. Fix: keep types simple, and name complex ones with clear aliases.
5. **Forgetting `this` in a decorator wrapper.** Using an arrow function or calling `original()` without `this` breaks the method. Fix: use a normal `function` and `apply` or `call` with `this`.

## Compare with

| | TypeScript decorator | C# attribute | Angular interceptor |
| --- | --- | --- | --- |
| What it is | A function that runs at class definition | Metadata on code | A class in the HTTP pipeline |
| Can change behaviour by itself | Yes | No; other code must read it with reflection | Yes, for HTTP requests only |
| When it runs | Once per class definition | Read whenever code asks | On every HTTP request |
| Typical use | `@Component`, logging wrapper | `[Authorize]`, `[Required]` | Auth header, error handling |

## Where I used this

- Did you write a generic `ApiResponse<T>` or a generic base service? What did it save you?
- Did you use `Partial` or `Omit` for create and update requests?
- Have you moved any components from `@Input()` to `input()`? What changed?
- Did you ever write a custom decorator? Would you do it again?

## Remember this

- Generics = one shape, many types. They are erased at run time, unlike C#.
- `Partial`, `Pick`, `Omit` and `Record` build new types from old ones. `Exclude` and `Extract` work on unions.
- Mapped type: `{ [K in keyof T]: T[K] }`. Conditional type: `A extends B ? X : Y`.
- A decorator is a function that runs once when the class is defined.
- Angular's compiler reads its decorators at build time. New code can use `input()`, `output()` and `inject()` instead.
