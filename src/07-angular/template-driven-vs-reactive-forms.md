# Template-driven vs reactive forms

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A small contact form has two fields: email and message. A loan application form has 40 fields, sections that appear based on earlier answers, and rules like "end date must be after start date". The same tool does not fit both well.

Angular has two classic ways to build forms. **Template-driven forms** keep the form in the HTML and are quick for small forms. **Reactive forms** keep the form in TypeScript and are better for big, dynamic and well-tested forms. Interviewers ask about the difference in almost every Angular round.

## The idea in plain words

Think of two ways to fill a bank account opening form.

- In a small branch, the clerk gives you a printed form. You fill it, and the clerk reads it at the end. The form lives on paper. That is **template-driven**: the form lives in the HTML.
- In a big bank, the clerk types your details into a computer screen. The system checks each field as you go and can add sections on the fly. The form lives in the system. That is **reactive**: the form lives in TypeScript code.

A **template-driven form** is built with directives in the template, mainly `ngModel`. A **reactive form** is built as objects in the component, like `FormGroup` and `FormControl`, and the template only connects to them.

## How it works

Both kinds use the same building blocks under the hood:

- **`FormControl`** holds the value and the state of one field.
- **`FormGroup`** holds a set of named controls, like a whole form or an address section.
- **`FormArray`** holds a list of controls, like many phone numbers.

**Template-driven forms:**

1. You import `FormsModule`.
2. You put `[(ngModel)]` and a `name` on each input.
3. Angular's `NgForm` directive creates the `FormGroup` for you. Each `NgModel` directive creates a `FormControl`.
4. You add validation with HTML attributes like `required`, `minlength` and `email`.
5. You get the form in the template with `#f="ngForm"`.

**Reactive forms:**

1. You import `ReactiveFormsModule`.
2. You create the `FormGroup` in the component, often with `FormBuilder`.
3. You add validators as functions, like `Validators.required`.
4. In the template, you connect with `[formGroup]` and `formControlName`.
5. You read and react to changes with `valueChanges` or `form.value`.

Every control tracks the same states. Angular adds a CSS class for each:

| State | Meaning | CSS class |
| --- | --- | --- |
| `valid` / `invalid` | Passes or fails its validators | `ng-valid` / `ng-invalid` |
| `pending` | An async validator is running | `ng-pending` |
| `pristine` / `dirty` | The user has not changed / has changed the value | `ng-pristine` / `ng-dirty` |
| `untouched` / `touched` | The user has not left / has left the field (blur) | `ng-untouched` / `ng-touched` |
| `disabled` | The control is turned off and its value is left out of `value` | none |

```mermaid
flowchart LR
    subgraph Template-driven
      T1[HTML with ngModel] --> T2[Directives create FormControls]
    end
    subgraph Reactive
      R1[FormGroup in TypeScript] --> R2[Template binds with formControlName]
    end
    T2 --> M[Same FormControl and FormGroup classes]
    R2 --> M
```

## Code you would write at work

**A small template-driven form** (Angular 17 and later for `@if`):

```typescript
@Component({
  selector: 'app-contact',
  imports: [FormsModule],
  template: `
    <form #f="ngForm" (ngSubmit)="send(f)">
      <input name="email" [(ngModel)]="model.email" required email #email="ngModel" />
      @if (email.invalid && email.touched) { <small>Enter a valid email.</small> }

      <textarea name="message" [(ngModel)]="model.message" required maxlength="500"></textarea>
      <button [disabled]="f.invalid">Send</button>
    </form>
  `,
})
export class ContactComponent {
  model = { email: '', message: '' }; // ngModel writes into this object

  send(f: NgForm) {
    console.log(this.model); // already up to date because of two-way binding
    f.resetForm();           // clears values and the submitted state
  }
}
```

**A typed reactive form** (Angular 14 and later for typed forms):

```typescript
@Component({
  selector: 'app-customer-form',
  imports: [ReactiveFormsModule],
  template: `
    <form [formGroup]="form" (ngSubmit)="save()">
      <input formControlName="name" />
      @if (form.controls.name.touched && form.controls.name.hasError('required')) {
        <small>Name is required.</small>
      }
      <input formControlName="email" />
      <div formGroupName="address">
        <input formControlName="city" />
        <input formControlName="pinCode" />
      </div>
      <button type="submit">Save</button>
    </form>
  `,
})
export class CustomerFormComponent {
  private fb = inject(FormBuilder);

  form = this.fb.nonNullable.group({            // nonNullable: reset() goes back to '' not null
    name: ['', Validators.required],
    email: ['', [Validators.required, Validators.email]],
    address: this.fb.nonNullable.group({
      city: [''],
      pinCode: ['', Validators.pattern(/^\d{6}$/)], // Indian PIN code: 6 digits
    }),
  });

  save() {
    if (this.form.invalid) {
      this.form.markAllAsTouched(); // show all errors at once
      return;
    }
    const dto = this.form.getRawValue(); // typed: { name: string; email: string; address: {...} }
    // this.customerApi.create(dto).subscribe(...)
  }
}
```

**Loading data from the API into the form:**

```typescript
this.customerApi.getById(id).subscribe(c => this.form.patchValue(c)); // fills only matching fields
```

**Reacting to a field change:**

```typescript
this.form.controls.address.controls.pinCode.valueChanges.pipe(
  debounceTime(400),
  filter(pin => /^\d{6}$/.test(pin)),
  switchMap(pin => this.pinApi.lookup(pin).pipe(catchError(() => EMPTY))), // one failure must not end the stream
  takeUntilDestroyed(),                           // call in the constructor
).subscribe(place => this.form.controls.address.controls.city.setValue(place.city));
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | `ng-model` on inputs. A named `<form>` gives `form.field.$valid`, `$dirty`, `$touched`. Validation with `required` and `ng-pattern`. | "Template-driven forms in Angular feel like AngularJS forms." |
| Angular 2 to 13 | Both kinds exist. Reactive form values are typed as `any`. | "Before 14, `form.value` was `any`, so typos in field names were not caught." |
| Angular 14 | **Typed forms.** `FormControl<string \| null>`, `nonNullable`, `FormRecord`. `ng update` changes old code to `UntypedFormGroup` and `UntypedFormControl`. | "Typed forms catch wrong field names and types at compile time." |
| Angular 15 to 17 | Standalone components import `FormsModule` or `ReactiveFormsModule` directly. | "Forms work the same in standalone components; only the imports moved." |
| Angular 18 | Each control has an `events` observable. It reports value, status, touched, pristine, submit and reset changes in one stream. | "In 18 we can listen to touched and pristine changes, which was hard before." |
| Angular 21 | **Signal Forms** arrive as experimental, in `@angular/forms/signals`. | "In 21 they were experimental, so we stayed on reactive forms." |
| Angular 22 and later | Signal Forms are stable. Template-driven and reactive forms are still fully supported. | "For new forms on 22, I can use Signal Forms. I keep working reactive forms." |

## Interview questions

### Q1. What is the difference between template-driven and reactive forms?

**Say this first:** In template-driven forms, the form is defined in the HTML with `ngModel`, and Angular creates the form objects for you. In reactive forms, I create the `FormGroup` and `FormControl` objects in TypeScript, and the template only binds to them. Reactive forms are easier to test, type and change at run time.

<details>
<summary>Deeper answer</summary>

| | Template-driven | Reactive |
| --- | --- | --- |
| Module | `FormsModule` | `ReactiveFormsModule` |
| Form model | Created by directives | Created by you in the class |
| Validation | HTML attributes, or custom directives | Validator functions |
| Data flow | Async, through two-way binding | Sync, you read the model directly |
| Unit tests | Need the template | Test the class without the DOM |
| Dynamic fields | Hard | Easy, with `FormArray` and `addControl` |

Both use the same `FormControl` and `FormGroup` classes in the end.

</details>

**Follow-ups:**
- Which one do you use in your project, and why?
- Can you mix both in one form? (avoid it; Angular warns when `ngModel` is used with `formControlName`)

**Avoid saying:** "Template-driven forms cannot do validation." They can, with attributes and custom directives.

### Q2. When would you choose each one?

**Say this first:** I use template-driven forms for small, simple forms, like a login or a search box. I use reactive forms for big forms, forms with dynamic fields, cross-field rules, or forms that need strong unit tests. Most enterprise apps use reactive forms.

<details>
<summary>Deeper answer</summary>

Reactive forms give you the whole form as an object. So you can add or remove controls, change validators at run time and listen to `valueChanges` with RxJS. That suits screens like a loan application or an insurance claim. Template-driven forms need less code and are easy for simple screens. In a team, pick one style per app where you can, so the code stays consistent.

</details>

**Follow-ups:**
- How would you build a form whose fields come from the server?
- How do you test a reactive form?

**Avoid saying:** "Reactive forms are always better." For a two-field form, they add code with little gain.

### Q3. What is the difference between `setValue` and `patchValue`?

**Say this first:** `setValue` needs a value for every control in the group. If one is missing, it throws an error. `patchValue` updates only the controls you pass and ignores the rest.

<details>
<summary>Deeper answer</summary>

Use `patchValue` when you load a DTO from the API that may have extra or missing fields. Use `setValue` when you want a strict check that the shape matches. Both accept `{ emitEvent: false }`, so `valueChanges` does not fire. This helps when you fill a form and do not want your "on change" logic to run. `reset()` sets values back and marks the form pristine and untouched.

</details>

**Follow-ups:**
- What does `reset()` set a control to? (`null`, or the initial value with `nonNullable`)
- What does `emitEvent: false` do?

**Avoid saying:** "`patchValue` is the async version of `setValue`." Both are sync.

### Q4. What is the difference between touched and dirty?

**Say this first:** `dirty` means the user changed the value. `touched` means the user focused the field and then left it, even without typing. We usually show errors when a field is touched or after submit, so the user does not see red text right away.

<details>
<summary>Deeper answer</summary>

The opposite states are `pristine` and `untouched`. Angular adds CSS classes like `ng-touched` and `ng-dirty`, so you can style errors in CSS. On submit, call `markAllAsTouched()` to show errors on fields the user skipped. After saving, call `markAsPristine()` so an unsaved-changes guard knows the work is saved.

</details>

**Follow-ups:**
- How do you show all errors when the user clicks Submit?
- What does `pending` mean? (an async validator is still running)

**Avoid saying:** "Touched means the value changed." That is dirty.

### Q5. What are typed forms, and why is a control typed `string | null`?

**Say this first:** Since Angular 14, reactive forms know the type of each control. So `form.value.email` is a `string`, not `any`, and typos fail at compile time. The type includes `null` because `reset()` sets the value to `null` by default.

<details>
<summary>Deeper answer</summary>

Use `nonNullable: true` on a control, or `fb.nonNullable.group(...)`. Then `reset()` goes back to the initial value, and the type has no `null`. `form.value` has every field as optional, because disabled controls are left out. `form.getRawValue()` includes disabled controls and has the full type. When `ng update` moved old apps to 14, it changed `FormGroup` to `UntypedFormGroup` so the code still compiled. Teams then moved to typed forms one form at a time.

</details>

**Follow-ups:**
- What is `FormRecord`? (a group with dynamic keys, all of one type)
- Why are fields in `form.value` optional?

**Avoid saying:** "Typed forms need a library." They are built into Angular 14 and later.

### Q6. Why are template-driven forms called asynchronous?

**Say this first:** The `ngModel` directives create the controls while Angular renders the template. They also write values after a change detection tick. So in `ngOnInit`, the form controls may not exist yet. Reactive forms are created in the class, so they are ready at once.

<details>
<summary>Deeper answer</summary>

If you read `this.ngForm.controls.email` too early, it can be `undefined`. Writing a value to the model and reading the control in the same tick can also give the old value. This is why tests of template-driven forms often need `fixture.whenStable()`. With reactive forms, `form.controls.email.setValue('a')` and `form.value.email` are in sync on the next line.

</details>

**Follow-ups:**
- How do you get the `NgForm` in the class? (`@ViewChild('f') form!: NgForm` or `viewChild`)
- Why do reactive form tests need less async code?

**Avoid saying:** "They are async because they call the server." It is about how the form model is built.

### Q7. How do you show validation errors that come back from the .NET API?

**Say this first:** ASP.NET Core returns a `ValidationProblemDetails` body with an `errors` object. Each key is a field name and each value is a list of messages. I map each key to the form control and call `setErrors({ server: message })`, then show that message in the template.

<details>
<summary>Deeper answer</summary>

```typescript
error: (err: HttpErrorResponse) => {
  const errors = err.error?.errors as Record<string, string[]> | undefined;
  for (const [field, messages] of Object.entries(errors ?? {})) {
    const name = field.charAt(0).toLowerCase() + field.slice(1); // "Email" -> "email"
    this.form.get(name)?.setErrors({ server: messages[0] });
  }
}
```

The server error stays until the user edits the field, because the next validation run clears it. Always validate on both sides. Client checks give fast feedback. Server checks are the real rules.

</details>

**Follow-ups:**
- Why validate on the server if the client already does?
- How would you show a form-level error, not tied to one field?

**Avoid saying:** "Client-side validation is enough." Anyone can call the API directly.

### Q8. What does `updateOn` do?

**Say this first:** `updateOn` decides when a control updates its value and runs validation. The default is `'change'`, on every key press. `'blur'` waits until the user leaves the field. `'submit'` waits until the form is submitted.

<details>
<summary>Deeper answer</summary>

Use `'blur'` for expensive checks, like an async "is this username taken?" call. Set it on one control with `new FormControl('', { updateOn: 'blur' })`, or on a whole group. In template-driven forms, use `[ngModelOptions]="{ updateOn: 'blur' }"`.

</details>

**Follow-ups:**
- How else can you limit calls from an async validator? (debounce inside the validator)

**Avoid saying:** "Use `updateOn: 'blur'` for every field." Users then see errors late.

## Mistakes in real projects

1. **Missing `name` on an `ngModel` input inside a form.** Angular throws an error. Fix: add `name`, or `[ngModelOptions]="{ standalone: true }"`.
2. **Using `ngModel` and `formControlName` on the same input.** Two models fight. Fix: pick one style per form.
3. **Reading `form.value` and losing disabled fields.** The DTO misses the id or a locked field. Fix: `getRawValue()`.
4. **Showing errors before the user types.** The form looks broken on load. Fix: show errors when touched or after submit, with `markAllAsTouched()`.
5. **Subscribing to `valueChanges` without cleanup.** Memory leaks on big screens. Fix: `takeUntilDestroyed()` or the async pipe.

## Compare with

| | Template-driven | Reactive | Signal Forms |
| --- | --- | --- | --- |
| Where the form lives | HTML | TypeScript `FormGroup` | A signal holding the model |
| How you read values | Bound model object | `form.value`, `valueChanges` | Signals, like `form.email().value()` |
| Status | Stable since Angular 2 | Stable since Angular 2 | Stable from Angular 22 |
| Best for | Small forms | Big, dynamic, tested forms | New forms in signal-based apps |

For the new style, see [Signal Forms](signal-forms.md). For custom rules and dynamic fields, see [Validators and dynamic forms](validators-and-dynamic-forms.md).

## Where I used this

- Which form style does your project use? Was that a team decision?
- What was the biggest form you built? How did you split it into groups?
- Did you move forms to typed forms after Angular 14? What problems did you find?
- How do you show .NET API validation errors in your forms today?

## Remember this

- Template-driven = `FormsModule`, `ngModel`, form lives in HTML. Reactive = `ReactiveFormsModule`, `FormGroup`, form lives in TypeScript.
- Small form: template-driven is fine. Big, dynamic or tested form: reactive.
- `setValue` needs all fields. `patchValue` takes some.
- `dirty` = value changed. `touched` = field was left. Use `markAllAsTouched()` on submit.
- Typed forms (14+): use `nonNullable`. `getRawValue()` includes disabled fields.
