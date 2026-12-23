# State management: services, NgRx Store, NgRx Signal Store

> Type: A · Level: Mid · Asked in: frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A user adds a product to the cart on the product page. The cart icon in the header must show "3". The checkout page must show the same three items. The order summary in the side panel must update too.

If each component loads and keeps its own copy of the cart, the copies go out of sync. One shows 2 items and another shows 3. **State management** is how you keep one copy of shared data and let every screen read it.

## The idea in plain words

Think of the token display board at a bank branch. There is one board. The clerk updates it when a token is served. Every customer in the hall reads the same board. Nobody keeps their own list on paper.

- The board is the **store**: one place that holds shared data.
- The customers are components. They only read the board.
- Only the clerk changes the board, and only in fixed ways, like "next token".

**State** is the data your app remembers right now: the logged-in user, the cart, the selected filters, a list loaded from the API.

**State management** means deciding where that data lives, who may change it, and how screens learn that it changed.

Angular gives you three common choices:

| Choice | In one line |
| --- | --- |
| A service with signals or a `BehaviorSubject` | A singleton service holds the data. Components read it and call its methods. |
| NgRx Store | A Redux-style store. You dispatch actions, reducers make new state, selectors read it, effects call APIs. |
| NgRx Signal Store | A newer, lighter store built on signals. You describe state, computed values and methods in one function. |

## How it works

**1. A service with signals (Angular 16 and later).**

1. A service with `providedIn: 'root'` is a singleton, so every component gets the same object.
2. The service keeps a private writable signal, like `private _items = signal<CartItem[]>([])`.
3. It shows a read-only version with `asReadonly()`, plus `computed` values like the item count.
4. Components read the signals. Only the service's methods change them.

Before signals, the same pattern used a private `BehaviorSubject` and a public `asObservable()`.

**2. NgRx Store.** It follows the Redux pattern. Data moves in one direction.

1. A component **dispatches** an action. An **action** is a plain object that describes an event, like `[Cart Page] Add Item`.
2. A **reducer** is a pure function. It takes the old state and the action, and returns a new state object. It never changes the old one.
3. The store saves the new state.
4. **Selectors** are functions that read a slice of the state. They are memoized, which means they recompute only when their input changes.
5. Components read selectors with `store.select()` or `store.selectSignal()`.
6. **Effects** listen for actions and do side work, like calling the .NET API. When the call returns, they dispatch a success or failure action.

```mermaid
flowchart LR
    C[Component] -->|dispatch action| S[Store]
    S --> R[Reducer: old state + action = new state]
    R --> S
    S -->|selector| C
    S -->|action| E[Effect]
    E -->|HTTP call| API[.NET API]
    API --> E
    E -->|success or failure action| S
```

**3. NgRx Signal Store** (package `@ngrx/signals`).

1. You call `signalStore(...)` with features.
2. `withState` gives the starting data. Each property becomes a signal.
3. `withComputed` adds derived signals.
4. `withMethods` adds methods. Inside them, `patchState` changes the state.
5. `withHooks` runs code when the store is created or destroyed, like loading data.
6. The result is an injectable class. You can provide it in root or in one component.

## Code you would write at work

**A service with signals** (Angular 16 and later). This is enough for most apps:

```typescript
@Injectable({ providedIn: 'root' })
export class CartService {
  private http = inject(HttpClient);
  private _items = signal<CartItem[]>([]);

  readonly items = this._items.asReadonly();          // components cannot call set()
  readonly count = computed(() => this._items().reduce((n, i) => n + i.qty, 0));

  add(item: CartItem) {
    this._items.update(list => [...list, item]);      // new array, so OnPush and computed see the change
  }

  load() {
    this.http.get<CartItem[]>('/api/cart').subscribe(list => this._items.set(list));
  }
}
```

**The older version with RxJS** (any Angular version):

```typescript
private items$$ = new BehaviorSubject<CartItem[]>([]);
readonly items$ = this.items$$.asObservable();                 // read-only stream
add(item: CartItem) { this.items$$.next([...this.items$$.value, item]); }
```

**NgRx Store** (NgRx 15 and later for standalone setup):

```typescript
// cart.actions.ts
export const CartActions = createActionGroup({
  source: 'Cart',
  events: {
    'Load Cart': emptyProps(),
    'Load Cart Success': props<{ items: CartItem[] }>(),
    'Load Cart Failure': props<{ error: string }>(),
  },
});

// cart.reducer.ts
export const cartFeature = createFeature({
  name: 'cart',
  reducer: createReducer(
    { items: [] as CartItem[], loading: false },
    on(CartActions.loadCart, s => ({ ...s, loading: true })),
    on(CartActions.loadCartSuccess, (s, { items }) => ({ ...s, items, loading: false })),
    on(CartActions.loadCartFailure, s => ({ ...s, loading: false })),
  ),
}); // createFeature also creates selectors like selectItems and selectLoading
```

```typescript
// cart.effects.ts: a functional effect
export const loadCart = createEffect(
  (actions$ = inject(Actions), http = inject(HttpClient)) =>
    actions$.pipe(
      ofType(CartActions.loadCart),
      switchMap(() => http.get<CartItem[]>('/api/cart').pipe(
        map(items => CartActions.loadCartSuccess({ items })),
        catchError(() => of(CartActions.loadCartFailure({ error: 'Could not load cart' }))),
      )),
    ),
  { functional: true }
);

// app.config.ts
providers: [provideStore(), provideState(cartFeature), provideEffects({ loadCart })]
```

**NgRx Signal Store** for the same cart:

```typescript
export const CartStore = signalStore(
  { providedIn: 'root' },
  withState({ items: [] as CartItem[], loading: false }),
  withComputed(({ items }) => ({
    count: computed(() => items().reduce((n, i) => n + i.qty, 0)),
  })),
  withMethods((store, http = inject(HttpClient)) => ({
    load() {
      patchState(store, { loading: true });
      http.get<CartItem[]>('/api/cart').subscribe({
        next: items => patchState(store, { items, loading: false }),
        error: () => patchState(store, { loading: false }), // never leave the spinner on
      });
    },
  })),
  withHooks({ onInit: store => store.load() }), // load once when the store is created
);

// in a component
readonly cart = inject(CartStore);   // template: {{ cart.count() }}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | Shared data lived in services (singletons) or on `$rootScope`. Some teams used Redux with ng-redux. | "We kept shared data in services. Putting it on `$rootScope` made bugs hard to trace." |
| Angular 2 to 15 | Services with `BehaviorSubject`. NgRx Store for big apps. Older NgRx code uses action classes and `@Effect()`. NgRx 8 added `createAction`, `createReducer` and `createEffect`. | "Before signals, we used a BehaviorSubject in a service, or NgRx for complex apps." |
| Angular 14 to 15 | Standalone APIs arrive. NgRx adds `provideStore`, `provideState` and `provideEffects` for apps without NgModules. NgRx ComponentStore is used for local state. | "In standalone apps we set up NgRx in `app.config.ts`." |
| Angular 16 to 17 | Signals arrive. Services can hold state in signals. NgRx adds `selectSignal`. NgRx Signal Store (`@ngrx/signals`) arrives with NgRx 17. | "Signals made the plain service approach much simpler." |
| Angular 18 and later | Signals are the main tool for state in new Angular code. Signal Store becomes stable and keeps adding features, like entity helpers. Check the NgRx docs for when each feature became stable. Classic NgRx Store still works and is still common. | "For new apps I start with signals in services. I add Signal Store or NgRx Store only when the app needs it." |

NgRx major versions follow Angular major versions. NgRx 19 is for Angular 19, and so on. Check the NgRx docs for the exact version that matches your Angular version.

## Interview questions

### Q1. How do you share data between components that are not parent and child?

**Say this first:** I use a service provided in root, so all components share one instance. The service holds the data in a signal or a `BehaviorSubject`. Components read it and call methods on the service to change it.

<details>
<summary>Deeper answer</summary>

Keep the writable part private. Expose `asReadonly()` for signals or `asObservable()` for subjects. Then only the service can change the data, and every change goes through a method you can debug.

`BehaviorSubject` is used, not a plain `Subject`, because it holds a current value. A new subscriber gets the latest value at once.

For a big app with many teams, I would consider NgRx Store or Signal Store. They add rules and tools on top of this idea.

</details>

**Follow-ups:**
- Why `BehaviorSubject` and not `Subject`?
- What happens if you provide the service in a component's `providers` instead of root? (Each component gets its own instance.)

**Avoid saying:** "I use `localStorage` to share data between components." That is for keeping data after a reload, not for sharing live state.

### Q2. Explain NgRx Store: actions, reducers, selectors and effects.

**Say this first:** A component dispatches an action that describes what happened. A reducer, which is a pure function, takes the old state and the action and returns new state. Selectors read parts of the state. Effects handle side work like API calls and dispatch new actions with the result.

<details>
<summary>Deeper answer</summary>

Data moves in one direction: component, action, reducer, store, selector, component. Because reducers are pure and state is never changed in place, you can see every change in the Redux DevTools browser extension. You can even replay changes. This is called **time-travel debugging**.

A **pure function** gives the same output for the same input and has no side effects. That is why reducers must not call APIs. The API call goes in an effect.

Name actions as events with a source, like `[Cart Page] Add Item`. Do not name them as commands like `setCart`. The source shows where the action came from.

</details>

**Follow-ups:**
- Why must reducers be pure?
- What is a memoized selector?
- Where does the API call go? (In an effect, never in a reducer.)

**Avoid saying:** "The component changes the store directly." In NgRx Store, only reducers produce new state.

### Q3. When would you use NgRx, and when is a service enough?

**Say this first:** A service with signals is enough for most apps. I choose NgRx Store when many features share complex state and many developers work on it. It also helps when we need strict rules, DevTools history or complex async flows. NgRx adds files and boilerplate, so it has a real cost.

<details>
<summary>Deeper answer</summary>

Questions I ask before choosing:
- Is the state shared by many unrelated screens?
- Do many events change the same data?
- Do we need to debug the order of changes?
- Is the team large, so one fixed pattern helps?

If most answers are no, use services. Signal Store sits in between. It gives structure and plugins with much less code than classic NgRx.

Not all data needs a global store. Form input belongs in the form. Data for one page can live in that page's component or in a store provided at that component.

</details>

**Follow-ups:**
- What is boilerplate, and how did NgRx reduce it? (`createActionGroup`, `createFeature`, functional effects.)
- Would you put form values in NgRx? (Usually no.)

**Avoid saying:** "Every Angular app must use NgRx." Many big apps work well with services.

### Q4. What is NgRx Signal Store, and how is it different from NgRx Store?

**Say this first:** Signal Store is a lighter store built on Angular signals. You define state, computed values and methods in one `signalStore` call, and change state with `patchState`. There are no actions or reducers by default, so it needs much less code.

<details>
<summary>Deeper answer</summary>

| | NgRx Store | NgRx Signal Store |
| --- | --- | --- |
| Reads | Selectors, as observables or signals | Signals |
| Changes | Dispatch actions, reducers | Methods call `patchState` |
| Async work | Effects | Methods, or `rxMethod` for RxJS streams |
| Scope | One global store, with feature slices | Many small stores, in root or in a component |

Signal Store is built from features like `withState`, `withComputed`, `withMethods` and `withHooks`. You can write your own reusable features too. `@ngrx/signals/entities` adds `withEntities` for lists with ids.

</details>

**Follow-ups:**
- What does `patchState` do? (It merges a partial object into the state, as a new object.)
- Can you provide a Signal Store at component level? (Yes. Then each component instance gets its own store.)

**Avoid saying:** "Signal Store replaces RxJS completely." It still works well with RxJS through `rxMethod`.

### Q5. Why must state be immutable?

**Say this first:** Angular checks for changes by reference, especially with OnPush and signals. If I change an array in place, the reference stays the same, so the screen may not update. I always create a new object or array, like `[...list, item]`.

<details>
<summary>Deeper answer</summary>

A signal compares the old and new value with `Object.is` by default. If you call `items.set(items())` after a `push`, it is the same array. The signal does not notify anyone, and `computed` values do not recompute.

In NgRx, memoized selectors also compare by reference. A changed-in-place state can show old data.

NgRx has runtime checks that warn you in development when state is changed in place. Libraries like Immer can help write "change" code that creates new objects.

</details>

**Follow-ups:**
- What is the difference between `signal.set()` and `signal.update()`?

**Avoid saying:** "Immutability is only about performance." It is mainly about correct change detection.

### Q6. How do you handle loading and error state for an API call?

**Say this first:** I keep three things together: the data, a loading flag and an error message. In NgRx, the effect dispatches success or failure actions and the reducer sets them. In a service or Signal Store, the method sets loading before the call and clears it after.

<details>
<summary>Deeper answer</summary>

A simple shape: `{ items: [], loading: false, error: null }`. The template shows a spinner when `loading` is true, the error when `error` is set and the list otherwise.

In an NgRx effect, catch the error inside the inner observable, like `switchMap(() => http.get(...).pipe(catchError(...)))`. If you catch outside, the effect stream ends after the first error. Then it stops listening for actions.

For read-only data in Angular 19.2 and later (stable in 22), `httpResource` also gives `value()`, `isLoading()` and `error()` signals for you.

</details>

**Follow-ups:**
- What happens if an effect throws an error that is not caught?
- Which flattening operator would you use in an effect for a search? For a save?

**Avoid saying:** "I show a spinner with a boolean in each component." Then the loading logic is repeated and easy to get wrong.

### Q7. What is the facade pattern with NgRx?

**Say this first:** A facade is a service that hides the store from components. Components call `cartFacade.addItem()` and read `cartFacade.items`. They do not know about actions or selectors. This makes components simpler and lets you change the state library later.

<details>
<summary>Deeper answer</summary>

The facade dispatches actions and exposes selectors as signals or observables. In tests, you mock the facade instead of the whole store.

The risk is a facade that only renames store calls. Use it when it really simplifies components or protects them from change.

</details>

**Follow-ups:**
- How would you test a component that uses NgRx? (`provideMockStore` with fake state, or mock the facade.)

**Avoid saying:** "A facade is a design pattern from NgRx." It is a general pattern. Teams use it with NgRx.

### Q8. How would you move an app from NgRx Store to Signal Store, or from services to NgRx?

**Say this first:** I move one feature at a time, not the whole app. Both can live in the same app. I start with a feature that has simple state and good tests, then move others when the team is happy with the pattern.

<details>
<summary>Deeper answer</summary>

A safe order:
1. Add the new library next to the old one.
2. Pick one feature. Write its new store with the same public shape, often behind a facade.
3. Switch the components of that feature.
4. Remove the old actions, reducer and effects for that feature.
5. Repeat.

Keep the global, cross-feature state in classic NgRx if it works well. There is no need to move everything.

</details>

**Follow-ups:**
- How do you avoid breaking the app during the move? (Feature flags, tests, one feature per release.)

**Avoid saying:** "We rewrote all state in one sprint." It is risky and hard to review.

## Mistakes in real projects

1. **Everything in the global store.** Form input and one-page data go into NgRx, and simple screens need five files. Fix: keep local state local. Use the store only for shared state.
2. **Changing state in place.** `this.items().push(x)` does not update the screen. Fix: always set a new array or object.
3. **Public writable subjects or signals.** Any component can call `next()` or `set()`, and nobody knows who changed the data. Fix: keep them private and expose read-only versions.
4. **API calls in reducers.** Reducers become impure and hard to test. Fix: put API calls in effects or store methods.
5. **`catchError` outside `switchMap` in an effect.** One failed call kills the effect. Fix: catch inside the inner observable.

## Compare with

| | Service with signals | NgRx Store | NgRx Signal Store |
| --- | --- | --- | --- |
| Code size | Smallest | Largest | Small to medium |
| Learning curve | Low | High | Medium |
| DevTools history | No | Yes | Through an extra plugin library |
| Async work | Service methods or RxJS | Effects | Methods or `rxMethod` |
| Best for | Most apps, simple shared data | Big apps, many teams, complex flows | New apps that want structure without much code |

## Where I used this

- How did your app share data like the logged-in user or the cart? Service, NgRx or something else?
- Did you ever see a bug where two screens showed different values? How did you fix it?
- If you used NgRx, which part was hardest for new team members? Did you add a facade?
- Have you tried signals or Signal Store for state? What became simpler?

## Remember this

- Start with a service in root, a private writable signal and a public read-only signal.
- NgRx Store: action, then reducer, then new state, then selector. Effects do API calls.
- Signal Store: `signalStore` with `withState`, `withComputed`, `withMethods`, and `patchState` to change.
- Never change state in place. Create new arrays and objects.
- Choose the store by need. NgRx adds structure and cost.
