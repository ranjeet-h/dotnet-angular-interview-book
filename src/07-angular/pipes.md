# Pipes: built-in, custom, pure vs impure, async pipe

> Type: A · Level: Basic · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

Your API sends dates like `2026-12-22T10:30:00Z` and prices like `1234.5`. The user wants to see "22 Dec 2026" and "₹1,234.50". You could format these in every component with TypeScript code. Then the same formatting code repeats in 40 places.

Later the business wants dates in `dd/MM/yyyy`. Now you must find and change all 40 places. Pipes fix this. You write the format once and use it in any template.

## The idea in plain words

Think of a water purifier in your kitchen. Tap water goes in. Clean water comes out. The tap water itself does not change. The purifier only changes what you get in the glass.

- The tap water is the value in your component, like a date.
- The purifier is the **pipe**.
- The glass of clean water is the text the user sees.
- You can join two purifiers in a line, and the water goes through both.

A **pipe** is a small class that takes a value in a template and returns a changed value for display. It does not change the original value. You use it with the `|` symbol: `{{ price | currency:'INR' }}`.

## How it works

1. **You write the pipe in the template.** For example, `{{ order.date | date:'dd/MM/yyyy' }}`. The part after the colon is a **parameter**, an extra input to the pipe.
2. **Angular finds the pipe class.** In a standalone component, you add the pipe to the component's `imports`. In an NgModule app, `CommonModule` brings the built-in pipes.
3. **Angular calls the pipe's `transform` method.** It passes the value and the parameters. The method returns the new value.
4. **Angular shows the result.** It puts the returned value on the screen.
5. **On the next change detection, Angular decides whether to call `transform` again.** **Change detection** is the step where Angular checks if the screen needs an update. A **pure** pipe runs again only when its input changes. An **impure** pipe runs on every change detection.

```mermaid
flowchart LR
    V[Value in component] --> P1[Pipe 1: transform]
    P1 --> P2[Pipe 2: transform]
    P2 --> S[Text on screen]
```

"Input changes" for a pure pipe means one of two things:

- A primitive value changed. Primitives are strings, numbers and booleans.
- An object or array is a new reference. A **reference** is the memory address of the object. Adding an item to the same array with `push` does not make a new reference.

These are the built-in pipes you should know:

| Pipe | Example | Output |
| --- | --- | --- |
| `date` | `{{ d \| date:'dd/MM/yyyy' }}` | 22/12/2026 |
| `currency` | `{{ 1234.5 \| currency:'INR' }}` | ₹1,234.50 |
| `number` (DecimalPipe) | `{{ 3.14159 \| number:'1.2-2' }}` | 3.14 |
| `percent` | `{{ 0.256 \| percent }}` | 26% |
| `uppercase`, `lowercase`, `titlecase` | `{{ 'hello world' \| titlecase }}` | Hello World |
| `slice` | `{{ [1,2,3,4] \| slice:1:3 }}` | 2,3 |
| `json` | `{{ user \| json }}` | the object as JSON text, useful for debugging |
| `keyvalue` | `@for (e of map \| keyvalue; ...)` | key and value pairs from an object or Map |
| `async` | `{{ user$ \| async }}` | the latest value of an observable or promise |
| `i18nPlural`, `i18nSelect` | `{{ count \| i18nPlural:map }}` | "1 item" or "3 items" |

The `number` format `'1.2-2'` means: at least 1 digit before the point, at least 2 and at most 2 digits after it.

## Code you would write at work

**Using built-in pipes in a standalone component** (Angular 17 and later, because of `@if` and `@for`):

```typescript
// order-list.component.ts
import { Component, input } from '@angular/core';
import { CurrencyPipe, DatePipe } from '@angular/common';

@Component({
  selector: 'app-order-list',
  imports: [CurrencyPipe, DatePipe], // standalone: import only the pipes you use
  template: `
    @for (order of orders(); track order.id) {
      <p>{{ order.placedOn | date:'dd MMM yyyy' }} - {{ order.total | currency:'INR' }}</p>
    }
  `,
})
export class OrderListComponent {
  orders = input<Order[]>([]);
}
```

**Indian number grouping.** With the default `en-US` locale, `{{ 123456.5 | currency:'INR' }}` shows `₹123,456.50`. Register the `en-IN` locale to get Indian grouping:

```typescript
// main.ts
import { LOCALE_ID } from '@angular/core';
import { registerLocaleData } from '@angular/common';
import localeEnIn from '@angular/common/locales/en-IN';

registerLocaleData(localeEnIn); // loads en-IN number and date rules
bootstrapApplication(AppComponent, {
  providers: [{ provide: LOCALE_ID, useValue: 'en-IN' }], // now 123456.5 shows as ₹1,23,456.50
});
```

**A custom pure pipe.** It cuts long text and adds dots:

```typescript
// truncate.pipe.ts
import { Pipe, PipeTransform } from '@angular/core';

@Pipe({ name: 'truncate' }) // standalone by default in Angular 19+; add standalone: true in 14 to 18
export class TruncatePipe implements PipeTransform {
  transform(value: string | null | undefined, limit = 20): string {
    if (!value) return '';          // handle null from the API
    return value.length > limit ? value.slice(0, limit) + '...' : value;
  }
}
// Template: {{ product.description | truncate:50 }}
```

**The async pipe.** It subscribes for you and unsubscribes when the component is destroyed:

```typescript
@Component({
  selector: 'app-profile',
  imports: [AsyncPipe],
  template: `
    @if (user$ | async; as user) {
      <h2>{{ user.name }}</h2>
    } @else {
      <p>Loading...</p>
    }
  `,
})
export class ProfileComponent {
  private userService = inject(UserService);
  user$ = this.userService.getCurrentUser(); // no manual subscribe, no leak
}
```

**Formatting in TypeScript, not in a template.** Use the format functions. Do not create a pipe with `new`:

```typescript
import { formatCurrency, formatDate } from '@angular/common';

const label = formatDate(new Date(), 'dd/MM/yyyy', 'en-IN');   // for an Excel export file name
const price = formatCurrency(1234.5, 'en-IN', '₹', 'INR');      // same rules as the pipe
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | The same idea is called a **filter**: `{{ price \| currency }}`. Built-in `filter` and `orderBy` filter and sort arrays. Filters run on every digest cycle. | "AngularJS filters became pipes. Angular dropped `filter` and `orderBy` because they were slow on big lists." |
| Angular 2 to 13 | Pipes are declared in an NgModule's `declarations`. `CommonModule` gives the built-in pipes. | "In our module-based app, we declared custom pipes in a shared module and exported them." |
| Angular 14 to 18 | Standalone pipes arrive: `@Pipe({ name: 'x', standalone: true })`. Components import pipes directly. | "Standalone pipes go straight into a component's `imports`." |
| Angular 17 | `@if (x$ \| async; as x)` replaces `*ngIf="x$ \| async as x"`. | "The new control flow works with the async pipe in the same way." |
| Angular 19 and later | `standalone` is `true` by default, so you can leave it out. Signals reduce the need for the async pipe. | "With signals, I often use `computed()` for derived values. I still use pipes for formatting dates and money." |

## Interview questions

### Q1. What is a pipe in Angular?

**Say this first:** A pipe takes a value in the template and returns a formatted value for display. It does not change the original data. We use it with the `|` symbol, like `{{ price | currency:'INR' }}`.

<details>
<summary>Deeper answer</summary>

A pipe is a class with the `@Pipe` decorator and a `transform` method. Angular calls `transform` with the value and any parameters. Pipes keep formatting logic out of components and in one reusable place. You can chain pipes: `{{ name | lowercase | titlecase }}` runs left to right. You can also use pipes inside bindings, like `[title]="user.name | uppercase"`.

</details>

**Follow-ups:**
- Name five built-in pipes.
- How do you pass two parameters to a pipe? (`{{ list | slice:1:3 }}`, one colon before each)

**Avoid saying:** "A pipe changes the value in the component." It only changes what the template shows.

### Q2. What is the difference between a pure and an impure pipe?

**Say this first:** A pure pipe runs only when its input changes. For an object or array, that means a new reference. An impure pipe runs on every change detection, so it can be slow. Pipes are pure by default.

<details>
<summary>Deeper answer</summary>

You make a pipe impure with `@Pipe({ name: 'x', pure: false })`. Here is the classic case. A pure filter pipe gets an array. The component calls `items.push(newItem)`. The array reference is the same, so the pure pipe does not run again. The new item does not appear.

There are two fixes. You can make the pipe impure, but then it runs many times a second. The better fix is to create a new array: `items = [...items, newItem]`. Then the pure pipe sees a new reference and runs once.

The `async` pipe is impure. It must check the latest value of the observable on each change detection.

</details>

**Follow-ups:**
- Why is a pure pipe faster than a method call in a template?
- Is the `async` pipe pure or impure? (impure)

**Avoid saying:** "Impure pipes are for side effects like HTTP calls." No pipe should make HTTP calls or change state.

### Q3. Why is a pipe better than calling a method in the template?

**Say this first:** A method like `{{ formatPrice(price) }}` runs on every change detection, for every row. A pure pipe runs only when the input changes. On a big table, the pipe is much faster.

<details>
<summary>Deeper answer</summary>

Angular cannot know if a method returns the same result for the same input. So it calls the method each time it checks the template. A pure pipe promises "same input, same output". Angular uses this promise and skips the call when the input is the same. With signals, `computed()` gives the same benefit: it caches its result until a signal it reads changes.

</details>

**Follow-ups:**
- How would you find slow template calls? (Angular DevTools profiler)
- When would you use `computed()` instead of a pipe?

**Avoid saying:** "There is no difference, both run once." Methods run on every check.

### Q4. How does the async pipe work, and why do we use it?

**Say this first:** The async pipe subscribes to an observable or promise and returns its latest value. When the component is destroyed, it unsubscribes for us. So we get no memory leaks and no manual `subscribe` code.

<details>
<summary>Deeper answer</summary>

Until the first value arrives, the pipe returns `null`. Each time a new value comes, the pipe marks the component for check. So the async pipe works well with `OnPush` change detection. If the observable reference changes, the pipe unsubscribes from the old one and subscribes to the new one.

Watch one trap. If you use `user$ | async` three times in one template, you create three subscriptions. With an HTTP observable, that means three API calls. Use `@if (user$ | async; as user)` once and read `user` inside.

</details>

**Follow-ups:**
- What is the signal-based way to do this? (`toSignal(user$)`)
- How else can you unsubscribe? (`takeUntilDestroyed()`, `takeUntil`)

**Avoid saying:** "The async pipe makes the HTTP call faster." It only handles subscribing and unsubscribing.

### Q5. How do you create a custom pipe?

**Say this first:** Create a class with the `@Pipe` decorator and a name. Implement `PipeTransform` and write the `transform` method. Then add the pipe to the component's `imports`, or to an NgModule's `declarations` in older apps.

<details>
<summary>Deeper answer</summary>

Run `ng generate pipe truncate` to create the file. Keep `transform` pure: same input, same output, no side effects. Handle `null` and `undefined`, because API data is often missing. If the pipe needs a service, use `inject()` inside the pipe class. Here are good real examples:

- a pipe that masks a phone number as `98XXXXXX10`
- a pipe that shows "2 hours ago"
- a pipe that maps a status code to a label

</details>

**Follow-ups:**
- Can a pipe use dependency injection? (yes, with `inject()` or the constructor)
- How do you test a pipe? (create it with `new` and call `transform` in a unit test)

**Avoid saying:** "Pipes must be added to `providers`." They go in `imports` or `declarations`.

### Q6. Why does Angular not have filter and orderBy pipes like AngularJS?

**Say this first:** In AngularJS, `filter` and `orderBy` ran on every digest cycle and made big lists slow. Angular removed them on purpose. Filter and sort the data in the component or service instead.

<details>
<summary>Deeper answer</summary>

To work like the AngularJS filters, these pipes would need to be impure. They would then re-filter and re-sort the full list on every change detection. The Angular team chose to leave them out. Today you do it in a `computed()` signal or in the RxJS stream. Then the work happens once, only when the data or the filter changes.

```typescript
search = signal('');
visibleProducts = computed(() =>
  this.products().filter(p => p.name.toLowerCase().includes(this.search().toLowerCase()))
); // runs only when products or search change
```

</details>

**Follow-ups:**
- Where would you sort a 10,000-row list? (on the server, with paging)

**Avoid saying:** "Write an impure filter pipe." It works on small lists but becomes slow.

### Q7. How do you show amounts in Indian format, like ₹1,23,456.50?

**Say this first:** Use the `currency` pipe with `'INR'`. Also register the `en-IN` locale and set `LOCALE_ID` to `'en-IN'`. Without the locale, Angular uses US grouping, so you get ₹123,456.50.

<details>
<summary>Deeper answer</summary>

Import the locale data from `@angular/common/locales/en-IN` and call `registerLocaleData`. Provide `LOCALE_ID` in `bootstrapApplication` or in the root module. You can also pass the locale as the last parameter of one pipe call: `{{ amount | currency:'INR':'symbol':'1.2-2':'en-IN' }}`. The `date` pipe also follows the locale, for example for month names.

</details>

**Follow-ups:**
- How do you show the code "INR" instead of the symbol? (display parameter `'code'`)
- How do you change the date pipe's default time zone? (`DATE_PIPE_DEFAULT_OPTIONS`, Angular 15 and later)

**Avoid saying:** "Write a custom pipe for Indian commas." The built-in pipe does it with the right locale.

## Mistakes in real projects

1. **Using `push` with a pure filter pipe.** The list does not update on screen. Fix: create a new array with the spread syntax.
2. **Using `| async` many times on one HTTP observable.** Each use calls the API again. Fix: use it once with `as`, or convert it with `toSignal`.
3. **Making a pipe impure to "fix" a refresh bug.** The page becomes slow. Fix: pass new references, or use `computed()`.
4. **Doing heavy work or HTTP calls inside `transform`.** Pipes run often. Fix: load data in a service and keep pipes for formatting.
5. **Forgetting `null` checks.** The pipe throws when the API sends `null`. Fix: return an empty string or a default.

## Compare with

| | Pure pipe | Method in template | `computed()` signal |
| --- | --- | --- | --- |
| When it runs | Only when the input changes | On every change detection | Only when a signal it reads changes |
| Reuse | Any template, any component | Only that component | Only that component |
| Best for | Formatting for display | Avoid in templates | Derived data, like a filtered list |

## Where I used this

- Which custom pipe did you write? What did it format, and where did you use it?
- Did you ever see a list not update because of a pure pipe and `push`? How did you fix it?
- Did you replace `subscribe` code with the async pipe or with `toSignal`? What changed?
- Did your app need Indian money or date formats? How did you set the locale?

## Remember this

- Pipe = format a value for display: `{{ value | pipe:param }}`. The original value does not change.
- Pure (default): runs only when the input or reference changes. Impure: runs on every change detection.
- `push` does not trigger a pure pipe. Use a new array.
- The async pipe subscribes and unsubscribes for you. Use it once per stream.
- For ₹1,23,456.50, register `en-IN` and set `LOCALE_ID`.
