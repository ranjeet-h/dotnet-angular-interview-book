# Signal Forms

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A team has moved its components to signals. State lives in `signal()` and `computed()`. But the forms are still reactive forms, built on RxJS. To show a live total from the form, they write `toSignal(form.valueChanges)`. To react to "touched", they need extra code. The form model and the component state are two separate worlds that must be kept in sync.

**Signal Forms** join these worlds. Your data lives in one signal, and the form reads and writes that signal directly. Angular 21 added them as an **experimental** API. Angular 22 made them stable. Experimental means the names can change in any release, so check the docs on Angular 21.

## The idea in plain words

Think of a bank passbook and the bank's computer. In the old way, the clerk writes in the passbook and later types the same entry into the computer. Two copies can go out of sync. In the new way, the passbook is printed straight from the computer. There is one source of truth.

- The computer record is your **model signal**, like `signal({ email: '', password: '' })`.
- The printed passbook is the form on the screen.
- The bank's rules, like "minimum balance", are the **schema**: the list of validation rules.

**Signal Forms** are a way to build forms where the data is a signal you own. `form()` wraps that signal and gives a **field tree**: one field object for each property, with its value and state as signals.

## How it works

1. **You create a model signal.** It holds the form data, like `signal<LoginModel>({ email: '', password: '' })`.
2. **You call `form(model, schema)`.** The second argument is a **schema function**. Inside it, you attach rules to paths, like `required(p.email)`. A **path** points to one property of the model.
3. **Angular builds a field tree.** `loginForm.email` is the field for `email`. When you call it, `loginForm.email()`, you get its **field state**.
4. **The field state is a set of signals.** Examples are `value()`, `valid()`, `invalid()`, `errors()`, `touched()`, `dirty()`, `pending()` and `disabled()`.
5. **You bind inputs to fields in the template.** In Angular 22, this is the `FormField` directive with `[formField]="loginForm.email"`. Early Angular 21 releases called it `Field`, with `[field]`.
6. **When the user types, Angular writes into the model signal.** When code sets the model signal, the input updates. There is no separate copy of the data.
7. **Validation re-runs when the signals it reads change.** Errors appear in `errors()` as objects with a `kind` and an optional `message`.

```mermaid
flowchart LR
    M[Model signal] <--> F[form: field tree]
    S[Schema: required, email, validate] --> F
    F --> E[Field state signals: value, valid, errors, touched]
    F <--> I[Inputs bound with the field directive]
    E --> T[Template shows errors]
```

Rules you can use in the schema:

| Rule | What it does |
| --- | --- |
| `required`, `email`, `min`, `max`, `minLength`, `maxLength`, `pattern` | Built-in checks, like the classic `Validators` |
| `validate(path, fn)` | Your own sync rule. Return an error object or `null`. |
| `validateAsync`, `validateHttp` | Async rules, for example "is this email taken?" |
| `disabled`, `hidden`, `readonly` | Change a field's state based on a condition |
| `applyEach(path, schema)` | Apply a schema to each item of an array |
| `schema(fn)` and `apply(path, s)` | Make a reusable schema, like an address block |

## Code you would write at work

**A login form** (Angular 22):

```typescript
import { Component, signal } from '@angular/core';
import { form, FormField, required, email, minLength, submit } from '@angular/forms/signals';

interface LoginModel { email: string; password: string; }

@Component({
  selector: 'app-login',
  imports: [FormField],
  template: `
    <input type="email" [formField]="loginForm.email" />
    @if (loginForm.email().touched() && loginForm.email().invalid()) {
      @for (err of loginForm.email().errors(); track err.kind) { <small>{{ err.message }}</small> }
    }
    <input type="password" [formField]="loginForm.password" />
    <button (click)="login()">Login</button>
  `,
})
export class LoginComponent {
  model = signal<LoginModel>({ email: '', password: '' });

  loginForm = form(this.model, p => {
    required(p.email, { message: 'Email is required' });
    email(p.email, { message: 'Enter a valid email' });
    minLength(p.password, 8, { message: 'Use at least 8 characters' });
  });

  login() {
    // submit() marks all fields touched and runs the action only when the form is valid
    submit(this.loginForm, async form => {
      console.log(form().value()); // same data as this.model()
    });
  }
}
```

**A cross-field rule and a conditional rule:**

```typescript
signup = form(this.signupModel, p => {
  required(p.password);
  // The context gives value() for this field and valueOf() for any other field
  validate(p.confirmPassword, ({ value, valueOf }) =>
    value() === valueOf(p.password)
      ? null
      : { kind: 'mismatch', message: 'Passwords do not match' } // early previews used a customError() helper
  );
  // Phone is required only when the user picks "phone"
  required(p.phone, { when: ({ valueOf }) => valueOf(p.contactBy) === 'phone' });
});
```

**A reusable schema for an address:**

```typescript
const addressSchema = schema<Address>(a => {
  required(a.city);
  pattern(a.pinCode, /^\d{6}$/, { message: 'PIN code must be 6 digits' });
});

customerForm = form(this.customer, p => {
  required(p.name);
  apply(p.billingAddress, addressSchema);  // same rules, two places
  apply(p.shippingAddress, addressSchema);
});
```

**Loading data from the API.** Set the model signal; the form follows:

```typescript
this.customerApi.getById(id).subscribe(c => this.customer.set(c)); // inputs update at once
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | `ng-model` writes straight into `$scope`. The digest cycle keeps the screen in sync. | "AngularJS had one model too, but it used dirty checking, not signals." |
| Angular 2 to 13 | Template-driven and reactive forms. Reactive form values are `any`. | "Forms were built on RxJS and zone.js." |
| Angular 14 to 20 | Typed reactive forms. Signals arrive in 16, but forms are not signal-based. Teams use `toSignal(form.valueChanges)`. | "We bridged forms to signals by hand with `toSignal`." |
| Angular 21 | **Signal Forms** arrive as experimental, in `@angular/forms/signals`. Inputs bind with the `Field` directive and `[field]`. | "Signal Forms are new and experimental. The model is a signal we own." |
| Later 21 releases | The directive is renamed to `FormField`, bound with `[formField]`. Other names could still change. | "I check the exact names in our Angular version before using them." |
| Angular 22 and later | Signal Forms are stable. `form()`, `[formField]` and `submit()` are the core. | "Since 22 they are stable, so I use them for new forms." |

## Interview questions

### Q1. What are Signal Forms?

**Say this first:** Signal Forms are a newer forms API, experimental in Angular 21 and stable in 22. You keep your form data in a signal, and `form()` wraps it in a field tree. Each field gives its value, errors and touched state as signals, and the inputs write straight into your model signal.

<details>
<summary>Deeper answer</summary>

The main ideas are three. First, **one source of truth**: the model signal is the data, not a copy. Second, **schema-based validation**: rules live in one function next to the form, not on each control. Third, **everything is a signal**, so templates, `computed()` and zoneless change detection work without RxJS bridges. The API is in `@angular/forms/signals`. Template-driven and reactive forms are still supported.

</details>

**Follow-ups:**
- When did they become stable? (Angular 22)
- Do Signal Forms replace reactive forms? (not yet; both exist)

**Avoid saying:** "Signal Forms are reactive forms with `toSignal` added." They are a new model with no `FormControl` objects.

### Q2. How are Signal Forms different from reactive forms?

**Say this first:** In reactive forms, the `FormGroup` holds the values, and you read them with `form.value` or `valueChanges`. In Signal Forms, your own signal holds the values, and the form is a view over it. State like valid and touched is a signal, not an observable or a property.

<details>
<summary>Deeper answer</summary>

| | Reactive forms | Signal Forms |
| --- | --- | --- |
| Where data lives | Inside `FormControl` objects | In your model signal |
| Validators | On each control: `['', Validators.required]` | In a schema: `required(p.email)` |
| Change events | `valueChanges` observable | Read signals; use `computed` |
| Conditional rules | Add and remove validators by hand | `when` option, `disabled`, `hidden` |
| Status | Stable | Experimental in 21, stable in 22 |

With reactive forms, you often write `valueChanges` subscriptions to switch validators. With Signal Forms, a rule like `required(p.phone, { when: ... })` re-checks itself when the signal it reads changes.

</details>

**Follow-ups:**
- How do you get the form value in each style?
- Which one is easier to unit test, and why?

**Avoid saying:** "Signal Forms do not need validation on the server." The .NET API must still validate.

### Q3. How do you add validation in Signal Forms?

**Say this first:** I pass a schema function as the second argument to `form()`. Inside it, I call rules like `required(p.email)` and `minLength(p.password, 8)` on paths. For my own rules, I use `validate()` and return an error object with a `kind` and a `message`, or `null` when valid.

<details>
<summary>Deeper answer</summary>

Each rule accepts options, like a `message` for the error text. The errors show up in `field().errors()` as a list, so the template can loop over them. For async checks, like "email already registered", there are `validateAsync` and `validateHttp`. They use resources under the hood, so the field is `pending()` while the check runs. Rules can be grouped with `schema()` and reused with `apply()`, which keeps big forms tidy.

</details>

**Follow-ups:**
- How would you write a PAN number rule?
- How do you show the first error only? (read `errors()[0]`)

**Avoid saying:** "You add validators in the template with attributes." That is template-driven forms.

### Q4. How do you write cross-field and conditional rules?

**Say this first:** Inside `validate()`, the context gives `value()` for the current field and `valueOf(path)` for any other field. So I can compare password and confirm password. For conditional rules, I pass a `when` function, like "phone is required when contactBy is phone".

<details>
<summary>Deeper answer</summary>

Because `valueOf()` reads a signal, Angular tracks it. When the other field changes, the rule runs again by itself. In reactive forms, you need a group validator or a `valueChanges` subscription for this. Rules like `disabled(p.gstNumber, ...)` and `hidden(p.companyName, ...)` change field state from conditions too. A hidden or disabled field is not validated, which matches how users expect a form to behave.

</details>

**Follow-ups:**
- Where does a cross-field error appear in reactive forms? (on the group)
- How would you show or hide a whole section?

**Avoid saying:** "You need an effect to re-check the other field." The rule tracks it already.

### Q5. How do you read form state, like valid or touched?

**Say this first:** I call the field to get its state, then call the signal. For example, `loginForm.email().touched()` or `loginForm().invalid()` for the whole form. They are signals, so I can use them in templates and in `computed()`.

<details>
<summary>Deeper answer</summary>

`loginForm.email` is the field. `loginForm.email()` is its state object. `loginForm.email().value()` is the value. The root form works the same: `loginForm().valid()`. Common state signals are `value`, `valid`, `invalid`, `errors`, `touched`, `dirty`, `pending`, `disabled`, `hidden` and `readonly`. A `computed(() => loginForm().valid() && !saving())` can drive the Save button.

</details>

**Follow-ups:**
- What is the difference between `loginForm.email` and `loginForm.email()`?
- How do you mark all fields as touched on submit? (check the docs; there is a submit helper that does this)

**Avoid saying:** "Use `valueChanges` to know when the value changes." Signal Forms have no `valueChanges`; you read signals.

### Q6. Would you use Signal Forms in production today?

**Say this first:** It depends on the Angular version. On 22 they are stable, so I would use them for new forms. On 21 they are experimental, so I would try one small form first. I would not rewrite working reactive forms without a reason.

<details>
<summary>Deeper answer</summary>

A safe plan looks like this:

1. Keep all existing reactive forms. They are stable and fully supported.
2. Use Signal Forms for new forms once you are on Angular 22.
3. On Angular 21, try one small form, and expect names to change on upgrade.
4. Move an old form only when you need to change it anyway.

In the interview, this shows you know new features and also plan change with care.

</details>

**Follow-ups:**
- What did the Angular team rename during the experimental phase? (for example `Field` became `FormField`)
- How would you move one reactive form to Signal Forms?

**Avoid saying:** "We will rewrite every reactive form now." Reactive forms are still supported.

### Q7. How do you submit a Signal Form and show server errors?

**Say this first:** I call `submit(form, action)`. It marks all fields touched and runs the action only when the form is valid. The action sends the data to the .NET API. It returns the server's errors, and Angular shows them on the matching fields.

<details>
<summary>Deeper answer</summary>

The model is already a plain object in the shape of your DTO. ASP.NET Core returns a `ValidationProblemDetails` body with an `errors` object keyed by field name. In the action, turn each message into an error object and return it:

```typescript
await submit(this.signupForm, async f => {
  try {
    await firstValueFrom(this.api.register(f().value()));
    return undefined;                                   // no errors
  } catch {
    return { kind: 'server', fieldTree: f.email, message: 'Email already registered' };
  }
});
```

Keep server validation as the real rule. Client checks only give fast feedback.

</details>

**Follow-ups:**
- What does ASP.NET Core return for a model validation failure? (400 with `ValidationProblemDetails`)
- How do you stop a double submit? (disable the button while saving)

**Avoid saying:** "The form posts itself to the server." You still call `HttpClient` yourself.

## Mistakes in real projects

1. **Copying examples from an older or newer version.** Early previews used `[field]`; current versions use `[formField]`. Fix: use the docs for your exact Angular version.
2. **Changing the model object in place.** Writing `model().email = 'x'` does not notify Angular. Fix: `model.update(m => ({ ...m, email: 'x' }))`.
3. **Keeping a second copy of the data.** A separate `user` signal drifts from the form model. Fix: make the model signal the only copy.
4. **Using `effect` to re-check related fields.** Rules already track the signals they read. Fix: use `validate` with `valueOf`, or the `when` option.
5. **Mixing Signal Forms and reactive forms in one form.** Two models fight. Fix: one style per form.

## Compare with

| | Template-driven | Reactive | Signal Forms |
| --- | --- | --- | --- |
| Data lives in | A model object bound with `ngModel` | `FormGroup` and `FormControl` | Your model signal |
| Validation | Attributes and directives | Validator functions per control | Schema rules on paths |
| Reacting to changes | Two-way binding | `valueChanges` (RxJS) | Signals and `computed` |
| Status | Stable | Stable | Stable from Angular 22 |

See also [Template-driven vs reactive forms](template-driven-vs-reactive-forms.md) and [Signals](signals.md).

## Where I used this

- Did you try Signal Forms in a side project or a small form? What felt easier than reactive forms?
- Which reactive form in your app has the most `valueChanges` code? How would Signal Forms change it?
- What is your team's rule for experimental Angular APIs?
- How do you map .NET validation errors to form fields today?

## Remember this

- Signal Forms: `form(modelSignal, schema)`, from `@angular/forms/signals`. Experimental in 21, stable in 22.
- The model signal is the only copy of the data. Update it with `set` or `update`.
- Rules go in the schema: `required(p.email)`, `validate(p.x, fn)`, `when` for conditions, `valueOf` for other fields.
- Read state as signals: `form.email().errors()`, `form().valid()`.
- Bind inputs with `[formField]` (early previews used `[field]`). Submit with `submit()`.
