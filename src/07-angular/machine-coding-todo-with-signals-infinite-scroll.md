# Machine coding: a todo app with signals, and infinite scroll

> Type: B · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

Interviewers use a todo app because everyone knows the feature. So they can watch how you manage state: where it lives, how it changes, and how the screen stays in sync. In Angular rounds today, they expect signals. Infinite scroll is the second common task. It tests browser APIs, loading guards and cleanup.

This page has two problems:

1. A todo app with signals: add, toggle, delete, filter, a "left" count, and saving to `localStorage`.
2. An order list that loads 20 more rows when the user scrolls near the end.

The code is for Angular 17 and later. Components are standalone by default from Angular 19. On Angular 17 or 18, add `standalone: true` to each `@Component`. `viewChild()` needs Angular 17.2 or later. Read [Signals](signals.md) first if signals are new to you.

## Problem 1: Todo app with signals

Build a todo app. The user can add a task, mark it done, delete it, and filter by All, Active or Done. Show "3 items left". Clear all done tasks with one button. Keep the list after a page refresh.

## What the interviewer is checking

- Do you keep state in one place, a store service, instead of spreading it across components?
- Do you change signals with new arrays, never with `push` or by editing an item in place?
- Do you use `computed` for derived values like the filtered list and the count?
- Do you know when an `effect` is the right tool, like saving to `localStorage`?
- Do you use `track` in `@for`, so Angular reuses DOM rows?

## Think before you code

1. The **source of truth** is one signal: the list of todos. The filter is a second signal.
2. The visible list and the "left" count are **derived state**. They come from the two signals, so they are `computed`.
3. Every change makes a new array with `update`: spread to add, `map` to toggle, `filter` to delete. Signals only see a new reference.
4. Saving to `localStorage` is a side effect. It syncs state to something outside Angular. That is a good use of `effect`.
5. Expose the list as read-only. Components call store methods to change it. This keeps all changes in one place.

## Solution

The store:

```typescript
// todo.store.ts
export interface Todo { id: string; title: string; done: boolean; }
export type Filter = 'all' | 'active' | 'done';

@Injectable({ providedIn: 'root' })
export class TodoStore {
  private readonly _todos = signal<Todo[]>(loadTodos());
  readonly todos = this._todos.asReadonly();          // components can read, not set
  readonly filter = signal<Filter>('all');

  readonly visible = computed(() => {
    const f = this.filter();
    return this._todos().filter(t => f === 'all' || (f === 'done' ? t.done : !t.done));
  });
  readonly left = computed(() => this._todos().filter(t => !t.done).length);

  constructor() {
    // Runs once now, then after every change to the list: keeps storage in sync
    effect(() => localStorage.setItem('todos', JSON.stringify(this._todos())));
  }

  add(title: string) {
    const clean = title.trim();
    if (!clean) return;                                          // ignore empty and spaces-only
    this._todos.update(list => [...list, { id: crypto.randomUUID(), title: clean, done: false }]);
  }
  toggle(id: string) {
    this._todos.update(list => list.map(t => (t.id === id ? { ...t, done: !t.done } : t)));
  }
  remove(id: string) { this._todos.update(list => list.filter(t => t.id !== id)); }
  clearDone() { this._todos.update(list => list.filter(t => !t.done)); }
}

function loadTodos(): Todo[] {
  try { return JSON.parse(localStorage.getItem('todos') ?? '[]'); }
  catch { return []; }                                           // broken data should not crash the app
}
```

The component:

```typescript
@Component({
  selector: 'app-todos',
  template: `
    <input #box placeholder="What needs to be done?" (keyup.enter)="add(box)" aria-label="New task" />

    @for (t of store.visible(); track t.id) {
      <div [class.done]="t.done">
        <input type="checkbox" [checked]="t.done" (change)="store.toggle(t.id)" />
        <span>{{ t.title }}</span>
        <button (click)="store.remove(t.id)" aria-label="Delete">x</button>
      </div>
    } @empty {
      <p>Nothing here.</p>
    }

    <p>{{ store.left() }} {{ store.left() === 1 ? 'item' : 'items' }} left</p>
    <button (click)="store.filter.set('all')">All</button>
    <button (click)="store.filter.set('active')">Active</button>
    <button (click)="store.filter.set('done')">Done</button>
    <button (click)="store.clearDone()">Clear done</button>`,
})
export class TodosComponent {
  store = inject(TodoStore);

  add(box: HTMLInputElement) {
    this.store.add(box.value);
    box.value = '';
  }
}
```

**Cost:** each action is O(n), because it makes a new array of n items. `visible` and `left` run once per change, not once per read. For a todo list, n is small, so this is fine.

## Dry run

Start with an empty list.

1. The user adds "Pay electricity bill" and "Book train ticket". `_todos` holds two items, both not done. `left` = 2. The effect saves both to `localStorage`.
2. The user ticks "Pay electricity bill". `toggle` makes a new array. The first item is a new object with `done: true`. The second item is the same object as before.
3. `left` runs again and returns 1. The screen shows "1 item left".
4. The user clicks Active. `filter` becomes `'active'`. `visible` runs again and returns only "Book train ticket".
5. The user clicks Clear done. `_todos` now holds one item. The effect saves it.
6. The user refreshes the page. `loadTodos` reads `localStorage` and the list comes back with one item.

## Edge cases

- **Empty or spaces-only title:** `trim()` and the early `return` ignore it.
- **Broken JSON in `localStorage`:** the `try`/`catch` starts with an empty list instead of a blank screen.
- **`crypto.randomUUID()`:** it works in modern browsers on `https` and on `localhost`. On plain `http`, use another id, like `Date.now()` plus a counter.
- **Server-side rendering (SSR):** `localStorage` does not exist on the server. Check `isPlatformBrowser`, or load the list inside `afterNextRender`.
- **Two browser tabs:** each tab has its own signal. Listen to the `storage` event if both must stay in sync.
- **Do not set signals inside `computed`.** A `computed` must only read and return a value.

## Follow-up versions

- **Before signals (Angular 2 to 15):** keep a private `BehaviorSubject<Todo[]>` in the service and expose `todos$ = this.subject.asObservable()`. Derive `visible$` with `combineLatest([todos$, filter$]).pipe(map(...))`. Show it with the `async` pipe.
- **Bigger apps:** NgRx Store, or the lighter NgRx SignalStore, gives the same pattern with dev tools and strict rules.
- **Save to an API instead of `localStorage`:** use an optimistic update. Change the signal first, call the API, and roll back if the call fails.
- **Edit a title on double-click:** keep an `editingId` signal. Show an input for that row, and save on Enter or blur.
- **AngularJS 1.x:** the list lives on `$scope` or in a service. `ng-repeat` with `track by todo.id` does the same job as `track`.

## Remember this

- One writable signal for the list. Everything else is `computed`.
- Change signals with `update` and a new array: spread, `map`, `filter`.
- `effect` is for syncing to the outside world, like `localStorage`. Do not use it to set other signals.

## Problem 2: Infinite scroll for an order list

An API returns orders page by page, 20 at a time: `GET /api/orders?page=1&pageSize=20` returns `{ items, hasMore }`. Show the first 20. When the user scrolls near the bottom, load the next 20 and add them to the list. Stop when there are no more. Show a loading line, and a Retry button on error.

## What the interviewer is checking

- Do you use `IntersectionObserver` instead of a scroll event that fires hundreds of times a second?
- Do you guard against loading the same page twice while a request is running?
- Do you stop when `hasMore` is false?
- Do you clean up the observer when the component is destroyed?
- Do you know what to do with 10,000 rows in the DOM?

## Think before you code

1. Put an empty `div` at the end of the list. Call it the **sentinel**, which means a guard that watches.
2. An **IntersectionObserver** is a browser API that tells you when an element enters the screen. When the sentinel comes into view, load the next page.
3. Use `rootMargin: '200px'` to start loading 200 px before the user reaches the end. The user waits less.
4. Keep `loading` and `hasMore` signals. `loadMore` returns at once if a load is running or nothing is left.
5. Create the observer in `afterNextRender`. That runs only in the browser, after the sentinel exists in the DOM. Disconnect it in `DestroyRef.onDestroy`.

## Solution

```typescript
// order-feed.component.ts (Angular 17.2+)
@Component({ selector: 'app-order-feed', templateUrl: './order-feed.component.html' })
export class OrderFeedComponent {
  private api = inject(OrderService);
  private destroyRef = inject(DestroyRef);
  private sentinel = viewChild.required<ElementRef<HTMLElement>>('sentinel');

  orders = signal<Order[]>([]);
  loading = signal(false);
  hasMore = signal(true);
  error = signal('');
  private page = 0;

  constructor() {
    afterNextRender(() => {                    // browser only, after the sentinel is in the DOM
      const observer = new IntersectionObserver(
        entries => { if (entries[0].isIntersecting) this.loadMore(); },
        { rootMargin: '200px' },               // start before the user reaches the very end
      );
      observer.observe(this.sentinel().nativeElement);
      this.destroyRef.onDestroy(() => observer.disconnect()); // no leak after the page closes
    });
  }

  loadMore() {
    if (this.loading() || !this.hasMore()) return;          // one request at a time, stop at the end
    this.loading.set(true);
    this.error.set('');
    this.api.getPage(this.page + 1, 20).subscribe({
      next: res => {
        this.page++;                                        // move forward only after success
        this.orders.update(list => [...list, ...res.items]);
        this.hasMore.set(res.hasMore);
        this.loading.set(false);
      },
      error: () => {
        this.error.set('Could not load more orders.');
        this.loading.set(false);                            // the same page can be tried again
      },
    });
  }
}
```

The template:

```html
@for (o of orders(); track o.id) {
  <div class="order">#{{ o.id }} - {{ o.customer }} - {{ o.total }}</div>
}

@if (loading()) { <p>Loading more...</p> }
@if (error()) { <p>{{ error() }} <button (click)="loadMore()">Retry</button></p> }
@if (!hasMore() && orders().length > 0) { <p>You have seen all orders.</p> }

<div #sentinel></div>
```

**Cost:** each load adds 20 items. The spread copy is O(n) for n loaded items. After many pages, the real cost is the number of DOM rows, not the array copy.

## Dry run

The API has 45 orders.

1. The page loads. The list is empty, so the sentinel is on screen. The observer fires. `loadMore` asks for page 1.
2. Page 1 returns orders 1 to 20 and `hasMore: true`. `page` becomes 1. The list pushes the sentinel below the screen.
3. The user scrolls. The sentinel comes within 200 px of the screen. The observer fires and asks for page 2.
4. The user scrolls fast and the observer fires again while page 2 is loading. `loading()` is true, so `loadMore` returns. No duplicate call.
5. Page 2 returns orders 21 to 40. Page 3 returns orders 41 to 45 and `hasMore: false`.
6. The sentinel fires again later. `hasMore()` is false, so `loadMore` returns. "You have seen all orders." shows.

## Edge cases

- **The first page does not fill the screen:** the sentinel stays visible. The observer fires only when visibility changes, so it does not fire again. Fix: after each load, if `hasMore` is true, call `observer.unobserve(el)` and then `observer.observe(el)`. Observing again sends a fresh notice. Or choose a page size that fills a tall screen.
- **Errors:** `page` moves forward only on success, so Retry asks for the same page again.
- **Rows added on the server while the user scrolls:** offset pages can repeat a row. Use keyset paging on the API: send the last order id and ask for rows after it.
- **Very long lists:** thousands of DOM rows make scrolling slow. Use Angular CDK virtual scroll, which keeps only the visible rows in the DOM.
- **Old zone.js apps:** if the screen does not update after a load, run the call inside `NgZone.run()`. With signals in recent versions, Angular schedules the update for you.

## Follow-up versions

- **RxJS version:** turn sentinel visibility into an observable, then use `exhaustMap` to load a page. `exhaustMap` ignores new triggers while a load runs, which replaces the `loading` guard. See [switchMap vs mergeMap vs concatMap vs exhaustMap](rxjs-flattening-operators.md).
- **Angular 2 to 16:** use `@ViewChild('sentinel')` and set up the observer in `ngAfterViewInit`. Disconnect it in `ngOnDestroy`. Use `*ngFor` with `trackBy`.
- **Older browsers or very old code:** `@HostListener('window:scroll')` with a check like `scrollY + innerHeight > scrollHeight - 200`, plus `throttleTime` to limit calls.
- **CDK virtual scroll:** `<cdk-virtual-scroll-viewport itemSize="48">` with `*cdkVirtualFor`. Listen to `scrolledIndexChange` to load the next page near the end.
- **The .NET API:** EF Core `Skip` and `Take` with `OrderByDescending(o => o.Id)`. Ask for `pageSize + 1` rows. If you get the extra row, `hasMore` is true, and you drop that row.

## Remember this

- Use a sentinel with `IntersectionObserver`, not a raw scroll event.
- Guard `loadMore` with `loading` and `hasMore`. Move `page` forward only after success.
- Create the observer in `afterNextRender` and disconnect it on destroy.
- For thousands of rows, use virtual scroll.
