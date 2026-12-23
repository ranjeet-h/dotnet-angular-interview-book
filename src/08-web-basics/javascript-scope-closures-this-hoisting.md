# JavaScript: scope, closures, this and hoisting

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A developer writes a loop that adds a click handler to three buttons. Every button shows "Button 3". They expected 0, 1 and 2.

In an Angular service, another developer passes `this.format` to `array.map()`. The app crashes with "Cannot read properties of undefined". The same method works when called directly.

A third developer uses a variable before the line that declares it. With `var` they get `undefined`. With `let` they get an error. They cannot explain why.

These bugs come from four ideas: **scope**, **closures**, **`this`** and **hoisting**. They are the most asked JavaScript topics in Indian interviews, often as "what does this print?" questions.

## The idea in plain words

Think of a housing society.

- Each flat has its own cupboard. Only people inside the flat can use it. That is **function scope**.
- Each room inside the flat can have its own drawer. That is **block scope**, from `let` and `const`.
- The society office notice board is seen by everyone. That is **global scope**.
- A person who moves out takes a key to their old cupboard. They can still open it later. That is a **closure**: a function keeps access to the variables of the place where it was created.
- The word "my" in "bring my bag" depends on who is speaking. That is **`this`**: its value depends on how the function is called.
- The watchman's register lists every resident's name at the start of the day, before they arrive. That is **hoisting**: JavaScript knows about declarations before it runs the code.

## How it works

### Scope

**Scope** is the part of the code where a variable can be used.

1. **Global scope:** variables declared outside any function or block.
2. **Function scope:** `var` belongs to the whole function it is declared in.
3. **Block scope:** `let` and `const` belong only to the nearest `{ }` block, like an `if` or a `for`.
4. **Lexical scope:** an inner function can read the variables of the outer function. "Lexical" means it depends on where you write the code, not where you call it.
5. When you use a variable, JavaScript looks in the current scope, then the outer one, and so on up to global. This chain is the **scope chain**.

```mermaid
flowchart BT
    I[Inner function scope] -->|not found? look up| O[Outer function scope]
    O -->|not found? look up| G[Global scope]
    G -->|not found| E[ReferenceError]
```

### Hoisting

Before running a scope, JavaScript first scans it for declarations. This is **hoisting**.

| Declaration | Hoisted? | Value before its line runs |
| --- | --- | --- |
| `function sayHi() {}` | Yes, with its body | The full function. You can call it early |
| `var x = 5` | Yes, the name only | `undefined` |
| `let x = 5`, `const x = 5` | Yes, but not ready | Using it throws `ReferenceError` |
| `class Person {}` | Yes, but not ready | Using it throws `ReferenceError` |
| `var f = function () {}` | Only `var f` | `undefined`, so calling it throws `TypeError` |

The time between the start of the block and the `let` line is the **temporal dead zone (TDZ)**. The variable exists, but you cannot touch it.

### Closures

1. A function is created inside another function.
2. The inner function uses a variable from the outer function.
3. The outer function returns. Normally its variables would be cleaned up.
4. But the inner function still holds a reference to them, so they stay alive.
5. Each call to the outer function creates a fresh set of variables, so each closure has its own copy.

A **closure** is a function plus the variables it remembers from where it was created.

### `this`

The value of `this` is decided when a normal function is **called**, not when it is written. Check these rules in order:

1. **Called with `new`?** `this` is the new object.
2. **Called with `call`, `apply` or `bind`?** `this` is the object you passed.
3. **Called as `obj.method()`?** `this` is `obj`, the object before the dot.
4. **Called alone, like `fn()`?** `this` is `undefined` in strict mode. In old non-strict scripts, it is the global object (`window` in a browser).
5. **Arrow function?** It has no `this` of its own. It uses the `this` of the code around it. The rules above do not apply.

Classes, ES modules and TypeScript output for Angular all run in **strict mode**. So in Angular code, a method called alone gets `this` as `undefined`.

## Code you would write at work

The loop bug and its fix. We ran this in Node 22:

```javascript
// var: one shared i for the whole loop. Timers run after the loop ends, when i is 3
for (var i = 0; i < 3; i++) {
  setTimeout(() => console.log(i), 0);   // prints 3, 3, 3
}

// let: a new i for each loop round, so each arrow remembers its own value
for (let j = 0; j < 3; j++) {
  setTimeout(() => console.log(j), 0);   // prints 0, 1, 2
}
```

A closure that keeps private state. The `count` variable cannot be changed from outside:

```javascript
function makeCounter() {
  let count = 0;                         // private: only the returned functions see it
  return {
    increment: () => ++count,
    current: () => count,
  };
}

const counter = makeCounter();
counter.increment();
counter.increment();
console.log(counter.current());          // 2
```

A debounce helper. It is a closure that remembers its timer between calls. Search boxes use this:

```javascript
function debounce(fn, waitMs) {
  let timerId;                           // kept alive by the closure between calls
  return function (...args) {
    clearTimeout(timerId);               // cancel the previous wait
    timerId = setTimeout(() => fn.apply(this, args), waitMs); // arrow keeps this and args
  };
}

input.addEventListener('input', debounce(e => search(e.target.value), 300));
```

The lost `this` bug in an Angular service, and three fixes:

```typescript
// Angular service, TypeScript (strict mode)
@Injectable({ providedIn: 'root' })
export class OrderFormatter {
  private prefix = 'ORD-';

  format(id: number) { return this.prefix + id; }

  formatAll(ids: number[]) {
    // ids.map(this.format);              // crash: map calls format alone, so this is undefined
    return ids.map(id => this.format(id)); // fix 1: arrow keeps the class's this
    // return ids.map(this.format.bind(this)); // fix 2: bind fixes this
  }

  // fix 3: an arrow function stored as a class field always uses this instance
  formatSafe = (id: number) => this.prefix + id;
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ES5 (2009) and older scripts in MVC and WebForms | Only `var` and function scope. No arrow functions. Teams used an **IIFE** (a function that runs at once, `(function () { ... })()`) to make private scope. To keep `this`, they wrote `var self = this;`. `'use strict'` was opt-in. | "In old jQuery files we wrapped code in an IIFE so variables did not leak into window." |
| ES2015 (ES6) | Adds `let`, `const`, arrow functions, classes and modules. Modules and classes are always strict. | "Since ES6 I use `const` by default, `let` when the value changes, and never `var`." |
| ES2022 | Class fields, including private `#fields`. Arrow functions as class fields are common for handlers. | "Private `#fields` are real private state, enforced at run time." |
| AngularJS 1.x | Controllers used `$scope`, or the `controllerAs` style with `var vm = this;` to keep `this` safe inside callbacks. | "In AngularJS we saved `this` as `vm` because callbacks lost it." |
| Angular 2 and later (TypeScript) | Classes, strict mode and arrow functions everywhere. TypeScript does not change how `this` works at run time. It can warn you with the `noImplicitThis` option, which `strict` turns on. | "TypeScript catches some `this` mistakes, but the run-time rules are still JavaScript's." |

## Interview questions

### Q1. What is the difference between `var`, `let` and `const`?

**Say this first:** `var` is function scoped, is hoisted as `undefined`, and can be declared twice. `let` and `const` are block scoped and sit in the temporal dead zone until their line runs. `const` cannot be reassigned, but the object it points to can still change.

<details>
<summary>Deeper answer</summary>

```javascript
var x = 1; { var x = 2; } console.log(x); // 2: same variable
let y = 1; { let y = 2; } console.log(y); // 1: the inner y is a different variable

const user = { name: 'Asha' };
user.name = 'Ravi';    // allowed: the object changes, the binding does not
// user = {};          // TypeError: assignment to constant variable
```

A `var` at the top level of a classic script also becomes a property of `window`. `let` and `const` do not.

To stop an object from changing, use `Object.freeze()`. It is shallow: nested objects can still change.

</details>

**Follow-ups:**
- Why does `const` not make an object read-only?
- Which do you use by default? (`const`. Then `let` if I must reassign.)

**Avoid saying:** "`let` and `const` are not hoisted." They are hoisted, but they are in the TDZ until their line.

### Q2. What is hoisting?

**Say this first:** Hoisting means JavaScript reads all declarations in a scope before it runs the code. Function declarations are ready with their body. `var` is ready with the value `undefined`. `let`, `const` and `class` are known but cannot be used until their line runs.

<details>
<summary>Deeper answer</summary>

A classic puzzle (checked in Node 22):

```javascript
var name = 'outer';
function show() {
  console.log(name);   // undefined, not 'outer'
  var name = 'inner';  // this var is hoisted to the top of show()
}
show();
```

The inner `var name` is hoisted to the top of `show`. So inside `show`, `name` exists from the first line, with the value `undefined`. It hides the outer `name`. This is called **shadowing**.

A function expression is not ready early:

```javascript
sayHi();                          // TypeError: sayHi is not a function
var sayHi = function () {};       // only "var sayHi" was hoisted
```

</details>

**Follow-ups:**
- What is the temporal dead zone?
- Is a class hoisted? (Yes, but like `let`. Using it early throws `ReferenceError`.)

**Avoid saying:** "Hoisting moves the code to the top." Nothing moves. The engine registers declarations first.

### Q3. What is a closure? Give a real use.

**Say this first:** A closure is a function that remembers the variables from the place where it was created. It keeps them even after that outer function has finished. I use closures for private state, for debounce and throttle helpers, and for factory functions.

<details>
<summary>Deeper answer</summary>

Real uses:

- **Private data:** a counter or cache that outside code cannot touch.
- **Debounce:** the returned function remembers its timer between calls.
- **Partial application:** `const addTax = rate => price => price * (1 + rate);` and then `const addGst = addTax(0.18);`.
- **Event handlers:** a handler created in a loop remembers which item it belongs to.
- **Module pattern:** before ES6 modules, an IIFE returned an object with public functions and kept the rest private.

Angular code is full of closures. Every arrow function you pass to `subscribe` or `map` that reads a component field is a closure.

</details>

**Follow-ups:**
- Can closures cause memory leaks? (Yes, if a long-lived handler or timer keeps a big object alive.)
- How is this like a C# lambda capturing a variable? (Same idea. C# creates a hidden class to hold captured variables.)

**Avoid saying:** "A closure is a function inside a function." Nesting alone is not the point. Remembering outer variables after the outer function ends is.

### Q4. Why does a `for` loop with `var` and `setTimeout` print the same number three times?

**Say this first:** With `var`, there is only one `i` for the whole loop. The timers run after the loop ends, when `i` is already 3. With `let`, each loop round gets a new `i`, so each callback remembers its own value: 0, 1, 2.

<details>
<summary>Deeper answer</summary>

Before ES6, the fix was an IIFE that captured the value:

```javascript
for (var i = 0; i < 3; i++) {
  (function (copy) {
    setTimeout(() => console.log(copy), 0); // 0, 1, 2
  })(i);
}
```

Another old fix was `setTimeout(fn, 0, i)`, which passes `i` as an argument.

C# had a similar issue. Since C# 5, `foreach` gives a new variable each round. A C# `for` loop still shares one variable, so lambdas in it see the last value.

</details>

**Follow-ups:**
- What would `setTimeout(..., 1000 * i)` print with `var`? (Still 3, 3, 3, just one second apart.)
- How does `let` create a new variable each round? (The spec makes a fresh binding for each loop round.)

**Avoid saying:** "`setTimeout` is broken." The timers are fine; they all read the same shared variable.

### Q5. How is `this` decided in JavaScript?

**Say this first:** For a normal function, `this` depends on how the function is called. With `new` it is the new object. With `call`, `apply` or `bind` it is what you pass. With `obj.method()` it is `obj`. Called alone, it is `undefined` in strict mode. Arrow functions have no own `this`; they use the surrounding one.

<details>
<summary>Deeper answer</summary>

```javascript
const user = {
  name: 'Asha',
  regular() { return this.name; },
};
console.log(user.regular());                      // 'Asha': called on user
const fn = user.regular;
// fn();                                          // strict mode: this is undefined
console.log(user.regular.call({ name: 'Meena' })); // 'Meena'
console.log(user.regular.bind({ name: 'Ravi' })()); // 'Ravi'
```

- `call(obj, a, b)` calls at once with arguments one by one.
- `apply(obj, [a, b])` calls at once with an array of arguments.
- `bind(obj)` does not call. It returns a new function with `this` fixed forever.

In an event handler added with `addEventListener` and a normal function, `this` is the element the listener is on.

</details>

**Follow-ups:**
- What is the difference between `call`, `apply` and `bind`?
- Can you change `this` of an arrow function with `bind`? (No. Arrow functions ignore it.)

**Avoid saying:** that `this` is the object where the function is written. Only arrow functions look at where they are written. Even then, they use the surrounding code's `this`.

### Q6. When should you not use an arrow function?

**Say this first:** Do not use an arrow function when you need your own `this`. That means object methods that use `this`, constructors, and event handlers where you need `this` to be the element. Arrow functions also have no `arguments` object and cannot be used with `new`.

<details>
<summary>Deeper answer</summary>

```javascript
const cart = {
  items: [1, 2],
  count: () => this.items.length,   // wrong: this is the outer scope, not cart
  total() { return this.items.length; }, // right: method shorthand
};
```

Arrow functions are best for callbacks inside methods, like `map`, `filter`, `subscribe` and `setTimeout`. There they keep the method's `this`, which is what you want.

</details>

**Follow-ups:**
- Why are Angular event handler fields often written as arrow functions? (So `this` stays the component when you pass the handler around.)
- What replaces `arguments` in an arrow function? (Rest parameters: `(...args) => {}`.)

**Avoid saying:** "Arrow functions are just shorter syntax." The `this` behaviour is the real difference.

### Q7. Why does `ids.map(this.format)` fail in an Angular service?

**Say this first:** `map` calls `format` as a plain function, not as `this.format()`. So inside `format`, `this` is `undefined` in strict mode, and reading `this.prefix` crashes. Fix it with an arrow function, `ids.map(id => this.format(id))`, or with `bind(this)`.

<details>
<summary>Deeper answer</summary>

The same thing happens when you pass a method as a callback to `setTimeout`, `addEventListener`, a third-party chart library, or `subscribe(this.onData)`.

Three fixes:

1. Wrap it in an arrow at the call: `subscribe(d => this.onData(d))`.
2. Bind it once: `this.onData = this.onData.bind(this)` in the constructor.
3. Write the method as an arrow class field: `onData = (d: Data) => { ... }`.

Fix 3 creates one function per instance. That is fine for components, but it is less ideal for classes with thousands of instances.

</details>

**Follow-ups:**
- Does TypeScript catch this? (Not always. It types `this` inside the class, so it cannot see how the method will be called.)

**Avoid saying:** "Angular breaks `this`." It is plain JavaScript behaviour.

### Q8. What is an IIFE, and is it still used?

**Say this first:** An IIFE is an Immediately Invoked Function Expression: a function that is defined and run at once, like `(function () { ... })()`. It was the old way to make private scope so variables did not leak into `window`. With ES modules and `let`, new code rarely needs it.

<details>
<summary>Deeper answer</summary>

You still see IIFEs in:

- Old jQuery files in MVC 5 and WebForms projects.
- Library bundles, which wrap code in an IIFE.
- `(async () => { await main(); })()` to use `await` at the top of an old script.

Each ES module has its own scope. A `const` at the top of a module is not global. This is why Angular code does not need IIFEs.

</details>

**Follow-ups:**
- What is the module pattern? (An IIFE that returns an object with public functions and keeps the rest private.)

**Avoid saying:** "IIFEs make code faster." They only control scope.

### Q9. What is the scope chain and lexical scope?

**Say this first:** Lexical scope means a function can see variables from where it is written, not from where it is called. When you use a variable, JavaScript looks in the current scope first, then in each outer scope up to global. That path is the scope chain. If it is not found anywhere, you get a `ReferenceError`.

<details>
<summary>Deeper answer</summary>

```javascript
const city = 'Pune';
function outer() {
  const city = 'Mumbai';
  return function inner() { return city; };
}
function other() {
  const city = 'Delhi';
  return outer()();     // 'Mumbai': inner looks where it was written, not here
}
```

This is why closures work. The inner function keeps a link to the scope where it was created.

</details>

**Follow-ups:**
- What happens if you assign to an undeclared variable? (In non-strict mode it creates a global. In strict mode it throws `ReferenceError`.)

**Avoid saying:** "JavaScript uses dynamic scope." Variables use lexical scope. Only `this` depends on the call.

### Q10. What is prototypal inheritance?

**Say this first:** Every JavaScript object has a hidden link to another object, called its prototype. When a property is missing on the object, JavaScript looks on the prototype, then on that object's prototype, and so on. This is how objects share methods.

<details>
<summary>Deeper answer</summary>

```javascript
const animal = { eat() { return `${this.name} eats`; } };
const dog = Object.create(animal);   // dog's prototype is animal
dog.name = 'Moti';
console.log(dog.eat());              // 'Moti eats': found on the prototype
console.log(Object.getPrototypeOf(dog) === animal); // true

class Animal { eat() { return 'eating'; } }
class Dog extends Animal {}
console.log(Object.getPrototypeOf(Dog.prototype) === Animal.prototype); // true
```

The chain of links is the **prototype chain**. It ends at `null`.

`class` is a cleaner way to write the same thing. Methods live once on `Dog.prototype`, not on every object. In C#, classes are fixed types. In JavaScript, you can change a prototype at run time.

**Prototype pollution** is an attack that adds properties to `Object.prototype`, so every object gets them. Do not deep-merge untrusted JSON with keys like `__proto__`.

</details>

**Follow-ups:**
- What is the difference between `__proto__` and `prototype`? (`prototype` is a property on constructor functions. `__proto__` is an old way to read an object's own link.)
- How do you check for an own property? (`Object.hasOwn(obj, 'name')`.)

**Avoid saying:** "JavaScript classes work like C# classes inside." They are built on prototypes.

### Q11. What is the difference between debounce and throttle?

**Say this first:** Debounce waits until the events stop, then runs once. Throttle runs at most once in each time window while events keep coming. I debounce a search box and throttle a scroll handler.

<details>
<summary>Deeper answer</summary>

```javascript
function throttle(fn, waitMs) {
  let last = 0;                        // the closure remembers the last run
  return function (...args) {
    const now = Date.now();
    if (now - last >= waitMs) {
      last = now;
      fn.apply(this, args);
    }
  };
}

window.addEventListener('scroll', throttle(saveScrollPosition, 200));
```

With debounce, a user who types for two seconds causes one call, after they pause. With throttle, a user who scrolls for two seconds causes about ten calls at 200 ms.

This simple throttle drops the last event if it falls inside a window. Libraries such as Lodash add a final "trailing" call. In Angular, use the RxJS operators `debounceTime` and `throttleTime`.

</details>

**Follow-ups:**
- Which would you use for window resize? (Debounce if only the final size matters. Throttle if the screen should follow the drag.)

**Avoid saying:** "They are two names for the same thing."

## Mistakes in real projects

1. **`var` in loops with async callbacks.** Every callback sees the last value. Fix: use `let`.
2. **Passing a method as a callback.** `this` becomes `undefined` and the app crashes. Fix: use an arrow wrapper, `bind`, or an arrow class field.
3. **Arrow function as an object method.** `this` is not the object. Fix: use method shorthand, `total() { ... }`.
4. **Globals in old scripts.** Two jQuery files both declare `var data`, and one overwrites the other. Fix: wrap files in an IIFE, or move to modules.
5. **Closures that keep big objects alive.** A `setInterval` or event listener holds a reference to a large list, and memory grows. Fix: clear intervals and remove listeners when the component or page is destroyed.

## Compare with

| | Normal function | Arrow function |
| --- | --- | --- |
| Own `this` | Yes, set by how it is called | No, uses the surrounding `this` |
| `arguments` object | Yes | No, use `...args` |
| Can use with `new` | Yes | No |
| Hoisted | Declarations are, with the body | Only the variable it is stored in: `var` as `undefined`, `let` and `const` in the TDZ |
| Best for | Object methods, constructors, DOM handlers needing the element | Callbacks inside methods: `map`, `subscribe`, `setTimeout` |

## Where I used this

- Did you ever fix a "Cannot read properties of undefined" error caused by a lost `this`? Where was it?
- Think of an old jQuery or WebForms script file. Did it use globals or an IIFE? Did you clean it up?
- Did you write a debounce, throttle or memoize helper? How did the closure keep its state?
- Did a memory leak in your Angular app come from a listener or timer that was never removed?

## Remember this

- `var`: function scope, hoisted as `undefined`. `let` and `const`: block scope, TDZ before their line.
- A closure is a function that remembers outer variables after the outer function ends.
- `this` depends on the call: `new`, then `call`/`apply`/`bind`, then `obj.method()`, then alone (`undefined` in strict mode).
- Arrow functions have no own `this`. Use them for callbacks, not for object methods.
- Loop with `var` and `setTimeout` prints the last value; with `let` it prints each value.
