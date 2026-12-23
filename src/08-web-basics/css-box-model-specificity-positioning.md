# CSS: box model, specificity and positioning

> Type: A · Level: Basic · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A developer sets a card to `width: 300px` and adds `padding: 20px`. Now the card is 340 pixels wide, and the last card in the row drops to the next line. Nobody knows why.

Another developer changes a button colour in `styles.css`. Nothing happens. They add `!important`, and it works. A month later the file has 80 `!important` rules, and every change breaks something else.

A third developer makes a dropdown with `position: absolute`. It opens in the top corner of the page, not under the button.

All three bugs come from three core ideas: the **box model**, **specificity** and **positioning**. Interviewers ask about them because they show if you really understand CSS.

## The idea in plain words

Think of a gift box sent by courier.

- The **content** is the gift itself.
- The **padding** is the bubble wrap around the gift, inside the box.
- The **border** is the cardboard box.
- The **margin** is the empty space the courier keeps between this box and the next box on the shelf.

The **box model** says every HTML element is a rectangle made of these four layers: content, padding, border and margin.

**Specificity** is how the browser picks a winner when two CSS rules style the same element. Think of a bank token number. A higher token category is served first, no matter who came in first.

**Positioning** decides where a box sits: in the normal flow of the page, or moved to a fixed place.

## How it works

### The box model

1. Every element has content, padding, border and margin, from inside to outside.
2. By default, `width` sets only the content width. This is `box-sizing: content-box`.
3. So the total width is: width + left and right padding + left and right border.
4. With `box-sizing: border-box`, `width` includes padding and border. A 300 px box stays 300 px.
5. Margin is always outside the box. It is never part of the width.

```text
content-box:  width 300 + padding 2×20 + border 2×1 = 342 px on screen
border-box:   width 300 (padding and border fit inside) = 300 px on screen
```

**Margin collapsing** is a special rule. When two block boxes sit one above the other, their vertical margins do not add up. The larger margin wins. A 20 px bottom margin above a 30 px top margin gives a 30 px gap, not 50 px. This does not happen for left and right margins. It also does not happen inside flex or grid containers.

### Specificity

When rules clash, the browser decides in this order. This order is called the **cascade**.

1. **Importance.** A declaration with `!important` beats normal ones.
2. **Cascade layers.** In newer CSS, rules in a later `@layer` beat rules in an earlier one. Rules outside any layer beat rules in layers.
3. **Specificity.** The more specific selector wins.
4. **Order.** If all else is equal, the rule written last wins.

Specificity is counted as three numbers (A, B, C). Compare A first, then B, then C.

| Part | What counts | Example | Score |
| --- | --- | --- | --- |
| A | ID selectors | `#menu` | (1, 0, 0) |
| B | Classes, attributes, pseudo-classes | `.active`, `[type="text"]`, `:hover` | (0, 1, 0) each |
| C | Elements and pseudo-elements | `div`, `li`, `::before` | (0, 0, 1) each |
| None | `*`, and combinators like `>`, `+`, space | `*` | (0, 0, 0) |

Inline styles, like `style="color: red"`, beat any selector. Only `!important` beats an inline style.

Two worked examples:

- `#nav .item a` is (1, 1, 1).
- `.nav .item a:hover` is (0, 3, 1).

The first one wins, because A is 1 against 0. Even ten classes never beat one ID.

### Inheritance

Some properties pass from parent to child. This is **inheritance**. Text properties like `color`, `font-family` and `line-height` inherit. Box properties like `margin`, `padding`, `border` and `width` do not.

You can control it with the keywords `inherit`, `initial`, `unset` and `revert`.

### Positioning

| Value | Stays in the page flow? | Moves relative to | Common use |
| --- | --- | --- | --- |
| `static` (default) | Yes | Nothing. `top` and `left` do nothing | Normal content |
| `relative` | Yes, its space is kept | Its own normal place | Small nudges, and a parent for absolute children |
| `absolute` | No, other content fills its space | The nearest ancestor that is not `static` | Dropdowns, badges, tooltips |
| `fixed` | No | The browser window (viewport) | Sticky headers, chat buttons |
| `sticky` | Yes, until you scroll past a point | Its scroll container | Table headers that stay on top while you scroll |

The ancestor that an absolute box measures from is its **containing block**. If no ancestor is positioned, the box measures from the page itself. That is why a dropdown flies to the top corner.

```mermaid
flowchart TD
    A[Element has position: absolute] --> B{Is the parent positioned? relative, absolute, fixed or sticky}
    B -->|Yes| C[Place it inside the parent]
    B -->|No| D{Check the next ancestor up}
    D -->|Found one| C
    D -->|Reached the top| E[Place it relative to the page]
```

### z-index and stacking

`z-index` sets which box is on top when boxes overlap. A higher number is in front. It works on positioned elements, and on flex and grid items.

A **stacking context** is a group of layers that move together. A child can never go above something outside its group, however high its `z-index` is. New stacking contexts are created by `position` with a `z-index`, `opacity` below 1, `transform`, `filter` and some other properties.

## Code you would write at work

A safe reset that most projects use. Bootstrap and many Angular starter projects include something like it:

```css
/* Make width include padding and border, for every element */
*,
*::before,
*::after {
  box-sizing: border-box;
}

.card {
  width: 300px;     /* stays 300px on screen */
  padding: 20px;
  border: 1px solid #ccc;
  margin-bottom: 16px; /* space outside the card */
}
```

A dropdown that opens under its button:

```css
.dropdown {
  position: relative;       /* the menu measures from here */
}

.dropdown-menu {
  position: absolute;
  top: 100%;                /* right below the button */
  left: 0;
  z-index: 1000;            /* above the page content */
}

.table-head th {
  position: sticky;
  top: 0;                   /* sticks when it reaches the top while scrolling */
  background: white;        /* so rows do not show through */
}
```

Keep specificity low and even. Classes are easier to override than IDs:

```css
/* Hard to override later: (1,1,1) */
#orders .row td { color: gray; }

/* Better: one class, (0,1,0). Easy to change with another class */
.order-cell { color: gray; }
.order-cell--late { color: red; }   /* BEM naming: block__element--modifier */
```

In Angular, component styles are scoped. Angular adds an attribute like `_ngcontent-abc-c12` to each element. Your selector gets one extra attribute selector, which adds (0, 1, 0):

```typescript
// Angular 17.1+ standalone component (signal input)
@Component({
  selector: 'app-badge',
  template: `<span class="badge">{{ count() }}</span>`,
  styles: `
    :host { display: inline-block; position: relative; } /* styles the <app-badge> tag itself */
    .badge { position: absolute; top: -8px; right: -8px; }
  `,
})
export class BadgeComponent {
  count = input(0);
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| Old IE in quirks mode | Width included padding and border, like `border-box`. Pages without a doctype still render this way. | "If an old page has no doctype, the box model can differ. Always add `<!DOCTYPE html>`." |
| CSS 2.1 | Box model, specificity, `static`, `relative`, `absolute` and `fixed` all work as today. | "These basics have not changed in many years." |
| CSS3 modules | `box-sizing`, `border-radius`, `opacity`, `transform`, new pseudo-classes like `:nth-child()`. `position: sticky` works in modern browsers but never in IE11. | "For IE11 users we needed a JavaScript fallback for sticky headers." |
| Modern CSS (about 2021 to 2023) | `:is()` and `:where()` selectors. `:where()` has zero specificity, so it is easy to override. Cascade layers with `@layer`. Native CSS nesting. The `:has()` parent selector. | "With `@layer` and `:where()`, we control the cascade without `!important`." |
| AngularJS and MVC 5 | Global CSS files, often bundled with `StyleBundle`. Every rule can affect every page. | "In MVC 5 all CSS was global, so we used BEM class names to avoid clashes." |
| Angular 2 and later | `ViewEncapsulation.Emulated` (default) scopes styles with attributes. `ShadowDom` uses real shadow DOM. `None` makes styles global. `::ng-deep` is deprecated but still works. | "Angular scopes component CSS by default. We avoid `::ng-deep` and use CSS variables to theme children." |

## Interview questions

### Q1. What is the CSS box model?

**Say this first:** Every element is a box with four layers: content, padding, border and margin. By default, `width` sets only the content, so padding and border make the box bigger. With `box-sizing: border-box`, the width includes padding and border.

<details>
<summary>Deeper answer</summary>

Example: `width: 200px; padding: 10px; border: 2px solid`. With `content-box`, the box is 200 + 20 + 4 = 224 px wide. With `border-box`, it is 200 px, and the content area shrinks to 176 px.

Most projects set `border-box` on all elements, because it makes layout maths easy. Bootstrap does this too.

Margin is outside the box. It never counts in the width. Background colour fills content and padding, not margin.

</details>

**Follow-ups:**
- What is the difference between margin and padding? (Padding is inside the border and shows the background. Margin is outside.)
- Can margin be negative? (Yes. Padding cannot.)

**Avoid saying:** "Margin is part of the element's width." It is not.

### Q2. What is margin collapsing?

**Say this first:** When two block elements sit one above the other, their vertical margins merge. You get the larger margin, not the sum. It only happens with top and bottom margins in normal block flow.

<details>
<summary>Deeper answer</summary>

Example: a paragraph with `margin-bottom: 20px` sits above one with `margin-top: 30px`. The gap is 30 px.

A child's top margin can also "leak" out of its parent. This happens when the parent has no border, no padding and nothing else between them. Fixes: add padding to the parent, or make the parent a flex container, or use `display: flow-root`.

Margins do not collapse in flex or grid layouts, or on absolutely positioned elements. Many teams use `gap` in flex or grid instead of margins to avoid the problem.

</details>

**Follow-ups:**
- Why does my heading's top margin push the whole card down?
- Do left and right margins collapse? (No.)

**Avoid saying:** "Margins always add up." Vertical block margins collapse.

### Q3. What is CSS specificity, and how is it calculated?

**Say this first:** Specificity decides which rule wins when two rules target the same element. It is counted as IDs, then classes, attributes and pseudo-classes, then elements. An inline style beats all selectors, and `!important` beats normal declarations.

<details>
<summary>Deeper answer</summary>

Count three numbers (IDs, classes, elements) and compare from left to right.

- `p` is (0, 0, 1).
- `.note p` is (0, 1, 1).
- `#main .note p` is (1, 1, 1).

If two rules have the same score, the one written later wins. The universal selector `*` and combinators like `>` add nothing.

`:not()` and `:is()` take the score of their most specific argument. `:where()` always scores zero.

</details>

**Follow-ups:**
- Which wins: `#a` or `.b.c.d.e`? (`#a`. One ID beats any number of classes.)
- Why do teams avoid ID selectors in CSS? (They are hard to override without another ID or `!important`.)

**Avoid saying:** "The last rule in the file always wins." Only when specificity is equal.

### Q4. Why is `!important` a bad habit, and when is it acceptable?

**Say this first:** `!important` skips normal specificity. To override it, you need another `!important` with higher specificity. This starts a war, and the CSS becomes hard to change. It is acceptable for small utility classes, like `.d-none`, and to override third-party styles you cannot edit.

<details>
<summary>Deeper answer</summary>

Bootstrap uses `!important` in its utility classes, like `.d-none` and `.text-center`. That is on purpose: a utility should always win.

Better tools in modern CSS:

- Lower your selectors to one class each, so a later class can win.
- Use `@layer` to put library CSS in a lower layer than your own.
- Use `:where()` for base styles so they are easy to override.

</details>

**Follow-ups:**
- How would you override a Bootstrap or Angular Material style without `!important`?
- What beats an inline style? (Only `!important` in a stylesheet.)

**Avoid saying:** "I add `!important` when a style does not apply." First find out why with DevTools.

### Q5. What is the difference between relative, absolute, fixed and sticky positioning?

**Say this first:** `relative` moves an element from its normal place but keeps its space. `absolute` takes it out of the flow and places it inside the nearest positioned ancestor. `fixed` places it relative to the browser window, so it stays put while scrolling. `sticky` acts normal until you scroll to a point, then it sticks.

<details>
<summary>Deeper answer</summary>

The common pattern is a `relative` parent with an `absolute` child. The parent becomes the reference point. Examples: a badge on an icon, a close button on a card, a dropdown menu.

Gotchas I have seen:

- `sticky` does nothing if an ancestor has `overflow: hidden` or `overflow: auto`. That ancestor becomes the scroll container, and the element sticks inside it, not the page.
- `sticky` needs a `top` (or `bottom`) value.
- `fixed` stops being relative to the window if an ancestor has a `transform`. It then sticks to that ancestor.

</details>

**Follow-ups:**
- My `position: sticky` header does not stick. What do you check?
- What is the default position? (`static`.)

**Avoid saying:** "Absolute is relative to the parent." It is relative to the nearest positioned ancestor, which may not be the direct parent.

### Q6. Why does `z-index: 9999` not bring my element to the front?

**Say this first:** Usually because of stacking contexts. If the element's parent creates a stacking context, the child can never go above things outside that parent. Also, `z-index` does nothing on a `static` element that is not a flex or grid item.

<details>
<summary>Deeper answer</summary>

Things that create a stacking context include:

- `position: relative` or `absolute` with a `z-index` other than `auto`
- `position: fixed` or `sticky`
- `opacity` less than 1
- `transform`, `filter` or `will-change`

Fix: raise the `z-index` of the parent that creates the context, or move the modal to the end of `<body>`. Angular CDK Overlay and Angular Material dialogs do this. They render the dialog in an overlay container at the end of the body.

</details>

**Follow-ups:**
- How does Angular Material place a dialog above everything?
- How do you find which ancestor creates the stacking context? (Check ancestors in DevTools for `transform`, `opacity` or `z-index`.)

**Avoid saying:** "Just use a bigger number." The number only competes inside the same stacking context.

### Q7. What is the difference between `display: none`, `visibility: hidden` and `opacity: 0`?

**Say this first:** `display: none` removes the element from the layout, so it takes no space. `visibility: hidden` hides it but keeps its space. `opacity: 0` makes it see-through, but it keeps its space and can still be clicked.

<details>
<summary>Deeper answer</summary>

Screen readers skip `display: none` and `visibility: hidden`. They can still read an element with `opacity: 0`.

To hide text visually but keep it for screen readers, use a "visually hidden" class. Bootstrap calls it `.visually-hidden` (in Bootstrap 4 it was `.sr-only`).

In Angular, `@if` (or `*ngIf`) removes the element from the DOM entirely. `[hidden]` or a class with `display: none` keeps it in the DOM but hides it.

</details>

**Follow-ups:**
- Which one can you animate? (`opacity` animates smoothly. `display` does not.)
- When would you use `[hidden]` instead of `@if`? (When the content is costly to create again and you toggle it often.)

**Avoid saying:** "All three are the same." Space, clicks and screen readers differ.

### Q8. What is the difference between `px`, `em`, `rem` and `%`?

**Say this first:** `px` is a fixed size. `em` is relative to the current element's font size. `rem` is relative to the root `<html>` font size. `%` is relative to the parent, usually its width.

<details>
<summary>Deeper answer</summary>

Most teams use `rem` for font sizes and spacing. If the user sets a bigger default font in the browser, the whole layout grows with it. This helps accessibility.

`em` compounds. A list inside a list, both at `1.2em`, ends up at 1.44 times the base. That is why `rem` is easier.

Other units: `vw` and `vh` are 1% of the window width and height. Newer units `dvh` and `svh` fix the mobile address bar problem with `100vh`.

</details>

**Follow-ups:**
- Why does `height: 100vh` look wrong on mobile?
- What is the default root font size in most browsers? (16 px.)

**Avoid saying:** "`em` and `rem` are the same." `em` depends on the parent chain.

### Q9. How do Angular component styles stay scoped, and what is `::ng-deep`?

**Say this first:** With the default `ViewEncapsulation.Emulated`, Angular adds a unique attribute to each element in the component. It rewrites your selectors to include that attribute, so styles do not leak out. `::ng-deep` turns this off for one rule, so it can style child components. It is deprecated, so use it rarely.

<details>
<summary>Deeper answer</summary>

`.title` in your component becomes something like `.title[_ngcontent-abc-c12]`. This adds one attribute selector, so its specificity rises by (0, 1, 0).

`:host` styles the component's own tag. `:host(.active)` styles it when it has the `active` class.

To theme a child component without `::ng-deep`, use CSS custom properties (variables). Variables pass through encapsulation:

```css
:host { --badge-bg: #d32f2f; }     /* parent sets it */
.badge { background: var(--badge-bg, gray); } /* child reads it, with a fallback */
```

</details>

**Follow-ups:**
- What does `ViewEncapsulation.None` do? (Styles become global, like a normal CSS file.)
- Where do global styles go in an Angular CLI project? (`styles.css` or `styles.scss`, listed in `angular.json`.)

**Avoid saying:** "Angular uses shadow DOM by default." It emulates it with attributes.

### Q10. What is the difference between a pseudo-class and a pseudo-element?

**Say this first:** A pseudo-class selects an element in a certain state, like `:hover` or `:first-child`. A pseudo-element styles a part of an element, or adds a box to it, like `::before` or `::placeholder`. A pseudo-class uses one colon, and a pseudo-element uses two.

<details>
<summary>Deeper answer</summary>

```css
input:focus-visible { outline: 2px solid #1a73e8; }   /* state */
li:nth-child(odd)   { background: #f5f5f5; }          /* position */
.required-label::after { content: " *"; color: red; } /* extra box after the text */
```

In specificity, a pseudo-class counts like a class (0, 1, 0). A pseudo-element counts like an element (0, 0, 1).

`::before` and `::after` need a `content` property, or they do not show. They do not work on elements such as `<img>` or `<input>`.

</details>

**Follow-ups:**
- Why use `:focus-visible` and not `:focus`? (It shows the ring mainly for keyboard users.)

**Avoid saying:** "`::before` adds an element to the DOM." It only draws a box. JavaScript cannot select it as a node.

## Mistakes in real projects

1. **Forgetting `box-sizing: border-box`.** Grid columns add padding and wrap to the next line. Fix: set `border-box` on all elements at the top of the global CSS.
2. **`!important` to win fights.** Every later change needs a stronger `!important`. Fix: lower selector specificity, use one class per rule, or use `@layer`.
3. **Absolute child with no positioned parent.** The dropdown opens in the page corner. Fix: add `position: relative` to the wrapper.
4. **Sticky header inside `overflow: hidden`.** It never sticks. Fix: remove the overflow from the ancestor, or make that ancestor the scroll area on purpose.
5. **Huge `z-index` numbers everywhere.** Values like 99999 still lose because of stacking contexts. Fix: keep a small z-index scale (for example 10, 100, 1000) and render modals at the end of `<body>`.

## Compare with

| | `display: none` | `visibility: hidden` | `opacity: 0` | `@if` or `*ngIf` in Angular |
| --- | --- | --- | --- | --- |
| Takes space | No | Yes | Yes | No |
| Can be clicked | No | No | Yes | No (not in the DOM) |
| Read by screen readers | No | No | Yes | No |
| Still in the DOM | Yes | Yes | Yes | No |

## Where I used this

- Think of a layout bug that turned out to be the box model or margin collapse. How did you find it in DevTools?
- Did you clean up a CSS file full of `!important`? What rules did the team agree on?
- Did you build a dropdown, tooltip or sticky table header? Which `position` did you use?
- Did you style an Angular Material or third-party component from outside? How did you do it without `::ng-deep`?

## Remember this

- Box: content, padding, border, margin. Use `box-sizing: border-box` everywhere.
- Vertical margins between blocks collapse; the bigger one wins.
- Specificity: inline, then IDs, then classes, then elements. Equal score: last rule wins.
- `absolute` places a box inside the nearest positioned ancestor. Add `position: relative` to the parent.
- `z-index` only competes inside one stacking context.
