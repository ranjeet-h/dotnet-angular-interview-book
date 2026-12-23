# Angular output questions 2: signals, outputs, async pipe, router and content

> Type: C · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

This page has eight more "what happens" puzzles. They cover signals, `output()`, the `async` pipe, the router and content projection. These are the places where real bugs hide. Try each puzzle first, then open the answer.

The code uses Angular 17 and later syntax. Components are standalone by default from Angular 19. On Angular 17 or 18, add `standalone: true` to each `@Component`. Where older code behaves the same, the step-by-step part says so. See [Signals](signals.md), [Pipes](pipes.md) and [Routing and lazy loading](routing-and-lazy-loading.md) for the full topics.

## Puzzle 1: when does `computed` run?

What does the console print?

## The code

```typescript
import { signal, computed } from '@angular/core';

const count = signal(1);
const double = computed(() => {
  console.log('compute');
  return count() * 2;
});

console.log('start');
count.set(2);
count.set(3);
console.log(double());
console.log(double());
count.set(3);           // the same value again
console.log(double());
```

## The answer

<details>
<summary>Show the answer</summary>

```text
start
compute
6
6
6
```

</details>

## Step by step

1. Creating a `computed` does not run its function. A computed signal is **lazy**: it runs only when someone reads it.
2. `start` prints. Then `count` changes to `2` and then `3`. Nobody has read `double` yet, so nothing runs.
3. The first `double()` read runs the function. It prints `compute` and returns `6`.
4. The second read finds that `count` did not change. It returns the saved value `6` without running again. This saving is called **memoization**.
5. `count.set(3)` sets the same value. Signals compare with `Object.is` by default. The value is equal, so the signal does not notify anyone.
6. The last read still uses the saved value. It prints `6`, with no `compute` line.

## What it tests

It tests that `computed` is lazy and cached. It also tests that setting an equal value does nothing.

## Why people get it wrong

People think `computed` runs every time a dependency changes, like an event handler. It does not. It only marks itself as stale, and runs again on the next read.

## Remember this

- `computed` runs on first read, then only when a dependency changed.
- Reading it many times is cheap.
- `set` with an equal value does not notify.

## Puzzle 2: `push` into a signal's array

The template shows `{{ count() }}`. At load it shows `3`. The user clicks **Add wrong**, then **Add right**. What does each click log? What does the screen show after each one?

## The code

```typescript
@Component({
  selector: 'app-list',
  template: `<p>{{ count() }}</p>
    <button (click)="addWrong()">Add wrong</button>
    <button (click)="addRight()">Add right</button>`,
})
export class ListComponent {
  items = signal([1, 2, 3]);
  count = computed(() => this.items().length);

  addWrong() {
    this.items().push(4);                       // changes the array in place
    console.log(this.items().length, this.count());
  }

  addRight() {
    this.items.update(list => [...list, 5]);    // gives the signal a new array
    console.log(this.items().length, this.count());
  }
}
```

## The answer

<details>
<summary>Show the answer</summary>

- **Add wrong** logs `4 3`. The screen still shows `3`.
- **Add right** logs `5 5`. The screen shows `5`.

</details>

## Step by step

1. `this.items()` returns the array. `push(4)` changes that same array. The array now has 4 items.
2. But the signal was never told. It holds the same reference, so it does not notify `count`.
3. `count()` returns its cached value, `3`. So the log is `4 3`, and the screen shows `3`.
4. `update(list => [...list, 5])` creates a new array `[1, 2, 3, 4, 5]`. The signal sees a new reference and notifies `count`.
5. `count()` runs again and returns `5`. The log is `5 5`, and the screen shows `5`.

## What it tests

It tests that signals track changes by reference. Changing an object or array in place is invisible to them.

## Why people get it wrong

People used `mutate` in Angular 16, which allowed in-place changes. Angular 17 removed `mutate`. Now you must give the signal a new value with `set` or `update`.

## Remember this

- Never change a signal's array or object in place.
- Use `update` with spread, `map` or `filter` to make a new value.
- The same rule applies to OnPush inputs and pure pipes.

## Puzzle 3: effect and three quick changes

What prints when the component loads? What prints after one click on **Add three**?

## The code

```typescript
@Component({
  selector: 'app-counter',
  template: `<button (click)="addThree()">Add three</button>`,
})
export class CounterComponent {
  count = signal(0);

  constructor() {
    effect(() => console.log('effect sees', this.count()));
  }

  addThree() {
    this.count.set(1);
    this.count.set(2);
    this.count.set(3);
    console.log('handler done');
  }
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
effect sees 0
handler done
effect sees 3
```

The first line prints at load. The last two print after the click.

</details>

## Step by step

1. An `effect` always runs at least once. Angular schedules that first run. It prints `effect sees 0`.
2. On the click, the handler sets the signal three times. Each `set` only marks the effect as dirty. The effect does not run in the middle of your code.
3. The handler finishes and prints `handler done`.
4. Later, Angular runs dirty effects once. The effect reads the latest value and prints `effect sees 3`.
5. Values `1` and `2` are never seen. Effects are for syncing to the latest state, not for logging every change.

## What it tests

It tests that effects are **asynchronous** and **batched**. Many quick changes cause one effect run.

## Why people get it wrong

People expect three effect runs, one per `set`, like an RxJS subscription. If you need every value, use an observable or an event, not an effect.

## Remember this

- An effect runs once at start, then after changes, later, not inside your code.
- Many `set` calls in a row give one effect run with the last value.
- Do not use an effect to count or record every change.

## Puzzle 4: is `emit` synchronous?

The child emits an event. The parent listens with `(saved)="onSaved($event)"`. What is the order of the three log lines?

## The code

```typescript
@Component({ selector: 'app-editor', template: `<button (click)="save()">Save</button>` })
export class EditorComponent {
  saved = output<string>();          // Angular 17.3+; older code uses @Output() + EventEmitter

  save() {
    console.log('child: before emit');
    this.saved.emit('Order 42');
    console.log('child: after emit');
  }
}

// In the parent:
// template: <app-editor (saved)="onSaved($event)" />
onSaved(name: string) {
  console.log('parent got', name);
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
child: before emit
parent got Order 42
child: after emit
```

</details>

## Step by step

1. The child prints `child: before emit`.
2. `emit` calls every listener straight away, in the same call stack. So the parent's `onSaved` runs now and prints `parent got Order 42`.
3. When the parent's handler returns, `emit` returns too. The child prints `child: after emit`.
4. The same is true for `@Output() saved = new EventEmitter<string>()`. Only `new EventEmitter(true)` makes it asynchronous, and few projects use that.

## What it tests

It tests that component outputs are **synchronous** by default. The parent's code runs inside the child's `emit` call.

## Why people get it wrong

People think events go through a queue, like browser events or HTTP results. They do not. But errors are different. If the parent's handler throws, Angular catches the error and sends it to the `ErrorHandler`. The child's `save` method carries on, and `child: after emit` still prints.

## Remember this

- `emit` runs the parent's handler right away.
- Code after `emit` runs after the parent's handler finishes.
- A `try/catch` around `emit` does not catch errors from a template handler. Angular catches them first.
- This is the same for `output()` and `EventEmitter`.

## Puzzle 5: two `async` pipes on one HTTP call

How many requests go to `/api/users/1` when this component loads?

## The code

```typescript
@Component({
  selector: 'app-profile',
  imports: [AsyncPipe],
  template: `
    <h2>{{ (user$ | async)?.name }}</h2>
    <p>{{ (user$ | async)?.email }}</p>`,
})
export class ProfileComponent {
  private http = inject(HttpClient);
  user$ = this.http.get<User>('/api/users/1');
}
```

## The answer

<details>
<summary>Show the answer</summary>

Two requests. The Network tab shows two `GET /api/users/1` calls.

</details>

## Step by step

1. `http.get` returns a **cold** observable. Cold means nothing happens until someone subscribes. Each subscription starts its own request.
2. Each `async` pipe subscribes on its own. There are two pipes, so there are two subscriptions.
3. So the browser sends two identical requests.
4. Fix 1: subscribe once. Use `@if (user$ | async; as user)` and read `user.name` and `user.email` inside. In Angular 18.1 and later, `@let user = user$ | async;` also works.
5. Fix 2: turn it into a signal with `user = toSignal(this.http.get<User>('/api/users/1'))`, then read `user()?.name`.
6. Fix 3: share it with `shareReplay({ bufferSize: 1, refCount: true })` when many places need the same result.

## What it tests

It tests cold observables. `HttpClient` makes a new request for every subscriber.

## Why people get it wrong

People think the observable "holds" the response, like a promise does. A promise runs once and shares its result. A cold observable runs again for each subscriber.

## Remember this

- One `async` pipe = one subscription = one HTTP call.
- Subscribe once with `@if ... as`, `@let`, or `toSignal`.
- Use `shareReplay` when a service shares one result with many components.

## Puzzle 6: the `async` pipe and the number 0

The API says the user has 0 unread messages. What does the page show?

## The code

```typescript
@Component({
  selector: 'app-inbox',
  imports: [AsyncPipe],
  template: `
    @if (unread$ | async; as unread) {
      <p>You have {{ unread }} new messages</p>
    }`,
})
export class InboxComponent {
  unread$ = inject(InboxService).unreadCount();   // emits 0
}
```

## The answer

<details>
<summary>Show the answer</summary>

The page shows nothing. The `<p>` is not rendered.

</details>

## Step by step

1. The observable emits `0`. The `async` pipe returns `0`.
2. `@if` checks whether the value is truthy. In JavaScript, `0` is falsy, like `''`, `null`, `undefined` and `false`.
3. So `@if` hides the block. The same happens with `*ngIf="unread$ | async as unread"` in older code.
4. Fix: use `@let unread = unread$ | async;` (Angular 18.1+), then `@if (unread !== null) { ... }`.
5. Another fix: let the service emit an object, like `{ count: 0 }`. An object is always truthy.

## What it tests

It tests JavaScript truthiness inside Angular templates. The `as` syntax is a common trap for numbers and empty strings.

## Why people get it wrong

People think `as` only names the value. It also uses the value as the condition. A valid `0` or `''` makes the block disappear.

## Remember this

- `@if (x$ | async; as x)` hides the block for `0`, `''` and `false`.
- Check for `null` instead when 0 is a real value.
- Wrapping the value in an object also avoids the trap.

## Puzzle 7: the same route with a new id

The user is on `/users/1`. They click a link to `/users/2`. What does the console print? What does the page show?

## The code

```typescript
// Route: { path: 'users/:id', component: UserDetailComponent }
@Component({
  selector: 'app-user-detail',
  imports: [RouterLink],
  template: `<h2>User {{ id }}</h2>
             <a routerLink="/users/2">Next user</a>`,
})
export class UserDetailComponent implements OnInit {
  private route = inject(ActivatedRoute);
  id = '';

  ngOnInit() {
    this.id = this.route.snapshot.paramMap.get('id') ?? '';
    console.log('init', this.id);
  }
}
```

## The answer

<details>
<summary>Show the answer</summary>

- The console prints `init 1` only once, at the start.
- The URL changes to `/users/2`, but the page still shows `User 1`.

</details>

## Step by step

1. The app opens `/users/1`. Angular creates the component. `ngOnInit` reads the snapshot and prints `init 1`.
2. The user clicks the link to `/users/2`. It is the same route, with only a new parameter.
3. By default, the router **reuses** the component. It does not destroy and create it again. So `ngOnInit` does not run again.
4. The snapshot was read once. `id` stays `'1'`.
5. Fix 1: subscribe to `this.route.paramMap`. It emits `1`, then `2`. Use `switchMap` to load the user for each id.
6. Fix 2 (Angular 16+): add `withComponentInputBinding()` to `provideRouter`. Then declare `id = input<string>()`. The router sets the input on every navigation.

## What it tests

It tests component reuse in the router. It also tests the difference between `snapshot` and the `paramMap` observable.

## Why people get it wrong

People expect every navigation to create a new component. That only happens when the route itself changes. A new parameter on the same route reuses the component.

## Remember this

- Same route, new parameter: the component is reused, and `ngOnInit` does not run.
- `snapshot` is a one-time read. Use `paramMap` or input binding for changing ids.
- Route reuse works the same in every Angular version. Very old code reads `route.params` instead of `paramMap`, which came in Angular 4.

## Puzzle 8: projected content inside a closed panel

`app-panel` starts closed. Nothing inside it is visible. Does `heavy init` print when the page loads?

## The code

```typescript
@Component({
  selector: 'app-panel',
  template: `
    <button (click)="open = !open">Toggle</button>
    @if (open) { <ng-content /> }`,
})
export class PanelComponent { open = false; }

@Component({ selector: 'app-heavy', template: `<p>Big report</p>` })
export class HeavyComponent implements OnInit {
  ngOnInit() { console.log('heavy init'); }
}

// Parent template:
// <app-panel><app-heavy /></app-panel>
```

## The answer

<details>
<summary>Show the answer</summary>

Yes. `heavy init` prints at load, even though the panel is closed and nothing is visible.

</details>

## Step by step

1. `<app-heavy />` is written in the parent's template. So the parent creates it, not the panel.
2. The parent creates all of its content when it renders, before the panel decides where to show it.
3. `<ng-content />` only chooses where the content appears. It cannot stop the content from being created.
4. So `HeavyComponent` is created, and its `ngOnInit` prints `heavy init`. Any API call it makes in `ngOnInit` also runs.
5. Fix: let the parent pass an `<ng-template>` instead. The panel reads it with `@ContentChild(TemplateRef)` or `contentChild()`. Then it renders it with `ngTemplateOutlet` only when `open` is true. Now the content is created only when needed.

## What it tests

It tests content projection. The component that writes the content in its template owns it and creates it.

## Why people get it wrong

People think `@if` around `<ng-content />` works like `@if` around a component. It does not. The Angular docs warn about this: projected content is always created.

## Remember this

- Content inside `<app-panel>...</app-panel>` is always created by the parent.
- `<ng-content />` places content. It does not create it lazily.
- For lazy content, pass an `<ng-template>` and render it with `ngTemplateOutlet`, or use `@defer`.
