# DOM, events and event delegation

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

An orders table has 2,000 rows. Each row has a "Delete" button, and the code adds a click listener to each one. The page gets slow. Rows added later by AJAX do not respond to clicks at all.

On another page, a user clicks "Delete" inside a clickable row. The delete runs, and then the row's click opens the details page too. The user sees both actions.

A third developer sets `innerHTML` with a customer's name. The name was `<img src=x onerror=alert(1)>`, and a script runs on the page. This is an XSS (cross-site scripting) attack.

All three are about the **DOM** and how **events** travel through it. Event delegation fixes the first problem. Knowing event phases fixes the second. Using `textContent` fixes the third.

## The idea in plain words

Think of a housing society with a security guard at the main gate.

- The society is the page. The buildings, floors and flats are elements inside elements. That is the **DOM tree**.
- A visitor walks in from the main gate to a flat. That is the **capture phase**: the event travels down from the top to the element.
- The visitor reaches the flat. That is the **target phase**.
- News of the visit then travels back up: flat, floor, building, gate. That is the **bubble phase**.
- Instead of a guard at every flat door, the society keeps one guard at the gate with a register. The guard checks which flat each visitor is for. That is **event delegation**: one listener on a parent handles events for all its children, even new ones.

The **DOM (Document Object Model)** is the tree of objects the browser builds from your HTML. JavaScript reads and changes the page through it.

An **event** is a signal that something happened, like a click, a key press or a form submit.

## How it works

### Finding and changing elements

1. `document.getElementById('total')` finds one element by id.
2. `document.querySelector('.order-row')` finds the first match for any CSS selector.
3. `document.querySelectorAll('.order-row')` finds all matches. It returns a **static** list: it does not change when the page changes.
4. `getElementsByClassName` returns a **live** list: it updates when elements are added or removed.
5. `textContent` sets plain text. `innerHTML` parses HTML, which is dangerous with user data.
6. `createElement`, `append` and `remove` add and remove elements.

### How an event travels

1. **Capture phase.** The event starts at `window` and moves down through each ancestor to the target.
2. **Target phase.** It reaches the element that was clicked. This is `event.target`.
3. **Bubble phase.** It moves back up through each ancestor to `window`.
4. A listener runs in the bubble phase by default. Pass `{ capture: true }` to run in the capture phase.
5. Inside a listener, `event.currentTarget` is the element the listener is attached to. `event.target` is the element where the event started.

```mermaid
flowchart TD
    W[window] -->|1 capture| D[document]
    D -->|capture| T[table]
    T -->|capture| R[tr row]
    R -->|2 target| B[button Delete]
    B -->|3 bubble| R2[tr row]
    R2 -->|bubble| T2[table: delegated listener runs here]
    T2 -->|bubble| D2[document]
```

### Controlling an event

| Method | What it does | Example |
| --- | --- | --- |
| `event.preventDefault()` | Stops the browser's default action | Stop a form from submitting, or a link from opening |
| `event.stopPropagation()` | Stops the event moving to other elements | Stop a button click from also clicking its row |
| `event.stopImmediatePropagation()` | Also stops other listeners on the same element | Rare; use with care |

### Event delegation

1. Add **one** listener to a parent that is always on the page, like the `<table>` or `<ul>`.
2. When a child is clicked, the event bubbles up to the parent.
3. In the listener, use `event.target.closest('selector')` to find which child was clicked.
4. If it is not one you care about, ignore it.

**Event delegation** means handling events of many children with one listener on their parent. It uses less memory, and it works for children added later.

Some events do **not** bubble: `focus`, `blur`, `mouseenter` and `mouseleave`. For delegation, use `focusin`, `focusout`, `mouseover` and `mouseout`, which do bubble.

## Code you would write at work

Event delegation on a table. One listener handles every row, including rows added later:

```javascript
const table = document.querySelector('#orders');

table.addEventListener('click', (event) => {
  const button = event.target.closest('button[data-action]'); // works even if the icon inside was clicked
  if (!button || !table.contains(button)) return;            // click was somewhere else

  const id = button.closest('tr').dataset.orderId;           // reads data-order-id
  if (button.dataset.action === 'delete') {
    event.stopPropagation();                                 // do not also open the row
    deleteOrder(id);
  }
});
```

Safe text, and the XSS bug to avoid:

```javascript
const cell = document.querySelector('#customer-name');

cell.textContent = customer.name;   // safe: shown as text, never run as HTML
// cell.innerHTML = customer.name;  // unsafe: a name with <img onerror=...> runs script
```

Listener options. `once`, `passive` and `signal` are common in modern code:

```javascript
const controller = new AbortController();

window.addEventListener('scroll', onScroll, {
  passive: true,              // promise not to call preventDefault, so scrolling stays smooth
  signal: controller.signal,  // remove the listener later with one call
});
button.addEventListener('click', showTip, { once: true }); // removed after the first click

controller.abort();           // removes every listener that used this signal
```

Stop a form from posting and handle it with JavaScript:

```javascript
form.addEventListener('submit', async (event) => {
  event.preventDefault();                         // no full page reload
  const data = Object.fromEntries(new FormData(form)); // reads every named field
  await fetch('/api/feedback', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
});
```

The same ideas in Angular. Angular adds and removes the listener for you:

```typescript
// Angular 17+ standalone component
@Component({
  selector: 'app-order-row',
  template: `
    <div class="order-row" (click)="open()">
      <span>{{ order().id }}</span>
      <button type="button" (click)="remove($event)">Delete</button>
    </div>
    <input (keyup.enter)="search()" />   <!-- key event filter: only Enter -->
  `,
  host: { '(document:keydown.escape)': 'close()' }, // listen on document; removed on destroy
})
export class OrderRowComponent {
  order = input.required<Order>();
  remove(event: MouseEvent) {
    event.stopPropagation(); // stop the row's (click) from also running
    // ...
  }
  open() {}
  search() {}
  close() {}
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| IE8 and older (very old WebForms pages) | `attachEvent('onclick', fn)` instead of `addEventListener`. No capture phase. `window.event` and `srcElement` instead of the event argument and `target`. | "Old IE had its own event model. jQuery hid those differences." |
| IE9 and later, all modern browsers | Standard `addEventListener`, capture and bubble phases, `target` and `currentTarget`. | "Since IE9 the DOM event API is the same everywhere." |
| jQuery (MVC 5 and WebForms) | `$('#orders').on('click', '.delete', fn)` does delegation. `return false` in a jQuery handler calls both `preventDefault` and `stopPropagation`. | "In jQuery, delegation is the second argument to `.on`." |
| Modern browsers | `closest()`, `append()`, `remove()`, listener options `once`, `passive` and `signal`, and `AbortController`. | "I remove many listeners at once with an AbortController signal." |
| AngularJS 1.x | `ng-click`, `ng-submit`, `ng-keyup`. Listeners added with plain JavaScript or jQuery needed `$scope.$apply()` to update the view. | "In AngularJS, outside listeners had to call `$apply`." |
| Angular 2 and later | `(click)` template bindings. `@HostListener` or the `host` property for host and global events. `Renderer2.listen` returns a function to remove the listener. With zone.js, each event triggers change detection. From Angular 21, new apps are zoneless by default. A template listener still tells Angular to check the view. | "Angular removes template listeners when the component is destroyed. I clean up any listener I add by hand." |

## Interview questions

### Q1. What is event bubbling and capturing?

**Say this first:** When you click an element, the event first travels down from `window` to the element. That is capturing. Then it reaches the element, and then it travels back up through every ancestor. That is bubbling. Listeners run in the bubble phase by default.

<details>
<summary>Deeper answer</summary>

Order for a click on a button inside a row inside a table:

1. Capture: `window`, `document`, `html`, `body`, `table`, `tr`.
2. Target: `button`.
3. Bubble: `tr`, `table`, `body`, `html`, `document`, `window`.

`addEventListener('click', fn, true)` or `{ capture: true }` runs `fn` in the capture phase. Capture is useful when a parent must see an event before the child can stop it, like closing a dropdown on any outside click.

</details>

**Follow-ups:**
- Which events do not bubble? (`focus`, `blur`, `mouseenter`, `mouseleave`.)
- What is the third argument to `addEventListener`? (`true` for capture, or an options object.)

**Avoid saying:** "Bubbling goes from the top down." Bubbling goes up, from the target to `window`.

### Q2. What is event delegation, and why use it?

**Say this first:** Event delegation means adding one listener on a parent instead of one on every child. The child's event bubbles up to the parent, and the parent checks `event.target` to see which child was clicked. It saves memory and works for children added later.

<details>
<summary>Deeper answer</summary>

Benefits:

- A table with 2,000 rows needs 1 listener, not 2,000.
- Rows added by AJAX work at once, with no new listeners.
- You do not need to remove listeners when rows are removed.

Use `event.target.closest('.row-button')`. The click may land on an icon or `<span>` inside the button, so `event.target` may not be the button itself.

In Angular you rarely need delegation by hand. `(click)` in an `@for` loop adds a listener per row, and Angular removes them when rows go away. For a very large list, you can still bind one `(click)` on the parent and read `data-*` attributes.

</details>

**Follow-ups:**
- Why does delegation not work with `focus`? (It does not bubble. Use `focusin`.)
- How did jQuery do delegation? (`$(parent).on('click', '.child', handler)`.)

**Avoid saying:** "Delegation means one handler calls another handler." It is about one listener on a parent.

### Q3. What is the difference between `event.target` and `event.currentTarget`?

**Say this first:** `event.target` is the element where the event started, the one actually clicked. `event.currentTarget` is the element the listener is attached to. In delegation, `currentTarget` is the parent, and `target` is the child.

<details>
<summary>Deeper answer</summary>

If a `<button>` holds an `<i>` icon and the user clicks the icon:

- A listener on the button sees `target` as the `<i>` and `currentTarget` as the `<button>`.
- That is why `target.closest('button')` is safer than checking `target.tagName`.

In a normal function listener, `this` is the same as `currentTarget`. In an arrow function, `this` is not, so use `currentTarget`.

</details>

**Follow-ups:**
- How do you find the row from a clicked button? (`event.target.closest('tr')`.)

**Avoid saying:** "They are always the same." They differ whenever the event bubbles.

### Q4. What is the difference between `preventDefault` and `stopPropagation`?

**Say this first:** `preventDefault` stops the browser's default action, like following a link or submitting a form. The event still bubbles. `stopPropagation` stops the event from reaching other elements, but the default action still happens.

<details>
<summary>Deeper answer</summary>

Examples:

- A "Save" button in a form that saves with AJAX: call `preventDefault` on the form's `submit` event, so the page does not reload.
- A "Delete" button inside a clickable row: call `stopPropagation`, so the row click does not run.
- Both at once: some code needs both. jQuery's `return false` does both. In plain `addEventListener`, `return false` does nothing.

Use `stopPropagation` with care. It can break outside listeners, like analytics or a "close dropdown on outside click" handler.

</details>

**Follow-ups:**
- What does `stopImmediatePropagation` add? (It also stops other listeners on the same element.)
- What is a passive listener? (A promise not to call `preventDefault`, so the browser can scroll without waiting.)

**Avoid saying:** "`return false` stops everything." That is true only in jQuery handlers and inline `onclick` attributes.

### Q5. What is the difference between `innerHTML`, `innerText` and `textContent`?

**Say this first:** `innerHTML` reads or sets HTML markup, so the browser parses it. `textContent` reads or sets plain text and is safe for user data. `innerText` is like `textContent` but respects CSS: it skips hidden text and is slower, because the browser must work out the layout.

<details>
<summary>Deeper answer</summary>

Setting `innerHTML` with user data is the most common cause of DOM-based XSS. If you must render HTML from users, clean it first with a sanitiser like DOMPurify.

Angular protects you by default. `{{ name }}` is always treated as text. `[innerHTML]="html"` is sanitised: Angular removes scripts and dangerous attributes. Only `bypassSecurityTrustHtml` turns this off, so use it only for HTML you fully trust.

In Razor, `@Model.Name` is HTML-encoded. `@Html.Raw(...)` is not, so it carries the same risk.

</details>

**Follow-ups:**
- How does Angular stop XSS? (Text interpolation, plus sanitising `[innerHTML]`, `[href]` and `[style]`.)
- What is the Razor equivalent of `innerHTML`? (`@Html.Raw`.)

**Avoid saying:** "`innerHTML` is fine if we trust our database." Data in the database can come from users.

### Q6. What is the difference between `DOMContentLoaded` and `load`?

**Say this first:** `DOMContentLoaded` fires when the HTML is parsed and the DOM is ready. It does not wait for images or stylesheets to finish. `load` fires on `window` when everything, including images and iframes, has loaded.

<details>
<summary>Deeper answer</summary>

Most setup code needs only the DOM, so `DOMContentLoaded` is enough. jQuery's `$(document).ready()` is like it.

Use `load` when you need image sizes, or for a page-level "all loaded" timing.

A script with `defer`, or a script at the end of `<body>`, already runs after the HTML is parsed. Then you do not need to wait for either event. Angular handles this itself: it starts after its scripts load.

</details>

**Follow-ups:**
- What do `async` and `defer` do on a script tag? (Both download without blocking. `defer` runs in order after parsing. `async` runs as soon as it downloads.) See [how the browser loads and renders a page](how-the-browser-loads-and-renders-a-page.md).

**Avoid saying:** "`DOMContentLoaded` waits for images." It does not.

### Q7. How do you handle DOM events in Angular, and why avoid touching the DOM directly?

**Say this first:** I use template event bindings like `(click)="save()"`, and the `host` property or `@HostListener` for events on the host or on `window`. I avoid `document.querySelector` and direct DOM changes. Angular may not know about them, they can break server-side rendering, and Angular already handles cleanup for its own listeners.

<details>
<summary>Deeper answer</summary>

- `(click)`, `(input)`, `(keyup.enter)`: template bindings. `$event` gives the native event.
- `host: { '(window:resize)': 'onResize()' }` or `@HostListener('window:resize')`: global events, removed when the component is destroyed. The Angular style guide now prefers the `host` property.
- `Renderer2.listen(target, event, handler)`: returns a function that removes the listener. Call it in `ngOnDestroy`, or register it with `DestroyRef`.
- `viewChild()` or `@ViewChild` with `ElementRef`: when you must reach a native element, like to set focus.

In a zone.js app, every event runs change detection. For events that fire very often, like `mousemove` or `scroll`, listen inside `NgZone.runOutsideAngular()`. Then re-enter the zone only when the screen must change.

</details>

**Follow-ups:**
- Does an Angular `@Output` event bubble like a DOM event? (No. Only the direct parent can listen to it.)
- How do you listen to a click outside a component? (A `document:click` host listener that checks `elementRef.nativeElement.contains(event.target)`.)

**Avoid saying:** "I use jQuery inside Angular components to handle clicks." It fights Angular's rendering.

### Q8. How do you create and listen to a custom event?

**Say this first:** Create it with `new CustomEvent('name', { detail: data, bubbles: true })` and send it with `element.dispatchEvent(event)`. Listen with `addEventListener('name', handler)` and read the data from `event.detail`.

<details>
<summary>Deeper answer</summary>

```javascript
const evt = new CustomEvent('cart-updated', {
  detail: { count: 3 },
  bubbles: true,        // custom events do not bubble unless you ask
});
cartIcon.dispatchEvent(evt);

document.addEventListener('cart-updated', e => console.log(e.detail.count));
```

This is useful for widgets that must talk without knowing each other, like in old jQuery pages or with Angular Elements (web components). Inside one Angular app, prefer `output()` or a shared service.

</details>

**Follow-ups:**
- What is the default for `bubbles` on a `CustomEvent`? (`false`.)

**Avoid saying:** "Custom events need a library." They are built into the browser.

### Q9. How do you add many elements to the page without making it slow?

**Say this first:** Build them off the page first, then add them in one step. Use a `DocumentFragment`, or build one HTML string from trusted data and set it once. Each DOM change can make the browser recalculate layout, so many small changes in a loop are slow.

<details>
<summary>Deeper answer</summary>

```javascript
const fragment = document.createDocumentFragment();
for (const o of orders) {
  const li = document.createElement('li');
  li.textContent = o.name;   // safe text
  fragment.append(li);       // not on the page yet, so no layout work
}
list.append(fragment);       // one change to the page
```

Also avoid reading layout values, like `offsetHeight`, right after each change in a loop. Mixing reads and writes forces the browser to recalculate layout again and again. This is called **layout thrashing**.

For long lists in Angular, use `track` in `@for` (or `trackBy` with `*ngFor`), and a virtual scroll like CDK `cdk-virtual-scroll-viewport`.

</details>

**Follow-ups:**
- What is the difference between reflow and repaint? (Reflow recalculates sizes and positions. Repaint redraws pixels. Reflow costs more.)

**Avoid saying:** "DOM changes are always cheap." The layout work after them is the cost.

## Mistakes in real projects

1. **A listener on every row.** Memory grows, and new rows do not work. Fix: one delegated listener on the table.
2. **Button click also triggers the row click.** Fix: `event.stopPropagation()` in the button handler, or check `event.target` in the row handler.
3. **`innerHTML` with user data.** It opens an XSS hole. Fix: use `textContent`, or sanitise with DOMPurify. In Angular, use interpolation.
4. **Listeners never removed.** A `window` scroll or resize listener added in a component keeps running after it is destroyed, and keeps the component in memory. Fix: use the `host` property or `@HostListener`, or remove it in `ngOnDestroy`.
5. **Heavy work in `scroll` or `mousemove` handlers.** The page stutters. Fix: `passive: true`, throttle the handler, and in Angular listen outside the zone.

## Compare with

| | Direct listener on each child | Event delegation on the parent |
| --- | --- | --- |
| Number of listeners | One per child | One |
| Works for children added later | No, you must add new listeners | Yes |
| Code to find the child | Not needed | `event.target.closest(...)` |
| Works for non-bubbling events | Yes | No; use `focusin` or `focusout` instead |
| Typical use | A few fixed buttons | Tables, lists and menus that change |

## Where I used this

- Did you have a jQuery or plain JavaScript table where new rows did not respond to clicks? How did you fix it?
- Did a click inside a row or card trigger two actions? Where did you add `stopPropagation`?
- Did a security scan or code review find `innerHTML` or `Html.Raw` with user data? What did you change?
- In Angular, did you add a `window` or `document` listener? How did you make sure it was removed?

## Remember this

- Event path: capture down, target, bubble up. Listeners run on bubble by default.
- Delegation: one listener on the parent plus `event.target.closest(...)`.
- `target` is where the event started; `currentTarget` is where the listener is.
- `preventDefault` stops the browser action; `stopPropagation` stops the travel.
- Use `textContent` for user data, never `innerHTML`.
