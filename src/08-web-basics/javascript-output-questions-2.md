# JavaScript output questions 2: event loop, promises, objects and arrays

> Type: C · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

These puzzles test the event loop, promises, async and await, and how objects and arrays behave. Angular developers meet these in real bugs: a value that is not ready yet, or a "copy" that changes the original. Read each program, write your answer, then open the answer.

Run each program with `node file.js` or in the browser console. We ran every program in Node 22, and the answers below are its real output. Some programs use `.join(',')` so the output looks the same in Node and in the browser.

The first page, [JavaScript output questions 1](javascript-output-questions-1.md), covers scope, hoisting, `this` and types. For the theory, read [JavaScript: event loop, promises, async and await](javascript-event-loop-promises-async-and-await.md).

Three words you need for this page:

- The **call stack** runs your normal code, one line after another.
- The **microtask queue** holds promise callbacks (`.then`, code after `await`) and `queueMicrotask` callbacks.
- The **task queue** (also called the macrotask queue) holds `setTimeout`, `setInterval` and event callbacks.

The **event loop** follows one rule. When the call stack is empty, run **all** microtasks first, then **one** task. Then repeat.

## Puzzle 1: setTimeout vs promise vs plain code

What does this print?

## The code

```javascript
console.log('1');
setTimeout(() => console.log('2'), 0);
Promise.resolve().then(() => console.log('3'));
queueMicrotask(() => console.log('4'));
console.log('5');
```

## The answer

<details>
<summary>Show the answer</summary>

```text
1
5
3
4
2
```

</details>

## Step by step

1. `console.log('1')` runs at once. Prints `1`.
2. `setTimeout(..., 0)` puts its callback in the **task queue**. Zero means "as soon as possible", not "now".
3. `Promise.resolve().then(...)` puts its callback in the **microtask queue**.
4. `queueMicrotask(...)` also goes in the microtask queue, after the promise callback.
5. `console.log('5')` runs at once. Prints `5`.
6. The script ends and the call stack is empty. The event loop runs all microtasks in order: `3`, then `4`.
7. Then it runs one task: the timeout prints `2`.

## What it tests

The order of the event loop: plain code first, then microtasks, then tasks.

## Why people get it wrong

People think `setTimeout(fn, 0)` runs immediately, or before promises. A timeout always waits for the current code and every microtask to finish.

## Remember this

- Order: plain code, then all microtasks (promises), then one task (timeouts).
- `setTimeout(fn, 0)` never runs before a resolved promise's `.then`.

## Puzzle 2: async and await order

What does this print?

## The code

```javascript
async function load() {
  console.log('A');
  await null;
  console.log('B');
}

console.log('C');
load();
console.log('D');
```

## The answer

<details>
<summary>Show the answer</summary>

```text
C
A
D
B
```

</details>

## Step by step

1. `console.log('C')` prints `C`.
2. `load()` starts. An `async` function runs **synchronously** until its first `await`. So it prints `A` at once.
3. `await null` pauses `load`. The rest of the function goes into the microtask queue. `load()` returns a promise to the caller.
4. The caller continues and prints `D`.
5. The script ends. The microtask runs, and `load` continues. It prints `B`.

## What it tests

That `await` splits an async function in two. The part before the first `await` runs at once. The part after runs later as a microtask.

## Why people get it wrong

People think calling an async function makes all of it run later. Others think `await` blocks the whole program, like `.Result` or `.Wait()` in C#. It only pauses this one function.

## Remember this

- An async function runs normally until its first `await`.
- `await` pauses only that function. The caller keeps going.
- Code after `await` runs as a microtask.

## Puzzle 3: the promise executor runs at once

What does this print?

## The code

```javascript
const p = new Promise(resolve => {
  console.log('executor');
  resolve('ok');
  console.log('after resolve');
});

p.then(value => console.log(value));
console.log('end');
```

## The answer

<details>
<summary>Show the answer</summary>

```text
executor
after resolve
end
ok
```

</details>

## Step by step

1. `new Promise(fn)` calls `fn` at once. This function is called the **executor**. It prints `executor`.
2. `resolve('ok')` marks the promise as done with the value `'ok'`. It does **not** stop the executor.
3. The next line still runs. It prints `after resolve`.
4. `p.then(...)` puts its callback in the microtask queue, because the promise is already resolved.
5. `console.log('end')` prints `end`.
6. The microtask runs and prints `ok`.

## What it tests

That a promise's executor is synchronous. And that `resolve` is not `return`.

## Why people get it wrong

People think everything inside `new Promise` is async. Only the `.then` callbacks are async. Others think `resolve` exits the function. Use `return resolve(x)` if you want to stop there.

## Remember this

- The executor of `new Promise` runs at once, on the current call stack.
- `resolve` does not stop the code after it.
- `.then` callbacks always run later, even for an already resolved promise.

## Puzzle 4: errors in a promise chain

What does this print?

## The code

```javascript
Promise.resolve(1)
  .then(x => { console.log(x); throw new Error('bad'); })
  .then(() => console.log('skipped'))
  .catch(e => { console.log('caught', e.message); return 2; })
  .then(x => console.log('after', x))
  .finally(() => console.log('done'));
```

## The answer

<details>
<summary>Show the answer</summary>

```text
1
caught bad
after 2
done
```

</details>

## Step by step

1. The first `.then` gets `1` and prints it. Then it throws. The promise from this `.then` is now **rejected**.
2. The second `.then` has only a success handler. A rejected promise skips it. `skipped` never prints.
3. `.catch` handles the rejection. It prints `caught bad`. It returns `2`, so the chain is **fulfilled** again with the value `2`.
4. The next `.then` gets `2` and prints `after 2`.
5. `.finally` runs at the end, whether the chain succeeded or failed. It prints `done`.

## What it tests

How errors move down a promise chain, and how `catch` recovers it.

## Why people get it wrong

People think `.catch` ends the chain. It does not. A `.catch` that returns a value turns the chain back to success. This is like a C# `catch` block that handles the error, after which the code below it runs.

RxJS works the same way. A `catchError` that returns `of(value)` lets the stream continue with that value.

## Remember this

- A throw skips every `.then` until the next `.catch`.
- `.catch` that returns a value makes the chain succeed again.
- `.finally` always runs and does not change the value.

## Puzzle 5: await inside forEach

What does this print?

## The code

```javascript
async function run() {
  [1, 2, 3].forEach(async n => {
    await null;
    console.log('item', n);
  });
  console.log('loop finished');
}

run();
```

## The answer

<details>
<summary>Show the answer</summary>

```text
loop finished
item 1
item 2
item 3
```

</details>

## Step by step

1. `forEach` calls the async callback three times, once per item.
2. Each callback starts, reaches `await null`, and pauses. It returns a promise.
3. `forEach` ignores the returned promises. It does not wait for them.
4. So `forEach` ends at once, and `run` prints `loop finished`.
5. Then the three paused callbacks continue as microtasks and print `item 1`, `item 2`, `item 3`.

## What it tests

That `forEach` does not work with `async` callbacks. This is a common real bug. For example, code saves three rows with `forEach(async ...)` and then shows "All saved" before the saves finish.

## Why people get it wrong

People expect `forEach` to wait, like `foreach` with `await` inside it in C#. JavaScript's `forEach` has no idea the callback is async.

The fixes:

```javascript
for (const n of [1, 2, 3]) { await save(n); }              // one by one, in order
await Promise.all([1, 2, 3].map(n => save(n)));             // all at once, wait for all
```

## Remember this

- `forEach` never waits for async callbacks.
- Use `for...of` with `await` for one by one.
- Use `Promise.all` with `map` for all at once.

## Puzzle 6: reference copy vs spread copy

What does this print?

## The code

```javascript
const a = { name: 'Asha', address: { city: 'Pune' } };
const b = a;
const c = { ...a };

b.name = 'Ravi';
c.name = 'Neha';
c.address.city = 'Mumbai';

console.log(a.name, a.address.city, c.name);
```

## The answer

<details>
<summary>Show the answer</summary>

```text
Ravi Mumbai Neha
```

</details>

## Step by step

1. `const b = a` copies the **reference**, not the object. `a` and `b` point to the same object.
2. `const c = { ...a }` makes a new object. This is a **shallow copy**: only the top level is new.
3. `c.address` still points to the same `address` object as `a.address`.
4. `b.name = 'Ravi'` changes the shared object, so `a.name` is now `'Ravi'`.
5. `c.name = 'Neha'` changes only `c`, because `name` is a top-level field of the new object.
6. `c.address.city = 'Mumbai'` changes the shared `address`. So `a.address.city` is `'Mumbai'` too.

## What it tests

Reference types and shallow vs deep copy. Objects behave like C# reference types: assigning copies the reference.

## Why people get it wrong

People think the spread operator makes a full copy. It copies only one level. Nested objects and arrays are still shared.

This matters in Angular. With `OnPush` and NgRx, you must create a new object at every level you change. To make a full deep copy, use `structuredClone(a)`.

## Remember this

- `b = a` shares one object. Changing `b` changes `a`.
- `{ ...a }` and `Object.assign({}, a)` are shallow. Nested objects stay shared.
- Use `structuredClone` for a deep copy.

## Puzzle 7: sort and map surprises

What does this print?

## The code

```javascript
console.log([10, 1, 2, 25].sort().join(','));
console.log([10, 1, 2, 25].sort((x, y) => x - y).join(','));
console.log(['1', '2', '3'].map(parseInt).join(','));
```

## The answer

<details>
<summary>Show the answer</summary>

```text
1,10,2,25
1,2,10,25
1,NaN,NaN
```

</details>

## Step by step

1. `sort()` with no compare function turns each item into a **string** and sorts the strings. `'10'` comes before `'2'` because `'1'` is less than `'2'`. Result: `1,10,2,25`.
2. With `(x, y) => x - y`, sort compares numbers. A negative result puts `x` first. Result: `1,2,10,25`.
3. `map` calls its callback with three arguments: the item, the index and the array. So `map(parseInt)` calls `parseInt('1', 0)`, `parseInt('2', 1)` and `parseInt('3', 2)`.
4. `parseInt`'s second argument is the **radix** (the number base). Radix `0` means "work it out", so `'1'` gives `1`.
5. Radix `1` is not valid, so it gives `NaN`.
6. In base `2`, only digits `0` and `1` exist, so `'3'` gives `NaN`.

## What it tests

Default sort order, and how `map` passes extra arguments to the callback.

## Why people get it wrong

People expect `sort()` to sort numbers, like `List<int>.Sort()` in C#. It sorts as text. Also, `sort` changes the original array and returns that same array.

People also forget that `map` passes the index. `parseInt` uses that index as the radix.

## Remember this

- Always pass a compare function to sort numbers: `sort((a, b) => a - b)`.
- `sort` changes the array itself. Use `toSorted` or `[...arr].sort()` for a new array.
- Write `map(s => parseInt(s, 10))` or `map(Number)`, not `map(parseInt)`.

## Puzzle 8: object key order and equality

What does this print?

## The code

```javascript
const obj = { b: 1, 2: 'two', a: 2, 1: 'one' };
console.log(Object.keys(obj).join(','));

console.log({} === {});
console.log([1] == 1);
console.log([1, 2] == '1,2');

const x = { id: 1 };
const y = x;
console.log(x === y);
```

## The answer

<details>
<summary>Show the answer</summary>

```text
1,2,b,a
false
true
true
true
```

</details>

## Step by step

1. Object keys that look like whole numbers come first, in number order: `1`, `2`.
2. Other string keys come next, in the order they were added: `b`, then `a`.
3. `{} === {}` is `false`. These are two different objects. `===` on objects compares references, not contents.
4. `[1] == 1`: `==` turns the array into a string, `'1'`, then into the number `1`. So it is `true`.
5. `[1, 2] == '1,2'`: the array becomes the string `'1,2'`. So it is `true`.
6. `x === y` is `true`. Both point to the same object.

## What it tests

Key order rules, and that objects are compared by reference.

## Why people get it wrong

People think key order is always insertion order. Number-like keys are the exception. People also expect `{} === {}` to compare contents. To compare contents, compare fields yourself or use a library helper.

This matters with Angular change detection and `distinctUntilChanged`. A new object with the same data still counts as a change.

## Remember this

- Number-like keys come first, in number order. Other keys keep insertion order.
- `===` on objects and arrays compares references.
- `==` turns arrays into strings. Use `===`.
