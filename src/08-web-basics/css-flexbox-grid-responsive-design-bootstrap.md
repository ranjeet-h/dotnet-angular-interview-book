# CSS: flexbox, grid, responsive design and Bootstrap

> Type: A · Level: Basic · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

Ten years ago, putting three cards side by side took floats, clear fixes and guesswork. Centring a box both ways was an interview trick question. Every team had its own hacks.

Today most users open your app on a phone first. A dashboard that shows four columns on a laptop must show one column on a phone. The client also wants it to look the same in Chrome, Edge and Safari.

**Flexbox**, **grid** and **media queries** solve these layout problems with a few lines of CSS. **Bootstrap** packs them into ready-made classes. Classic MVC 5 projects and many Angular projects use it.

## The idea in plain words

Think of a dabbawala sorting tiffin boxes.

- **Flexbox** is one long wooden plank. The boxes line up in one row (or one column). The dabbawala can push them to one side, spread them out evenly, or let some take more space. It thinks in **one direction** at a time.
- **Grid** is the big wooden rack with rows and columns at the station. Each box goes into a cell, and you can make a box take two cells. It thinks in **two directions** at once.
- **Responsive design** is the dabbawala using a bigger rack at the big station and a small plank at the small one. The same boxes fit different spaces.

**Flexbox** is a CSS layout for items in one row or one column. **CSS grid** is a CSS layout for rows and columns together. **Responsive design** means one page adapts its layout to the screen size.

## How it works

### Flexbox

1. You set `display: flex` on the parent. The parent is the **flex container**. Its direct children become **flex items**.
2. Items line up along the **main axis**. By default that is a row, left to right. `flex-direction: column` makes it top to bottom.
3. The other direction is the **cross axis**.
4. `justify-content` places items along the main axis: `flex-start`, `center`, `space-between`, `space-around`, `space-evenly`.
5. `align-items` places items along the cross axis: `stretch` (default), `center`, `flex-start`, `flex-end`.
6. `flex-wrap: wrap` lets items move to a new line when they do not fit. The default, `nowrap`, squeezes them into one line.
7. `gap` sets the space between items. You do not need margins.

Each item can say how it grows and shrinks with the `flex` shorthand: `flex: grow shrink basis`.

| You write | It means | Effect |
| --- | --- | --- |
| `flex: 0 1 auto` | The default | Item keeps its own size and may shrink |
| `flex: 1` | `1 1 0%` | Items share the free space equally |
| `flex: 2` | `2 1 0%` | This item gets twice the share of a `flex: 1` item |
| `flex: none` | `0 0 auto` | Item never grows or shrinks |

### Grid

1. You set `display: grid` on the parent.
2. You define columns with `grid-template-columns`, and rows with `grid-template-rows` if needed.
3. The `fr` unit means "one share of the free space". `1fr 2fr` gives one third and two thirds.
4. `repeat(3, 1fr)` makes three equal columns.
5. `minmax(200px, 1fr)` means "at least 200 px, at most one share".
6. Items fill cells in order. An item can span cells with `grid-column: span 2` or `grid-column: 1 / 3`.
7. `grid-template-areas` lets you name areas like `"header header" "menu main"` and place items by name.

### Responsive design

1. Add the viewport meta tag. Without it, phones show a zoomed-out desktop page.
2. Write the mobile layout first, as the default CSS.
3. Add **media queries** for bigger screens. A media query is a CSS block that applies only when a condition is true, like "the window is at least 768 px wide".
4. Use flexible sizes: `%`, `fr`, `rem` and `max-width: 100%` on images.
5. In modern CSS, **container queries** let a component change its layout based on the width of its own container, not the whole window.

```mermaid
flowchart LR
    A[Phone: 1 column, default CSS] -->|min-width 768px| B[Tablet: 2 columns]
    B -->|min-width 1200px| C[Desktop: 4 columns]
```

### Bootstrap's grid

1. A `.container` sets the page width and side padding.
2. A `.row` holds columns. It is a flex container.
3. Columns use a **12-column** system. `.col-md-6` means "take 6 of 12 columns (half) from the md size and up".
4. Below that size, columns stack one above the other.

Bootstrap 5 breakpoints:

| Name | Class infix | Applies from window width |
| --- | --- | --- |
| Extra small | none (`.col-6`) | 0 |
| Small | `sm` | 576 px |
| Medium | `md` | 768 px |
| Large | `lg` | 992 px |
| Extra large | `xl` | 1200 px |
| Extra extra large | `xxl` | 1400 px |

## Code you would write at work

Centre anything, both ways, with flexbox:

```css
.center-box {
  display: flex;
  justify-content: center;  /* main axis: left to right */
  align-items: center;      /* cross axis: top to bottom */
  min-height: 100vh;
}
```

A toolbar: title on the left, buttons on the right. The text can shrink without breaking the layout:

```css
.toolbar { display: flex; align-items: center; gap: 8px; }
.toolbar__title {
  flex: 1;          /* takes all free space, pushes buttons right */
  min-width: 0;     /* lets long text shrink; flex items do not shrink below content by default */
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
```

A card grid that fits as many 220 px cards as the screen allows. It needs no media query:

```css
.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 16px;
}
```

A page layout with named areas, mobile first:

```css
.page { display: grid; gap: 16px; grid-template-areas: "header" "main" "menu"; }
.page header { grid-area: header; }
.page main   { grid-area: main; }
.page nav    { grid-area: menu; }

@media (min-width: 992px) {               /* desktop: menu moves to the left */
  .page {
    grid-template-columns: 240px 1fr;
    grid-template-areas: "header header" "menu main";
  }
}
```

The same responsive row in Bootstrap 5. On phones the cards stack; from md they are two per row; from xl, four:

```html
<div class="container">
  <div class="row g-3">                 <!-- g-3: gutter (gap) between columns -->
    <div class="col-12 col-md-6 col-xl-3"><div class="card">Orders</div></div>
    <div class="col-12 col-md-6 col-xl-3"><div class="card">Revenue</div></div>
    <div class="col-12 col-md-6 col-xl-3"><div class="card">Returns</div></div>
    <div class="col-12 col-md-6 col-xl-3"><div class="card">Users</div></div>
  </div>
</div>
```

In Angular, you can react to screen size in code with the CDK `BreakpointObserver`:

```typescript
// Angular 17+ with @angular/cdk
private breakpoints = inject(BreakpointObserver);

// true on small screens; toSignal turns the observable into a signal for the template
isHandset = toSignal(
  this.breakpoints.observe(Breakpoints.Handset).pipe(map(r => r.matches)),
  { initialValue: false }
);
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| Before flexbox (old WebForms and early MVC) | Layout with `float`, clear fixes, `display: inline-block` and tables. | "In older pages we used floats. I replace them with flexbox when I touch the page." |
| Bootstrap 3 (shipped with the MVC 5 project template) | Float-based grid. Classes `col-xs-*`, `col-sm-*`, `col-md-*`, `col-lg-*`. Breakpoints at 768, 992 and 1200 px. Panels, wells and Glyphicons. Needs jQuery for its JavaScript. Written in Less. | "Our MVC 5 app used Bootstrap 3. Moving to 4 or 5 means renaming many classes." |
| Bootstrap 4 | Flexbox grid. Five sizes: xs, sm (576 px), md (768 px), lg (992 px) and xl (1200 px). `col-xs-*` becomes `col-*`. Cards replace panels and wells. Glyphicons removed. Written in Sass. Needs jQuery and Popper. | "Bootstrap 4 moved the grid to flexbox and dropped `xs` from class names." |
| Bootstrap 5 | No jQuery. No IE support. Adds xxl at 1400 px. Data attributes become `data-bs-*`. Left and right helpers become start and end, like `ms-2` and `me-2`, for right-to-left support. Gutter classes like `g-3`. Version 5.3 adds dark mode with `data-bs-theme`. | "Bootstrap 5 removed jQuery. In Angular we use ng-bootstrap or plain CSS classes, not Bootstrap's JavaScript." |
| Flexbox and grid in browsers | Flexbox works in all modern browsers. IE11 had an old, buggy grid version and flexbox bugs. `gap` for flexbox arrived in browsers around 2021. Subgrid arrived around 2023. | "If you still support IE11, test flexbox carefully and avoid modern grid." |
| Modern CSS | Container queries with `container-type` and `@container`. New viewport units like `dvh`. | "Container queries let a card adapt to its slot, not to the window." |
| Angular | Angular Flex-Layout (`fxLayout`) is deprecated. Teams use plain CSS flexbox and grid, Angular Material, or Tailwind. The CDK has `BreakpointObserver`. | "We removed Angular Flex-Layout and used plain CSS grid and flexbox." |

## Interview questions

### Q1. What is the difference between flexbox and CSS grid?

**Say this first:** Flexbox lays out items in one direction, a row or a column. Grid lays out items in two directions, rows and columns together. I use flexbox for toolbars, menus and centring, and grid for page layouts and card galleries.

<details>
<summary>Deeper answer</summary>

Flexbox is **content first**. The size of each item decides how the row looks. Grid is **layout first**. You define the columns, and items fill them.

They work well together. A page uses grid for header, menu and main. Inside the header, flexbox places the logo and buttons.

If items in different rows must line up in the same columns, use grid. With flexbox and wrap, each row is sized on its own, so the columns may not line up.

</details>

**Follow-ups:**
- Can you nest a grid inside a flex item? (Yes.)
- When would you still use a table? (For real tabular data, like an order list. Not for layout.)

**Avoid saying:** "Grid replaced flexbox." They solve different problems.

### Q2. What do `justify-content` and `align-items` do?

**Say this first:** `justify-content` places items along the main axis. `align-items` places them along the cross axis. In a normal row, `justify-content` is left to right and `align-items` is top to bottom.

<details>
<summary>Deeper answer</summary>

If you set `flex-direction: column`, the axes swap. Now `justify-content` works top to bottom, and `align-items` works left to right. Many people forget this.

Other related properties:

- `align-self` on one item overrides `align-items` for that item.
- `align-content` places whole lines when items wrap to more than one line.
- `margin-left: auto` on one item pushes it, and everything after it, to the right.

</details>

**Follow-ups:**
- How do you centre a div both ways? (Flex with both set to `center`, or grid with `place-items: center`.)
- How do you push one button to the far right of a toolbar? (`margin-left: auto` on it.)

**Avoid saying:** "`justify-content` is always horizontal." It follows the main axis.

### Q3. What does `flex: 1` mean?

**Say this first:** `flex: 1` is short for `flex-grow: 1`, `flex-shrink: 1` and `flex-basis: 0%`. All items with `flex: 1` share the free space equally, whatever their content size.

<details>
<summary>Deeper answer</summary>

- `flex-grow`: how much of the extra space this item takes, as a share.
- `flex-shrink`: how much this item shrinks when space is short.
- `flex-basis`: the starting size before growing or shrinking.

`flex: auto` is `1 1 auto`. Items start at their content size, then share the extra. So a longer item stays longer.

A common bug: a flex item with long text will not shrink. The reason is that flex items have `min-width: auto` by default. They will not get smaller than their content. Set `min-width: 0` to fix it.

</details>

**Follow-ups:**
- What is the default `flex` value? (`0 1 auto`.)
- Why does my long file name overflow the card? (`min-width: auto`; fix with `min-width: 0`.)

**Avoid saying:** "`flex: 1` means width 100%." It means one equal share of the free space.

### Q4. What is the difference between `auto-fill` and `auto-fit` in grid?

**Say this first:** Both create as many columns as fit. `auto-fill` keeps empty columns when there are few items. `auto-fit` collapses the empty columns, so the items stretch to fill the row.

<details>
<summary>Deeper answer</summary>

Take `repeat(auto-fill, minmax(200px, 1fr))` in a 1000 px wide area with two items. `auto-fill` makes five 200 px columns. Two hold items, three stay empty.

With `auto-fit`, the three empty columns collapse to zero. The two items grow to 500 px each.

Use `auto-fill` when cards should keep the same width. Use `auto-fit` when a few items should fill the row.

</details>

**Follow-ups:**
- What does `minmax()` do?
- What is the `fr` unit? (One share of the free space in the grid.)

**Avoid saying:** "They are the same." They differ only when there are fewer items than columns, but that case is common.

### Q5. What is responsive design, and what is mobile-first?

**Say this first:** Responsive design means one page adapts to every screen size. Mobile-first means the default CSS is for small screens. Then you add `min-width` media queries to change the layout for bigger screens.

<details>
<summary>Deeper answer</summary>

The basics:

1. The viewport meta tag: `<meta name="viewport" content="width=device-width, initial-scale=1">`.
2. Flexible layouts with flexbox, grid and `%`.
3. Media queries at a few breakpoints.
4. Images with `max-width: 100%`, and `srcset` so phones download smaller images.
5. Touch targets big enough to tap.

Mobile-first is easier to maintain. Phones get the simple CSS. Big screens add to it. Bootstrap is mobile-first: `.col-md-6` applies from md and up.

</details>

**Follow-ups:**
- What is the difference between a media query and a container query?
- How do you test responsive pages? (Chrome DevTools device mode, and real phones.)

**Avoid saying:** "We make a separate mobile site." That is the old m-dot approach. It is costly to keep two sites.

### Q6. How does the Bootstrap grid work?

**Say this first:** Bootstrap uses a 12-column grid inside a `.container` and `.row`. You give each column a share of 12 for a screen size, like `col-md-4` for one third from medium screens up. Below that size, columns stack.

<details>
<summary>Deeper answer</summary>

- Classes stack up: `col-12 col-md-6 col-lg-4` means full width on phones, half on tablets, one third on laptops.
- `.row` is a flex container, so columns line up and can wrap.
- Gutters (gaps between columns) come from padding on columns. In Bootstrap 5 you control them with `g-*`, `gx-*` and `gy-*`.
- `.col` with no number shares the space equally.
- Offsets like `offset-md-2` push a column to the right.
- You can nest a `.row` inside a column.

</details>

**Follow-ups:**
- What breakpoints does Bootstrap 5 use? (576, 768, 992, 1200 and 1400 px.)
- What changed from Bootstrap 3 to 5? (Floats to flexbox, `col-xs` to `col`, no jQuery in 5, `data-bs-*` attributes.)

**Avoid saying:** "Bootstrap has 10 columns." It has 12, because 12 divides by 2, 3, 4 and 6.

### Q7. Should an Angular app use Bootstrap? How?

**Say this first:** Using Bootstrap's CSS in Angular is fine and common. Avoid Bootstrap's own JavaScript, because it changes the DOM behind Angular's back. For dropdowns, modals and tooltips, use ng-bootstrap or ngx-bootstrap, which are written as Angular components.

<details>
<summary>Deeper answer</summary>

Steps I follow:

1. Install `bootstrap` from npm.
2. Add its CSS (or Sass) in `angular.json` under `styles`, or import it in `styles.scss`.
3. For interactive parts, use ng-bootstrap. It does not need jQuery.
4. If the team uses Angular Material, do not mix both design systems on one screen. Pick one and keep the layout utilities light.

Importing only the Sass parts you need (grid and utilities) keeps the CSS bundle small.

</details>

**Follow-ups:**
- What is the difference between ng-bootstrap and ngx-bootstrap? (Two separate libraries with Angular components for Bootstrap. Both avoid jQuery.)
- How do you change Bootstrap's theme colours? (Override Sass variables before the import, or use CSS variables in Bootstrap 5.)

**Avoid saying:** "We added jQuery to Angular so Bootstrap modals would work." It works, but it fights Angular's change detection.

### Q8. What are container queries?

**Say this first:** A container query changes a component's style based on the size of its parent container, not the window. The same card can show one layout in a narrow sidebar and another in a wide main area.

<details>
<summary>Deeper answer</summary>

```css
.card-slot { container-type: inline-size; }   /* this box can be measured */

@container (min-width: 400px) {
  .product-card { display: flex; gap: 12px; } /* image beside text when there is room */
}
```

Media queries only know the window width. A card in a 300 px sidebar on a big screen would wrongly get the "desktop" style. Container queries fix this. They work in all modern browsers, but not in IE11.

</details>

**Follow-ups:**
- When would you still use a media query? (For page-level layout, like showing or hiding the side menu.)

**Avoid saying:** "Container queries replace media queries." They work together.

## Mistakes in real projects

1. **No viewport meta tag.** The phone shows a tiny desktop page. Fix: add `<meta name="viewport" content="width=device-width, initial-scale=1">`.
2. **Long text breaks a flex layout.** A flex item will not shrink below its content. Fix: `min-width: 0` on the item, plus text overflow rules.
3. **Bootstrap 3 class names in a Bootstrap 5 app.** `col-xs-6`, `panel` and `pull-right` silently do nothing. Fix: use the migration guide and search for old class names.
4. **Fixed pixel widths on containers.** A `width: 1200px` wrapper scrolls sideways on phones. Fix: use `max-width` with `width: 100%`.
5. **Bootstrap JavaScript plus Angular.** Modals open twice or lose state. Fix: use ng-bootstrap or Angular Material dialogs.

## Compare with

| | Flexbox | CSS grid | Bootstrap grid |
| --- | --- | --- | --- |
| Directions | One (row or column) | Two (rows and columns) | Rows of 12 columns |
| Who decides sizes | The content | The layout you define | Class names you add |
| Best for | Toolbars, menus, centring, small parts | Page layouts, galleries, dashboards | Quick responsive pages in MVC or Angular |
| Built on | CSS | CSS | Flexbox (Bootstrap 4 and 5), floats (Bootstrap 3) |

## Where I used this

- Which Bootstrap version did your MVC 5 project use? Did you ever upgrade it, and what broke?
- Think of one screen you made responsive. What changed at each breakpoint?
- Did you replace floats or Angular Flex-Layout with plain flexbox or grid? Why?
- Did a long name or number ever break a card layout? How did you fix it?

## Remember this

- Flexbox is one direction; grid is two. Use both together.
- `justify-content` follows the main axis; `align-items` follows the cross axis.
- `flex: 1` = share space equally. Add `min-width: 0` if text will not shrink.
- Mobile first: default CSS for phones, `min-width` media queries for bigger screens.
- Bootstrap 5: 12 columns, breakpoints at 576, 768, 992, 1200 and 1400 px, and no jQuery.
