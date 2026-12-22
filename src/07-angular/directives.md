# Directives: built-in, custom attribute and structural

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

In a big app, twenty forms need the same thing: when the user presses Enter in a field, move focus to the next field. Developers copy the same key handler into twenty components. Later the rule changes, and someone must fix twenty places.

Another team needs to hide buttons based on the user's role. Each template has `*ngIf="user.roles.includes('Admin')"`, written a little differently each time. A **directive** puts this behaviour in one class, and every template reuses it with one attribute. Interviewers ask about directive types, and often ask you to write one.

## The idea in plain words

Think of stickers on courier parcels. A "Fragile" sticker does not change what is inside the box. It changes how everyone handles it. A "Hold at counter" sticker decides whether the parcel goes out at all. Directives are those stickers on HTML elements.

- An attribute directive is the "Fragile" sticker. It changes how an element looks or behaves.
- A structural directive is the "Hold at counter" sticker. It decides whether the element exists, or how many copies exist.

A **directive** is a class with `@Directive` that adds behaviour to an element in a template. A **component** is a directive that also has its own template.

## How it works

There are three kinds of directives.

1. **Components.** Directives with a template, like `<app-order-list>`.
2. **Attribute directives.** They change the look or behaviour of the element they sit on. Built-in examples are `ngClass`, `ngStyle` and `ngModel`. They do not add or remove elements.
3. **Structural directives.** They add or remove elements by creating views from a template. Built-in examples are `*ngIf`, `*ngFor` and `*ngSwitchCase`. The `*` is short for wrapping the element in an `<ng-template>`.

How a custom attribute directive works:

1. You give it a **selector**, usually an attribute in square brackets, like `[appAutofocus]`. Angular attaches the directive to every element that matches.
2. It reads values through inputs, just like a component.
3. It changes its own element through **host bindings** and **host listeners**. A host binding sets a property on the element. A host listener reacts to an event on the element.
4. It can get the element with `ElementRef`. To change the DOM safely, use `Renderer2` or host bindings rather than touching `nativeElement`. That keeps server-side rendering working.

How a custom structural directive works:

1. Angular gives it a **`TemplateRef`**, which is the HTML inside the `ng-template`.
2. It also gets a **`ViewContainerRef`**, which is the place in the DOM where views can be added.
3. It calls `viewContainer.createEmbeddedView(templateRef)` to show the HTML, and `viewContainer.clear()` to remove it.

```mermaid
flowchart LR
    T[Button with *appHasRole] --> W[Angular wraps it in ng-template]
    W --> D[HasRole directive gets TemplateRef and ViewContainerRef]
    D -->|role matches| C[createEmbeddedView: button appears]
    D -->|role does not match| X[clear: no button]
```

**Directive composition** (Angular 15 and later) lets a component or directive reuse other directives with `hostDirectives`. For example, a button component can always include a tooltip directive, without the user adding it in every template.

## Code you would write at work

A custom attribute directive with signal inputs and the `host` property (Angular 17.1 and later):

```typescript
@Directive({
  selector: '[appHighlight]',
  host: {
    '(mouseenter)': 'active.set(true)',                 // host listener
    '(mouseleave)': 'active.set(false)',
    '[style.backgroundColor]': 'active() ? color() : null', // host binding
  },
})
export class Highlight {
  color = input('yellow', { alias: 'appHighlight' });  // <p appHighlight="lightblue">
  protected active = signal(false);
}
```

The same with decorators (Angular 2 and later, very common in older code):

```typescript
@Directive({ selector: '[appHighlight]' })
export class HighlightDirective {
  @Input('appHighlight') color = 'yellow';
  @HostBinding('style.backgroundColor') bg: string | null = null;

  @HostListener('mouseenter') onEnter() { this.bg = this.color; }
  @HostListener('mouseleave') onLeave() { this.bg = null; }
}
```

A custom structural directive that shows content only for a role:

```typescript
@Directive({ selector: '[appHasRole]' })
export class HasRole {
  private templateRef = inject(TemplateRef);
  private viewContainer = inject(ViewContainerRef);
  private auth = inject(AuthService);
  role = input.required<string>({ alias: 'appHasRole' });

  constructor() {
    effect(() => {                                     // runs again when the role input changes
      this.viewContainer.clear();
      if (this.auth.hasRole(this.role())) {
        this.viewContainer.createEmbeddedView(this.templateRef);
      }
    });
  }
}

// Template: <button *appHasRole="'Admin'" (click)="deleteUser()">Delete</button>
```

The classic structural directive example, `appUnless` (the opposite of `*ngIf`):

```typescript
@Directive({ selector: '[appUnless]' })
export class UnlessDirective {
  private hasView = false;
  constructor(private templateRef: TemplateRef<unknown>, private vcr: ViewContainerRef) {}

  @Input() set appUnless(condition: boolean) {
    if (!condition && !this.hasView) {
      this.vcr.createEmbeddedView(this.templateRef);  // show when the condition is false
      this.hasView = true;
    } else if (condition && this.hasView) {
      this.vcr.clear();                               // remove when it becomes true
      this.hasView = false;
    }
  }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | `module.directive()` with `restrict` (E, A, C, M), `scope`, `link` and `compile`. Built-ins like `ng-if`, `ng-repeat`, `ng-show`, `ng-class`. | "AngularJS directives did everything, including what components do now." |
| Angular 2 to 14 | `@Directive` with `@Input`, `@HostBinding`, `@HostListener`, `ElementRef`, `Renderer2`. Declared in an NgModule. | "We wrote attribute directives with HostListener and declared them in a SharedModule." |
| Angular 15 to 16 | Standalone directives are stable. `hostDirectives` (directive composition) arrives in 15. `inject()` works in directives. | "We can compose directives on a host with hostDirectives." |
| Angular 17 to 19 | Signal `input()` works in directives. From Angular 19, directives are standalone by default. | "New directives are standalone and use signal inputs." |
| Angular 20 and later | The style guide prefers the `host` property over `@HostBinding` and `@HostListener`, and `[class.x]` over `ngClass`. `*ngIf`, `*ngFor` and `*ngSwitch` are deprecated, but custom structural directives are not. | "Structural directives as a feature are not deprecated. Only the three old built-ins are." |

## Interview questions

### Q1. What are the types of directives in Angular?

**Say this first:** There are three: components, attribute directives and structural directives. A component is a directive with a template. An attribute directive changes the look or behaviour of an element, like `ngClass`. A structural directive adds or removes elements, like `*ngIf` and `*ngFor`.

<details>
<summary>Deeper answer</summary>

Attribute directives work on their host element with host bindings and listeners. Structural directives work with `TemplateRef` and `ViewContainerRef` to create and remove views. Angular 17 added built-in control flow blocks, like `@if` and `@for`, which do the job of the built-in structural directives. You can still write custom structural directives, like a role check.

</details>

**Follow-ups:**
- What is the difference between a component and a directive?
- Name some built-in attribute directives. (`ngClass`, `ngStyle`, `ngModel`, `routerLinkActive`)

**Avoid saying:** "There are only two types, components and directives."

### Q2. How do you write a custom attribute directive?

**Say this first:** Create a class with `@Directive` and an attribute selector, like `[appHighlight]`. Read values with inputs. React to events with a host listener, and change the element with a host binding. In new code, put both in the `host` property of the decorator.

<details>
<summary>Deeper answer</summary>

Avoid changing `elementRef.nativeElement` directly. Direct DOM access does not work on the server during SSR, and it skips Angular's security checks. Use host bindings, or `Renderer2` methods like `addClass` and `setStyle`. If you want a default value from the attribute itself, alias the input to the selector name: `input('yellow', { alias: 'appHighlight' })`. Note that `<p appHighlight>` with no value passes an empty string, not the default.

</details>

**Follow-ups:**
- What is the difference between `ElementRef` and `Renderer2`?
- How do you pass a value to a directive?

**Avoid saying:** "Use `document.querySelector` inside the directive." It may find the wrong element and breaks SSR.

### Q3. How does a structural directive work?

**Say this first:** Angular wraps the element in an `ng-template`. The directive receives a `TemplateRef`, which is that HTML, and a `ViewContainerRef`, which is the place to put it. The directive calls `createEmbeddedView` to show it, and `clear` to remove it.

<details>
<summary>Deeper answer</summary>

`<button *appHasRole="'Admin'">` becomes `<ng-template [appHasRole]="'Admin'"><button>...</button></ng-template>`. The input name must match the selector, so the `*` value goes to the right input. You can pass context data to the template as the second argument of `createEmbeddedView`, like `*ngFor` does with `index`. For strong types in the template, add a static `ngTemplateContextGuard` method.

</details>

**Follow-ups:**
- Why can you put only one structural directive on an element?
- What is `ng-container`?

**Avoid saying:** "A structural directive hides the element with CSS." It adds and removes views.

### Q4. What is the difference between `@HostBinding`/`@HostListener` and the `host` property?

**Say this first:** Both bind to the host element. The decorators sit on class members. The `host` property lists all bindings and listeners in the `@Directive` or `@Component` decorator. The current style guide prefers the `host` property, but both work.

<details>
<summary>Deeper answer</summary>

```typescript
host: {
  'role': 'button',                    // static attribute
  '[class.active]': 'isActive()',      // binding
  '(keydown.enter)': 'activate()',     // listener
}
```

The `host` property keeps all host behaviour in one place. It works well with signals, because you can call them in the binding. The decorators are still common in older code, and you must know both.

</details>

**Follow-ups:**
- Can a host listener listen to `window` or `document`? (yes: `'(window:resize)': 'onResize()'`)

**Avoid saying:** "`@HostListener` is removed." It still works.

### Q5. What is the directive composition API?

**Say this first:** It lets a component or directive add other directives to its host with `hostDirectives`. So the behaviour is always there, without the user adding attributes. It came in Angular 15 and works with standalone directives.

<details>
<summary>Deeper answer</summary>

```typescript
@Component({
  selector: 'app-icon-button',
  hostDirectives: [
    { directive: Tooltip, inputs: ['appTooltip: tooltip'] }, // expose the input with a new name
  ],
  template: `<ng-content />`,
})
export class IconButton {}
```

Inputs and outputs of host directives are hidden unless you list them. This is a way to share behaviour without inheritance.

</details>

**Follow-ups:**
- Why prefer composition over a base class for shared behaviour?

**Avoid saying:** "Use inheritance to share directive behaviour." Inheritance works, but composition is clearer.

### Q6. What is the difference between `ngClass` and `[class.x]`?

**Say this first:** Both add CSS classes. `[class.active]="cond"` handles one class. `ngClass` takes an object, array or string for many classes. Since Angular 20, the style guide prefers class and style bindings, like `[class]="{ active: cond }"`, over `ngClass` and `ngStyle`.

<details>
<summary>Deeper answer</summary>

The `[class]` binding also accepts an object or a string, so you rarely need `ngClass` now. Plain bindings need no import and are a little faster. Angular 21 added optional migrations to move from `ngClass` and `ngStyle` to plain bindings. In old projects, `ngClass` is still everywhere, and it still works.

</details>

**Follow-ups:**
- How do you bind a style with a unit? (`[style.width.px]="w"`)

**Avoid saying:** "`ngClass` is deprecated." The style guide prefers bindings, but `ngClass` works.

### Q7. What is `exportAs`?

**Say this first:** `exportAs` gives a directive a name you can use in the template. Then a template reference variable can point to the directive, not the element. For example, `#f="ngForm"` gives you the form directive.

<details>
<summary>Deeper answer</summary>

```typescript
@Directive({ selector: '[appToggle]', exportAs: 'appToggle' })
export class Toggle { open = signal(false); flip() { this.open.update(v => !v); } }
```

```html
<button appToggle #t="appToggle" (click)="t.flip()">{{ t.open() ? 'Hide' : 'Show' }}</button>
```

Without `exportAs`, `#t` points to the DOM element.

</details>

**Follow-ups:**
- What does `#f="ngForm"` give you in a template-driven form?

**Avoid saying:** "`exportAs` exports the directive from the module."

## Mistakes in real projects

1. **Changing `nativeElement` directly.** It breaks SSR and can open XSS holes. Fix: use host bindings or `Renderer2`.
2. **Not cleaning up global listeners.** A directive adds `window.addEventListener` and never removes it. Fix: use a host listener like `'(window:scroll)'`, which Angular removes for you, or clean up with `DestroyRef`.
3. **Two structural directives on one element.** The build fails. Fix: wrap with `<ng-container>`.
4. **Role checks only on the client.** `*appHasRole` hides a button, but the API still allows the action. Fix: always check the role on the .NET API too. The directive is only for the screen.
5. **Copying the same behaviour into many components.** Fix: move it into one directive, or use `hostDirectives`.

## Compare with

| | Component | Attribute directive | Structural directive |
| --- | --- | --- | --- |
| Has its own template | Yes | No | No (uses the host's template) |
| Changes | Its own view | The look or behaviour of its element | Whether elements exist, and how many |
| Main tools | Template, inputs, outputs | Host bindings, host listeners, `Renderer2` | `TemplateRef`, `ViewContainerRef` |
| Example | `<app-cart>` | `ngClass`, `appHighlight` | `*ngIf`, `*appHasRole` |

## Where I used this

- Did you write a custom directive at work? What did it do: autofocus, a permission check, a number-only input?
- Did you use `@HostListener` for keyboard or scroll events? Did you clean up?
- Did you ever hide UI by role? How did the .NET API enforce the same rule?
- Did you replace copied code in many components with one directive?

## Remember this

- Three kinds: components, attribute directives, structural directives.
- Attribute directives use host bindings and listeners. New code uses the `host` property.
- Structural directives use `TemplateRef` and `ViewContainerRef`. The `*` means `ng-template`.
- Use `Renderer2` or bindings, not direct `nativeElement` changes.
- `hostDirectives` (Angular 15+) shares behaviour without inheritance.
