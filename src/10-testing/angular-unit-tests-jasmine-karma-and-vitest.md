# Angular unit tests: Jasmine, Karma and Vitest

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A developer changes a price pipe. The page looks fine, so they merge the change. Two days later, the invoice screen shows "NaN" for free items. The same pipe was used there too.

A unit test for the pipe would have caught this in a few milliseconds. But interviewers also ask about the tools. Jasmine, Karma, Jest and Vitest sound alike, and many developers mix them up.

This matters more now. Karma is deprecated, and new Angular projects use Vitest. You should be able to explain both setups.

## The idea in plain words

Think of a school exam.

- The **question paper with the answer key** says what is right. This is the **test framework**. It gives you `describe`, `it` and `expect`.
- The **exam hall and the staff** make the exam happen. They seat the students, start the clock and collect the results. This is the **test runner**.
- The **room** where students sit is the **environment**. It is a real browser, or a pretend browser inside Node.js.

Now the names are clear:

- **Jasmine** is a test framework. You write tests with it.
- **Karma** is a test runner. It opens a real browser and runs the Jasmine tests there.
- **Vitest** is both. It is a framework and a runner in one tool, built on Vite.
- **Jest** is also both. It is an older, popular tool from the React world.

## How it works

Here is what happens when you run `ng test`.

1. The Angular CLI finds all files that end in `.spec.ts`.
2. It compiles your code and your tests.
3. The runner starts the environment. Karma starts a browser. Vitest starts Node.js with a pretend DOM.
4. The runner runs each `describe` block and each `it` inside it.
5. It prints which tests passed and which failed.
6. On your machine, it watches the files and runs again after each save.

```mermaid
flowchart TB
    NG[ng test] --> B[CLI compiles code and spec files]
    B -->|older projects| K[Karma]
    B -->|new projects, Angular 21 and later| V[Vitest]
    K --> CH[Real browser, such as Chrome]
    CH --> J[Jasmine runs the tests]
    V --> N[Node.js with jsdom, a pretend DOM]
    V -.optional.-> RB[Real browser mode]
```

The **DOM** is the tree of page elements in memory. **jsdom** is a JavaScript copy of it that runs in Node.js. It is fast because no browser opens. But it does not do real layout. So sizes, scrolling and CSS positions are not reliable there.

### The parts of a spec file

| Part | What it does |
| --- | --- |
| `describe` | Groups related tests |
| `it` | One test |
| `beforeEach` | Runs before every test in the group |
| `afterEach` | Runs after every test, for cleanup |
| `expect(...)` | Checks a result |
| `toBe` | Same value, or the same object in memory |
| `toEqual` | Same content, for objects and arrays |
| spy | A fake function that records its calls |

### What TestBed does

**TestBed** is Angular's testing tool. It builds a small Angular app for your test. It gives you dependency injection and can create components. It works the same way with Jasmine, Jest and Vitest.

You do not need TestBed for a plain function or a simple class. Create those with `new`. That test is faster and shorter.

## Code you would write at work

**A pipe test.** This file works in Jasmine and in Vitest without a change:

```typescript
// short-price.pipe.ts
import { Pipe, PipeTransform } from '@angular/core';

@Pipe({ name: 'shortPrice' }) // standalone by default from Angular 19
export class ShortPricePipe implements PipeTransform {
  transform(value: number | null | undefined): string {
    if (value == null) return '-';     // catches null and undefined, but not 0
    return value === 0 ? 'Free' : `₹${value.toFixed(2)}`;
  }
}

// short-price.pipe.spec.ts
describe('ShortPricePipe', () => {
  const pipe = new ShortPricePipe();   // no TestBed needed, it has no dependencies

  it('shows two decimals', () => {
    expect(pipe.transform(99.5)).toBe('₹99.50');
  });

  it('shows Free for zero', () => {
    expect(pipe.transform(0)).toBe('Free');
  });

  it('shows a dash when there is no price', () => {
    expect(pipe.transform(null)).toBe('-');
  });
});
```

**A service with a fake dependency, in Jasmine:**

```typescript
// cart.service.spec.ts (Jasmine)
describe('CartService', () => {
  it('logs when an item is added', () => {
    const logger = jasmine.createSpyObj<LoggerService>('LoggerService', ['info']);
    TestBed.configureTestingModule({
      providers: [{ provide: LoggerService, useValue: logger }], // the fake replaces the real one
    });
    const cart = TestBed.inject(CartService);

    cart.add({ id: 1, name: 'Pen' });

    expect(cart.count()).toBe(1);
    expect(logger.info).toHaveBeenCalledWith('Added Pen');
  });
});
```

**The same test in Vitest.** Only the way to make the fake changes:

```typescript
// cart.service.spec.ts (Vitest)
import { vi } from 'vitest';

describe('CartService', () => {
  it('logs when an item is added', () => {
    const logger = { info: vi.fn() }; // vi.fn() makes a fake function that records calls
    TestBed.configureTestingModule({
      providers: [{ provide: LoggerService, useValue: logger }],
    });
    const cart = TestBed.inject(CartService);

    cart.add({ id: 1, name: 'Pen' });

    expect(cart.count()).toBe(1);
    expect(logger.info).toHaveBeenCalledWith('Added Pen');
  });
});
```

**The runner setting in `angular.json`, for an Angular 21 or later project:**

```json
"test": {
  "builder": "@angular/build:unit-test"
}
```

Vitest is the default runner for this builder. Older projects use a Karma builder here, such as `@angular-devkit/build-angular:karma`.

**An Azure Pipelines step for an older Karma project:**

```yaml
- script: npm ci
  displayName: Install packages
- script: npx ng test --watch=false --browsers=ChromeHeadless --code-coverage
  displayName: Run Angular unit tests
```

`--watch=false` is important. Without it, the runner may wait for file changes, and the build hangs. For Vitest projects, check the coverage option in the CLI docs for your version.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | Jasmine with Karma. The `angular-mocks` library gives `module()`, `inject()` and `$httpBackend`. | "For AngularJS we used Karma, Jasmine and `angular-mocks`." |
| Angular 2 to 15 | The CLI creates projects with Jasmine and Karma. Some teams move to Jest with `jest-preset-angular`. | "The CLI gave us Jasmine and Karma by default." |
| Angular 16 to 20 | The Karma project was deprecated in 2023. The CLI still used it by default. The Angular team tried other runners. | "Karma still worked, but we planned to leave it." |
| Angular 21 and later | New projects use Vitest by default. Karma and Jasmine still work for older projects. New apps are also zoneless. | "New apps use Vitest. An update does not force old specs to move at once." |

.NET note: the server side has its own tools. See [Unit tests: xUnit, NUnit, MSTest](unit-tests-xunit-nunit-mstest.md).

## Interview questions

### Q1. What is the difference between Jasmine and Karma?

**Say this first:** Jasmine is the test framework. It gives me `describe`, `it`, `expect` and spies. Karma is the test runner. It opens a browser, loads the tests there and reports the results.

<details>
<summary>Deeper answer</summary>

They are separate tools. Karma can run other frameworks, such as Mocha. Jasmine can run in Node.js without Karma.

In an older Angular project, `karma.conf.js` lists the browsers and reporters. The spec files use Jasmine. Newer CLI versions hide the Karma config file. You can create one with `ng generate config karma`.

</details>

**Follow-ups:**
- Where does Vitest fit in? (it does both jobs)
- What is ChromeHeadless? (Chrome with no window, used on build servers)

**Avoid saying:** "Karma is used to write tests." You write tests with Jasmine.

### Q2. Why did Angular move from Karma to Vitest?

**Say this first:** Karma is deprecated, so it gets no new features. It also starts a real browser, which is slower. Vitest is modern, fast and actively developed, and it works well with the Vite-based tools that Angular uses.

<details>
<summary>Deeper answer</summary>

Reasons to name:

- The Karma team deprecated the project in 2023.
- Vitest runs in Node.js with jsdom by default, so it starts fast.
- It has clear error output, watch mode, mocking and coverage in one tool.
- It can still use a real browser when you need one.
- Its API is close to Jest, so many developers know it already.

</details>

**Follow-ups:**
- What do you lose with jsdom? (real layout and real browser behaviour)
- Is Jasmine deprecated too? (No. Karma is.)

**Avoid saying:** "Karma stops working in Angular 21." Existing projects can still use it.

### Q3. How would you move an old project from Jasmine and Karma to Vitest?

**Say this first:** First I update Angular and make sure that all tests pass. Then I change the test builder in `angular.json`. The CLI has a schematic that changes most Jasmine calls to Vitest calls. I fix the rest by hand.

<details>
<summary>Deeper answer</summary>

The usual changes:

| Jasmine | Vitest |
| --- | --- |
| `jasmine.createSpy()` | `vi.fn()` |
| `spyOn(obj, 'save').and.returnValue(1)` | `vi.spyOn(obj, 'save').mockReturnValue(1)` |
| `spyOn(obj, 'save')` | `vi.spyOn(obj, 'save').mockImplementation(() => {})` |
| `.toBeTrue()` | `.toBe(true)` |
| `jasmine.clock()` | `vi.useFakeTimers()` |
| `expectAsync(p).toBeRejected()` | `expect(p).rejects.toThrow()` for errors |

Look closely at the third row. A Jasmine spy **replaces** the method. It does not call the real one. A Vitest spy **calls** the real method unless you change it.

`fakeAsync` and `tick` need zone.js. The Angular guide says to use Vitest's own fake timers in place of them. Check the migration guide for your version.

Move in small steps. Do not mix this with other big changes in one pull request.

</details>

**Follow-ups:**
- What is a schematic? (a CLI script that changes your code)
- How do you check that no test was lost? (compare the test count before and after)

**Avoid saying:** "Just search and replace." The default spy behaviour is different.

### Q4. What is TestBed, and when do you not need it?

**Say this first:** TestBed builds a small Angular environment for a test. It gives me dependency injection and creates components. I do not need it for plain functions, simple pipes or classes with no Angular features.

<details>
<summary>Deeper answer</summary>

Main methods:

- `TestBed.configureTestingModule({ imports, providers })` sets up the test.
- `TestBed.inject(CartService)` returns a service.
- `TestBed.createComponent(OrderCard)` creates a component and returns a fixture.
- `TestBed.runInInjectionContext(() => ...)` runs code that calls `inject()`. It is useful for functional guards.

A class that calls `inject()` in a field cannot be created with `new` alone. It throws an error, because there is no injection context. Use TestBed there.

Angular resets TestBed between tests, so tests do not share services.

</details>

**Follow-ups:**
- What is a `ComponentFixture`?
- What was `TestBed.get`? (the older form, replaced by `TestBed.inject` in Angular 9)

**Avoid saying:** "Every Angular test needs TestBed." It makes simple tests slower.

### Q5. What is a spy? How do you use one?

**Say this first:** A spy is a fake function. It records how it was called, and it can return any value I choose. I use it to replace a dependency and to check that my code called it correctly.

<details>
<summary>Deeper answer</summary>

```typescript
// Jasmine
const api = jasmine.createSpyObj<OrderApi>('OrderApi', ['getOrders']);
api.getOrders.and.returnValue(of([{ id: 1 }]));

// Vitest
const api = { getOrders: vi.fn().mockReturnValue(of([{ id: 1 }])) };

// Both
expect(api.getOrders).toHaveBeenCalledTimes(1);
```

`of(...)` is an RxJS function. It makes an Observable that gives the value at once. So the test does not wait.

Check the result first. Check calls only when the call is the point of the test, such as "it sends an email once".

</details>

**Follow-ups:**
- What is the difference between a stub and a mock?
- How do you make the spy return an error? (`throwError(() => new Error('fail'))`)

**Avoid saying:** "A spy always calls the real method." In Jasmine it does not, unless you add `.and.callThrough()`.

### Q6. How do you test asynchronous code?

**Say this first:** For promises, I make the test `async` and use `await`. For timers, like a debounce, I use fake timers and move the clock by hand. In older zone-based projects, I used `fakeAsync` with `tick`.

<details>
<summary>Deeper answer</summary>

```typescript
// Vitest: test a 300 ms debounce without waiting
it('sends only the last search text', () => {
  vi.useFakeTimers();
  try {
    const typed = new Subject<string>();
    const sent: string[] = [];
    typed.pipe(debounceTime(300)).subscribe(text => sent.push(text));

    typed.next('pe');
    vi.advanceTimersByTime(299);
    typed.next('pen');            // starts the 300 ms wait again
    vi.advanceTimersByTime(300);

    expect(sent).toEqual(['pen']);
  } finally {
    vi.useRealTimers();           // do not leak the fake clock into other tests
  }
});
```

The options in short:

| Tool | Use it for | Needs zone.js |
| --- | --- | --- |
| `async` and `await` | Promises and `fixture.whenStable()` | No |
| `vi.useFakeTimers()` or `jasmine.clock()` | Timers and debounce | No |
| `fakeAsync` and `tick` | Timers in zone-based projects | Yes |
| `waitForAsync` | Async work in zone-based projects | Yes |

</details>

**Follow-ups:**
- What is the difference between `tick()` and `flush()`? (`tick` moves the clock by a given time; `flush` runs all waiting timers)
- What happens if you forget `await`? (the test can pass before the check runs)

**Avoid saying:** "I add a `setTimeout` in the test." That makes it slow and flaky.

### Q7. What is the difference between toBe and toEqual?

**Say this first:** `toBe` checks for the same value or the same object in memory. `toEqual` compares the content. I use `toBe` for numbers and strings, and `toEqual` for objects and arrays.

<details>
<summary>Deeper answer</summary>

```typescript
expect({ id: 1 }).toEqual({ id: 1 }); // passes: same content
expect({ id: 1 }).toBe({ id: 1 });    // fails: two different objects
expect(2 + 3).toBe(5);                // passes: simple values
```

`toBe` is useful for objects when you want to prove that it is the same instance. One example is a cache test.

</details>

**Follow-ups:**
- How do you check only some fields of an object? (`jasmine.objectContaining` or `expect.objectContaining`)
- How do you compare decimal numbers? (`toBeCloseTo`)

**Avoid saying:** "They are the same." This is a common warm-up question.

### Q8. What do you unit test in an Angular app, and what do you skip?

**Say this first:** I test logic: pipes, services, validators, guards and component behaviour that the user can see. I skip things that Angular already tests, and styling. For full user journeys, I use a few end-to-end tests.

<details>
<summary>Deeper answer</summary>

Good targets:

- A pipe or a validator with edge cases.
- A service that builds requests or keeps state.
- A component that shows an error, disables a button or sends an output.
- A guard that sends a guest to the login page.

Weak targets:

- "Should create" as the only test. It proves very little.
- Private methods. Test them through the public ones.
- Exact HTML or CSS class names that change often.

</details>

**Follow-ups:**
- What coverage number do you aim for?
- How do you test a component's template?

**Avoid saying:** "I keep the tests that the CLI created." Those only check that the component can be created.

## Mistakes in real projects

1. **Leaving `fdescribe` or `fit` in the code.** Jasmine then runs only those tests. The build is green, but most tests did not run. Fix: add a lint rule, and check the test count.
2. **Running in watch mode on the build server.** The pipeline hangs. Fix: use `--watch=false`.
3. **Forgetting to restore spies and timers.** One test changes the result of another. Fix: clean up in `afterEach`. Vitest has `vi.restoreAllMocks()` and `vi.useRealTimers()`.
4. **An `expect` inside a `subscribe` that never runs.** The test passes with no check. Fix: save the value and check it outside, or use `await firstValueFrom(...)`.
5. **Trusting jsdom for layout.** An element's size is often 0 there. Fix: use browser mode or an end-to-end test for layout.

## Compare with

| | Jasmine + Karma | Jest | Vitest |
| --- | --- | --- | --- |
| Framework and runner | Two tools | One tool | One tool |
| Runs in | Real browser | Node.js with jsdom | Node.js with a pretend DOM, or a real browser |
| Fake function | `jasmine.createSpy()` | `jest.fn()` | `vi.fn()` |
| A spy calls the real method by default | No | Yes | Yes |
| Status in Angular | Older default, Karma is deprecated | Used by many teams through community tools | Default for new projects from Angular 21 |

For the next step, see [Testing Angular components, services and HTTP calls](testing-angular-components-services-and-http-calls.md).

## Where I used this

- Which runner does your current Angular or AngularJS project use? Who set it up?
- Name one bug that a unit test caught, or should have caught.
- How long do your frontend tests take in Azure DevOps? What did you do to make them faster?
- If you had to move your project to Vitest, what would you do first?

## Remember this

- Jasmine = write tests. Karma = run them in a browser. Vitest = both jobs.
- Karma is deprecated. New Angular projects use Vitest from version 21.
- TestBed works with all of them. Skip it for plain classes.
- A Jasmine spy replaces the method. A Vitest spy calls the real one unless you change it.
- Use fake timers for debounce, never a real wait.
