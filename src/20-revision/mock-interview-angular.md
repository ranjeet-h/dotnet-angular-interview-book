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

Explain Zone.js, `OnPush` and zoneless mode. With `OnPush`, a new input reference, a template event, the `async` pipe or a changed signal can trigger a check. Say that `OnPush` is the default from Angular 22. Read: [Change detection](../07-angular/change-detection-zone-js-zoneless-onpush.md).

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

## Likely follow-ups for rounds 1 to 5

Ask these straight after each answer.

| Q | Follow-up | A short good reply |
| --- | --- | --- |
| 1 | When is a shared service wrong? | For a simple parent and child. Inputs and outputs are clearer. |
| 2 | Why not start an API call in the constructor? | Inputs are not set yet, and tests are harder. |
| 3 | What if two components need separate copies? | Provide the service on each component. |
| 4 | Can you mix both styles? | Yes. Standalone parts can be imported into modules and back. |
| 5 | When would `markForCheck` help? | When `OnPush` misses a change made outside its triggers. |
| 6 | Can a signal replace a `Subject` for events? | No. A signal holds state, not a stream of events. |
| 7 | Which one for a form submit button? | `exhaustMap`, so double clicks are ignored. |
| 8 | Does `HttpClient` need unsubscribing? | It completes, but cancel if the component can leave first. |
| 9 | What order do interceptors run in? | The order you register them, and reversed for responses. |
| 11 | How do you add a cross-field check? | A validator on the form group. |
| 13 | Where can XSS still enter? | Bypass methods, direct DOM writes and server-rendered HTML. |

## Extra set: second sitting (about 40 minutes)

### 16. What is `ViewChild`, and when is it available?

It gets a reference to a child element, component or directive. It is ready in `ngAfterViewInit`, unless the query is static. Newer code can use the `viewChild()` signal function.

**Follow-up:** What happens if the child is inside `@if`?

### 17. What is content projection?

The parent passes markup into the child. The child places it with `ng-content`. Named slots use the `select` attribute.

**Follow-up:** How is it different from `ng-template` with an outlet?

### 18. Pure or impure pipe?

A pure pipe runs when its input value or reference changes. An impure pipe runs on every check, so it can be slow. Say why filtering a list in an impure pipe is a bad idea.

**Follow-up:** How else would you filter a large list?

### 19. What is the difference between `Subject` and `BehaviorSubject`?

A `Subject` gives only later values. A `BehaviorSubject` holds the current value and needs a starting one. A service often exposes it with `asObservable()`.

**Follow-up:** Why hide the subject itself?

### 20. How do you share one HTTP result between two screens?

Cache it in a service with `shareReplay`, or keep it in a signal. Say when the cache is cleared, such as after a save.

**Follow-up:** What does `refCount` change?

### 21. How would you structure a large Angular app?

By feature folders, with lazy routes, a small shared library and clear rules on what may import what. Avoid one huge shared module.

**Follow-up:** How do you stop features importing each other?

### 22. How do you handle a `401` error?

An interceptor catches it. It tries one token refresh, repeats the request and otherwise sends the user to login. Many calls must not start many refreshes.

**Follow-up:** How do you queue the waiting requests?

### 23. What do `track` and `trackBy` do?

They give each row an identity. Angular then moves or reuses DOM nodes instead of rebuilding the list.

**Follow-up:** Why is the index a poor key when rows move?

### 24. How do you test a component that calls a service?

Provide a fake service in `TestBed`, set inputs, call `detectChanges` and check the screen. For HTTP, use `HttpTestingController`.

**Follow-up:** How do you test a debounced search?

### 25. What is a resolver, and when do you avoid it?

It loads data before a route opens. Avoid it when the screen can show a loading state instead, because navigation feels stuck.

**Follow-up:** What happens if the resolver errors?

### 26. How do you move from AngularJS or an old version?

Upgrade one major version at a time with `ng update`, with tests after each. For AngularJS, run both side by side or move screen by screen.

**Follow-up:** What would you do first on a project with no tests?

### 27. What makes a form accessible?

Real labels, keyboard use, visible focus and error messages linked to their fields. Test with the keyboard only.

**Follow-up:** How do you announce an error to a screen reader?

## Coding check (15 minutes)

**Task A:** write a search that calls an API as the user types.

```ts
results = toSignal(
  this.term.valueChanges.pipe(
    debounceTime(300),
    distinctUntilChanged(),
    switchMap(q => this.api.search(q).pipe(catchError(() => of([])))),
  ),
  { initialValue: [] },
);
```

**Check:** is `catchError` inside `switchMap`? Are loading and empty states handled?

**Task B:** what prints, and why?

```ts
of(1, 2, 3).pipe(
  map(x => x * 2),
  filter(x => x > 2),
  take(1),
).subscribe(console.log);
```

It prints `4`. The value 2 is filtered out, and `take(1)` then completes.

**Task C:** turn a list with `*ngFor` and `*ngIf` into the new control flow. Check that `track` uses a stable id.

## What a strong candidate does

- Gives a definition, then a real case from their work.
- Says what they would not do, and why.
- Admits a gap and says how they would find out.
- Writes clean code and talks while coding.

## Score yourself

There are 54 marks in total over both sittings. Give 0, 1 or 2 per question.

- 44 to 54: ready. Book interviews.
- 31 to 43: close. Revise every answer marked 0 or 1.
- Below 31: build the search screen again from memory, then retry.
