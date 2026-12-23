# Control flow: *ngIf, *ngFor and the new @if, @for, @switch

> Type: A · Level: Basic · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

Every screen shows some parts only sometimes, and repeats some parts for each item. For example:

- Show the error box only when the API fails.
- Show one row per order.
- Show a different badge for each status.

So templates need if, loop and switch.

For years Angular did this with directives: `*ngIf`, `*ngFor` and `ngSwitch`. Angular 17 added built-in blocks: `@if`, `@for` and `@switch`. Your next project may use either, so interviewers ask about both and why Angular changed.

## The idea in plain words

Think of a dabbawala sorting tiffins. If the box has a red mark, it goes to the office building (if). Each box on the cart goes to its own desk (for). The colour code decides which train it goes on (switch). He knows each box by the name on its lid, not by its place on the cart. That name is like `track` in `@for`.

**Control flow** in a template means showing, hiding and repeating parts of the HTML based on data. Old syntax uses structural directives with a `*`. New syntax uses blocks that start with `@`.

## How it works

**The old way: structural directives**

1. `*ngIf="cond"` adds the element when `cond` is true and removes it when false. The `*` is short for wrapping the element in an `ng-template`. An **`ng-template`** is a piece of HTML that Angular does not render until code asks for it.
2. `*ngIf="cond; else other"` shows another `ng-template` when false. `*ngIf="user$ | async as user"` stores the value in a local name.
3. `*ngFor="let item of items; trackBy: trackById; let i = index"` repeats the element. `trackBy` is optional.
4. `[ngSwitch]` with `*ngSwitchCase` and `*ngSwitchDefault` picks one branch.
5. They need `CommonModule`, or the single directive import, such as `NgIf`.
6. You can put only one structural directive on one element. For `*ngIf` plus `*ngFor`, wrap one in `<ng-container>`. An **`ng-container`** is a grouping tag that adds no element to the DOM.

**The new way: built-in blocks (Angular 17 and later)**

1. `@if (cond) { ... } @else if (other) { ... } @else { ... }`. Use `@if (user$ | async; as user)` to keep a value.
2. `@for (item of items; track item.id) { ... } @empty { ... }`. `track` is required. `@empty` shows when the list is empty.
3. Inside `@for`, you can use `$index`, `$count`, `$first`, `$last`, `$even` and `$odd`.
4. `@switch (value) { @case ('a') { ... } @default { ... } }`. A case never falls through to the next one. Newer versions let you write several `@case` lines above one block.
5. Blocks are part of the template language, so they need no import.
6. `@let name = expression;` (Angular 18.1 and later) stores a value in the template, to avoid repeating a long expression.

**What `track` does.** When the list changes, Angular uses the track key to match old rows with new rows. Rows with the same key are kept and moved. Only new keys create new DOM rows. Without a good key, Angular may destroy and rebuild every row. That loses focus and input text, and is slow.

```mermaid
flowchart LR
    L[New list from API] --> K{Same track key as before?}
    K -->|Yes| Keep[Keep the DOM row, move it if needed]
    K -->|No| New[Create a new row]
    Old[Keys no longer in the list] --> Del[Remove those rows]
```

## Code you would write at work

The new syntax (Angular 17 and later):

```html
@if (loading()) {
  <app-spinner />
} @else if (error()) {
  <p class="error">{{ error() }}</p>
} @else {
  <table>
    @for (order of orders(); track order.id; let i = $index) {
      <tr [class.odd]="$odd">
        <td>{{ i + 1 }}</td>
        <td>{{ order.customerName }}</td>
        <td>
          @switch (order.status) {
            @case ('Paid') { <span class="badge green">Paid</span> }
            @case ('Cancelled') { <span class="badge red">Cancelled</span> }
            @default { <span class="badge">Pending</span> }
          }
        </td>
      </tr>
    } @empty {
      <tr><td colspan="3">No orders yet.</td></tr>
    }
  </table>
}
```

The same with the old syntax (Angular 2 and later; deprecated since Angular 20):

```html
<app-spinner *ngIf="loading; else content"></app-spinner>
<ng-template #content>
  <p class="error" *ngIf="error">{{ error }}</p>
  <table *ngIf="!error">
    <tr *ngFor="let order of orders; trackBy: trackById; let i = index; let odd = odd"
        [class.odd]="odd">
      <td>{{ i + 1 }}</td>
      <td [ngSwitch]="order.status">
        <span *ngSwitchCase="'Paid'" class="badge green">Paid</span>
        <span *ngSwitchDefault class="badge">Pending</span>
      </td>
    </tr>
  </table>
</ng-template>
```

```typescript
trackById(index: number, order: Order) { return order.id; } // keep DOM rows when the list reloads
```

`@let` to avoid repeating an async pipe (Angular 18.1 and later):

```html
@let user = user$ | async;           <!-- one subscription, reused below -->
<h2>Hello {{ user?.name }}</h2>
<p>Plan: {{ user?.plan }}</p>
```

Moving an old app to the new syntax:

```bash
ng generate @angular/core:control-flow   # rewrites *ngIf, *ngFor and ngSwitch to @if, @for and @switch
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | `ng-if` (removes from DOM), `ng-show` (hides with CSS), `ng-repeat` with `track by`, `ng-switch`. | "ng-repeat with track by is the same idea as track in @for." |
| Angular 2 to 16 | `*ngIf`, `*ngFor` with optional `trackBy`, `[ngSwitch]`. `*ngIf` with `else` arrived in Angular 4. Need `CommonModule` or the single directive import. | "We used *ngIf with else and *ngFor with trackBy." |
| Angular 17 | Built-in `@if`, `@for`, `@switch` arrive as a developer preview. `track` is required. A migration schematic arrives. | "Angular 17 added built-in control flow." |
| Angular 18 to 19 | Control flow is stable. `@let` arrives in 18.1. | "The new blocks are the standard in new code." |
| Angular 20 and later | `*ngIf`, `*ngFor` and `*ngSwitch` are deprecated, but they still work in Angular 22. `ng update` to 21 runs the control flow migration if it was not done. Newer versions add more `@switch` features. | "The old directives are deprecated and will be removed in a future major version. New code uses @if and @for." |

## Interview questions

### Q1. What is the difference between `*ngIf` and `@if`?

**Say this first:** Both add or remove HTML based on a condition. `*ngIf` is a structural directive that you must import. `@if` is built into the template language, so it needs no import. `@if` also supports `@else if`, has better type narrowing, and is a bit faster.

<details>
<summary>Deeper answer</summary>

`*ngIf` needs an `ng-template` for the else part. `@if` writes `@else` right next to it, which is easier to read. Inside `@if (order) { }`, TypeScript knows `order` is not null, so `order.id` type-checks. The new blocks also make bundles a little smaller, because there is no directive code. `*ngIf` is deprecated since Angular 20.

</details>

**Follow-ups:**
- What does the `*` in `*ngIf` mean?
- How do you store the result of an async pipe in `@if`? (`@if (data$ | async; as data)`)

**Avoid saying:** "`@if` hides the element with CSS." Like `*ngIf`, it removes it from the DOM.

### Q2. Why is `track` required in `@for`?

**Say this first:** `track` tells Angular how to know each item, usually by its id. When the list changes, Angular keeps the rows whose key did not change and only creates or removes the rest. Making it required stops the common performance bug of re-creating every row.

<details>
<summary>Deeper answer</summary>

With old `*ngFor` and no `trackBy`, Angular matched items by object reference. After an API reload, every object is new, so every row was destroyed and created again. Users lost focus and typed text, and big tables were slow. With `track order.id`, rows stay. Use `track $index` only for static lists that never reorder. If two items have the same key, Angular warns in dev mode.

</details>

**Follow-ups:**
- When is `track $index` OK?
- What is `trackBy` in `*ngFor`?

**Avoid saying:** "`track` sorts the list." It only identifies items.

### Q3. What does the `*` in `*ngIf` mean?

**Say this first:** The `*` is short syntax. Angular wraps the element in an `<ng-template>` and passes it to the directive. The directive then decides when to create the view from that template.

<details>
<summary>Deeper answer</summary>

```html
<p *ngIf="show">Hi</p>
<!-- becomes -->
<ng-template [ngIf]="show"><p>Hi</p></ng-template>
```

That is why only one `*` directive fits on one element. Angular cannot wrap the same element in two templates. Use `<ng-container>` to add a second level without adding a DOM element.

</details>

**Follow-ups:**
- What is `ng-container`?
- Can you write your own structural directive? (yes, with `TemplateRef` and `ViewContainerRef`)

**Avoid saying:** "The star means the directive is required."

### Q4. What is the difference between `*ngIf` and hiding with CSS?

**Say this first:** `*ngIf` and `@if` remove the element and destroy the component inside. CSS like `[hidden]` or `display: none` keeps it in the DOM and keeps it alive. Use removal for heavy or rarely shown parts. Use CSS for parts that toggle often and are cheap to keep.

<details>
<summary>Deeper answer</summary>

When `@if` becomes false, the inner component's `ngOnDestroy` runs and its state is lost. When it becomes true again, a fresh component is created and `ngOnInit` runs again. That can call the API again. With `[hidden]`, the component stays, keeps its state and its subscriptions keep running. In AngularJS this was `ng-if` versus `ng-show`.

</details>

**Follow-ups:**
- Which is better for tabs? (depends: keep heavy tabs removed; keep form tabs alive so data stays)

**Avoid saying:** "They are the same, just different syntax."

### Q5. What variables can you use inside `@for`?

**Say this first:** `$index`, `$count`, `$first`, `$last`, `$even` and `$odd`. You can rename them with `let`, like `let i = $index`. You can also add an `@empty` block for an empty list.

<details>
<summary>Deeper answer</summary>

In old `*ngFor`, the same values were `index`, `count`, `first`, `last`, `even` and `odd`, exported with `let i = index`. The `@empty` block replaces the old pattern of an extra `*ngIf="items.length === 0"`. Renaming matters in nested loops, where inner `$index` hides the outer one.

</details>

**Follow-ups:**
- How do you get the outer index in a nested `@for`? (`let outer = $index` on the outer loop)

**Avoid saying:** "You must compute the index yourself."

### Q6. How do you migrate an app from the old syntax?

**Say this first:** Run `ng generate @angular/core:control-flow`. It rewrites `*ngIf`, `*ngFor` and `ngSwitch` to the new blocks. Then review the diff, check that each `@for` has a good `track` key, and run the tests.

<details>
<summary>Deeper answer</summary>

The schematic uses `trackBy` functions when they exist. When there was no `trackBy`, it may use a fallback, like the object itself or the index. Replace that with a real id where you can. You can run it on one folder at a time with its path option. After the migration, remove unused `NgIf` and `NgFor` imports. `ng update` to Angular 21 also runs this migration if it was not done.

</details>

**Follow-ups:**
- Will the old syntax stop working? (deprecated since 20, still there in 22; removal is planned for a future major version)

**Avoid saying:** "We must rewrite every template by hand."

### Q7. What is `@let`?

**Say this first:** `@let` declares a read-only variable in a template, like `@let total = cart().total;`. It helps when you would repeat a long expression or an async pipe many times. It came in Angular 18.1.

<details>
<summary>Deeper answer</summary>

The value updates each time the template is checked. It is visible only after its declaration and inside the same block and its children. You cannot assign to it from an event. Keep real logic in the class or a `computed` signal. Use `@let` only for small template conveniences.

</details>

**Follow-ups:**
- What did people do before `@let`? (`*ngIf="x$ | async as x"`, or a field in the class)

**Avoid saying:** "`@let` lets you change variables in the template." It is read-only.

## Mistakes in real projects

1. **No `trackBy` in old `*ngFor`.** Every reload rebuilds every row, and typed text is lost. Fix: add `trackBy` with the id, or use `@for` with `track item.id`.
2. **`track $index` on a list that reorders or deletes.** Rows keep the wrong state, such as a ticked checkbox on the wrong row. Fix: track by a real id.
3. **Two structural directives on one element.** `*ngIf` and `*ngFor` together give a build error. Fix: use `<ng-container>` or the new blocks.
4. **Many async pipes on the same observable.** Each `| async` subscribes again, so the API may be called many times. Fix: use `@if (x$ | async; as x)`, `@let`, or `toSignal`.
5. **Using `@if` for tabs with forms.** Switching tabs destroys the form, and typed data is lost. Fix: keep the form alive with `[hidden]`, or keep state in a service.

## Compare with

| | Old directives | New blocks |
| --- | --- | --- |
| If | `*ngIf="x; else y"` | `@if (x) { } @else { }` |
| Loop | `*ngFor="let i of list; trackBy: fn"` | `@for (i of list; track i.id) { } @empty { }` |
| Switch | `[ngSwitch]`, `*ngSwitchCase` | `@switch`, `@case`, `@default` |
| Import needed | Yes (`CommonModule` or `NgIf`, `NgFor`) | No |
| Tracking | Optional `trackBy` | Required `track` |
| Status | Deprecated since Angular 20 | Stable since Angular 18 |

## Where I used this

- Does your project use `*ngIf` and `*ngFor`, or the new blocks? Did you run the migration?
- Did you ever see a table lose typed values or flicker on reload? Was `trackBy` missing?
- Did you ever choose `[hidden]` over `*ngIf` to keep a component alive? Why?
- Did you hit the "one structural directive per element" error? How did you fix it?

## Remember this

- New: `@if`, `@for`, `@switch`, `@let`. No import needed. Stable since Angular 18.
- `@for` needs `track`. Track by a real id, not `$index`, when the list can change.
- `*` means "wrap in `ng-template`". Only one per element; use `ng-container` for more.
- `*ngIf`, `*ngFor`, `*ngSwitch` are deprecated since 20 but still work in 22.
- Migrate with `ng generate @angular/core:control-flow`.
