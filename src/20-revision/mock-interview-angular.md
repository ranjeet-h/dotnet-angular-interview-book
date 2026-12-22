# Mock interview: Angular

> Type: Guide · Checked on: 2026-12-22

A practice interview of about 60 minutes for an Angular developer with around 6 years of work.

## How to use this page

Answer out loud before you read the notes. Keep an editor open for the coding round. Give each answer a mark from 0 to 2: 0 for stuck, 1 for partly right, 2 for clear and complete.

## Round 1: core Angular (15 minutes)

### 1. How can two components talk to each other?

Parent to child uses inputs. Child to parent uses outputs. Unrelated components use a shared service. Read: [Component communication](../07-angular/component-communication.md).

### 2. Which lifecycle hooks do you use, and why?

Name `ngOnInit`, `ngOnChanges`, `ngAfterViewInit` and `ngOnDestroy`, with one real use for each. Read: [Lifecycle hooks](../07-angular/lifecycle-hooks.md).

### 3. How does dependency injection work in Angular?

Injectors form a tree. Where you provide a service decides how many copies exist. Read: [DI in Angular](../07-angular/dependency-injection-in-angular.md).

### 4. Standalone components or NgModules?

Standalone components list their own imports. NgModules group declarations. Say how you would move an old app step by step. Read: [Standalone and NgModules](../07-angular/standalone-components-vs-ngmodules.md).

## Round 2: change detection and state (10 minutes)

### 5. How does Angular know when to update the screen?

Explain Zone.js, `OnPush` and zoneless mode. With `OnPush`, a new input reference, a template event, the `async` pipe or a changed signal can trigger a check. Read: [Change detection](../07-angular/change-detection-zone-js-zoneless-onpush.md).

### 6. What are signals, and when do you still use RxJS?

A signal holds a current value. `computed` derives values and `effect` reacts to them. RxJS fits streams of events over time. Read: [Signals and RxJS](../07-angular/signals-vs-rxjs.md).

## Round 3: RxJS and HTTP (10 minutes)

### 7. Compare switchMap, mergeMap, concatMap and exhaustMap.

`switchMap` cancels the old inner stream. `mergeMap` runs them together. `concatMap` queues them. `exhaustMap` ignores new values while busy. Give a screen example for each. Read: [Flattening operators](../07-angular/rxjs-flattening-operators.md).

### 8. How do you avoid memory leaks from subscriptions?

Use the `async` pipe, `takeUntilDestroyed` or `toSignal`. Say which streams complete on their own. Read: [Unsubscribing](../07-angular/unsubscribing-and-memory-leaks.md).

### 9. What can an HTTP interceptor do?

It can add a token, log, show errors and retry. Order matters. Read: [HttpClient and interceptors](../07-angular/httpclient-and-interceptors.md).

## Round 4: machine coding (15 minutes)

### 10. Build a search box with a paginated table.

A good answer waits before calling the API, skips repeated terms and cancels old calls. It also shows loading, empty and error states. Read: [Search with debounce](../07-angular/machine-coding-search-with-debounce-paginated-table.md).

## Round 5: forms, speed, safety and JavaScript (10 minutes)

### 11. Template-driven or reactive forms?

Reactive forms keep the model in TypeScript and are easier to test. Read: [Forms](../07-angular/template-driven-vs-reactive-forms.md).

### 12. A page is slow to load. What do you check?

Bundle size, lazy routes, `@defer`, images and repeated API calls. Measure before and after. Read: [A slow Angular page](../14-troubleshooting/a-slow-angular-page-and-a-large-bundle.md).

### 13. How does Angular protect against XSS?

It treats template values as unsafe and cleans them. Calling the bypass methods turns that protection off. Read: [Security in Angular](../07-angular/security-in-angular.md).

### 14. Explain the event loop.

Run the current code, then all microtasks such as promise callbacks, then the next task such as a timer. Read: [Event loop](../08-web-basics/javascript-event-loop-promises-async-and-await.md).

### 15. What is a closure?

A function that keeps access to variables from the place where it was made. Read: [Scope and closures](../08-web-basics/javascript-scope-closures-this-hoisting.md).

## Score yourself

- 25 to 30: ready. Book interviews.
- 17 to 24: close. Revise every answer marked 0 or 1.
- Below 17: build the search screen again from memory, then retry.
