# JavaScript: event loop, promises, async and await

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A user clicks "Export" on a report. The page freezes for eight seconds. The spinner does not even spin. The code sorts 200,000 rows on the main thread, and nothing else can run.

On another screen, a developer calls three APIs one after another with `await`. Each takes one second, so the page takes three seconds. The calls did not depend on each other. They could have finished in one second.

A third developer asks: "I wrote `setTimeout(fn, 0)`. Why did my promise code run first?"

All three need one picture in your head: how JavaScript runs many things with only **one thread**. That picture is the **event loop**.

## The idea in plain words

Think of a bank with one cashier and a token machine.

- The **cashier** is the JavaScript thread. The cashier serves one person at a time and never serves two at once.
- The person at the counter now is the **call stack**: the code running right now.
- Some work goes to the back office, like checking a cheque. The cashier does not wait. That is a **Web API**: timers, HTTP calls and clicks that the browser handles outside JavaScript.
- When the back office finishes, the person gets a normal token and waits in the **task queue** (also called the **macrotask queue**).
- Some people have a priority slip. They are served right after the current person, before any normal token. That is the **microtask queue**. Promise callbacks go here.
- The **event loop** is the rule the cashier follows: finish the current person, then serve every priority slip, then call the next normal token.

**The event loop** is how a single JavaScript thread runs your code, then microtasks, then the next task, again and again.

## How it works

1. JavaScript runs your synchronous code on the **call stack** until the stack is empty.
2. When code calls `setTimeout`, `fetch` or `addEventListener`, the browser takes over the waiting. JavaScript moves on at once.
3. When a timer ends or a click happens, the browser puts its callback in the **task queue**.
4. When a promise settles, its `.then` callback goes to the **microtask queue**. Code after an `await` also goes there.
5. After the call stack is empty, the event loop runs **all** microtasks, including new ones added on the way.
6. Then the browser may **render**: it updates the screen.
7. Then the event loop takes **one** task from the task queue, and goes back to step 1.

```mermaid
flowchart TD
    S[Run sync code on the call stack] --> E{Stack empty?}
    E -->|No| S
    E -->|Yes| M[Run ALL microtasks: promise then, await, queueMicrotask]
    M --> R[Browser may update the screen]
    R --> T[Take ONE task: timer, click, message]
    T --> S
```

| Goes to the microtask queue | Goes to the task (macrotask) queue |
| --- | --- |
| `promise.then`, `.catch`, `.finally` | `setTimeout`, `setInterval` |
| Code after `await` | User events like `click` and `keyup` |
| `queueMicrotask(fn)` | Messages from `postMessage` and Web Workers |
| `MutationObserver` callbacks | Network events, like a `fetch` response arriving |

### Promises

A **promise** is an object for a value that will come later. It has three states:

1. **Pending**: the work is still running.
2. **Fulfilled**: it finished with a value. `.then` runs.
3. **Rejected**: it failed with an error. `.catch` runs.

Once a promise is fulfilled or rejected, it is **settled**. A settled promise never changes again.

### async and await

1. A function marked `async` always returns a promise.
2. `await` pauses only that function until the promise settles. The thread is free to do other work.
3. When the promise settles, the rest of the function continues as a microtask.
4. If the promise rejects, `await` throws. You catch it with `try`/`catch`, like normal code.

`async`/`await` is a nicer way to write `.then` chains. Under the hood it still uses promises.

## Code you would write at work

The order puzzle every interviewer asks. We ran it in Node 22:

```javascript
console.log('1 sync start');
setTimeout(() => console.log('2 timeout'), 0);        // task queue
Promise.resolve().then(() => console.log('3 promise')); // microtask queue
queueMicrotask(() => console.log('4 microtask'));       // microtask queue
console.log('5 sync end');

// Output: 1 sync start, 5 sync end, 3 promise, 4 microtask, 2 timeout
```

Sequential `await` when calls depend on each other. Parallel `Promise.all` when they do not:

```javascript
// Each call needs the result of the one before, so they must wait
const customer = await getCustomer(id);
const orders = await getOrders(customer.accountNo);

// These do not depend on each other: start all, then wait once
const [profile, invoices, tickets] = await Promise.all([
  getProfile(id),
  getInvoices(id),
  getTickets(id),
]); // takes as long as the slowest call, not the sum
```

Error handling with `fetch`. Note that `fetch` does not reject on a 404 or 500:

```javascript
async function loadOrder(id) {
  try {
    const response = await fetch(`/api/orders/${id}`);
    if (!response.ok) {                                // fetch only rejects on network failure
      throw new Error(`HTTP ${response.status}`);
    }
    return await response.json();
  } catch (err) {
    console.error('Could not load order', err);        // network error or our thrown error
    throw err;                                          // let the caller decide what to show
  }
}
```

In Angular, `HttpClient` returns an observable. You can turn it into a promise with `firstValueFrom` when a promise is easier:

```typescript
// Angular 17+ with RxJS 7
private http = inject(HttpClient);

async save(order: Order) {
  // firstValueFrom subscribes, takes the first value, and completes
  const saved = await firstValueFrom(this.http.post<Order>('/api/orders', order));
  this.router.navigate(['/orders', saved.id]);
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ES5 and jQuery (MVC 5, WebForms) | Callbacks, often nested ("callback hell"). jQuery `$.ajax` returns a jqXHR with `.done`, `.fail` and `.always`. jQuery 3 Deferreds follow the Promises/A+ rules. | "Our old pages used jQuery callbacks. In newer code I use promises or async/await." |
| ES2015 (ES6) | Native `Promise`, `Promise.all` and `Promise.race`. | "Promises gave us chaining and one place to catch errors." |
| ES2017 | `async` and `await`. | "async/await reads like synchronous code but does not block the thread." |
| ES2018 to ES2022 | `.finally` (2018). `Promise.allSettled` (2020). `Promise.any` (2021). Top-level `await` in modules (2022). | "For a dashboard where some widgets may fail, I use `allSettled`." |
| AngularJS 1.x | `$http` and `$q` return promises. Changes from `$timeout` and `$http` update the view through the digest cycle. Native `setTimeout` did not, so you needed `$scope.$apply()`. | "In AngularJS, use `$timeout` not `setTimeout`, or the view does not update." |
| Angular 2 and later | `HttpClient` returns observables. **zone.js** patches async browser APIs, so Angular knows when to run change detection. Angular can also run **zoneless**, where signals and events tell Angular what changed. From Angular 21, new apps are zoneless by default. | "With zone.js, Angular runs change detection after each async task. In zoneless apps, signals drive the updates." |

See also [change detection, zone.js and zoneless](../07-angular/change-detection-zone-js-zoneless-onpush.md) and [async and await in C#](../01-csharp/async-and-await-task-valuetask-task-vs-thread.md).

## Interview questions

### Q1. JavaScript is single-threaded. How does it do things at the same time?

**Say this first:** JavaScript runs your code on one thread, but the browser does the waiting for it. Timers, HTTP calls and clicks are handled by browser APIs outside JavaScript. When they finish, their callbacks wait in a queue, and the event loop runs them one at a time when the call stack is empty.

<details>
<summary>Deeper answer</summary>

So JavaScript is **concurrent**, not **parallel**. Many things are in progress, but only one piece of your code runs at any moment.

This is why a long loop freezes the page. While it runs, the event loop cannot take clicks, run timers or update the screen.

For real parallel work, use a **Web Worker**. It runs JavaScript on another thread and talks to the page with messages. The Angular CLI can generate one with `ng generate web-worker`.

</details>

**Follow-ups:**
- How would you stop a heavy sort from freezing the page? (Do it on the server, use a Web Worker, or split it into chunks.)
- Is Node.js single-threaded too? (Your JavaScript runs on one thread. Node uses a thread pool inside for some work, like file access.)

**Avoid saying:** "JavaScript is multi-threaded because of async." async does not add threads.

### Q2. What is the difference between the microtask queue and the task queue?

**Say this first:** Microtasks are promise callbacks, code after `await`, and `queueMicrotask`. Tasks are timers, user events and messages. After each task, the event loop runs every microtask before the next task. So a resolved promise always runs before a `setTimeout(fn, 0)`.

<details>
<summary>Deeper answer</summary>

The order is: current sync code, then **all** microtasks, then maybe a screen update, then **one** task.

If a microtask keeps adding new microtasks, the queue never empties. The page never renders and never handles a click. This is called **starving** the event loop.

`setTimeout(fn, 0)` does not mean "run now". It means "run in a later task, after at least 0 ms". Browsers also add a minimum delay of about 4 ms for deeply nested timers.

</details>

**Follow-ups:**
- What does this print: log 1, setTimeout 2, promise then 3, log 4? (1, 4, 3, 2.)
- Where does the browser update the screen in this cycle? (Between tasks, after microtasks.)

**Avoid saying:** "`setTimeout(fn, 0)` runs immediately." It waits for the stack and all microtasks.

### Q3. What does this code print?

```javascript
async function load() {
  console.log('B');
  await null;
  console.log('D');
}
console.log('A');
load();
console.log('C');
setTimeout(() => console.log('F'), 0);
Promise.resolve().then(() => console.log('E'));
```

**Say this first:** It prints A, B, C, D, E, F. An async function runs synchronously until its first `await`. The rest, D, becomes a microtask. E is the next microtask, and F is a timer task, so it comes last.

<details>
<summary>Deeper answer</summary>

Step by step (checked in Node 22):

1. `A` prints.
2. `load()` starts and prints `B` at once. There is no wait before the first `await`.
3. `await null` pauses `load`. The rest of `load` goes to the microtask queue.
4. `C` prints. The timer for `F` goes to the task queue. The `then` for `E` goes to the microtask queue, after D.
5. The stack is empty. Microtasks run in order: `D`, then `E`.
6. The next task runs: `F`.

</details>

**Follow-ups:**
- What if `load()` had no `await`? (B and D both print before C.)
- Does `await` block the thread? (No. It pauses only that function.)

**Avoid saying:** "B prints after C because load is async." Code before the first `await` runs at once.

### Q4. What are the states of a promise?

**Say this first:** Pending, fulfilled and rejected. A promise starts pending. It becomes fulfilled with a value or rejected with an error. Once settled, it never changes again.

<details>
<summary>Deeper answer</summary>

```javascript
const p = new Promise((resolve, reject) => {
  resolve(1);
  resolve(2);              // ignored: already settled
  reject(new Error('x'));  // ignored too
});
p.then(v => console.log(v)); // 1
```

Each `.then` returns a **new** promise. That is why you can chain them. If a `.then` callback throws, the next `.catch` gets the error. `.finally` runs on both success and failure, and it does not change the value.

</details>

**Follow-ups:**
- What happens if a promise rejects and nobody catches it? (The browser logs "Uncaught (in promise)". In recent Node versions, the process exits by default.)
- What is the difference between `.catch` at the end and a second argument to `.then`?

**Avoid saying:** "A promise can be resolved many times." Only the first settle counts.

### Q5. What is the difference between `Promise.all`, `allSettled`, `race` and `any`?

**Say this first:** `all` waits for every promise and fails fast if one fails. `allSettled` waits for every promise and never fails; it tells you each result. `race` settles with the first promise to settle, success or failure. `any` gives the first success and fails only if all fail.

<details>
<summary>Deeper answer</summary>

| Method | Settles when | Fails when | Typical use |
| --- | --- | --- | --- |
| `Promise.all` | All succeed | Any one fails (at once) | Load data a page cannot show without |
| `Promise.allSettled` | All finish | Never | Dashboard widgets that can fail one by one |
| `Promise.race` | The first one settles | If the first to settle fails | A timeout around a slow call |
| `Promise.any` | The first one succeeds | All fail, with an `AggregateError` | Try two mirror servers, use the fastest |

`Promise.all` does not cancel the other calls when one fails. They keep running; their results are ignored.

</details>

**Follow-ups:**
- How would you add a timeout to `fetch`? (`Promise.race` with a timer, or better, `AbortController` with `AbortSignal.timeout(ms)`.)
- What is the RxJS version of `Promise.all`? (`forkJoin`.)

**Avoid saying:** "`Promise.all` runs promises in parallel." Promises start when created. `all` only waits for them.

### Q6. How do you run API calls in parallel with async/await?

**Say this first:** Start all the calls first, then await them together with `Promise.all`. If you write `await` before each call, they run one after another, and the time adds up.

<details>
<summary>Deeper answer</summary>

```javascript
// Slow: about 600 ms if each call takes 300 ms
const a = await getA();
const b = await getB();

// Fast: about 300 ms. Both calls start before we wait
const [a2, b2] = await Promise.all([getA(), getB()]);
```

We timed both in Node 22 with fake 300 ms calls: 600 ms and 300 ms.

Be careful with `forEach`. `array.forEach(async x => await save(x))` does not wait for anything. Use `for...of` with `await` for one at a time, or `Promise.all(array.map(save))` for all at once.

</details>

**Follow-ups:**
- What if you have 500 calls? (Limit how many run at once, for example in batches of 5.)
- Why does `await` inside `forEach` not work? (`forEach` ignores the promises the callback returns.)

**Avoid saying:** "async/await always makes code faster." Serial awaits can make it slower.

### Q7. How do you handle errors with async/await?

**Say this first:** Wrap the awaits in `try`/`catch`. A rejected promise makes `await` throw, so the `catch` block gets the error. Also check `response.ok` with `fetch`, because `fetch` does not reject on 404 or 500.

<details>
<summary>Deeper answer</summary>

- Use `finally` to hide a spinner on both success and failure.
- Do not catch and ignore errors. At least log them, and show the user a message.
- In Angular, a global `ErrorHandler` catches uncaught errors. An HTTP interceptor can handle API errors in one place.
- With `Promise.all`, one `catch` sees only the first failure. Use `allSettled` if you need every error.

</details>

**Follow-ups:**
- Where do you handle HTTP errors in Angular? (An interceptor for common cases, like 401. The component for screen-specific messages.)

**Avoid saying:** "`fetch` throws on a 500 error." It resolves; you must check `response.ok` or `response.status`.

### Q8. What is the difference between a promise and an observable?

**Say this first:** A promise gives one value, starts at once, and cannot be cancelled. An observable can give many values over time, starts only when you subscribe, and can be cancelled by unsubscribing. Angular's `HttpClient` returns observables.

<details>
<summary>Deeper answer</summary>

| | Promise | Observable (RxJS) |
| --- | --- | --- |
| Values | One | Zero, one or many |
| Starts | When created (eager) | When subscribed (lazy) |
| Cancel | No (use `AbortController` with `fetch`) | Yes, unsubscribe |
| Operators | `then`, `catch`, `finally` | `map`, `filter`, `switchMap`, `retry`, many more |

Turn one into the other with `from(promise)` and `firstValueFrom(observable)`. For more on cancelling HTTP calls, see [switchMap vs mergeMap vs concatMap vs exhaustMap](../07-angular/rxjs-flattening-operators.md).

</details>

**Follow-ups:**
- When would you still use a promise in Angular? (A one-time call in an async method, or a library that returns promises.)

**Avoid saying:** "Observables are just promises with more features." Lazy start and cancel make them behave differently.

### Q9. How is JavaScript async different from C# async?

**Say this first:** Both use `async` and `await` with an object for a future result: `Promise` in JavaScript, `Task` in C#. But JavaScript has one thread, so the code after `await` always runs on that same thread. In C#, it may run on a thread pool thread, and CPU work can run in parallel with `Task.Run`.

<details>
<summary>Deeper answer</summary>

- JavaScript has no `Task.Run`. Heavy CPU work needs a Web Worker.
- JavaScript has no deadlock from `.Result` or `.Wait()`, because you cannot block on a promise.
- A C# `Task` can be cancelled with a `CancellationToken`. A JavaScript `fetch` can be cancelled with an `AbortController`.
- In both, `async void` (C#) and an un-awaited promise (JavaScript) hide errors.

</details>

**Follow-ups:**
- What is `ConfigureAwait(false)` in C#, and why is there nothing like it in JavaScript?

**Avoid saying:** "They are exactly the same." Threads behave very differently.

## Mistakes in real projects

1. **Heavy work on the main thread.** Sorting or parsing big data freezes the page. Fix: do it on the server, in a Web Worker, or in small chunks.
2. **Serial awaits for independent calls.** The page loads in the sum of all call times. Fix: `Promise.all`, or `forkJoin` in Angular.
3. **`await` inside `forEach`.** The code moves on before the saves finish. Fix: `for...of` with `await`, or `Promise.all(items.map(...))`.
4. **Not checking `response.ok` with `fetch`.** A 500 error page is parsed as JSON and crashes later. Fix: check `ok` and throw.
5. **Missing `catch`.** Errors vanish, or Node exits. Fix: catch at the right level and log, or use a global handler.

## Compare with

| | JavaScript `Promise` | C# `Task` |
| --- | --- | --- |
| Threads | One thread; the event loop runs callbacks | Thread pool; may resume on another thread |
| Blocking wait | Not possible | `.Result` and `.Wait()`, which can deadlock |
| Cancel | `AbortController` (for `fetch`) | `CancellationToken` |
| Wait for all | `Promise.all` | `Task.WhenAll` |
| First to finish | `Promise.race` | `Task.WhenAny` |
| CPU work in parallel | Web Worker | `Task.Run`, `Parallel.For` |

## Where I used this

- Did a screen in your app freeze? What was running on the main thread, and how did you fix it?
- Did you speed up a page by running API calls in parallel? Which calls, and how much time did you save?
- Did you move old jQuery callback code to promises or async/await?
- Did you ever use `$scope.$apply()` in AngularJS, or see change detection not run in Angular?

## Remember this

- One thread. Order: sync code, then all microtasks, then render, then one task.
- Promise `then` and code after `await` are microtasks. `setTimeout` and clicks are tasks.
- An async function runs synchronously until its first `await`.
- Independent calls: `Promise.all`. Some may fail: `allSettled`.
- `fetch` does not reject on 404 or 500. Check `response.ok`.
