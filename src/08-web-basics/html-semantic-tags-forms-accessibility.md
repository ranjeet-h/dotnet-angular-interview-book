# HTML: semantic tags, forms and accessibility

> Type: A · Level: Basic · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A team builds a page only with `<div>` and `<span>`. It looks fine on screen. But a blind user with a screen reader hears "group, group, group" and cannot find the menu. Google also cannot tell which part is the main content.

The same page has a login form with no `<label>` tags. The user taps the word "Email" on a phone, and nothing happens. A tester runs an accessibility audit, and the client's release is blocked.

Good HTML fixes all of this at almost no cost. You only pick the right tag for each job.

## The idea in plain words

Think of a railway station. Signboards say "Ticket counter", "Platform 3", "Waiting room" and "Exit". Anyone can find their way, even a person who cannot see well, because a helper can read the boards aloud.

- The signboards are **semantic tags** like `<nav>`, `<main>` and `<footer>`.
- The helper who reads them aloud is the **screen reader**. It is software that reads the page aloud for blind users.
- A station with no boards is a page built only from `<div>` tags.

**Semantic HTML** means you use tags that say what the content is, not only how it looks.

**Accessibility (a11y)** means people with disabilities can use your page. The short form "a11y" comes from "a", then 11 letters, then "y".

## How it works

The browser reads your HTML and builds two trees from it.

1. **The DOM tree.** The DOM (Document Object Model) is the tree of elements that JavaScript and CSS work with.
2. **The accessibility tree.** The browser builds a second, smaller tree for screen readers. Each node has a **role** (button, link, heading), a **name** (the text it reads out) and a **state** (checked, expanded).
3. **Semantic tags fill the accessibility tree for free.** A `<button>` gets the role "button". A `<nav>` gets the role "navigation". A `<div>` gets no useful role.
4. **Labels give names.** A `<label for="email">` gives the input with `id="email"` the name "Email". Without it, the screen reader only says "edit text".
5. **The keyboard follows the tree.** The Tab key moves through links, buttons and form fields in page order. Real `<button>` and `<a href>` elements get focus by default. A `<div>` with a click handler does not.

```mermaid
flowchart LR
    H[HTML file] --> D[DOM tree]
    D --> A[Accessibility tree: role, name, state]
    A --> S[Screen reader reads it aloud]
    D --> R[Screen: what you see]
```

### The main semantic tags

| Tag | Use it for |
| --- | --- |
| `<header>` | The top of the page or of an article: logo, title |
| `<nav>` | A block of main navigation links |
| `<main>` | The main content. Only one visible `<main>` per page |
| `<article>` | Content that makes sense alone: a blog post, a product card, a comment |
| `<section>` | A themed part of the page, usually with its own heading |
| `<aside>` | Side content: related links, ads, a sidebar |
| `<footer>` | The bottom of the page or of an article |
| `<figure>` and `<figcaption>` | An image or chart with its caption |
| `<time datetime="2026-12-22">` | A date or time that machines can read |
| `<h1>` to `<h6>` | Headings in order. Screen reader users jump by headings |

### How a form sends data

1. The `<form>` has an `action` (the URL) and a `method` (`GET` or `POST`).
2. When the user submits, the browser collects every field that has a `name` attribute. A field with no `name` is not sent.
3. With `GET`, the data goes in the URL query string. With `POST`, it goes in the request body.
4. For a file upload, the form needs `enctype="multipart/form-data"`. Otherwise only the file name is sent.
5. Before sending, the browser runs built-in checks like `required`, `type="email"`, `min`, `max` and `pattern`. This is **HTML5 validation**.

## Code you would write at work

A page layout with semantic tags (HTML5, works in every modern browser):

```html
<!DOCTYPE html>                      <!-- standards mode, not quirks mode -->
<html lang="en">                     <!-- screen readers pick the right voice -->
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1"> <!-- needed for mobile -->
  <title>Orders - Acme Portal</title> <!-- the first thing a screen reader says -->
</head>
<body>
  <a href="#main" class="skip-link">Skip to main content</a> <!-- keyboard users skip the menu -->
  <header><img src="logo.png" alt="Acme Portal"></header>
  <nav aria-label="Main">
    <ul><li><a href="/orders" aria-current="page">Orders</a></li></ul>
  </nav>
  <main id="main">
    <h1>Orders</h1>
    <section aria-labelledby="pending-title">
      <h2 id="pending-title">Pending orders</h2>
    </section>
  </main>
  <footer>© Acme</footer>
</body>
</html>
```

An accessible form. Each rule in the comments is a common interview point:

```html
<form action="/account/register" method="post" novalidate> <!-- novalidate: we show our own messages -->
  <fieldset>
    <legend>Contact details</legend>          <!-- groups fields and names the group -->

    <label for="email">Email</label>
    <input id="email" name="email" type="email" required
           autocomplete="email" aria-describedby="email-help email-error">
    <small id="email-help">We send the invoice here.</small>
    <span id="email-error" role="alert"></span> <!-- read aloud when text appears -->

    <label for="phone">Mobile number</label>
    <input id="phone" name="phone" type="tel" pattern="[0-9]{10}" inputmode="numeric">
  </fieldset>

  <label><input type="checkbox" name="terms" required> I accept the terms</label>

  <button type="submit">Register</button>     <!-- a real button: focus and Enter work -->
</form>
```

The same label rule in Razor. `LabelFor` writes `<label for="Email">`, and `TextBoxFor` writes `id="Email"`, so they match:

```cshtml
@* ASP.NET MVC 5 (.NET Framework 4.x) *@
@Html.LabelFor(m => m.Email)
@Html.TextBoxFor(m => m.Email, new { type = "email", autocomplete = "email" })
@Html.ValidationMessageFor(m => m.Email)

@* ASP.NET Core MVC: tag helpers do the same *@
<label asp-for="Email"></label>
<input asp-for="Email" />
<span asp-validation-for="Email"></span>
```

In Angular, keep native elements and bind ARIA attributes with `attr.`:

```html
<!-- Angular 17+ template -->
<label for="city">City</label>
<input id="city" formControlName="city" [attr.aria-invalid]="form.controls.city.invalid">

<button type="button" (click)="toggle()" [attr.aria-expanded]="open()">
  Filters
</button>
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| HTML 4 and XHTML 1 (old WebForms pages) | Layout with `<div>` and often `<table>`. No `<nav>`, `<main>` or new input types. XHTML needed closed tags like `<br />`. | "Old WebForms pages often used tables for layout. We moved them to divs and semantic tags." |
| HTML5 (W3C Recommendation in 2014) | Adds semantic tags, new input types (`email`, `date`, `number`, `tel`, `range`), `required`, `pattern`, `placeholder`, `data-*` attributes, `<video>` and `<audio>`. | "HTML5 gave us semantic tags and built-in form validation." |
| HTML Living Standard (WHATWG) | HTML has no more version numbers. Browsers follow one living standard that keeps changing. Newer additions include `<dialog>`, the `popover` attribute and the `inert` attribute. | "Today HTML is a living standard. I check browser support on MDN or Can I Use before I use a new tag." |
| WCAG 2.0, 2.1 and 2.2 | WCAG (Web Content Accessibility Guidelines) has levels A, AA and AAA. Most contracts ask for AA. WCAG 2.2 came in 2023 and added rules like a minimum target size for buttons. | "Our client asked for WCAG 2.1 AA. We checked contrast, labels, keyboard use and focus." |
| AngularJS 1.x | Plain HTML templates with `ng-model`. Form checks with `ng-required` and `ng-pattern`. Accessibility was mostly manual. The `ngAria` module added some ARIA attributes. | "In AngularJS we used ngAria and manual ARIA attributes." |
| Angular 2 and later | Angular adds `novalidate` to forms by default and uses its own validators. The Angular CDK has an a11y package with `FocusTrap`, `LiveAnnouncer` and `FocusMonitor`. Angular ESLint has template rules for accessibility. | "We used CDK a11y for dialogs and Angular ESLint template rules to catch missing labels and alt text." |

## Interview questions

### Q1. What is semantic HTML, and why does it matter?

**Say this first:** Semantic HTML means using tags that describe the content, like `<nav>`, `<main>`, `<article>` and `<button>`. It helps screen readers, search engines and other developers. It also gives keyboard support for free.

<details>
<summary>Deeper answer</summary>

There are three gains.

- **Accessibility.** The browser builds the accessibility tree from tags. A screen reader user can jump straight to `<main>` or list all `<nav>` blocks.
- **SEO.** SEO (search engine optimisation) means helping Google understand and rank your page. Headings and `<article>` tell it what matters.
- **Code that is easy to read.** `<footer>` says more than `<div class="footer">`.

Example: a `<div onclick="save()">Save</div>` cannot get focus with Tab and does not work with Enter. A `<button>` does both with no extra code.

</details>

**Follow-ups:**
- Which tags did you add when you cleaned up an old page?
- Does semantic HTML change how the page looks? (No. It only changes meaning. CSS controls the look.)

**Avoid saying:** "Semantic tags are only for SEO." Accessibility is the bigger reason.

### Q2. What is the difference between `<div>`, `<section>` and `<article>`?

**Say this first:** `<div>` has no meaning; it is only a box for styling. `<section>` is a themed part of a page, usually with a heading. `<article>` is content that still makes sense if you take it out of the page, like a blog post or a product card.

<details>
<summary>Deeper answer</summary>

A quick test: could you share this block alone, like in an RSS feed? Then use `<article>`. Does it have its own heading and belong to this page? Use `<section>`. Do you only need a wrapper for flexbox? Use `<div>`.

An `<article>` can hold sections. A section can hold articles, like a "Latest news" section with several news articles.

</details>

**Follow-ups:**
- What is the difference between `<span>` and `<div>`? (`<span>` is inline, `<div>` is block. Neither has meaning.)
- How many `<main>` elements can a page have? (Only one visible at a time.)

**Avoid saying:** "`<section>` is the new `<div>`." Using `<section>` everywhere adds noise for screen readers.

### Q3. How do you make a form accessible?

**Say this first:** Every field gets a visible `<label>` linked with `for` and `id`. Related fields go in a `<fieldset>` with a `<legend>`. Error messages are linked to the field with `aria-describedby`, and the form works fully with the keyboard.

<details>
<summary>Deeper answer</summary>

A checklist I use:

1. A `<label>` for every input. A placeholder is not a label, because it disappears when you type.
2. The right input `type`, so phones show the right keyboard. `type="email"` shows the @ key.
3. `autocomplete` values like `email`, `name` and `tel`, so the browser can fill them.
4. Error text linked with `aria-describedby`. Mark the field with `aria-invalid="true"` when it has an error.
5. On submit with errors, move focus to the first field with an error, or to an error summary.
6. Do not show errors with colour alone. Add text or an icon too.
7. Use a real `<button type="submit">`.

</details>

**Follow-ups:**
- How do you announce an error to a screen reader? (`role="alert"` or `aria-live="polite"` on the message area.)
- How does `LabelFor` in MVC help? (It writes the `for` attribute that matches the input `id`.)

**Avoid saying:** "We used placeholders instead of labels to save space." This fails WCAG and confuses users.

### Q4. What is ARIA, and when should you use it?

**Say this first:** ARIA (Accessible Rich Internet Applications) is a set of attributes that add roles, names and states for screen readers. Examples are `role`, `aria-label`, `aria-expanded` and `aria-live`. The first rule is: do not use ARIA when a native HTML element already does the job.

<details>
<summary>Deeper answer</summary>

Use native first. A `<button>` is better than `<div role="button" tabindex="0">`. With the div, you must also add Enter and Space key handling yourself.

Use ARIA when HTML has no element for your widget, like tabs, a combobox or a tree. Common attributes:

- `aria-label="Close"`: a name for an icon-only button.
- `aria-labelledby="id"`: take the name from another element's text.
- `aria-describedby="id"`: extra help or error text.
- `aria-expanded="true"`: a menu or accordion is open.
- `aria-live="polite"`: read new text in this area when it changes, like "3 results found".
- `aria-hidden="true"`: hide a decorative icon from screen readers.

ARIA changes only what the screen reader hears. It does not add behaviour or keyboard support.

</details>

**Follow-ups:**
- What happens if you put `aria-hidden="true"` on a focusable button? (Keyboard users can reach a button the screen reader cannot describe. Never do this.)
- What is the difference between `aria-label` and `aria-labelledby`?

**Avoid saying:** "We add ARIA roles to every div to make it accessible." Wrong ARIA is worse than no ARIA.

### Q5. What is the difference between GET and POST in a form?

**Say this first:** GET puts the form data in the URL query string. It is for reading, like a search form, and the result can be bookmarked. POST sends data in the request body. It is for changing data, like saving an order or logging in.

<details>
<summary>Deeper answer</summary>

- GET data shows in the browser history and server logs. Never send passwords with GET.
- URLs have length limits in browsers and servers, so large data needs POST.
- A file upload needs `method="post"` and `enctype="multipart/form-data"`.
- POST is not safe to repeat. That is why sites use the **Post/Redirect/Get** pattern. After a POST, the server redirects to a GET page, so a page refresh does not submit again.
- HTML forms only support GET and POST. PUT and DELETE come from JavaScript, for example from Angular `HttpClient`.

</details>

**Follow-ups:**
- Is POST more secure than GET? (Only a little: data is not in the URL. Both need HTTPS.)
- What is Post/Redirect/Get, and how did you do it in MVC? (`return RedirectToAction(...)` after saving.)

**Avoid saying:** "POST is encrypted and GET is not." HTTPS encrypts both.

### Q6. What is the difference between `disabled` and `readonly`?

**Say this first:** A `readonly` field cannot be changed, but it can get focus and its value is sent with the form. A `disabled` field cannot get focus, looks grey, and its value is not sent with the form.

<details>
<summary>Deeper answer</summary>

This causes real bugs. A developer disables a field to stop edits, and then the server gets `null` for it. If you need the value on the server, use `readonly` or a hidden field.

In Angular reactive forms, `control.disable()` also removes the value from `form.value`. Use `form.getRawValue()` to get disabled values too.

`readonly` works on text inputs and textareas. It does not work on checkboxes or `<select>`.

</details>

**Follow-ups:**
- How do you stop a user from changing a select box but still send its value?
- Can a user still change a `readonly` field? (Yes, with browser dev tools. Always check on the server.)

**Avoid saying:** "They are the same." The submit behaviour is different.

### Q7. How do you write good alt text for images?

**Say this first:** Alt text describes what the image means in this place, in a short phrase. A decorative image gets an empty `alt=""` so screen readers skip it. Never leave `alt` out.

<details>
<summary>Deeper answer</summary>

- A logo that links home: `alt="Acme Portal home"`.
- A chart: a short summary in `alt`, and the full data in a table or text nearby.
- A product photo: `alt="Blue cotton kurta, front view"`.
- A decorative line or background shape: `alt=""`.
- Do not start with "Image of". The screen reader already says "image".

If `alt` is missing, many screen readers read the file name, like "IMG_2041.jpg".

</details>

**Follow-ups:**
- How do you hide an icon font or SVG icon? (`aria-hidden="true"` on the icon, and a text label on the button.)
- What about images added in CSS? (They are decoration. Put meaningful images in HTML.)

**Avoid saying:** "We put the file name in alt." It helps nobody.

### Q8. How do you test a page for accessibility?

**Say this first:** I use automatic tools first, like Lighthouse or axe DevTools in Chrome. Then I test by hand: I use only the keyboard, I check focus is visible, and I try a screen reader like NVDA on Windows. Tools find only part of the problems, so the manual check matters.

<details>
<summary>Deeper answer</summary>

My steps:

1. Run Lighthouse in Chrome DevTools, or the axe browser extension.
2. Unplug the mouse. Use Tab, Shift+Tab, Enter, Space and Esc. Can I reach and use everything? Can I see where the focus is?
3. Zoom to 200%. Does the layout still work?
4. Check colour contrast. WCAG AA needs 4.5:1 for normal text and 3:1 for large text.
5. Use NVDA (free, Windows) or Narrator. Listen to the form labels and error messages.
6. In CI, add Angular ESLint template rules, or axe checks in end-to-end tests with Playwright or Cypress.

</details>

**Follow-ups:**
- What did the audit find in your project, and what did you fix?
- How do you trap focus inside a modal dialog? (CDK `cdkTrapFocus`, or the native `<dialog>` with `showModal()`.)

**Avoid saying:** "Lighthouse gives 100, so the page is accessible." Automatic tools cannot judge if a label makes sense.

### Q9. What is the use of `<!DOCTYPE html>` and the `lang` attribute?

**Say this first:** `<!DOCTYPE html>` tells the browser to use standards mode. Without it, the browser uses quirks mode, which copies old browser bugs. The `lang` attribute on `<html>` tells screen readers and translators which language the page uses.

<details>
<summary>Deeper answer</summary>

In quirks mode, the box model and some layout rules behave like very old Internet Explorer. Pages without a doctype can look broken in subtle ways.

For a page in Hindi, use `<html lang="hi">`. For one Hindi phrase on an English page, use `<span lang="hi">`. The screen reader then switches voice.

</details>

**Follow-ups:**
- What are `data-*` attributes? (Your own attributes, like `data-order-id="42"`, which JavaScript reads with `element.dataset.orderId`.)
- What are void elements? (Tags with no closing tag, like `<img>`, `<input>` and `<br>`.)

**Avoid saying:** "The doctype is just a comment." It changes how the browser renders the page.

## Mistakes in real projects

1. **Clickable `<div>` and `<span>`.** Keyboard users cannot reach them. Fix: use `<button>` for actions and `<a href>` for navigation.
2. **Placeholder used as the label.** The hint vanishes when the user types. Fix: add a visible `<label>`, and keep the placeholder only as an example.
3. **`outline: none` on focus.** Keyboard users lose track of where they are. Fix: keep the outline, or style `:focus-visible` with a clear ring.
4. **A disabled field whose value the server needs.** The value is not posted, so the server saves `null`. Fix: use `readonly`, or send the value another way.
5. **Headings picked for size.** A team uses `<h4>` because it "looks right", and skips `<h2>` and `<h3>`. Fix: use heading levels in order and set the size in CSS.

## Compare with

| | Native HTML element | ARIA on a `<div>` |
| --- | --- | --- |
| Role for screen readers | Built in | You add `role="..."` |
| Keyboard focus | Built in for buttons, links, inputs | You add `tabindex="0"` |
| Enter and Space keys | Built in | You write key handlers |
| Form submit and validation | Built in | Not available |
| When to use | Almost always | Only for custom widgets HTML does not have, like tabs or a tree |

## Where I used this

- Did any client or audit ask for WCAG AA? What did you fix to pass?
- Think of one old WebForms or MVC page you cleaned up. Which tags or labels did you add?
- Did you build a modal, dropdown or tabs in Angular? How did you handle focus and the Esc key?
- Did a disabled field ever send `null` to your API? How did you find and fix it?

## Remember this

- Pick the tag that says what the content is: `<nav>`, `<main>`, `<button>`, not only `<div>`.
- Every input needs a `<label for>`. A placeholder is not a label.
- Only fields with a `name` are posted. `disabled` fields are not posted; `readonly` ones are.
- First rule of ARIA: use a native element if one exists.
- Test with Lighthouse or axe, then with only the keyboard, then with a screen reader.
