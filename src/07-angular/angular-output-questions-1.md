# Angular output questions 1: hooks, inputs, OnPush, pipes and providers

> Type: C · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

Angular interviewers often show a small component and ask what happens when the page loads. Or they ask what the screen shows after a click. These puzzles test whether you know when Angular runs your code. Try each one yourself first. Then open the answer.

The code uses standalone components and the new `@if` syntax (Angular 17 and later). Components are standalone by default from Angular 19. On Angular 17 or 18, add `standalone: true` to each `@Component`. Older code works the same way. Write `*ngIf` instead of `@if`, and declare the component in an `NgModule` instead of using `imports`. Read [Lifecycle hooks](lifecycle-hooks.md) and [Change detection](change-detection-zone-js-zoneless-onpush.md) if a puzzle feels hard.

## Puzzle 1: the order of lifecycle hooks

The parent template has `<app-child [name]="'Asha'" />`. What does the console show when the page first loads?

## The code

```typescript
@Component({ selector: 'app-child', template: `<p>Hello {{ name }}</p>` })
export class ChildComponent implements OnChanges, OnInit, DoCheck,
  AfterContentInit, AfterContentChecked, AfterViewInit, AfterViewChecked {
  @Input() name = '';

  constructor() { console.log('constructor'); }
  ngOnChanges() { console.log('ngOnChanges'); }
  ngOnInit() { console.log('ngOnInit'); }
  ngDoCheck() { console.log('ngDoCheck'); }
  ngAfterContentInit() { console.log('ngAfterContentInit'); }
  ngAfterContentChecked() { console.log('ngAfterContentChecked'); }
  ngAfterViewInit() { console.log('ngAfterViewInit'); }
  ngAfterViewChecked() { console.log('ngAfterViewChecked'); }
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
constructor
ngOnChanges
ngOnInit
ngDoCheck
ngAfterContentInit
ngAfterContentChecked
ngAfterViewInit
ngAfterViewChecked
```

The three "Checked" hooks and `ngDoCheck` may print again later. They run on every change detection pass.

</details>

## Step by step

1. Angular creates the class, so the `constructor` runs first. The input is not set yet.
2. Angular sets the `name` input. Because a bound input changed, `ngOnChanges` runs.
3. `ngOnInit` runs once, after the first `ngOnChanges`.
4. `ngDoCheck` runs on every check, starting now.
5. Angular checks the projected content (anything between `<app-child>` and `</app-child>`). So `ngAfterContentInit` runs once, then `ngAfterContentChecked`.
6. Angular renders the component's own template. So `ngAfterViewInit` runs once, then `ngAfterViewChecked`.
7. On later checks, only `ngDoCheck`, `ngAfterContentChecked` and `ngAfterViewChecked` run. `ngOnChanges` runs again only when an input gets a new value.

## What it tests

It tests the exact hook order. It also tests which hooks run once and which run on every check.

## Why people get it wrong

Many people put `ngOnInit` before `ngOnChanges`. Others forget that content comes before view. Remember: "changes, init, check, content, view".

## Remember this

- Order: constructor, ngOnChanges, ngOnInit, ngDoCheck, content hooks, view hooks.
- `ngOnChanges` runs only if the component has bound inputs.
- Hooks with "Checked" in the name run on every check, so keep them light.

## Puzzle 2: parent and child hook order

The parent template has `<app-child />`. Both components log their `ngOnInit` and `ngAfterViewInit`. What is the order?

## The code

```typescript
@Component({ selector: 'app-child', template: `<p>child</p>` })
export class ChildComponent implements OnInit, AfterViewInit {
  ngOnInit() { console.log('Child ngOnInit'); }
  ngAfterViewInit() { console.log('Child ngAfterViewInit'); }
}

@Component({ selector: 'app-parent', imports: [ChildComponent], template: `<app-child />` })
export class ParentComponent implements OnInit, AfterViewInit {
  ngOnInit() { console.log('Parent ngOnInit'); }
  ngAfterViewInit() { console.log('Parent ngAfterViewInit'); }
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
Parent ngOnInit
Child ngOnInit
Child ngAfterViewInit
Parent ngAfterViewInit
```

</details>

## Step by step

1. Angular checks the tree from the top. The parent is checked first, so `Parent ngOnInit` runs first.
2. While Angular renders the parent's template, it reaches `<app-child />`. It checks the child, so `Child ngOnInit` runs.
3. The child's view is finished first, because it sits inside the parent's view. So `Child ngAfterViewInit` runs.
4. Now the parent's whole view, including the child, is ready. `Parent ngAfterViewInit` runs last.

## What it tests

It tests that init hooks go top down, but "view is ready" hooks go bottom up. A parent's view is not ready until all its children are ready.

## Why people get it wrong

People think the parent finishes everything before the child starts. In fact the parent's `ngAfterViewInit` waits for the children. This is why `@ViewChild` is ready in the parent's `ngAfterViewInit`.

## Remember this

- `ngOnInit`: parent first, then child.
- `ngAfterViewInit`: child first, then parent.
- That is why a parent can read its `@ViewChild` in `ngAfterViewInit`.

## Puzzle 3: reading an input in the constructor

The parent template has `<app-greeting [name]="'Asha'" />`. What does the console show?

## The code

```typescript
@Component({ selector: 'app-greeting', template: `<p>Hi {{ name }}</p>` })
export class GreetingComponent implements OnInit {
  @Input() name?: string;

  constructor() {
    console.log('constructor:', this.name);
  }

  ngOnInit() {
    console.log('ngOnInit:', this.name);
  }
}
```

## The answer

<details>
<summary>Show the answer</summary>

```text
constructor: undefined
ngOnInit: Asha
```

</details>

## Step by step

1. Angular must create the object before it can set any property on it. So the constructor runs while `name` is still `undefined`.
2. Next, Angular sets `name` to `'Asha'` from the parent's binding.
3. Then `ngOnInit` runs. The input is ready, so it prints `Asha`.
4. With a signal input, `name = input.required<string>()`, reading `this.name()` in the constructor throws an error. The value does not exist yet. Read it in `ngOnInit`, a `computed` or an `effect`.

## What it tests

It tests the difference between the constructor and `ngOnInit`. The constructor is for injecting services. `ngOnInit` is for work that needs inputs.

## Why people get it wrong

People think Angular passes inputs into the constructor, like constructor arguments. It does not. Angular sets inputs as properties after the object exists.

## Remember this

- Inputs are `undefined` (or their default value) in the constructor.
- Use `ngOnInit` for the first work that needs input values.
- A required signal input throws if you read it in the constructor.

## Puzzle 4: OnPush and a changed object

The parent passes a `user` object to an OnPush card. The user clicks **Rename**. What does the card show? Then the page reloads and the user clicks **Replace**. What does the card show now?

## The code

```typescript
@Component({
  selector: 'app-user-card',
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `<p>{{ user.name }}</p>`,
})
export class UserCardComponent {
  @Input({ required: true }) user!: { name: string };
}

@Component({
  selector: 'app-root',
  imports: [UserCardComponent],
  template: `
    <app-user-card [user]="user" />
    <button (click)="rename()">Rename</button>
    <button (click)="replace()">Replace</button>`,
})
export class AppComponent {
  user = { name: 'Asha' };
  rename() { this.user.name = 'Ravi'; }                 // changes the same object
  replace() { this.user = { ...this.user, name: 'Ravi' }; } // creates a new object
}
```

## The answer

<details>
<summary>Show the answer</summary>

- After **Rename**, the card still shows `Asha`.
- After **Replace**, the card shows `Ravi`.

</details>

## Step by step

1. The user clicks **Rename**. The click runs in the parent, so Angular checks the parent.
2. The parent's binding `[user]="user"` still points to the same object. The reference did not change.
3. The card uses OnPush. Its input reference is the same, and no event happened inside the card. So Angular skips the card. It still shows `Asha`.
4. The user clicks **Replace**. Now `this.user` is a new object.
5. Angular sees a new reference on the card's input. It marks the card as dirty and checks it. The card shows `Ravi`.

## What it tests

It tests how OnPush decides to check a component. It compares the input by reference, not by its contents.

## Why people get it wrong

People expect Angular to look inside the object. With the Default strategy (called Eager in newer versions), Angular checks every component on every pass, so Rename seems to work. Switch the card to OnPush and the bug appears. Newer Angular versions make OnPush the default, so this puzzle matters more each year.

## Remember this

- OnPush compares inputs by reference.
- Change data by creating a new object or array: spread, `map`, `filter`.
- Signals also fix this, because a signal tells Angular exactly what changed.

## Puzzle 5: a pure pipe and `push`

What does the page show after one click on **Add**? How many times does `pipe runs` print?

## The code

```typescript
@Pipe({ name: 'total' })   // pipes are pure unless you set pure: false
export class TotalPipe implements PipeTransform {
  transform(prices: number[]): number {
    console.log('pipe runs');
    return prices.reduce((sum, p) => sum + p, 0);
  }
}

@Component({
  selector: 'app-cart',
  imports: [TotalPipe],
  template: `<p>Total: {{ prices | total }}</p>
             <button (click)="add()">Add</button>`,
})
export class CartComponent {
  prices = [10, 20];
  add() { this.prices.push(30); }
}
```

## The answer

<details>
<summary>Show the answer</summary>

- The page shows `Total: 30` at load, and still `Total: 30` after the click.
- `pipe runs` prints once, when the page loads.

</details>

## Step by step

1. At load, Angular calls `transform([10, 20])`. It prints `pipe runs` and returns `30`.
2. The user clicks **Add**. `push` adds `30` to the same array. The array reference does not change.
3. Angular checks the template. A pure pipe runs again only when its input changes by reference. The reference is the same.
4. So Angular reuses the old result, `30`. The pipe does not run, and the screen does not change.
5. Fix: write `this.prices = [...this.prices, 30];`. The new array makes the pipe run, and the screen shows `60`.

## What it tests

It tests pure pipes. A **pure pipe** runs only when its input value or reference changes. This makes pure pipes fast.

## Why people get it wrong

People think a pipe runs on every change detection, like a method call in the template. That is true only for an impure pipe (`pure: false`). Impure pipes run on every check, so they can be slow.

## Remember this

- Pure pipes need a new reference to run again.
- Do not fix it with `pure: false` unless you must. Create a new array instead.
- A `computed` signal is another good way to show a total.

## Puzzle 6: a service in component `providers`

Two counters sit on one page: `<app-counter /> <app-counter />`. The user clicks the first button three times. What do the two buttons show? What changes if the service uses `providedIn: 'root'` and the component has no `providers`?

## The code

```typescript
@Injectable()
export class CounterService {
  count = signal(0);
}

@Component({
  selector: 'app-counter',
  providers: [CounterService],   // each component gets its own instance
  template: `<button (click)="add()">{{ svc.count() }}</button>`,
})
export class CounterComponent {
  svc = inject(CounterService);
  add() { this.svc.count.update(c => c + 1); }
}
```

## The answer

<details>
<summary>Show the answer</summary>

- With `providers: [CounterService]`, the buttons show `3` and `0`.
- With `providedIn: 'root'` and no `providers`, both buttons show `3`.

</details>

## Step by step

1. `providers` on a component creates a new injector for that component. Each `app-counter` gets its own `CounterService`.
2. The first button changes only its own service. The second service still holds `0`.
3. With `providedIn: 'root'`, there is one service for the whole app. It is a **singleton**, which means one shared instance.
4. Both components inject the same object. Both read the same signal. So both show `3`.

## What it tests

It tests hierarchical dependency injection. Where you provide a service decides how many copies exist and who shares them.

## Why people get it wrong

People think every `@Injectable` service is a singleton. It is a singleton only where it is provided once, usually at the root. Component `providers` give one instance per component.

## Remember this

- `providedIn: 'root'`: one instance for the whole app.
- Component `providers`: one instance per component, destroyed with it.
- Use component providers for state that belongs to one widget, like one form wizard.

## Puzzle 7: `@if` destroys, `[hidden]` hides

The user clicks the counter three times. It shows `3`. Then the user clicks **Toggle** twice, to hide and show it again. What does the counter show? What does the console print, from page load to the end?

## The code

```typescript
@Component({ selector: 'app-counter', template: `<button (click)="count.set(count() + 1)">{{ count() }}</button>` })
export class CounterComponent implements OnInit, OnDestroy {
  count = signal(0);
  ngOnInit() { console.log('init'); }
  ngOnDestroy() { console.log('destroy'); }
}

@Component({
  selector: 'app-root',
  imports: [CounterComponent],
  template: `
    <button (click)="show = !show">Toggle</button>
    @if (show) { <app-counter /> }`,
})
export class AppComponent { show = true; }
```

## The answer

<details>
<summary>Show the answer</summary>

The counter shows `0`. The console prints:

```text
init
destroy
init
```

</details>

## Step by step

1. At load, `show` is `true`. Angular creates the counter. It prints `init`.
2. The user clicks three times. The counter shows `3`.
3. The first **Toggle** sets `show` to `false`. `@if` removes the component from the page and destroys it. It prints `destroy`. Its state is gone.
4. The second **Toggle** sets `show` to `true`. `@if` creates a brand new counter. It prints `init`. The new `count` starts at `0`.
5. If the template used `<app-counter [hidden]="!show" />` instead, the component would stay alive. Nothing would print, and it would still show `3`.

## What it tests

It tests that `@if` and `*ngIf` add and remove components, while `[hidden]` only hides them with CSS.

## Why people get it wrong

People think `@if` hides the element like `display: none`. It does not. It destroys the component, runs `ngOnDestroy`, and loses all its state.

## Remember this

- `@if` / `*ngIf`: create and destroy. State is lost. Hooks run again.
- `[hidden]`: the component stays alive. State is kept.
- Choose `@if` for heavy content you rarely show. Choose `[hidden]` for content the user toggles often and whose state must stay.

## Puzzle 8: changing a value in `ngAfterViewInit`

The app runs in development mode. The component uses the Default change detection strategy, called Eager in newer versions. That is the default up to Angular 21. What does the screen show at first, and what appears in the console?

## The code

```typescript
@Component({ selector: 'app-root', template: `<p>{{ message }}</p>` })
export class AppComponent implements AfterViewInit {
  message = 'Loading';

  ngAfterViewInit() {
    this.message = 'Ready';   // the view was already checked with 'Loading'
  }
}
```

## The answer

<details>
<summary>Show the answer</summary>

- The screen shows `Loading` at first. With zone.js, another check often runs soon after, and then you may see `Ready`.
- The console shows an error like this: `NG0100: ExpressionChangedAfterItHasBeenCheckedError: Expression has changed after it was checked. Previous value: 'Loading'. Current value: 'Ready'.`
- In a production build there is no error. The screen still shows the old value until something else starts change detection.
- In Angular 22, components are `OnPush` unless you say otherwise. Then there is no error, and the screen stays on `Loading`.

</details>

## Step by step

1. Angular checks the template. It writes `Loading` into the `<p>`.
2. The view is done, so `ngAfterViewInit` runs. It changes `message` to `Ready`. But the DOM was already updated for this pass.
3. In development mode, Angular runs a second check pass to find this kind of bug. It sees `message` is now different from what it rendered.
4. So it reports `NG0100`. Production builds skip the second pass, so they show no error. The bug is still there, though.
5. Fix: set the value earlier, in the constructor or `ngOnInit`. If the value comes from a `@ViewChild` that is not inside `@if`, use `@ViewChild('ref', { static: true })`. Then the child is ready in `ngOnInit`.

## What it tests

It tests the one-way data flow rule. In one pass, data flows from parent to child, top to bottom. Code must not change a value after Angular has already rendered it.

## Why people get it wrong

People wrap the change in `setTimeout` to hide the error. That works, but it causes a second render and a flicker. Interviewers want you to fix the order of work instead.

## Remember this

- `NG0100` means a value changed after Angular rendered it in the same pass.
- `OnPush` views that are not marked for check are not re-checked. So the error can hide, and the screen stays old.
- It appears only in development mode, but the bug is real in production too.
- Fix the order: set the value in `ngOnInit`, or use `static: true` for a view child.
