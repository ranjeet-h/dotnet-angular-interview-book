# Signals: signal, computed, effect, linkedSignal

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A shopping cart page shows the item count in the header and the total at the bottom. Both depend on the same list of items. In older Angular, you kept the list in a `BehaviorSubject`. Then you wrote `map` operators, subscriptions and `async` pipes for each value.

Angular also could not tell which part of the screen used the cart. So zone.js checked the whole component tree after every click and every timer. On a big screen, that is slow. **Signals** fix both problems. A signal knows who reads it, so Angular updates only what depends on it.

## The idea in plain words

Think of a notice board in your housing society. The secretary writes the water timing on the board. Every flat that cares about water timing reads the board. When the secretary changes the timing, only those flats need to look again.

- The notice board is a **signal**. It holds one value.
- The flats that read it are the template and the `computed` values.
- When the value changes, Angular tells only the readers.

A **signal** is a wrapper around a value that tells Angular when the value changes. You read it by calling it like a function: `count()`. You change it with `set` or `update`.

## How it works

There are four main building blocks.

1. **`signal(initialValue)`** creates a **writable signal**. You read it with `count()`. You write it with `count.set(5)` or `count.update(c => c + 1)`.
2. **`computed(() => ...)`** creates a **read-only signal** from other signals. Angular tracks which signals the function reads. These are its **dependencies**. The result is cached. It runs again only when a dependency changes and someone reads it.
3. **`effect(() => ...)`** runs code when the signals it reads change. Use it for **side effects**. A side effect is work outside Angular's data, like writing to `localStorage` or logging.
4. **`linkedSignal(() => ...)`** creates a writable signal that resets itself when a source signal changes. Angular 19 added it.

```mermaid
flowchart LR
    I[items signal] --> C[count computed]
    I --> T[total computed]
    C --> H[Header template]
    T --> F[Footer template]
    I --> E[effect: save to localStorage]
```

A few rules make signals work:

- **Signals are synchronous.** After `set`, the next read gets the new value at once.
- **Equality check.** By default, Angular compares the old and new values with `Object.is`. If they are the same, nobody is told. So for arrays and objects, always set a new reference.
- **Computed values are lazy.** If nobody reads a `computed`, its function does not run.
- **Templates are readers.** When a template reads a signal, Angular marks that component for check when the signal changes. This works with `OnPush` and without zone.js.

## Code you would write at work

**A cart service with signals** (Angular 17 and later; works in 16 as developer preview):

```typescript
// cart.service.ts
import { Injectable, computed, signal } from '@angular/core';

@Injectable({ providedIn: 'root' })
export class CartService {
  private readonly _items = signal<CartItem[]>([]);
  readonly items = this._items.asReadonly(); // components can read but not write

  readonly count = computed(() => this._items().length);
  readonly total = computed(() =>
    this._items().reduce((sum, i) => sum + i.price * i.qty, 0)
  ); // cached until _items changes

  add(item: CartItem) {
    this._items.update(list => [...list, item]); // new array, so readers see a change
  }

  remove(id: number) {
    this._items.update(list => list.filter(i => i.id !== id));
  }
}
```

**Reading signals in a template.** No `async` pipe and no subscribe:

```typescript
@Component({
  selector: 'app-cart-header',
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `<span>Cart ({{ cart.count() }}) - {{ cart.total() | currency:'INR' }}</span>`,
  imports: [CurrencyPipe],
})
export class CartHeaderComponent {
  protected cart = inject(CartService);
}
```

**An effect for a side effect.** Save the cart when it changes:

```typescript
// inside CartService
constructor() {
  effect(() => {
    // reads _items, so it runs again whenever _items changes
    localStorage.setItem('cart', JSON.stringify(this._items()));
  });
}
```

**linkedSignal for a default selection** (Angular 19 and later):

```typescript
@Component({ /* ... */ })
export class ShippingComponent {
  options = input<ShippingOption[]>([]);

  // Starts as the first option. The user can pick another with selected.set().
  // When a new options list arrives, it resets to the first option again.
  selected = linkedSignal(() => this.options()[0]);
}
```

**Signal inputs and outputs** (`input()` from Angular 17.1, stable in 19):

```typescript
export class ProductCardComponent {
  product = input.required<Product>();          // signal input, read as product()
  quantity = model(1);                         // two-way: [(quantity)]="qty"
  addToCart = output<Product>();               // replaces @Output() + EventEmitter
  priceLabel = computed(() => `₹${this.product().price}`);
}
```

**Moving between RxJS and signals:**

```typescript
import { toObservable, toSignal } from '@angular/core/rxjs-interop';

user = toSignal(this.http.get<User>('/api/me'));             // undefined until the response arrives
searchTerm = signal('');
results$ = toObservable(this.searchTerm).pipe(
  debounceTime(300),
  switchMap(term => this.http.get<Product[]>('/api/products', { params: { q: term } }))
); // use RxJS for timing and cancelling, signals for state
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | No signals. `$scope` values and `$watch`. The digest cycle checks every watcher again and again until nothing changes. | "AngularJS dirty-checked every watcher. Signals tell Angular exactly what changed." |
| Angular 2 to 15 | No signals. zone.js triggers change detection after every event. Shared state lives in a `BehaviorSubject` in a service. | "We used services with BehaviorSubject and the async pipe, plus OnPush for speed." |
| Angular 16 | `signal`, `computed`, `effect`, `toSignal` and `toObservable` arrive as developer preview. | "Signals came in 16 as a preview." |
| Angular 17 | `signal` and `computed` become stable. The `mutate` method is removed; use `update` with a new object. `input()` arrives in 17.1, and `model()` and signal queries in 17.2. | "From 17 we used signals in production for local state." |
| Angular 19 | `input`, `output`, `model` and `viewChild`-style signal queries are stable. `linkedSignal` (developer preview) and `resource` (experimental) arrive. Effects can write to signals without the `allowSignalWrites` flag. | "In 19 the whole component API can be signal-based." |
| Angular 20 | `effect`, `linkedSignal` and `toSignal` become stable. Zoneless change detection is in developer preview. | "Since 20 all the core signal APIs are stable." |
| Angular 21 and later | New projects are zoneless by default. Signal Forms arrive as experimental. Check the official release notes for later changes. | "New apps are zoneless, so signals are the main way to update the screen." |

## Interview questions

### Q1. What is a signal in Angular?

**Say this first:** A signal is a wrapper around a value that tells Angular when the value changes. You read it by calling it, like `count()`, and change it with `set` or `update`. Angular knows which templates read it, so it updates only those parts.

<details>
<summary>Deeper answer</summary>

There are writable signals (`signal`) and read-only signals (`computed`, or `asReadonly()`). When a template or a `computed` reads a signal, Angular records it as a **consumer**. When the signal changes, Angular notifies its consumers. A template consumer marks its component for check. This is **fine-grained reactivity**: updates go only where the data is used. It is what makes zoneless Angular possible.

</details>

**Follow-ups:**
- How is a signal different from a normal class property?
- What does `asReadonly()` do?

**Avoid saying:** "A signal is the same as an observable." Signals always have a current value and are synchronous.

### Q2. What is the difference between signal, computed and effect?

**Say this first:** `signal` holds a value you can change. `computed` makes a read-only value from other signals and caches it. `effect` runs code, like logging or saving, when the signals it reads change.

<details>
<summary>Deeper answer</summary>

Use `computed` for anything you can calculate, like a total or a filtered list. It is lazy and cached. Use `effect` only to talk to the world outside Angular's data. Good examples are `localStorage`, analytics, or a chart library that is not Angular. An effect always runs at least once. It must be created in an **injection context**, like a constructor or a field initializer. It is cleaned up when its component or service is destroyed.

</details>

**Follow-ups:**
- Can you write to a signal inside `computed`? (No. Computed must be a pure calculation.)
- How do you stop an effect early? (call `destroy()` on the returned `EffectRef`)

**Avoid saying:** "Use effect to keep one signal in sync with another." That is what `computed` or `linkedSignal` is for.

### Q3. Signals vs RxJS observables: when do you use which?

**Say this first:** I use signals for state, meaning values the screen shows now. I use RxJS for events over time, like debounced search, cancelling HTTP calls and websockets. They work together through `toSignal` and `toObservable`.

<details>
<summary>Deeper answer</summary>

| | Signal | Observable |
| --- | --- | --- |
| Has a current value | Always | Only `BehaviorSubject` and similar |
| Sync or async | Sync | Can be either |
| Needs subscribe | No, you call it | Yes, or the async pipe |
| Time operators | None | `debounceTime`, `switchMap`, `retry` and many more |

A common pattern: a search box writes to a signal. Then `toObservable` feeds RxJS for `debounceTime` and `switchMap`. Finally, `toSignal` turns the result back into a signal for the template.

</details>

**Follow-ups:**
- What does `toSignal` need when the observable has no value yet? (`initialValue`, or the value is `undefined` at first)
- Will signals replace RxJS? (No. They replace many BehaviorSubjects, not time-based streams.)

**Avoid saying:** "Signals replace RxJS fully, so we removed RxJS." `HttpClient` and many libraries still use observables.

### Q4. You call `items().push(x)` but the screen does not update. Why?

**Say this first:** `push` changes the same array, so the signal is never told. Even with `set(items)`, the reference is the same, so the equality check says "no change". Use `update(list => [...list, x])` to set a new array.

<details>
<summary>Deeper answer</summary>

Signals compare old and new values with `Object.is` by default. Same reference means "not changed", so no consumer is notified. The same rule applies to objects: use `update(u => ({ ...u, name: 'Asha' }))`. You can pass a custom `equal` function when you create a signal, such as `signal(user, { equal: (a, b) => a.id === b.id })`. Angular 16 had a `mutate` method for in-place changes. Angular 17 removed it.

</details>

**Follow-ups:**
- Why do immutable updates help `OnPush` too?
- When would you write a custom `equal` function?

**Avoid saying:** "Call `detectChanges()` after `push`." It hides the real bug.

### Q5. What is linkedSignal?

**Say this first:** `linkedSignal` is a writable signal that depends on another signal. The user can change it. But when the source signal changes, it resets to a new value from its function. It came in Angular 19.

<details>
<summary>Deeper answer</summary>

Example: a dropdown shows shipping options. The selected option should default to the first one. The user can pick another. When a new list of options arrives, the selection should reset. A `computed` cannot do this, because you cannot write to it. A plain `signal` plus an `effect` can do it, but it is more code and runs late. `linkedSignal(() => this.options()[0])` does it in one line.

There is also a longer form with `source` and `computation`. The `computation` gets the new source value and the previous state. So you can keep the user's choice if it still exists in the new list.

</details>

**Follow-ups:**
- How is `linkedSignal` different from `computed`? (it is writable)
- How would you keep the old choice if it is still in the new list?

**Avoid saying:** "linkedSignal links two components." It links a value to a source signal.

### Q6. When should you not use effect?

**Say this first:** Do not use `effect` to copy or calculate data from one signal into another. That causes extra change detection runs and bugs that are hard to follow. Use `computed` or `linkedSignal` instead, and keep effects for work outside Angular.

<details>
<summary>Deeper answer</summary>

A bad example:

```typescript
effect(() => this.total.set(this.price() * this.qty())); // avoid
total = computed(() => this.price() * this.qty());        // do this
```

The `computed` version is always correct at the moment you read it. The effect version is wrong for a short time, until the effect runs. Effects can also form loops if they write to a signal they read. When you need to read a signal inside an effect without tracking it, wrap that read in `untracked(() => ...)`.

</details>

**Follow-ups:**
- What does `untracked` do?
- What is `afterRenderEffect` for? (work that needs the DOM after Angular renders, Angular 19 and later)

**Avoid saying:** "Effects are like ngOnChanges." They react to signals, not to input bindings only.

### Q7. How do signals change change detection?

**Say this first:** With zone.js, Angular checks the component tree after every event, because it does not know what changed. With signals, Angular knows which component read the changed value. So it marks only that component, and zoneless apps can drop zone.js fully.

<details>
<summary>Deeper answer</summary>

In an `OnPush` component, a signal change in the template marks that component for check. Angular does not need a new input reference or an event. In a zoneless app, change detection is scheduled by signal changes, `markForCheck`, the async pipe and template events. Since Angular 21, new projects are zoneless by default. In a zoneless app, code that changes a plain field inside `setTimeout` does not update the screen. Make that field a signal.

</details>

**Follow-ups:**
- What is the difference between Default and OnPush?
- What does zone.js do?

**Avoid saying:** "Signals make Angular skip change detection." It still runs, but only where needed.

### Q8. What is the difference between `@Input()` and `input()`?

**Say this first:** `@Input()` is a decorator on a normal property. `input()` creates a read-only signal. With `input()`, you can use `computed` on inputs directly, instead of writing `ngOnChanges` or setters.

<details>
<summary>Deeper answer</summary>

`input.required<T>()` gives a compile error when the parent forgets the binding. `input()` also accepts a `transform` option, such as `booleanAttribute`. You cannot write to an `input()` from inside the child. For two-way binding, use `model()`. Then the parent can bind with `[(value)]="x"` and the child can call `value.set(...)`. `output()` replaces `@Output()` with `EventEmitter`, and you still call `emit()`.

</details>

**Follow-ups:**
- How do you react to an input change with signals? (`computed` or `effect`)
- What output does `model()` create? (one named after it plus `Change`, like `valueChange`)

**Avoid saying:** "`input()` is the same as `@Input` with a new name." It is a signal, so you read it as `name()`.

## Mistakes in real projects

1. **Changing arrays in place.** `push`, `splice` or setting a property does not notify readers. Fix: `update` with a new array or object.
2. **Using `effect` to sync state.** Values are wrong for a moment and loops appear. Fix: `computed` or `linkedSignal`.
3. **Forgetting the brackets.** `{{ count }}` does not show the value. Fix: `{{ count() }}`.
4. **Public writable signals in services.** Any component can change shared state. Fix: keep a private `signal` and expose `asReadonly()` or `computed`.
5. **Calling `toSignal` outside an injection context.** It throws an error. Fix: call it in a field initializer or constructor, or pass an `injector`.

## Compare with

| | Signal | BehaviorSubject | Plain property with zone.js |
| --- | --- | --- | --- |
| Read | `count()` | `subscribe` or `async` pipe | `count` |
| Write | `set`, `update` | `next` | assignment |
| Tells Angular what changed | Yes, exactly | Only through the async pipe | No, zone.js checks everything |
| Derived values | `computed`, cached | `map`, `combineLatest` | getters, run every check |

## Where I used this

- Which service did you move from `BehaviorSubject` to signals? Was the code shorter?
- Did you use `computed` for totals or filtered lists? Did the page get faster?
- Did you have a bug from changing an array in place? How did you find it?
- Did you move any component from `@Input()` to `input()`? What did you learn?

## Remember this

- `signal` = value you can change. `computed` = cached value from other signals. `effect` = side effects only.
- Read with `count()`. Write with `set` or `update`. Always set a new array or object.
- `linkedSignal` = writable, but resets when its source changes (Angular 19 and later).
- Signals for state, RxJS for events over time. Join them with `toSignal` and `toObservable`.
- Signals are what make zoneless Angular work.
