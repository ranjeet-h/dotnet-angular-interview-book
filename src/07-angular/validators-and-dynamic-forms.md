# Custom, async and cross-field validators; dynamic forms

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A KYC form needs a PAN number in the right format. The email must not already be registered. The "to date" must be after the "from date". The phone number is required only if the user picks "Contact me by phone". And the order form must let the user add and remove product lines.

`Validators.required` alone cannot do any of this. Real forms need four more tools:

- **custom validators** for your own rules
- **async validators** that call the API
- **cross-field validators** that compare fields
- **dynamic forms** that add or remove fields at run time

Interviewers use these to see if you have built real forms, not only login pages.

## The idea in plain words

Think of the checks at a passport office.

- One clerk checks each field alone: "Is the date of birth filled? Is the PIN code 6 digits?" These are **sync validators**.
- One clerk phones the police station to check your address. You wait while the call happens. That is an **async validator**.
- One officer looks at two fields together: "Is the issue date before the expiry date?" That is a **cross-field validator**.
- If you say "I have an old passport", the clerk adds a section for the old passport number. That is a **dynamic form**.

A **validator** is a function that gets a control and returns `null` when the value is fine. When the value is wrong, it returns an **error object**, like `{ panFormat: true }`.

## How it works

1. **The value changes.** By default this happens on every key press. You can change it with `updateOn: 'blur'` or `'submit'`.
2. **Angular runs the sync validators of the control.** Each one returns `null` or an error object. Angular merges the error objects into `control.errors`.
3. **If any sync validator fails, async validators do not run.** This saves API calls for values that are already wrong.
4. **If all sync validators pass, async validators run.** The status is `PENDING` until they finish. If the value changes again, Angular drops the old async check and starts a new one.
5. **Group validators run after the controls inside the group.** A **group validator** is set on a `FormGroup`, so it can read many fields. Its errors go on the group, not on one field.
6. **The status goes up the tree.** If one field is invalid, its group and the whole form are invalid too.

```mermaid
flowchart TD
    V[Value changes] --> S[Run sync validators]
    S -->|any error| I[Status INVALID; skip async]
    S -->|all null| A[Run async validators; status PENDING]
    A -->|error| I
    A -->|null| OK[Status VALID]
    I --> G[Parent group re-checks its own validators]
    OK --> G
```

These are the built-in validators and the error keys they set:

| Validator | Error key and value |
| --- | --- |
| `Validators.required` | `{ required: true }` |
| `Validators.requiredTrue` (checkbox must be ticked) | `{ required: true }` |
| `Validators.email` | `{ email: true }` |
| `Validators.minLength(3)` / `maxLength(50)` | `{ minlength: { requiredLength: 3, actualLength: 1 } }` |
| `Validators.min(1)` / `max(100)` | `{ min: { min: 1, actual: 0 } }` |
| `Validators.pattern(/^\d{6}$/)` | `{ pattern: { requiredPattern: '/^\\d{6}$/', actualValue: '12' } }` |

## Code you would write at work

**A custom validator with a parameter** (works in all Angular versions with reactive forms):

```typescript
// pan.validator.ts: Indian PAN format, like ABCDE1234F
export function panValidator(): ValidatorFn {
  const panRegex = /^[A-Z]{5}[0-9]{4}[A-Z]$/;
  return (control: AbstractControl): ValidationErrors | null => {
    const value = (control.value ?? '').toString().toUpperCase();
    if (!value) return null;                      // empty is the job of Validators.required
    return panRegex.test(value) ? null : { panFormat: true };
  };
}
// pan: ['', [Validators.required, panValidator()]]
```

**An async validator that calls the .NET API, with a debounce:**

```typescript
export function emailTakenValidator(api: UserApi): AsyncValidatorFn {
  return (control: AbstractControl) =>
    timer(400).pipe(                                   // a new key press cancels this timer
      switchMap(() => api.isEmailTaken(control.value)), // GET /api/users/email-exists?email=...
      map(taken => (taken ? { emailTaken: true } : null)),
      catchError(() => of(null)),                      // API down: do not block the user
    );
}
// email: ['', { validators: [Validators.required, Validators.email],
//               asyncValidators: [emailTakenValidator(this.userApi)] }]
```

**A cross-field validator on the group:**

```typescript
export const dateRangeValidator: ValidatorFn = (group: AbstractControl) => {
  const from = group.get('fromDate')?.value;  // 'yyyy-MM-dd' strings compare correctly as text
  const to = group.get('toDate')?.value;
  return from && to && to < from ? { dateRange: true } : null;
};

form = this.fb.group(
  { fromDate: [''], toDate: [''] },
  { validators: dateRangeValidator },         // runs after both child controls
);
// Template: @if (form.hasError('dateRange')) { <small>To date must be after From date.</small> }
```

**A dynamic list with FormArray** (typed, Angular 14 and later):

```typescript
type LineForm = FormGroup<{ productId: FormControl<number | null>; qty: FormControl<number> }>;

export class OrderFormComponent {
  private fb = inject(FormBuilder);
  lines = new FormArray<LineForm>([]);
  form = this.fb.group({ customer: ['', Validators.required], lines: this.lines });

  addLine() {
    this.lines.push(this.fb.group({
      productId: this.fb.control<number | null>(null, Validators.required),
      qty: this.fb.nonNullable.control(1, [Validators.required, Validators.min(1)]),
    }));
  }

  removeLine(index: number) { this.lines.removeAt(index); }
}
```

```html
<div formArrayName="lines">
  @for (line of lines.controls; track line; let i = $index) {
    <div [formGroupName]="i">
      <select formControlName="productId">...</select>
      <input type="number" formControlName="qty" />
      <button type="button" (click)="removeLine(i)">Remove</button>
    </div>
  }
</div>
<button type="button" (click)="addLine()">Add product</button>
```

**A validator that turns on and off** (`addValidators` from Angular 12.2):

```typescript
this.form.controls.contactBy.valueChanges.pipe(takeUntilDestroyed()).subscribe(way => {
  const phone = this.form.controls.phone;
  if (way === 'phone') phone.addValidators(Validators.required);
  else phone.removeValidators(Validators.required); // must be the same function reference
  phone.updateValueAndValidity();                    // validators do not re-run by themselves
});
```

**A form built from a server config:**

```typescript
interface FieldConfig { key: string; label: string; type: 'text' | 'number'; required?: boolean; }

buildForm(fields: FieldConfig[]) {
  const form = new FormRecord<FormControl<string | number | null>>({}); // keys known only at run time
  for (const f of fields) {
    form.addControl(f.key, new FormControl<string | number | null>(null, f.required ? Validators.required : null));
  }
  return form;
}
// Template:
// @for (f of fields; track f.key) {
//   @if (f.type === 'number') { <input type="number" [formControlName]="f.key" /> }
//   @else { <input type="text" [formControlName]="f.key" /> }
// }
```

Write `type="number"` as fixed text, as above. With `[type]="f.type"`, Angular does not apply its number handling, so the control gets the string `'42'`, not `42`.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | Custom rules go into `ngModel.$validators`, async rules into `$asyncValidators` (from 1.3). Dynamic fields with `ng-repeat`. | "In AngularJS we wrote directives that added to `$validators`." |
| Angular 2 to 12.1 | `ValidatorFn` and `AsyncValidatorFn`. To change rules at run time, use `setValidators` (replaces all) and `clearValidators`. | "We had to pass the full list again with `setValidators`." |
| Angular 12.2 | `addValidators`, `removeValidators` and `hasValidator` arrive. | "Now we can add or remove one validator without touching the others." |
| Angular 14 | Typed forms. Typed `FormArray<T>` and `FormRecord` for dynamic keys. | "Typed `FormArray` catches wrong field names in dynamic lists." |
| Angular 18 | The `events` observable on every control reports value, status, touched and pristine changes. | "We can react when a field becomes touched, which helps custom error display." |
| Angular 21 and later | Signal Forms (experimental in 21, stable in 22) use schema functions like `required`, `validate` and `validateAsync`. | "Signal Forms move validation into a schema. The ideas are the same." |

## Interview questions

### Q1. How do you write a custom validator?

**Say this first:** A custom validator is a function that takes an `AbstractControl` and returns `null` when the value is valid. When it is invalid, it returns an error object like `{ panFormat: true }`. If it needs a parameter, I write a factory function that returns the validator.

<details>
<summary>Deeper answer</summary>

The type is `ValidatorFn`, returning `ValidationErrors | null`. Return `null` for an empty value and leave that case to `Validators.required`. That way each validator has one job, and an optional field can still use your rule. Put extra details in the error object, like `{ forbiddenWord: { word: 'test' } }`, so the template can show a clear message. Keep validators pure: no API calls and no changes to the form.

</details>

**Follow-ups:**
- How do you show different messages for different errors? (`control.hasError('panFormat')`)
- How do you unit test a validator? (call it with `new FormControl('abc')` and check the result)

**Avoid saying:** "A validator returns `true` when the value is valid." It returns `null` for valid.

### Q2. How does an async validator work, and how do you avoid an API call on every key press?

**Say this first:** An async validator returns an Observable or Promise of errors or `null`. Angular runs it only after all sync validators pass, and the status is `PENDING` meanwhile. To avoid many calls, I start it with `timer(400)` and `switchMap`, or set `updateOn: 'blur'`.

<details>
<summary>Deeper answer</summary>

On each new value, Angular unsubscribes from the old validator observable and subscribes to a new one. So `timer(400)` acts like a debounce. A quick next key press cancels the timer before the API call starts. The observable must complete. HTTP calls complete by themselves. For other streams, add `first()` or `take(1)`, or the control stays `PENDING` forever. Add `catchError` so an API failure does not lock the form. Async validators go in the third argument of `FormControl`, or in `asyncValidators` in the options object.

</details>

**Follow-ups:**
- What happens if the observable never completes? (status stays `PENDING`, so the form is never valid)
- How do you show a spinner while it checks? (`control.pending`)

**Avoid saying:** "Add `debounceTime` inside the validator." Each value gets a new observable, so `debounceTime` there does not help. `timer` does.

### Q3. How do you validate two fields together, like password and confirm password?

**Say this first:** I put a validator on the `FormGroup`, not on one control. It reads both values with `group.get(...)` and returns an error like `{ passwordMismatch: true }` on the group. In the template, I check `form.hasError('passwordMismatch')`.

<details>
<summary>Deeper answer</summary>

Pass it as `this.fb.group({...}, { validators: matchValidator })`. Group validators run after the child controls change, so they see fresh values. A field-level validator for this does not work well. It runs only when its own field changes, so editing the first password would not re-check the confirm field. Some teams also copy the error onto the confirm field with `setErrors`, to show it under that input. Then you must clear it carefully, so most teams keep the error on the group.

</details>

**Follow-ups:**
- Where does the group's error appear? (`form.errors`, not `form.controls.x.errors`)
- How would you validate "at least one of phone or email"?

**Avoid saying:** "Put the validator on the confirm field." It does not re-run when the first field changes.

### Q4. How do you add and remove fields at run time?

**Say this first:** For a list, like order lines or phone numbers, I use a `FormArray`. I call `push` to add a `FormGroup` and `removeAt(i)` to remove one. For single fields, I use `addControl` and `removeControl` on a `FormGroup`, or a `FormRecord` when the keys are dynamic.

<details>
<summary>Deeper answer</summary>

In the template, use `formArrayName` and loop over `lines.controls` with `[formGroupName]="i"`. Track by the control object, so Angular does not rebuild every row when one is removed. `FormArray` also has `insert`, `at`, `clear` and `length`. The array is valid only when all its items are valid. You can also put a validator on the array, like "at least one line".

</details>

**Follow-ups:**
- Why track by the control and not by `$index`?
- How do you write a "minimum one item" validator? (check `(control as FormArray).length`)

**Avoid saying:** "Create a new form each time a row is added." You lose state and touched flags.

### Q5. How do you make a field required only in some cases?

**Say this first:** I listen to the field that decides it, using `valueChanges`. Then I call `addValidators` or `removeValidators` on the other control, and `updateValueAndValidity()`. Another option is to disable the control, because disabled controls are not validated.

<details>
<summary>Deeper answer</summary>

Before Angular 12.2, you used `setValidators`, which replaces all validators, then `updateValueAndValidity()`. `removeValidators` finds the validator by reference. `Validators.required` is one shared function, so that works. But `Validators.minLength(3)` creates a new function each time. So keep it in a variable if you plan to remove it later. Disabling is often cleaner for whole sections. A disabled control has no errors, and `form.value` leaves it out.

</details>

**Follow-ups:**
- Why must you call `updateValueAndValidity()`?
- What is the difference between disabled and readonly for forms? (disabled is skipped in `value` and validation; readonly is not)

**Avoid saying:** "Validators update automatically when you add them." They run on the next value change unless you call `updateValueAndValidity()`.

### Q6. How would you build a form from a JSON config sent by the server?

**Say this first:** I loop over the config and create a `FormControl` for each field, with validators based on flags like `required`. I put them in a `FormGroup` or `FormRecord`. The template loops over the same config and uses `[formControlName]="field.key"`, with a switch on the field type.

<details>
<summary>Deeper answer</summary>

This is common in insurance, KYC and survey apps, where the business changes fields without a release. Keep the config typed with an interface, such as key, label, type, required, options and pattern. Map each field type to a small component, like text, number, date and dropdown. For complex needs, teams use a library such as Formly. Validate on the .NET side with the same config, because the client config can be changed.

</details>

**Follow-ups:**
- How do you handle a dropdown whose options depend on another field?
- How would you show and hide fields based on other answers?

**Avoid saying:** "Write a separate component for each form." That defeats the point of a dynamic form.

### Q7. How do you add a custom validator to a template-driven form?

**Say this first:** I wrap the validator in a directive that implements the `Validator` interface. I register it with `NG_VALIDATORS` and `multi: true`. Then I add the directive as an attribute on the input, next to `ngModel`.

<details>
<summary>Deeper answer</summary>

```typescript
@Directive({
  selector: '[appPan]',
  providers: [{ provide: NG_VALIDATORS, useExisting: PanDirective, multi: true }],
})
export class PanDirective implements Validator {
  private check = panValidator();               // reuse the same function as reactive forms
  validate(control: AbstractControl) { return this.check(control); }
}
// <input name="pan" ngModel appPan required />
```

For async rules, use `NG_ASYNC_VALIDATORS` and implement `AsyncValidator`. `multi: true` adds your validator to the list instead of replacing the built-in ones.

</details>

**Follow-ups:**
- What does `multi: true` do here?
- Can one validator function serve both form styles? (yes, wrap it as above)

**Avoid saying:** "Template-driven forms cannot have custom validators."

### Q8. What is ControlValueAccessor?

**Say this first:** `ControlValueAccessor` is an interface that lets your own component work like a normal input with `formControlName` or `ngModel`. You implement `writeValue`, `registerOnChange`, `registerOnTouched` and, if needed, `setDisabledState`. I used it for things like a star rating or a phone input with a country code.

<details>
<summary>Deeper answer</summary>

Angular calls `writeValue` when the form sets a value. Your component calls the saved `onChange` function when the user changes it, and `onTouched` on blur. Register it with `{ provide: NG_VALUE_ACCESSOR, useExisting: forwardRef(() => StarRatingComponent), multi: true }`. Then validators, touched and dirty all work on your component as on a normal input.

```typescript
@Component({
  selector: 'app-star-rating',
  template: `
    @for (s of [1, 2, 3, 4, 5]; track s) {
      <button type="button" [disabled]="disabled()" [attr.aria-label]="s + ' stars'"
              (click)="pick(s)" (blur)="onTouched()">{{ s <= value() ? '★' : '☆' }}</button>
    }
  `,
  providers: [{ provide: NG_VALUE_ACCESSOR, useExisting: forwardRef(() => StarRating), multi: true }],
})
export class StarRating implements ControlValueAccessor {
  value = signal(0);
  disabled = signal(false);
  private onChange: (v: number) => void = () => {};
  onTouched: () => void = () => {};

  writeValue(v: number | null) { this.value.set(v ?? 0); }        // form -> screen
  registerOnChange(fn: (v: number) => void) { this.onChange = fn; }
  registerOnTouched(fn: () => void) { this.onTouched = fn; }
  setDisabledState(isDisabled: boolean) { this.disabled.set(isDisabled); }

  pick(s: number) { this.value.set(s); this.onChange(s); }        // screen -> form
}
// <app-star-rating formControlName="rating" />
```

Signal Forms have their own, shorter contract for custom controls, called `FormValueControl`. The component exposes a `value = model()` property. Components built with `ControlValueAccessor` still work there.

</details>

**Follow-ups:**
- Why is `forwardRef` needed? (the class is used in its own decorator before it is defined)
- How does a custom control show its own errors? (inject `NgControl` instead of using `NG_VALUE_ACCESSOR`)

**Avoid saying:** "Use `@Input` and `@Output` and handle the form yourself." Then validation and touched state do not work with the form.

## Mistakes in real projects

1. **Custom validators that fail on empty values.** An optional field shows an error before the user types. Fix: return `null` when empty.
2. **Async validators with no debounce.** The API gets a call on every key press. Fix: `timer` with `switchMap`, or `updateOn: 'blur'`.
3. **Forgetting `updateValueAndValidity()` after changing validators.** The form stays valid or invalid wrongly. Fix: call it right after.
4. **`removeValidators(Validators.minLength(3))`.** Nothing is removed, because it is a new function. Fix: keep the validator in a variable.
5. **Tracking `FormArray` rows by `$index`.** Removing a row redraws the wrong rows and loses focus. Fix: track by the control.

## Compare with

| | Sync validator | Async validator | Group (cross-field) validator |
| --- | --- | --- | --- |
| Returns | `ValidationErrors \| null` | Observable or Promise of that | `ValidationErrors \| null` |
| Runs when | Value changes | Sync validators pass | A child control changes |
| Error appears on | The control | The control | The group |
| Example | PAN format | Email already registered | To date after From date |

## Where I used this

- Which custom validator did you write? Was it for an Indian format like PAN, GSTIN, IFSC or PIN code?
- Did you write an async "already exists" check? How did you stop extra API calls?
- Did you build a form with add and remove rows? How did you send it to the .NET API?
- Did your app build forms from a server config? Who owned the config?

## Remember this

- Validator = function. Return `null` if valid, an error object if not. Return `null` for empty values.
- Async validators run only after sync ones pass. Debounce with `timer(400)` and `switchMap`. They must complete.
- Cross-field rules go on the `FormGroup`. Check `form.hasError('key')`.
- `FormArray` for lists: `push`, `removeAt`, `formArrayName`, `[formGroupName]="i"`.
- After `addValidators` or `removeValidators`, call `updateValueAndValidity()`.
