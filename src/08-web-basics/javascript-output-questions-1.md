# JavaScript output questions 1: scope, hoisting, this and types

> Type: C · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

Frontend and full stack interviews in India often include "what does this print?" questions on JavaScript. They test closures, hoisting, `this` and type coercion. Read each program, write your answer on paper, then open the answer.

Run each program as a plain script: save it as a `.js` file and run `node file.js`, or paste it into the browser console. We ran every program in Node 22, and the answers below are its real output. Puzzle 4 changes in strict mode or an ES module, and its steps explain how.

The next page, [JavaScript output questions 2](javascript-output-questions-2.md), covers the event loop, promises, objects and arrays. For the theory behind these puzzles, read [JavaScript: scope, closures, this, hoisting](javascript-scope-closures-this-hoisting.md).

## Puzzle 1: var vs let in a loop with setTimeout

What does this print?

## The code

```javascript
for (var i = 0; i < 3; i++) {
  setTimeout(() => console.log('var', i), 0);
}
for (let j = 0; j < 3; j++) {
  setTimeout(() => console.log('let', j), 0);
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
var 3
var 3
var 3
let 0
let 1
let 2
```

</details>

## Step by step

1. Both loops finish first. `setTimeout` only puts the callbacks in a queue. They run later, after the current code is done.
2. `var` is **function-scoped**. There is only one `i` for the whole loop.
3. When the first three callbacks run, the loop has ended and `i` is `3`. So all three print `var 3`.
4. `let` is **block-scoped**. A `for` loop with `let` makes a new `j` for each round.
5. Each callback **closes over** its own `j`. They print `0`, `1` and `2`.
6. The callbacks run in the order they were queued, so all `var` lines come before the `let` lines.

## What it tests

Closures, and the difference between function scope (`var`) and block scope (`let`, `const`). A **closure** is a function that remembers the variables around it when it was created.

## Why people get it wrong

People think the callback copies the value of `i` when it is created. It does not. It keeps a link to the variable itself. With `var`, all callbacks share one variable.

Before `let` existed, the fix was an IIFE (a function that runs at once) to make a new scope each round: `(function (k) { setTimeout(() => console.log(k)); })(i);`.

## Remember this

- `var` = one variable for the whole function. `let` in a `for` loop = a new variable each round.
- A closure keeps the variable, not a copy of its value.

## Puzzle 2: hoisting of var and functions

What does this print?

## The code

```javascript
console.log(typeof greet);
console.log(typeof hello);
console.log(count);
greet();

var count = 5;
function greet() { console.log('Hello'); }
var hello = function () { console.log('Hi'); };
```

## The answer

<details>
<summary>Show the answer</summary>

```text
function
undefined
undefined
Hello
```

</details>

## Step by step

1. Before any line runs, JavaScript sets up all declarations in the scope. This is called **hoisting**.
2. A **function declaration** (`function greet() {}`) is hoisted with its body. So `greet` is a full function from the first line. `typeof greet` is `'function'`.
3. A `var` is hoisted, but only the name, set to `undefined`. The value comes later, on its own line.
4. `hello` is a `var` that will hold a **function expression**. On line 2 it is still `undefined`, so `typeof hello` is `'undefined'`.
5. `count` is also `undefined` at line 3. It does not throw an error.
6. `greet()` works, because the whole function was hoisted. It prints `Hello`.

## What it tests

Hoisting rules: function declarations are hoisted fully, `var` is hoisted as `undefined`, and function expressions follow the `var` rule.

## Why people get it wrong

People think code runs only top to bottom, so they expect an error on the first line. Others think `var hello = function` is hoisted like a function declaration. Only the name `hello` is hoisted, not the function.

## Remember this

- Function declarations: hoisted with their body. You can call them before the line.
- `var`: name hoisted as `undefined`. Function expressions and arrow functions in a `var` follow this rule.

## Puzzle 3: let and the temporal dead zone

What does this print?

## The code

```javascript
let city = 'Pune';

function show() {
  console.log(city);
  let city = 'Mumbai';
}

try {
  show();
} catch (e) {
  console.log(e.name);
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
ReferenceError
```

</details>

## Step by step

1. Inside `show`, there is a `let city`. This new `city` belongs to the function's scope.
2. `let` and `const` are hoisted too, but they are **not set up** until their line runs.
3. The time between the start of the scope and the `let` line is the **temporal dead zone** (TDZ). Reading the variable there throws a `ReferenceError`.
4. So `console.log(city)` does not see the outer `'Pune'`. The inner `city` hides it, and it is still in the TDZ.
5. The `catch` block prints the error's name: `ReferenceError`.

## What it tests

That `let` and `const` are hoisted but stay unusable until their line. It also tests **shadowing**: an inner variable with the same name hides the outer one.

## Why people get it wrong

Most people answer `Pune`. They think the inner `let` does not exist until its line, so the outer `city` should be used. But the inner one exists for the whole function. It only cannot be read yet.

## Remember this

- `let` and `const` are hoisted, but reading them before their line throws `ReferenceError`.
- An inner variable with the same name hides the outer one for the whole block.

## Puzzle 4: this in methods and arrow functions

What does this print? Run it as a plain script, not a module.

## The code

```javascript
const user = {
  label: 'Asha',
  regular() { return this.label; },
  arrow: () => this.label,
  delayed() {
    setTimeout(() => console.log('delayed:', this.label), 0);
  }
};

console.log(user.regular());
console.log(user.arrow());
const fn = user.regular;
console.log(fn());
user.delayed();
```

## The answer

<details>
<summary>Show the answer</summary>

```text
Asha
undefined
undefined
delayed: Asha
```

</details>

## Step by step

1. `user.regular()`: a normal function gets `this` from **how it is called**. It is called on `user`, so `this` is `user`. It prints `Asha`.
2. `user.arrow()`: an arrow function has no `this` of its own. It uses `this` from where it was **written**. It was written at the top level, not inside a method. There, `this` is not `user`. So `this.label` is `undefined`.
3. `fn()`: we copied the method into a variable and called it alone. Now nothing is before the dot. In a plain script, `this` becomes the global object, which has no `label`. It prints `undefined`.
4. `user.delayed()`: the arrow function inside `delayed` takes `this` from `delayed`. `delayed` was called on `user`, so it prints `delayed: Asha`. It prints last because `setTimeout` runs later.
5. In **strict mode** or an ES module, `this` in step 3 is `undefined`, so `fn()` throws a `TypeError`. In an ES module, the arrow function in step 2 also throws, for the same reason. Angular code is always in modules.

## What it tests

How `this` is decided. For normal functions, the call site decides. For arrow functions, the place where the function was written decides.

## Why people get it wrong

People think `this` inside an object always means that object. It does not. An arrow function written as an object property does not get the object as `this`. And a method copied into a variable loses its `this`.

This is why Angular code often passes `() => this.save()` instead of `this.save` as a callback. You can also use `this.save.bind(this)`.

## Remember this

- Normal function: `this` = the object before the dot at call time.
- Arrow function: `this` = the `this` of the code around it. Use arrows for callbacks inside methods.
- A method passed as a callback loses `this`. Wrap it in an arrow or use `bind`.

## Puzzle 5: type coercion with + and ==

What does this print?

## The code

```javascript
console.log(1 + '2');
console.log('5' - 2);
console.log(true + 1);
console.log([] + {});
console.log([] == false);
console.log(null == undefined);
console.log(null === undefined);
console.log(NaN === NaN);
console.log(0.1 + 0.2 === 0.3);
```

## The answer

<details>
<summary>Show the answer</summary>

```text
12
3
2
[object Object]
true
true
false
false
false
```

</details>

## Step by step

1. `1 + '2'`: if either side of `+` is a string, `+` joins strings. The result is `'12'`.
2. `'5' - 2`: `-` only works on numbers, so `'5'` becomes `5`. The result is `3`.
3. `true + 1`: `true` becomes `1`. The result is `2`.
4. `[] + {}`: both become strings. `[]` becomes `''` and `{}` becomes `'[object Object]'`. Joined, that gives `[object Object]`.
5. `[] == false`: `==` converts both sides. `false` becomes `0`. `[]` becomes `''`, then `0`. So `0 == 0` is `true`.
6. `null == undefined` is `true`. This is a special rule of `==`.
7. `null === undefined` is `false`. `===` does not convert, and the types differ.
8. `NaN === NaN` is `false`. `NaN` is the only value not equal to itself. Use `Number.isNaN(x)`.
9. `0.1 + 0.2` is `0.30000000000000004`, because numbers are stored in binary floating point. So it is not equal to `0.3`.

## What it tests

**Type coercion**, which means JavaScript changing a value's type by itself. It also tests the difference between `==` (loose equality, converts types) and `===` (strict equality, no conversion).

## Why people get it wrong

People expect `+` to add numbers, like in C#. People also expect `==` to behave like `===`. The rules of `==` are long and surprising, which is why teams use `===` everywhere.

For money, C# has `decimal`, but JavaScript has no such type. Do money maths in paise (whole numbers) or on the server.

## Remember this

- `+` with any string joins strings. `-`, `*` and `/` convert to numbers.
- Always use `===`. The one common exception is `x == null`, which checks both `null` and `undefined`.
- `NaN !== NaN`. Use `Number.isNaN`.
- `0.1 + 0.2 !== 0.3`. Do not use binary floating point for money.

## Puzzle 6: typeof surprises

What does this print?

## The code

```javascript
console.log(typeof null);
console.log(typeof []);
console.log(typeof function () {});
console.log(typeof NaN);
console.log(typeof notDeclared);
console.log(Array.isArray([]));
```

## The answer

<details>
<summary>Show the answer</summary>

```text
object
object
function
number
undefined
true
```

</details>

## Step by step

1. `typeof null` is `'object'`. This is an old bug in JavaScript that was never fixed, to keep old websites working.
2. `typeof []` is `'object'`. Arrays are objects in JavaScript.
3. `typeof function () {}` is `'function'`. Functions are objects too, but `typeof` gives them their own name.
4. `typeof NaN` is `'number'`. NaN means "not a number", but its type is still number.
5. `typeof notDeclared` is `'undefined'`. `typeof` is the one place where an undeclared name does not throw.
6. `Array.isArray([])` is `true`. This is the right way to check for an array.

## What it tests

That `typeof` returns a string, and which values give surprising results.

## Why people get it wrong

People answer `'null'` and `'array'`. Those strings never come from `typeof`. The possible results are `'undefined'`, `'object'`, `'boolean'`, `'number'`, `'bigint'`, `'string'`, `'symbol'` and `'function'`.

## Remember this

- `typeof null === 'object'`. Check for null with `x === null`.
- Check arrays with `Array.isArray(x)`, not `typeof`.
- `typeof` on an undeclared name gives `'undefined'` and does not throw.

## Puzzle 7: closures keep their own state

What does this print?

## The code

```javascript
function makeCounter() {
  let count = 0;
  return {
    inc: () => ++count,
    get: () => count
  };
}

const a = makeCounter();
const b = makeCounter();
a.inc();
a.inc();
b.inc();
console.log(a.get(), b.get());
```

## The answer

<details>
<summary>Show the answer</summary>

```text
2 1
```

</details>

## Step by step

1. Each call to `makeCounter` creates a new `count` variable, set to `0`.
2. The two returned functions, `inc` and `get`, close over that `count`. They share it with each other.
3. `a` and `b` come from two different calls, so they have two different `count` variables.
4. `a.inc()` runs twice, so `a`'s count is `2`.
5. `b.inc()` runs once, so `b`'s count is `1`.
6. `console.log` with two values prints them with a space: `2 1`.

## What it tests

Closures as private state. Nobody outside can change `count` except through `inc`. This is how JavaScript made private data before classes had `#private` fields.

## Why people get it wrong

People think `count` is shared by all counters, like a `static` field in C#. It is not. Each call to the outer function makes a fresh set of variables.

## Remember this

- Each call to the outer function creates a new closure with its own variables.
- Functions returned from the same call share the same variables.
- Closures give private state, like private fields in a C# class.
