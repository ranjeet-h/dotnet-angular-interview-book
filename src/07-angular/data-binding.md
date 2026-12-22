# Data binding: interpolation, property, event and two-way

> Type: A · Level: Basic · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A form shows a customer's name. The user changes it. The class must know the new value. When the API returns a new discount, the screen must show it. Without a framework, you write code for each direction: read the input box, then set the text of a label.

**Data binding** is how Angular connects the class and the template, so you do not write that glue code. Interviewers ask about the four kinds in almost every Angular round, often as the first question.

## The idea in plain words

Think of a bank token display board. The counter clerk presses a button (the class changes a value), and the board shows the new token number (the screen updates). That is one-way, from class to screen. When a customer presses "call me" at a kiosk, a message goes to the clerk (an event, from screen to class). A two-way system does both: the board shows the value, and a change on the board goes back to the clerk.

**Data binding** links values in the component class to the template. Data can flow from class to view, from view to class, or both ways.

## How it works

Angular has four kinds of binding.

1. **Interpolation** `{{ value }}` shows a value as text. Angular turns the result into a string.
2. **Property binding** `[property]="value"` sets a DOM property or a component input. For example, `[disabled]="isSaving"`.
3. **Event binding** `(event)="handler()"` calls a method when an event happens, like a click. `$event` holds the event object.
4. **Two-way binding** `[(value)]="field"` joins property and event binding. People call `[()]` "banana in a box". With form inputs, you use `[(ngModel)]`, which needs `FormsModule`.

```mermaid
flowchart LR
    C[Component class] -->|"{{ }} and [ ]"| V[Template / DOM]
    V -->|"( )"| C
    C <-->|"[( )]"| V
```

There are three special property bindings:

- **Attribute binding** `[attr.colspan]="cols"` sets an HTML attribute. Use it when no DOM property has that name, like `colspan` or `aria-label`.
- **Class binding** `[class.active]="isActive"` adds or removes one CSS class.
- **Style binding** `[style.width.px]="width"` sets one style, with a unit.

An **HTML attribute** is what you write in the HTML. A **DOM property** is the live value on the element object in JavaScript. For example, the `value` attribute is only the starting value of an input box. The `value` property changes as the user types. Angular property binding sets the property.

Template expressions have rules. They should be fast and have no side effects. You cannot use `new`, `++` or assignments in a binding. Event bindings are the place for actions. With signals, you call the signal in the template: `{{ count() }}`.

## Code you would write at work

All four kinds in one template (Angular 17 and later, with signals):

```typescript
@Component({
  selector: 'app-customer-form',
  imports: [FormsModule],                          // needed for [(ngModel)]
  template: `
    <h2>Edit {{ name() }}</h2>                      <!-- interpolation -->

    <input [(ngModel)]="email" name="email" />      <!-- two-way with a plain field -->

    <!-- property, class and event binding on one button -->
    <button [disabled]="saving()" [class.busy]="saving()" (click)="save()">Save</button>

    <!-- key filter: the handler runs only for Enter -->
    <input #box (keyup.enter)="search(box.value)" />

    <!-- aria-label is an attribute, so use attr. -->
    <button [attr.aria-label]="closeLabel" (click)="close()">X</button>
  `,
})
export class CustomerForm {
  name = signal('Asha');
  email = '';
  saving = signal(false);
  closeLabel = 'Close form';

  save() { this.saving.set(true); }
  search(text: string) { console.log(text); }
  close() { this.saving.set(false); }
}
```

Your own two-way binding with `model()` (Angular 17.2 and later):

```typescript
@Component({
  selector: 'app-quantity',
  template: `<button (click)="qty.set(qty() - 1)">-</button> {{ qty() }}
             <button (click)="qty.set(qty() + 1)">+</button>`,
})
export class Quantity {
  qty = model(1);                                   // the parent can bind [(qty)]
}

// Parent template: <app-quantity [(qty)]="cartQty" />
```

The older way to build two-way binding (any Angular 2 and later):

```typescript
@Input() qty = 1;
@Output() qtyChange = new EventEmitter<number>();   // the name must be input name + "Change"

increment() { this.qty++; this.qtyChange.emit(this.qty); }
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | `{{ }}`, `ng-bind`, `ng-model` (two-way), `ng-click`. Two-way binding works through watchers and the digest cycle. `::value` gives one-time binding (1.3 and later). | "AngularJS made two-way binding the default, which got slow with many watchers." |
| Angular 2 to 16 | The four kinds: `{{ }}`, `[ ]`, `( )`, `[( )]`. Custom two-way binding uses `@Input() x` plus `@Output() xChange`. | "Angular made one-way the default and two-way opt-in." |
| Angular 16 to 17 | Signals arrive. Templates read them with `()`, like `{{ count() }}`. `model()` arrives in 17.2 for two-way binding with signals. | "With signals, `[(value)]` can bind to a signal, and `model()` replaces the Input plus Output pair." |
| Angular 20 and later | Templates accept more JavaScript syntax, such as template literals, `**` and the `in` operator. Angular 22 adds more. The style guide prefers `[class.x]` and `[style.x]` over `ngClass` and `ngStyle`. | "Template syntax keeps growing. Check the docs for your version before using new syntax." |

## Interview questions

### Q1. What are the types of data binding in Angular?

**Say this first:** There are four. Interpolation `{{ }}` and property binding `[ ]` send data from the class to the view. Event binding `( )` sends events from the view to the class. Two-way binding `[( )]` does both.

<details>
<summary>Deeper answer</summary>

Interpolation is a short form of property binding to text. `<img src="{{ url }}">` and `<img [src]="url">` do the same thing. Two-way binding is a short form: `[(qty)]="x"` means `[qty]="x" (qtyChange)="x = $event"`. Also mention attribute, class and style bindings as special property bindings.

</details>

**Follow-ups:**
- Why is it called "banana in a box"?
- What is `$event`?

**Avoid saying:** "There are two types, one-way and two-way." Name all four.

### Q2. What is the difference between interpolation and property binding?

**Say this first:** Both send data from the class to the view. Interpolation always turns the value into a string and is used for text. Property binding can pass any type, like a boolean, an object or an array. So use property binding for `[disabled]` or a component input that takes an object.

<details>
<summary>Deeper answer</summary>

`<button disabled="{{ isSaving }}">` sets the string "false" or "true". The `disabled` property becomes true for any non-empty string, so the button stays disabled. `<button [disabled]="isSaving">` passes the real boolean. For child components, `[order]="selectedOrder"` passes the object itself.

</details>

**Follow-ups:**
- When would you use attribute binding instead?

**Avoid saying:** "They are exactly the same." The string conversion matters.

### Q3. What is the difference between an HTML attribute and a DOM property?

**Say this first:** An attribute is written in the HTML and sets the starting value. A property is the live value on the DOM element. Angular property binding sets properties, not attributes. For attributes with no matching property, like `colspan` or ARIA attributes, use `[attr.name]`.

<details>
<summary>Deeper answer</summary>

For an input box, the `value` attribute stays as the first value. The `value` property changes as the user types. Some attributes have a property with a different name. The `colspan` attribute is the `colSpan` property, so `[colspan]` fails. Some have no property at all, like most `aria-*` attributes. That is why `[attr.colspan]` and `[attr.aria-label]` exist.

</details>

**Follow-ups:**
- How do you bind an `aria-label`?

**Avoid saying:** "Attribute and property are the same thing."

### Q4. How does two-way binding work, and how do you make your own?

**Say this first:** Two-way binding is a property binding plus an event binding. For your own component, you add an input called `x` and an output called `xChange`. In Angular 17.2 and later, you use `model()`, which creates both for you.

<details>
<summary>Deeper answer</summary>

With `model()`:

```typescript
selected = model<string>('');   // parent writes [(selected)]="city"
pick(c: string) { this.selected.set(c); } // set() updates the parent too
```

Without `model()`, you need `@Input() selected` and `@Output() selectedChange = new EventEmitter<string>()`. The output name must be the input name plus `Change`, or `[( )]` will not work.

</details>

**Follow-ups:**
- Why does `[(ngModel)]` need `FormsModule`?
- What is the difference between `model()` and `input()`? (an input is read-only inside the child; a model can be set by the child)

**Avoid saying:** "Two-way binding is a separate mechanism." It is sugar over `[ ]` and `( )`.

### Q5. Why should you not call a method in a template binding?

**Say this first:** In zone-based apps, Angular runs template expressions on every change detection cycle. A method like `{{ getTotal() }}` runs every time, even if nothing changed. If it is slow, the page becomes slow. Use a computed signal, a pure pipe or a precomputed field instead.

<details>
<summary>Deeper answer</summary>

```typescript
total = computed(() => this.items().reduce((s, i) => s + i.price, 0)); // runs only when items change
```

A `computed` signal caches its value. It runs again only when a signal it reads changes. A pure pipe also runs only when its input reference changes. Calling a signal, like `{{ total() }}`, is fine. It only reads a cached value.

</details>

**Follow-ups:**
- What is a pure pipe?
- How does OnPush help here?

**Avoid saying:** "Function calls in templates are always bad." Calling a signal is fine, and a cheap function is fine too.

### Q6. How do you listen to only the Enter key?

**Say this first:** Use a key event filter: `(keyup.enter)="search()"`. Angular calls the handler only for the Enter key. You can also combine keys, like `(keydown.control.s)`.

<details>
<summary>Deeper answer</summary>

To read the value, use a template reference variable:

```html
<input #box (keyup.enter)="search(box.value)" />
```

The `#box` gives you the input element inside the template. This avoids reading `$event.target` and its type casting.

</details>

**Follow-ups:**
- What is a template reference variable?

**Avoid saying:** "You must check `event.keyCode` in the handler." That works but is the old, longer way.

### Q7. Is binding to `[innerHTML]` safe?

**Say this first:** Angular sanitizes values bound to `[innerHTML]`. It removes dangerous parts, like `<script>` tags and `onclick` attributes. So it is safe against most XSS. Do not turn that off with `bypassSecurityTrustHtml` unless you trust the source.

<details>
<summary>Deeper answer</summary>

**XSS (cross-site scripting)** means an attacker gets their script to run in your user's browser. Interpolation is always safe, because Angular escapes the text. With `[innerHTML]`, Angular sanitizes and logs a warning in dev mode when it removes something. `DomSanitizer.bypassSecurityTrustHtml` skips this check, so use it only for HTML your own team controls.

</details>

**Follow-ups:**
- What other contexts does Angular sanitize? (URLs, styles, resource URLs)

**Avoid saying:** "Angular never sanitizes, you must do it yourself."

## Mistakes in real projects

1. **`disabled="{{ flag }}"`.** The string "false" still disables the button. Fix: use `[disabled]="flag"`.
2. **Heavy methods in bindings.** `{{ calculateTax() }}` runs on every cycle. Fix: use `computed`, a pure pipe or a field.
3. **`[(ngModel)]` without `FormsModule`.** The build says "Can't bind to 'ngModel'". Fix: import `FormsModule` in the component or module.
4. **Mutating an object and expecting an OnPush child to update.** `order.status = 'Paid'` keeps the same reference. Fix: pass a new object, like `{ ...order, status: 'Paid' }`, or use signals.
5. **Using `ngModel` inside a reactive form.** Mixing `formControlName` and `ngModel` causes warnings and confusing bugs. Fix: pick one form style per form.

## Compare with

| | One-way binding | Two-way binding |
| --- | --- | --- |
| Syntax | `{{ }}`, `[ ]`, `( )` | `[( )]` |
| Direction | Class to view, or view to class | Both ways |
| Default in | Angular | AngularJS (`ng-model`) |
| Good for | Most of the UI | Form fields and simple pickers |
| Risk | Little | Hard to trace who changed a value in big forms |

## Where I used this

- Which binding do you use most? Show one template from your project with all four.
- Did you ever see the `disabled="{{ }}"` bug, or a method in a template that made a page slow?
- Did you build a custom component with two-way binding? Did you use `@Input`/`@Output` or `model()`?
- Did you ever need `[attr.]` binding for ARIA attributes?

## Remember this

- Four kinds: `{{ }}` text, `[ ]` property, `( )` event, `[( )]` two-way.
- Property binding sets DOM properties. Use `[attr.x]` when there is no property.
- Two-way is `[x]` plus `(xChange)`. In new code, use `model()`.
- `[(ngModel)]` needs `FormsModule`.
- Do not put slow methods in bindings. Use `computed` or a pure pipe.
