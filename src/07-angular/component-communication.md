# Component communication: inputs, outputs, queries and content projection

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

An order page has a list on the left and a details panel on the right. When the user clicks an order in the list, the panel must show it. When the user cancels the order in the panel, the list must change its status. The cart icon in the header, far away in the tree, must also update its count.

These are three different paths: parent to child, child to parent, and between components that are not related. Angular gives a tool for each. Interviewers ask "How do components talk to each other?" in almost every Angular round.

## The idea in plain words

Think of a family in one house. A parent gives pocket money to a child directly (an input). The child calls out "I need help" and the parent hears it (an output). Relatives in another city do not shout across the country. They use the family WhatsApp group that everyone has joined (a shared service).

**Component communication** means passing data and events between components. Parent to child uses inputs. Child to parent uses outputs. Unrelated components use a shared service.

## How it works

1. **Parent to child: inputs.** The child declares an input. The parent binds to it: `<app-order-details [order]="selected" />`. New code uses `input()`. Older code uses `@Input()`.
2. **Child to parent: outputs.** The child declares an output and emits an event. The parent listens: `(cancelled)="onCancel($event)"`. New code uses `output()`. Older code uses `@Output()` with `EventEmitter`.
3. **Both ways: model.** `model()` is an input the child can also change. The parent uses `[(value)]`.
4. **Parent reads the child directly: view queries.** `viewChild()` or `@ViewChild` gives the parent a reference to a child component or element in its own template. The parent can then call the child's methods.
5. **Parent passes HTML into the child: content projection.** The child template has `<ng-content>`. Whatever the parent puts between the child's tags appears there. `contentChild()` or `@ContentChild` reads projected content.
6. **Any component to any component: a shared service.** A service with `providedIn: 'root'` holds the state, as a signal or a `BehaviorSubject`. Any component can inject it, read the state and change it.
7. **Through the URL: the router.** Route parameters and query parameters pass an id from one page to another.

```mermaid
flowchart TD
    P[Parent: OrderPage] -->|"input: [order]"| C[Child: OrderDetails]
    C -->|"output: (cancelled)"| P
    P -.->|viewChild| C
    S[(CartService - signal)] --- H[Header cart icon]
    S --- C
```

## Code you would write at work

Signal inputs and outputs (Angular 17.1 and later; stable in Angular 19):

```typescript
@Component({
  selector: 'app-order-details',
  template: `
    <h3>Order {{ order().id }}</h3>
    <button (click)="cancel()" [disabled]="readOnly()">Cancel order</button>
  `,
})
export class OrderDetails {
  order = input.required<Order>();                         // the parent must pass this
  readOnly = input(false, { transform: booleanAttribute }); // lets the parent write just "readOnly"
  cancelled = output<number>();                            // tells the parent which order was cancelled

  cancel() { this.cancelled.emit(this.order().id); }
}

// Parent template:
// <app-order-details [order]="selected()" (cancelled)="onCancel($event)" />
```

The same with decorators (Angular 2 and later, still the most common in older code):

```typescript
export class OrderDetailsComponent implements OnChanges {
  @Input({ required: true }) order!: Order;    // "required" exists from Angular 16
  @Output() cancelled = new EventEmitter<number>();

  ngOnChanges(changes: SimpleChanges) {        // runs when the parent passes a new order
    if (changes['order']) { this.loadHistory(this.order.id); }
  }
}
```

A shared service for components that are not related:

```typescript
@Injectable({ providedIn: 'root' })            // one instance for the whole app
export class CartService {
  private readonly items = signal<CartItem[]>([]);
  readonly count = computed(() => this.items().length); // header reads this

  add(item: CartItem) { this.items.update(list => [...list, item]); } // new array, so readers update
}
```

Content projection with named slots:

```html
<!-- card.html: the child -->
<div class="card">
  <header><ng-content select="[card-title]" /></header>
  <ng-content />   <!-- everything else goes here -->
</div>

<!-- the parent -->
<app-card>
  <h3 card-title>Delivery address</h3>
  <p>12 MG Road, Pune</p>
</app-card>
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | Directive or component `bindings`: `<` one-way, `=` two-way, `@` string, `&` callback. `$scope.$emit` and `$broadcast` send events up and down. | "In AngularJS we used bindings with `<` and `&`, and sometimes `$broadcast`, which was hard to trace." |
| Angular 2 to 15 | `@Input`, `@Output` with `EventEmitter`, `@ViewChild`, `@ContentChild`, `ng-content`, and services with RxJS subjects. In Angular 8, `@ViewChild` needed a `static` flag. | "Inputs down, outputs up, services across." |
| Angular 16 | `@Input({ required: true })` and input `transform` (such as `booleanAttribute`). Route params can bind to inputs with `withComponentInputBinding()`. | "Required inputs give a build error if the parent forgets one." |
| Angular 17.1 to 18 | Signal-based `input()`, `model()`, `output()`, `viewChild()` and `contentChild()` arrive as previews. | "Inputs became signals, so we use `computed` instead of `ngOnChanges`." |
| Angular 19 and later | The signal-based APIs are stable. Migrations can convert `@Input`, `@Output` and queries. The decorators still work. | "New code uses `input()` and `output()`. Old decorators still work, and we can migrate with a schematic." |

## Interview questions

### Q1. How do components communicate in Angular?

**Say this first:** Parent to child with inputs. Child to parent with outputs. Unrelated components through a shared service that holds state as a signal or a BehaviorSubject. A parent can also call a child directly with `viewChild`, and pass HTML into it with `ng-content`.

<details>
<summary>Deeper answer</summary>

Pick by relationship. For a direct parent and child, use inputs and outputs, because they keep the child reusable. For siblings, lift the state up to the common parent, or use a service. For far-away components, use a service. For page to page, use route parameters. For app-wide complex state, a store like NgRx may fit.

</details>

**Follow-ups:**
- How do two sibling components share data?
- When would you use NgRx instead of a service?

**Avoid saying:** "Use `localStorage` to share data between components." That is for keeping data after a reload, not for communication.

### Q2. What is the difference between `@Input()` and `input()`?

**Say this first:** `@Input()` is a decorator on a plain property. `input()` returns a read-only signal, so you read it as `order()`. With signals, you can build `computed` values from inputs and do not need `ngOnChanges` or setters.

<details>
<summary>Deeper answer</summary>

```typescript
order = input.required<Order>();
total = computed(() => this.order().lines.reduce((s, l) => s + l.price, 0)); // updates when order changes
```

The child cannot set a signal input. If the child must change the value, use `model()`. Signal inputs also work well with OnPush and zoneless apps, because Angular knows exactly when they change. `input()` became stable in Angular 19.

</details>

**Follow-ups:**
- How do you react to an input change with decorators? (`ngOnChanges` or an input setter)
- What is `input.required`?

**Avoid saying:** "`input()` is just a new name for `@Input`." It returns a signal, which changes how you read and react to it.

### Q3. How do you react when an input value changes?

**Say this first:** With `@Input`, use `ngOnChanges`, which gives `SimpleChanges` with the old and new value. Or use a setter on the input. With `input()`, use `computed` for derived values, or `effect` for side effects.

<details>
<summary>Deeper answer</summary>

`ngOnChanges` runs only when the parent binds a new value. If the parent mutates the same object, the reference does not change, so `ngOnChanges` does not run. `SimpleChanges` has `previousValue`, `currentValue` and `firstChange`. A setter is simpler for one input:

```typescript
@Input() set orderId(id: number) { this.load(id); } // runs each time a new id comes
```

</details>

**Follow-ups:**
- Why did my child not update when I changed a property of the object? (same reference)

**Avoid saying:** "ngOnChanges runs on every change detection." That is `ngDoCheck`.

### Q4. What is `@ViewChild`, and when is it available?

**Say this first:** `@ViewChild` gives a component a reference to an element, directive or child component in its own template. It is ready in `ngAfterViewInit`, not in the constructor. With `{ static: true }`, it is ready in `ngOnInit`, but only if the element is not inside an `@if` or `*ngIf`.

<details>
<summary>Deeper answer</summary>

```typescript
@ViewChild(ChartComponent) chart!: ChartComponent;
ngAfterViewInit() { this.chart.redraw(); }

// Signal version, Angular 17.2 and later:
chart = viewChild(ChartComponent);   // Signal<ChartComponent | undefined>
```

`@ViewChildren` and `viewChildren()` return all matches, as a `QueryList` or a signal array. Prefer inputs and outputs. Use a view query when you must call a child's method, like `focus()` or `redraw()`.

</details>

**Follow-ups:**
- What is the difference between `ViewChild` and `ContentChild`?
- Why do I get `undefined` in `ngOnInit`?

**Avoid saying:** "ViewChild works in the constructor." The view does not exist yet.

### Q5. What is content projection?

**Say this first:** Content projection lets a parent pass HTML into a child component. The child puts `<ng-content>` where that HTML should appear. With `select`, you can have several slots, like a title slot and a body slot.

<details>
<summary>Deeper answer</summary>

This is how you build reusable cards, dialogs and tabs. The parent owns the projected content, so it binds to the parent's data. The child reads projected components with `@ContentChild` or `contentChild()`, which are ready in `ngAfterContentInit`. The child cannot render projected content twice, or create it later. For that, the parent passes an `ng-template`, and the child renders it with `ngTemplateOutlet`.

</details>

**Follow-ups:**
- What is `ng-template` and `ngTemplateOutlet`?
- What does `ngProjectAs` do?

**Avoid saying:** "ng-content copies the HTML." It moves the parent's content into the slot; it is created once.

### Q6. How do two unrelated components share data?

**Say this first:** Through a shared service with `providedIn: 'root'`. The service holds the state in a signal or a `BehaviorSubject`. One component calls a method to change it. Other components read it, and the screen updates.

<details>
<summary>Deeper answer</summary>

Keep the writable state private and expose a read-only view, like `asReadonly()` for a signal or `asObservable()` for a subject. This stops random components from changing the state. Use `BehaviorSubject` rather than `Subject`, because it gives the current value to new subscribers. If you use an observable, read it with the `async` pipe, or unsubscribe with `takeUntilDestroyed()`.

</details>

**Follow-ups:**
- Why `BehaviorSubject` and not `Subject`?
- How do you avoid memory leaks with subscriptions?

**Avoid saying:** "Use a global variable on `window`." It bypasses Angular and breaks testing.

### Q7. What does `EventEmitter` do, and should you use it in a service?

**Say this first:** `EventEmitter` is the class behind `@Output`. It extends RxJS `Subject`. Use it only for outputs. In services, use a `Subject`, `BehaviorSubject` or a signal instead.

<details>
<summary>Deeper answer</summary>

Angular's docs describe `EventEmitter` for component outputs only. The new `output()` function does not use `EventEmitter`. It returns an `OutputEmitterRef` with an `emit()` method. To turn an output into an observable, use `outputToObservable()` from `@angular/core/rxjs-interop`.

</details>

**Follow-ups:**
- Does an output event bubble up the DOM? (no, only the direct parent can listen)

**Avoid saying:** "Outputs bubble like DOM events." Angular outputs do not bubble.

### Q8. What is the difference between view queries and content queries?

**Say this first:** A view query finds things in the component's own template. A content query finds things the parent projected between its tags. View results are ready in `ngAfterViewInit`. Content results are ready in `ngAfterContentInit`.

<details>
<summary>Deeper answer</summary>

```typescript
// in <app-tabs>
header = viewChild<ElementRef>('header');   // in the tabs' own template
tabs = contentChildren(TabComponent);       // written by the parent inside <app-tabs>
```

With decorators, these are `@ViewChild` and `@ContentChildren`. A content query looks only at direct children by default. Set `descendants: true` to search deeper.

</details>

**Follow-ups:**
- What type does `@ContentChildren` return? (a `QueryList`)
- Why is a projected component not found with `viewChild`?

**Avoid saying:** "They are the same." They search different templates.

## Mistakes in real projects

1. **Mutating an input object.** The parent writes `order.status = 'Paid'`. The reference stays the same, so `ngOnChanges` and OnPush children do not update. Fix: pass a new object.
2. **Changing an input inside the child.** The parent's value and the child's value go out of sync. Fix: emit an output, or use `model()`.
3. **Using `@ViewChild` in `ngOnInit`.** It is `undefined`. Fix: use `ngAfterViewInit`, or `static: true` when the element is always there.
4. **A service that exposes a public `BehaviorSubject`.** Any component can call `next()`, so nobody knows who changed the state. Fix: keep it private and expose `asObservable()` and methods.
5. **Passing data through five levels of inputs.** Each middle component only forwards it. Fix: use a shared service for deep data.

## Compare with

| Need | Tool | Note |
| --- | --- | --- |
| Parent to child | `input()` / `@Input` | Keeps the child reusable |
| Child to parent | `output()` / `@Output` | Only the direct parent hears it |
| Both ways | `model()` / Input + `xChange` | Use for simple pickers and toggles |
| Parent calls the child | `viewChild()` / `@ViewChild` | Ready after view init |
| Pass HTML into a child | `ng-content` | Slots with `select` |
| Unrelated components | Service with a signal or BehaviorSubject | Keep the writable state private |

## Where I used this

- Think of one list and details screen. Which way did data flow, and which tools did you use?
- Did you share state through a service? Did it use a signal, a BehaviorSubject or NgRx?
- Did you build a reusable card or dialog with `ng-content`?
- Did a child ever not update because the parent mutated an object? How did you fix it?

## Remember this

- Inputs down, outputs up, services across.
- New code: `input()`, `output()`, `model()`, `viewChild()`. Stable since Angular 19.
- `@ViewChild` is ready in `ngAfterViewInit`. `@ContentChild` in `ngAfterContentInit`.
- `ngOnChanges` runs only for a new reference, not for a mutated object.
- Keep a service's writable state private. Expose read-only signals or observables.
