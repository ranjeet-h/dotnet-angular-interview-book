# Angular Material and component libraries

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

Your team must build 30 screens with tables, date pickers, dialogs, dropdowns and tabs. Writing each of these from scratch takes months. Making them work with the keyboard and screen readers takes even longer.

So most Angular projects use a **component library**: ready-made, tested UI parts. Interviewers ask which library you used, how you customized it, and how you handled its upgrades. In .NET companies in India, you will often meet Angular Material, PrimeNG, Kendo UI or DevExtreme.

## The idea in plain words

Think of building a house. You do not make your own doors, switches and taps. You buy them from a trusted brand, so they fit standard sizes and pass safety checks. You still choose the colours and where to put them.

- The brand's catalogue is the component library.
- The standard sizes are its APIs and design rules.
- Painting the doors to match your house is **theming**.
- Some brands also sell only the hinges and frames, so you can build your own door. That is the **Angular CDK**.

**Angular Material** is the Angular team's own component library. It follows Google's Material Design.

The **Angular CDK** (Component Dev Kit) is a set of building blocks without visual styles. Material is built on top of it. You can use it to build your own components.

## How it works

1. You add the library with `ng add @angular/material`. It installs the packages, adds a theme and sets up fonts.
2. In each component, you import only the parts you need, like `MatButtonModule` or `MatTableModule`. Unused parts are not in the bundle.
3. You use the components in templates, like `<button mat-flat-button>` or `<mat-form-field>`.
4. You set colours, fonts and density with a **theme** in your global Sass file. Components read the theme through CSS variables.
5. When you upgrade Angular, you run `ng update @angular/material` too. It runs code migrations for breaking changes.

The CDK gives you behaviour without looks:

| CDK part | What it gives you |
| --- | --- |
| Overlay | Floating panels, like menus and tooltips, placed next to an element |
| Drag and drop | `cdkDrag` and `cdkDropList` to reorder lists or move items between lists |
| Scrolling | Virtual scrolling for long lists |
| A11y | Focus trap, live announcer, keyboard list navigation |
| Layout | `BreakpointObserver` to react to screen size |
| Table, Stepper, Dialog | The logic of these, without Material styles |

## Code you would write at work

**A table with server-side paging and sorting** from a .NET API (Angular 17 and later):

```typescript
@Component({
  selector: 'app-orders-table',
  imports: [MatTableModule, MatPaginatorModule, MatSortModule],
  templateUrl: './orders-table.component.html',
})
export class OrdersTableComponent {
  private api = inject(OrderApi);
  columns = ['id', 'customer', 'total'];
  rows = signal<Order[]>([]);
  totalCount = signal(0);

  load(page = 0, size = 20, sort = 'id', dir: SortDirection = 'asc') {
    // the .NET API does OFFSET ... FETCH in SQL Server and returns one page plus the total count
    this.api.getPage({ page, size, sort, dir }).subscribe(r => {
      this.rows.set(r.items);
      this.totalCount.set(r.totalCount);
    });
  }
}
```

```html
<table mat-table [dataSource]="rows()" matSort (matSortChange)="load(0, 20, $event.active, $event.direction)">
  <ng-container matColumnDef="id">
    <th mat-header-cell *matHeaderCellDef mat-sort-header>Order</th>
    <td mat-cell *matCellDef="let o">{{ o.id }}</td>
  </ng-container>
  <!-- customer and total columns follow the same shape -->
  <tr mat-header-row *matHeaderRowDef="columns"></tr>
  <tr mat-row *matRowDef="let row; columns: columns"></tr>
</table>
<mat-paginator [length]="totalCount()" [pageSize]="20" (page)="load($event.pageIndex, $event.pageSize)" />
```

This short version resets the sort when the page changes. In real code, keep the current page and sort in one place and send both every time.

**A dialog that returns a result:**

```typescript
// opening it
const ref = this.dialog.open(ConfirmDialogComponent, {
  data: { message: 'Delete this order?' },
  width: '400px',
});
ref.afterClosed().subscribe(ok => { if (ok) this.deleteOrder(); });

// inside the dialog component
data = inject<{ message: string }>(MAT_DIALOG_DATA);
private ref = inject(MatDialogRef<ConfirmDialogComponent>);
confirm() { this.ref.close(true); }   // afterClosed() receives true
```

**A form field with errors:**

```html
<mat-form-field appearance="outline">
  <mat-label>Email</mat-label>
  <input matInput formControlName="email" />
  @if (form.controls.email.hasError('required')) {
    <mat-error>Email is required</mat-error>
  }
</mat-form-field>
```

**A theme** (Angular Material 19 and later; older versions use different mixins):

```scss
// styles.scss
@use '@angular/material' as mat;

html {
  @include mat.theme((
    color: mat.$azure-palette,   // a built-in Material 3 palette
    typography: Roboto,
    density: 0,
  ));
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | Angular Material for AngularJS (`ngMaterial`), UI Bootstrap and Kendo UI were common. AngularJS Material ended along with AngularJS. | "Old apps used ngMaterial or UI Bootstrap. They do not work in modern Angular." |
| Angular 2 to 14 | Angular Material and the CDK grow up. Components are styled with the older Material Design spec. Many apps changed styles with `::ng-deep`. | "We customized Material with global CSS and `::ng-deep`, which made upgrades hard." |
| Angular 15 to 16 | Components are rebuilt on MDC (Material Design Components for the web). The old versions move to `legacy` imports, like `MatLegacyButtonModule`. Sizes and CSS class names change. | "The MDC change in 15 broke a lot of custom CSS. We moved screen by screen using the legacy imports." |
| Angular 17 | The legacy components are removed. Material 3 arrives as experimental in 17.2. | "Before going to 17, every legacy import had to be gone." |
| Angular 18 to 20 | Material 3 is stable in 18. Angular Material 19 adds the simpler `mat.theme` mixin, system CSS variables and override mixins for each component. | "We theme with Material 3 tokens now, not by overriding internal classes." |
| Angular 21 and later | The Angular team introduced **Angular Aria** in 21 as a developer preview: accessible components without styles, for your own design system. Check the docs for its current status. | "If we need our own look, CDK or Angular Aria gives behaviour and accessibility without Material styles." |

Angular Material's major version follows Angular's. Material 19 is for Angular 19.

## Interview questions

### Q1. What is the difference between Angular Material and the Angular CDK?

**Say this first:** Angular Material is a full set of styled components that follow Material Design. The CDK is the layer under it. It gives behaviour like overlays, drag and drop, virtual scrolling and focus management, with no styles. I use the CDK when I need my own look but do not want to write that logic again.

<details>
<summary>Deeper answer</summary>

For example, a custom dropdown needs placement next to the input, closing on outside click and keyboard support. The CDK Overlay does the placement and the backdrop. The CDK A11y module does keyboard navigation. You add your own HTML and CSS.

Many teams with a company design system use the CDK and their own styles, instead of fighting Material's look.

</details>

**Follow-ups:**
- Which CDK parts have you used?
- How does CDK drag and drop reorder a list? (`cdkDropList` with `(cdkDropListDropped)` and the `moveItemInArray` helper.)

**Avoid saying:** "The CDK is an older version of Material." It is a separate, lower layer.

### Q2. How do you change Material's look without breaking it on every upgrade?

**Say this first:** I use the theme first: palette, typography and density. For one component, I use the official override mixins or CSS variables, from Material 19 on. I avoid `::ng-deep` and selectors on internal classes like `.mdc-...`, because those change between versions.

<details>
<summary>Deeper answer</summary>

Order of choice:
1. **Theme** for brand colours and fonts.
2. **Component inputs**, like `appearance="outline"` or `color`.
3. **Override mixins or CSS variables** for one component, like button height.
4. **Your own wrapper component** with your own styles.
5. `::ng-deep` only as a last step, with a comment. It is deprecated, but still works.

The Angular 15 MDC change showed why. Apps that styled internal class names had to fix hundreds of rules. Apps that used the theme had little to fix.

</details>

**Follow-ups:**
- What does `::ng-deep` do? (It turns off view encapsulation for that rule, so it reaches child components.)
- What is view encapsulation?

**Avoid saying:** "I put `!important` on everything." It wins today and breaks tomorrow.

### Q3. How do you build a Material table with paging and sorting from a .NET API?

**Say this first:** For small data, I give `MatTableDataSource` the whole list and connect `MatPaginator` and `MatSort`, which page and sort in the browser. For large data, I do it on the server. On page or sort change, I call the .NET API with page, size and sort. SQL Server returns one page and the total count.

<details>
<summary>Deeper answer</summary>

Browser-side paging is simple, but it downloads all rows. For 50,000 orders, that is slow and wastes memory.

Server-side paging:
1. Listen to `(page)` from the paginator and `(matSortChange)` from the sort.
2. Send `page`, `size`, `sort` and `dir` to the API.
3. The API uses `ORDER BY ... OFFSET @skip ROWS FETCH NEXT @size ROWS ONLY`. It also returns the total count.
4. Set `[length]` on the paginator to the total count, so it shows the right number of pages.

Use `switchMap` for these calls. Then a fast second click cancels the first call, and old results never replace new ones.

</details>

**Follow-ups:**
- How do you whitelist the sort column in the API? (Map the allowed names to columns. Never put user text into SQL.)
- What do you use for very complex grids? (AG Grid, Kendo Grid or DevExtreme DataGrid.)

**Avoid saying:** "I load all rows and let the paginator handle it." Not for large data.

### Q4. How do you open a Material dialog and pass data in and out?

**Say this first:** I call `dialog.open(MyDialogComponent, { data })`. Inside the dialog, I read the data with `inject(MAT_DIALOG_DATA)`. To return a value, the dialog calls `dialogRef.close(result)`. The caller gets it from `afterClosed()`.

<details>
<summary>Deeper answer</summary>

Useful options: `width`, `disableClose` (stop closing on outside click or Escape), `autoFocus` and `restoreFocus`. Focus handling is built in. The dialog traps focus inside, and gives it back to the button when it closes.

For a confirm dialog used in many places, wrap it in a service method like `confirm(message): Observable<boolean>`. Components then do not repeat the dialog code.

</details>

**Follow-ups:**
- How do you test a component that opens a dialog? (Mock `MatDialog` and return a fake `afterClosed()` observable.)

**Avoid saying:** "I pass data to the dialog with a global variable." Use `data` and `close()`.

### Q5. How do you choose a component library for a project?

**Say this first:** I check five things. Does it have the components we need, especially a data grid? What is the license and cost? How fast does it support new Angular versions? Is it accessible? And can we theme it to our design?

<details>
<summary>Deeper answer</summary>

A quick view of common choices:

| Library | Strength | Watch out for |
| --- | --- | --- |
| Angular Material | Official, accessible, same release cycle as Angular | Fewer components, simple grid |
| PrimeNG | Many components, rich table, free | Theming changed across major versions |
| Kendo UI for Angular | Strong grid, charts, Excel export, support | Paid license |
| DevExtreme (DevExpress) | Strong grid, common in .NET shops | Paid license, large bundle |
| ng-bootstrap or ngx-bootstrap | Bootstrap look, small | Fewer complex components |
| AG Grid | The most powerful data grid | Advanced features need a paid license |

In enterprise .NET projects, a paid suite is common when the screens are grid-heavy. Its server-side helpers often match .NET backends.

</details>

**Follow-ups:**
- What would you pick for an admin app with many data grids?
- How do you check accessibility of a library? (Try it with only the keyboard, use a screen reader, run axe.)

**Avoid saying:** "Material is always the best." It depends on the needs and the budget.

### Q6. What changed in Angular Material 15, and how did you upgrade?

**Say this first:** In version 15, Material rebuilt its components on MDC, the official Material Design web components. Sizes, spacing and CSS class names changed. The old components stayed for a while as `legacy` imports, and were removed in 17. We moved one screen or module at a time.

<details>
<summary>Deeper answer</summary>

A safe upgrade plan:
1. `ng update @angular/material@15`. The schematic could keep old components on legacy imports.
2. Run the MDC migration schematic for one part of the app at a time.
3. Fix custom CSS that used old class names like `.mat-form-field-wrapper`.
4. Check each screen visually, with screenshot tests if you have them.
5. Remove all legacy imports before moving to Angular 17.

Form fields became taller by default. Many teams set density to `-1` or `-2` to keep screens compact.

</details>

**Follow-ups:**
- How did you test that screens still looked right?

**Avoid saying:** "We stayed on Angular 14 because Material broke." That leaves the app on an unsupported version.

### Q7. Why wrap library components in your own components?

**Say this first:** A wrapper, like `app-date-picker`, hides the library from the rest of the app. Screens use our inputs and outputs, not the library's. When the library changes or we switch libraries, we change one wrapper instead of 200 screens.

<details>
<summary>Deeper answer</summary>

Wrappers also keep the UI the same everywhere. For example, every date picker gets the Indian date format `dd/MM/yyyy`, the same label style and the same error messages.

Do not wrap everything. A simple button does not need it. Wrap components that have complex setup, are used in many places, or come from a paid library you may replace.

For form controls, the wrapper implements `ControlValueAccessor`. Then it works with `formControlName` like a normal input.

</details>

**Follow-ups:**
- What is `ControlValueAccessor`?

**Avoid saying:** "Wrapping always doubles the work." It costs some code once and saves much more later.

### Q8. How do Material form fields show validation errors?

**Say this first:** I put `matInput` inside `mat-form-field` and add `mat-error` elements for each rule. Material shows the error when the control is invalid and the user has touched it or submitted the form. For custom timing, I can give an `ErrorStateMatcher`.

<details>
<summary>Deeper answer</summary>

`mat-hint` shows help text, and `mat-error` replaces it when there is an error. For a cross-field rule, like "confirm password must match", the error is on the form group, not the control. Then the control is not invalid by itself. A custom `ErrorStateMatcher` tells Material to also show the error when the parent group has it.

Show messages from the .NET API's `ProblemDetails` too. Set them on the control with `setErrors({ server: message })`.

</details>

**Follow-ups:**
- How do you show a server-side validation error on a field?

**Avoid saying:** "I show errors with `*ngIf="form.invalid"` above the form." Users need each error next to its field.

## Mistakes in real projects

1. **Styling internal class names.** Upgrades break the look. Fix: use the theme, component inputs and override mixins.
2. **Importing a big shared module with all Material modules** into every lazy module. Fix: import only what each component needs.
3. **Browser-side paging for huge tables.** Fix: server-side paging, sorting and filtering.
4. **Mixing two big libraries.** The app looks inconsistent and the bundle grows. Fix: pick one main library, plus a grid library if needed.
5. **Skipping `ng update @angular/material`.** Angular moves up but Material stays old, and the build fails. Fix: update both together.

## Compare with

| | Angular Material | Angular CDK | Your own components |
| --- | --- | --- | --- |
| Styles | Material Design | None | Yours |
| Behaviour and accessibility | Built in | Built in | You write it |
| Time to build screens | Fastest | Medium | Slowest |
| Fits a custom design system | Partly, with theming | Yes | Yes |

## Where I used this

- Which component library did your projects use? Why was it chosen?
- Which hard component did you build or customize, like a grid, a multi-select or a date picker?
- Did you face a breaking upgrade, like the Material 15 MDC change? How did you plan it?
- Did you wrap library components? What did that save later?

## Remember this

- Material = styled components. CDK = behaviour only, no styles.
- Customize with the theme and override mixins, not internal class names or `::ng-deep`.
- Large tables: server-side paging and sorting with the .NET API.
- Material 15 moved to MDC; legacy imports were removed in 17. Material 3 is stable from 18.
- Choose a library by components, license, Angular version support, accessibility and theming.
