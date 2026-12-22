# Internationalization and accessibility

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A bank's Angular app is in English only. The bank now wants Hindi and Marathi. All the text is typed straight into 300 templates, and dates show as `12/05/2026`. Some users read that as 12 May, others as 5 December.

The same app fails an audit. A blind user cannot log in, because the screen reader says only "button" for the eye icon. A keyboard user cannot close a popup. Both problems are cheaper to fix early than late. Interviewers ask about them because many Indian companies build for global clients and for government rules.

## The idea in plain words

Think of a railway station announcement. The same message plays in Hindi, English and the local language. The train number and time stay the same. Only the words change. The station also has ramps, Braille signs and a display board for people who cannot hear the announcement.

- The message in many languages is **internationalization**.
- The ramps, Braille and display boards are **accessibility**.

**Internationalization (i18n)** means building the app so text, dates, numbers and currency can change by language and region. "i18n" is short for "i", then 18 letters, then "n". **Localization (l10n)** is the actual work of translating into one language.

**Accessibility (a11y)** means people with disabilities can use the app. That includes people who use a screen reader, only a keyboard, zoom or high contrast.

A **locale** is a language plus a region, like `en-IN` (English, India) or `hi-IN` (Hindi, India).

## How it works

**Angular's built-in i18n works at build time.**

1. Install it with `ng add @angular/localize`.
2. Mark text in templates with the `i18n` attribute. Mark text in TypeScript with the `$localize` tag.
3. Run `ng extract-i18n`. It creates a source file, usually `messages.xlf` in the XLIFF format, with every marked text.
4. Translators fill a copy per language, like `messages.hi.xlf`.
5. In `angular.json`, list the locales and set `"localize": true` on the build.
6. `ng build` makes one copy of the app per locale, like `dist/app/browser/en-IN/` and `dist/app/browser/hi/`. Each copy has the text built in.
7. The server sends each user to the right folder. Changing language means loading the other folder.

**Runtime translation libraries work differently.** ngx-translate and Transloco load a JSON file of translations while the app runs. One build serves all languages, and the language can change without a reload.

**Accessibility works in layers.**

1. Use the right HTML element: `<button>` for actions, `<a>` for links, `<label>` for inputs, headings in order.
2. Give text to things that have none: `alt` on images, `aria-label` on icon buttons.
3. Make everything work with the keyboard: Tab to reach, Enter or Space to press, Escape to close.
4. Manage focus: move it into a dialog when it opens, and back when it closes.
5. Announce changes that happen without a page load, like "Order saved", with a live region.
6. Use enough colour contrast, and never use colour alone to show meaning.

**ARIA** (Accessible Rich Internet Applications) is a set of HTML attributes, like `aria-label` and `aria-expanded`. It tells screen readers what an element is and what state it is in. The first rule of ARIA: if a normal HTML element does the job, use it instead.

## Code you would write at work

**Marking text for translation** (Angular 9 and later):

```html
<!-- meaning|description@@id: the id stays the same even if the English text changes -->
<h1 i18n="Page title|Title of the orders page@@ordersTitle">My orders</h1>

<!-- translate an attribute -->
<input i18n-placeholder="@@searchPlaceholder" placeholder="Search orders" />

<!-- plural with ICU syntax -->
<span i18n="@@itemCount">{count, plural, =0 {No items} =1 {One item} other {{{count}} items}}</span>
```

**Text in TypeScript:**

```typescript
// $localize is a tagged template; the build replaces it with the translated text
this.toast.show($localize`:@@orderSaved:Order ${orderId} saved`);
```

**Building one app per language** in `angular.json`:

```json
"i18n": {
  "sourceLocale": "en-IN",
  "locales": {
    "hi": "src/locale/messages.hi.xlf",
    "mr": "src/locale/messages.mr.xlf"
  }
},
"architect": { "build": { "options": { "localize": true } } }
```

**Dates and money in Indian format:**

```html
<!-- ₹1,23,456.50: en-IN uses lakh grouping -->
{{ amount | currency: 'INR' : 'symbol' : '1.2-2' : 'en-IN' }}

<!-- 05/12/2026: say the format clearly, never rely on the default -->
{{ orderDate | date: 'dd/MM/yyyy' }}
```

The locale argument `'en-IN'` works only if that locale's data is loaded. A build with `localize` loads it for each built locale. Otherwise, call `registerLocaleData(localeEnIn)` at startup, with the data imported from `@angular/common/locales/en-IN`.

**An accessible icon button and a live message:**

```html
<!-- the screen reader says "Show password, toggle button, not pressed" -->
<button type="button" (click)="toggle()" aria-label="Show password" [attr.aria-pressed]="shown()">
  <mat-icon aria-hidden="true">visibility</mat-icon>
</button>
```

```typescript
private announcer = inject(LiveAnnouncer); // from @angular/cdk/a11y

save() {
  this.api.save(this.form.value).subscribe(() =>
    this.announcer.announce('Order saved', 'polite')); // read aloud without moving focus
}
```

**Moving focus to the page heading after navigation**, so screen reader users know the page changed:

```typescript
// app.component.ts
constructor() {
  inject(Router).events.pipe(
    filter(e => e instanceof NavigationEnd),
    takeUntilDestroyed(),
  ).subscribe(() => document.querySelector<HTMLElement>('h1')?.focus()); // h1 needs tabindex="-1"
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | No built-in translation. `angular-translate` was the common library. The `ngAria` module added some ARIA attributes. | "AngularJS apps used angular-translate at runtime." |
| Angular 2 to 8 | The `i18n` attribute and XLIFF files work in templates. There is no way to translate text in TypeScript code. Each language needs a full separate build. ngx-translate is very common. | "Old built-in i18n could not translate strings in code, so many teams used ngx-translate." |
| Angular 9 to 13 | `@angular/localize` and `$localize` arrive. The CLI builds the app once, then puts in each language's text, which is much faster. The older `ng xi18n` command becomes `ng extract-i18n`. | "`$localize` lets us translate text in TypeScript too." |
| Angular 14 to 20 | Routes get a `title` property, so each page sets the browser tab title. The CDK a11y tools (`LiveAnnouncer`, `FocusTrap`, `FocusMonitor`) keep improving. Angular ESLint has template accessibility rules. | "We set route titles and use the CDK for focus and announcements." |
| Angular 21 and later | Angular Aria arrives as a developer preview: unstyled components with keyboard and screen reader support built in. Built-in i18n works the same way. Check the docs for your version. | "For a custom design system, Angular Aria gives accessible behaviour without styles." |

## Interview questions

### Q1. How does Angular's built-in i18n work?

**Say this first:** I mark text with the `i18n` attribute in templates and `$localize` in code. `ng extract-i18n` collects it into an XLIFF file for translators. With `localize: true`, the build makes one copy of the app per language, with the translated text built in.

<details>
<summary>Deeper answer</summary>

Because translation happens at build time, there is no lookup cost while the app runs. The downside is one output folder per language. Switching language means a full page reload to another URL, like `/hi/orders`.

Give each message a custom id with `@@`, like `@@ordersTitle`. Without it, Angular makes an id from the text. Then a small change in the English text makes a new id, and the old translation is lost.

The server must send each locale's `index.html` for deep links. On IIS or Azure App Service, add a rewrite rule per locale folder.

</details>

**Follow-ups:**
- Why should you give custom ids?
- How do you serve one locale with `ng serve`? (Add a build configuration with `"localize": ["hi"]`.)

**Avoid saying:** "Angular translates the text using Google Translate." Human translators fill the XLIFF files.

### Q2. Built-in i18n or ngx-translate or Transloco: which would you choose?

**Say this first:** Built-in i18n is compile-time. It is fast and official, but needs one build per language and a reload to switch. ngx-translate and Transloco translate at runtime from JSON files. One build serves all languages, and the user can switch without a reload. I choose based on whether the language must change at runtime.

<details>
<summary>Deeper answer</summary>

| | Built-in `@angular/localize` | ngx-translate or Transloco |
| --- | --- | --- |
| When text is replaced | At build time | While the app runs |
| Switch language | Reload another URL | Instantly |
| Builds | One output folder per language | One for all |
| Translations in a database | Hard | Easy: load JSON from the .NET API |
| Speed | Fastest | Small runtime cost |

If business users must edit text in an admin screen, a runtime library is easier. The .NET API can serve translations from SQL Server as JSON.

</details>

**Follow-ups:**
- How would you lazy load translation files per feature? (Transloco supports scoped translations per lazy route.)

**Avoid saying:** "Built-in i18n is old and not used." It is the official option and works well for public sites.

### Q3. How do you handle plurals and gender in translations?

**Say this first:** I use ICU message syntax inside the text. For plurals: `{count, plural, =0 {No items} =1 {One item} other {{{count}} items}}`. For choices like gender, I use `select`. Each language can then use its own plural rules.

<details>
<summary>Deeper answer</summary>

Do not build sentences by joining strings, like `count + ' item' + (count > 1 ? 's' : '')`. Other languages have different plural rules and word order. Give translators the whole sentence.

`select` works like a switch: `{role, select, admin {Administrator} other {User}}`.

</details>

**Follow-ups:**
- Why is joining strings bad for translation?

**Avoid saying:** "I add 's' for plurals." That works only in English.

### Q4. How do you show dates, numbers and currency for Indian users?

**Say this first:** I use Angular's pipes with the right locale. `currency: 'INR'` with locale `en-IN` gives `₹1,23,456.50`, in lakh grouping. For dates, I give an explicit format like `dd/MM/yyyy`, so 05/12 is never confused. I keep dates in UTC in the .NET API and SQL Server, and convert only for display.

<details>
<summary>Deeper answer</summary>

`LOCALE_ID` sets the default locale for all pipes. You can also pass a locale to a single pipe. Locale data for anything other than `en-US` must be loaded, either by a localized build or by `registerLocaleData`.

For time zones, store `datetimeoffset` or UTC `datetime2` in SQL Server. Send ISO 8601 strings like `2026-12-05T10:30:00Z` from the API. The `date` pipe shows them in the user's local time zone by default.

</details>

**Follow-ups:**
- What happens if you use locale `'hi'` without loading its data? (Angular throws a "missing locale data" error.)
- How do you send dates from Angular to the .NET API? (As ISO strings.)

**Avoid saying:** "I format dates with string concatenation." Use pipes or `Intl` APIs.

### Q5. What do you do to make an Angular app accessible?

**Say this first:** I start with semantic HTML: real buttons, links, labels and headings. Then I make sure everything works with only the keyboard, with visible focus. I add ARIA only where HTML is not enough, like icon buttons. I check contrast and test with axe and a screen reader like NVDA.

<details>
<summary>Deeper answer</summary>

The target is usually **WCAG 2.1 or 2.2 level AA**. WCAG means Web Content Accessibility Guidelines. Many global clients require it. Indian government sites follow GIGW, the Guidelines for Indian Government Websites, which are based on WCAG.

Key checks:
- Every input has a `<label>` or `mat-label`.
- Every meaningful image has `alt`. A decorative image has `alt=""`.
- Text contrast is at least 4.5 to 1, or 3 to 1 for large text.
- Errors are shown in text, not only in red.
- Focus moves into dialogs and comes back when they close. Material dialogs do this for you.
- Each route sets a page title.

</details>

**Follow-ups:**
- What is WCAG AA?
- Which parts of Angular Material help? (Dialog focus trap, `mat-label`, keyboard support in menus and lists.)

**Avoid saying:** "Accessibility is only for government projects." It is often in client contracts and helps every user.

### Q6. Why is `<div (click)>` worse than `<button>`?

**Say this first:** A `<button>` can be reached with Tab, pressed with Enter or Space, and a screen reader calls it a button. A `<div>` with a click handler has none of these. To fix a div you need `role`, `tabindex` and key handlers, so it is better to use a button.

<details>
<summary>Deeper answer</summary>

To make a div work like a button you need `role="button"`, `tabindex="0"`, and handlers for both Enter and Space. You get all of this for free with `<button type="button">`. Style the button with CSS if it must look different.

Same idea for links. If it goes to another page, use `<a routerLink>`. If it does an action on this page, use `<button>`.

Angular ESLint has template rules that catch some of these, like click handlers without key handlers.

</details>

**Follow-ups:**
- Why add `type="button"`? (Inside a form, a button without a type submits the form.)

**Avoid saying:** "Adding `role="button"` is enough." Without `tabindex` and key handlers, keyboard users still cannot use it.

### Q7. How does a screen reader user know that something changed on the page?

**Say this first:** In a single-page app, the page does not reload, so the screen reader may say nothing. For messages like "Order saved", I use a live region, for example with the CDK `LiveAnnouncer`. After a route change, I move focus to the main heading and set a new page title.

<details>
<summary>Deeper answer</summary>

A **live region** is an element with `aria-live="polite"` or `aria-live="assertive"`. When its text changes, the screen reader reads it out. `polite` waits until the user is idle. `assertive` interrupts, so keep it for urgent errors.

`LiveAnnouncer.announce(message)` creates and manages this region for you.

For route changes, set `title` on each route (Angular 14 and later). Move focus to the `<h1>` with `tabindex="-1"` after `NavigationEnd`.

</details>

**Follow-ups:**
- What is the difference between `polite` and `assertive`?

**Avoid saying:** "Screen readers read everything that changes on the screen by themselves." They do not, unless you use live regions or move focus.

### Q8. How do you test accessibility?

**Say this first:** I use automated tools first: axe DevTools, the Lighthouse accessibility audit and Angular ESLint template rules in the build. Automated tools catch only part of the problems, so I also test by hand. I use the app with only the keyboard and try key flows with a screen reader.

<details>
<summary>Deeper answer</summary>

A practical routine:
1. ESLint template accessibility rules in the Azure DevOps pipeline, so the build warns early.
2. axe checks inside end-to-end tests with Playwright or Cypress, on main pages.
3. A manual keyboard pass before release: Tab order, visible focus, no keyboard traps.
4. A screen reader pass on the most important flows, like login and checkout. NVDA is free on Windows.
5. Zoom to 200 percent and check that nothing breaks or hides.

</details>

**Follow-ups:**
- What is a keyboard trap? (Focus goes into an element and cannot get out with the keyboard.)

**Avoid saying:** "Lighthouse gave 100, so the app is accessible." A perfect score still misses many real problems.

## Mistakes in real projects

1. **Hard-coded text everywhere.** Adding a language later means editing every template. Fix: mark text with `i18n` or a translate pipe from the start.
2. **Joining strings to build sentences.** Translations read wrong in other languages. Fix: one full message with ICU plurals and placeholders.
3. **Dates without a format or time zone.** 05/12 means two different days to two users. Fix: explicit formats, UTC in the API, convert only for display.
4. **Clickable divs and icon buttons without labels.** Keyboard and screen reader users are stuck. Fix: `<button>`, `aria-label` and `aria-hidden` on the icon.
5. **Removing focus outlines with CSS** because they "look ugly". Keyboard users cannot see where they are. Fix: style a clear focus ring with `:focus-visible`.

## Compare with

| | Internationalization (i18n) | Localization (l10n) | Accessibility (a11y) |
| --- | --- | --- | --- |
| What it means | Make the app ready for many languages and regions | Translate and adapt for one language | Make the app usable by people with disabilities |
| Who does it | Developers | Translators, with developers | Developers, designers and testers |
| Angular tools | `@angular/localize`, `$localize`, pipes, `LOCALE_ID` | XLIFF files, translation JSON | Semantic HTML, CDK a11y, Material, ESLint rules |

## Where I used this

- Did any app you built support more than one language? Built-in i18n or a library? Why?
- How did your app show dates, time zones and money? Did you ever fix a date bug?
- Did your project have an accessibility requirement, like WCAG AA, or an audit? What did you fix?
- Which screen was hardest to make work with only the keyboard?

## Remember this

- Built-in i18n: `i18n` attribute, `$localize`, `ng extract-i18n`, one build per language.
- Runtime libraries (ngx-translate, Transloco): one build, switch language without reload.
- Plurals: ICU `plural` syntax. Money: `currency: 'INR'` with `en-IN`. Dates: explicit format, UTC in the API.
- Accessibility: semantic HTML first, keyboard always, ARIA only where needed.
- Test with axe and ESLint, then by hand with the keyboard and a screen reader.
