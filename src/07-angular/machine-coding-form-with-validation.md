# Machine coding: a form with validation

> Type: B · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

"Build a registration form with validation" is a very common Angular machine coding task. It looks easy, but it tests many things. It covers reactive forms, built-in and custom validators, and when to show errors. It also covers async checks and errors that come back from the .NET API.

**The task:** "Build a sign-up form with full name, email, mobile number, password, confirm password and an 'I accept the terms' checkbox. Show clear error messages. Check if the email is already registered. Show server errors too."

This page builds it in three steps. Each step is one problem:

1. The form with sync validators and a cross-field rule (passwords must match).
2. An async validator that asks the API if the email is taken.
3. Showing validation errors that come back from ASP.NET Core.

The code is for Angular 17 and later, with standalone components and typed reactive forms (typed forms came in Angular 14). Components are standalone by default from Angular 19. On Angular 17 or 18, add `standalone: true` to each `@Component`. Read [Template-driven vs reactive forms](template-driven-vs-reactive-forms.md) and [Validators and dynamic forms](validators-and-dynamic-forms.md) for the theory.

## Problem 1: Sign-up form with sync and cross-field validation

Build the form. Rules: full name is required, 3 or more letters. Email is required and valid. Mobile is a 10-digit Indian number starting with 6, 7, 8 or 9. Password has at least 8 characters and one digit. Confirm password must match. Terms must be ticked.

## What the interviewer is checking

- Do you choose reactive forms for a form with many rules, and say why?
- Do you know the built-in validators: `required`, `email`, `minLength`, `pattern`, `requiredTrue`?
- Can you write a cross-field validator on the group, not on one control?
- Do you show errors at the right time, not while the user is still typing the first letter?
- On submit, do you mark all fields as touched so every error shows?

## Think before you code

1. A **validator** is a function that gets a control and returns `null` (valid) or an error object, like `{ required: true }`.
2. Rules for one field go on that control. A rule that compares two fields must go on the **form group**. Only the group can see both values.
3. Show an error when the field is invalid **and** the user has left it (touched), or has pressed Submit.
4. Use `NonNullableFormBuilder`. Then `reset()` sets fields back to `''`, not `null`, and the types stay simple.
5. Keep Submit enabled. On click, show all errors. A disabled button with no message confuses users. Mention both options to the interviewer.

## Solution

The cross-field validator:

```typescript
// passwords-match.validator.ts
export const passwordsMatch: ValidatorFn = (group: AbstractControl): ValidationErrors | null => {
  const password = group.get('password')?.value;
  const confirm = group.get('confirmPassword')?.value;
  // Stay quiet until both fields have a value, so we do not shout too early
  return password && confirm && password !== confirm ? { passwordsMismatch: true } : null;
};
```

The component:

```typescript
@Component({ selector: 'app-sign-up', imports: [ReactiveFormsModule], templateUrl: './sign-up.component.html' })
export class SignUpComponent {
  private fb = inject(NonNullableFormBuilder);
  submitted = signal(false);

  form = this.fb.group({
    fullName: ['', [Validators.required, Validators.minLength(3)]],
    email: ['', [Validators.required, Validators.email]],
    mobile: ['', [Validators.required, Validators.pattern(/^[6-9]\d{9}$/)]], // 10 digits, starts 6 to 9
    password: ['', [Validators.required, Validators.minLength(8), Validators.pattern(/\d/)]], // at least one digit
    confirmPassword: ['', Validators.required],
    acceptTerms: [false, Validators.requiredTrue],          // a checkbox must be true, not just present
  }, { validators: passwordsMatch });

  showError(name: string): boolean {
    const c = this.form.get(name);
    return !!c && c.invalid && (c.touched || this.submitted());
  }

  onSubmit() {
    this.submitted.set(true);
    if (this.form.invalid) {
      this.form.markAllAsTouched();                          // reveal every error at once
      return;
    }
    const { confirmPassword, ...body } = this.form.getRawValue(); // do not send confirmPassword to the API
    console.log('send to API', body);
  }
}
```

Part of the template. The other fields follow the same pattern:

```html
<form [formGroup]="form" (ngSubmit)="onSubmit()" novalidate>
  <label for="email">Email</label>
  <input id="email" type="email" formControlName="email" />
  @if (showError('email')) {
    @if (form.controls.email.hasError('required')) { <small>Email is required.</small> }
    @if (form.controls.email.hasError('email')) { <small>Enter a valid email.</small> }
  }

  <label for="mobile">Mobile</label>
  <input id="mobile" inputmode="numeric" maxlength="10" formControlName="mobile" />
  @if (showError('mobile')) { <small>Enter a 10-digit mobile number.</small> }

  <label for="confirm">Confirm password</label>
  <input id="confirm" type="password" formControlName="confirmPassword" />
  @if (form.hasError('passwordsMismatch') && (form.controls.confirmPassword.touched || submitted())) {
    <small>Passwords do not match.</small>
  }

  <label><input type="checkbox" formControlName="acceptTerms" /> I accept the terms</label>
  @if (showError('acceptTerms')) { <small>Please accept the terms.</small> }

  <button type="submit">Create account</button>
</form>
```

`novalidate` turns off the browser's own popups, so only Angular's messages show.

**Cost:** Angular runs the validators of a control when its value changes. Each validator here is O(length of the text), so the cost is tiny.

## Dry run

1. The page loads. All fields are empty, so the form is invalid. No errors show, because nothing is touched and `submitted` is false.
2. The user types `asha@` in email and tabs away. The control is touched. `Validators.email` fails. "Enter a valid email." shows.
3. The user types `9876543210` in mobile. The pattern `^[6-9]\d{9}$` matches: the first digit is 9, then 9 more digits. No error.
4. Password is `secret123`. Confirm is `secret12`. The group validator returns `{ passwordsMismatch: true }`. After the user leaves the confirm field, the message shows.
5. The user forgets the checkbox and clicks Create account. `submitted` becomes true. `markAllAsTouched` runs. "Please accept the terms." shows. Nothing is sent.
6. The user fixes everything and submits. `getRawValue()` returns all values. The code removes `confirmPassword` and sends the rest.

## Edge cases

- **`Validators.email` accepts `a@b`.** It follows the browser's email rule, which allows an address with no dot after `@`. If the business needs a dot, add a `pattern`. The server must validate again anyway.
- **Mobile with +91 or spaces:** decide the rule with the interviewer. You can strip spaces and `+91` before validating, or allow them in the pattern.
- **Password changes after confirm was typed:** the group validator runs on any change in the group. So the mismatch message updates for both fields.
- **Disabled fields:** `form.value` skips disabled controls. `getRawValue()` includes them. Choose on purpose.
- **Double submit:** add a `saving` signal and disable the button while the request runs.

## Follow-up versions

- **Template-driven version:** use `ngModel` with `required`, `email`, `minlength` and `pattern` attributes. A cross-field rule needs a custom directive that implements `Validator`. Say reactive forms are easier to test and to change.
- **Angular 2 to 13:** forms are untyped. `form.value` is `any`, so a typo like `form.value.emial` is not caught. Use `FormGroup` with `FormBuilder`.
- **Angular 21 and later:** Signal Forms arrived as experimental in 21 and are stable in 22. Rules live in a schema, with functions like `required` and `validate`. Read [Signal Forms](signal-forms.md). Check the docs for your version before using them in production.
- **AngularJS 1.x:** a named form gives `signUp.email.$error.required` and `$touched`. Custom rules go into `ngModel.$validators`.
- "Show the error only after the user leaves the field." Use `updateOn: 'blur'` on that control.

## Remember this

- One-field rules on the control. Two-field rules on the group.
- Show an error when invalid and (touched or submitted).
- On submit: set `submitted`, call `markAllAsTouched()`, and stop if invalid.

## Problem 2: Async validator for "email already registered"

When the user types an email, ask the API if it is taken. Do not call the API on every key press. Show "Checking..." while the call runs, and "This email is already registered" if it is taken.

## What the interviewer is checking

- Do you know the `AsyncValidatorFn` shape: it returns an observable or a promise?
- Do you debounce the call, and know that Angular cancels the old check when the value changes?
- Do you know that async validators run only after all sync validators pass?
- Do you use the `PENDING` status to show "Checking..." and block submit?

## Think before you code

1. An **async validator** returns an `Observable<ValidationErrors | null>`. The observable must complete, or the control stays pending.
2. While it runs, the control's `status` is `'PENDING'`, and `pending` is `true`.
3. When the value changes again, Angular unsubscribes from the old check. So `timer(400)` inside the validator works as a debounce. The timer of the old value is cancelled.
4. Angular skips async validators when a sync validator fails. So an invalid email never reaches the API.
5. If the API call fails, return `null`. Do not block the user because the check failed. The server checks again on submit.

## Solution

```typescript
// email-taken.validator.ts
export function emailTakenValidator(api: UserApi): AsyncValidatorFn {
  return (control: AbstractControl): Observable<ValidationErrors | null> =>
    timer(400).pipe(                                  // a new value cancels this timer: a debounce
      switchMap(() => api.isEmailTaken(control.value)),
      map(taken => (taken ? { emailTaken: true } : null)),
      catchError(() => of(null)),                     // never block the form because the check failed
    );
}

// user-api.service.ts
@Injectable({ providedIn: 'root' })
export class UserApi {
  private http = inject(HttpClient);
  isEmailTaken(email: string) {
    return this.http.get<boolean>('/api/users/email-taken', { params: { email } });
  }
}
```

Use it in the form. The third item in the array holds async validators:

```typescript
private api = inject(UserApi);   // declare before the form, so it exists when the form is built

form = this.fb.group({
  email: ['', [Validators.required, Validators.email], [emailTakenValidator(this.api)]],
  // ...other fields as in Problem 1
});
```

In the template:

```html
@if (form.controls.email.pending) { <small>Checking...</small> }
@if (form.controls.email.hasError('emailTaken')) { <small>This email is already registered.</small> }

<button type="submit" [disabled]="form.pending">Create account</button>
```

**Cost:** at most one API call per pause in typing, and none for invalid emails.

## Dry run

1. The user types `ravi@` quickly. `Validators.email` fails, so the async validator does not run. No API call.
2. The user types `ravi@mail.com`. Sync rules pass. The async validator starts `timer(400)`. Status is `PENDING`. "Checking..." shows.
3. After 100 ms the user adds `.in`, making `ravi@mail.com.in`. Angular unsubscribes from the first check. Its timer is cancelled before any call.
4. A new check starts for `ravi@mail.com.in`. After 400 ms with no typing, the API is called.
5. The API returns `true`. The validator returns `{ emailTaken: true }`. Status becomes `INVALID`. The message shows.

## Edge cases

- **The observable never completes:** the control stays `PENDING` forever. `http.get` completes, so it is fine here. A `Subject` or `valueChanges` would not complete.
- **Submit while pending:** `form.invalid` is false while pending, so check `form.pending` too, or disable the button.
- **Case differences:** `Ravi@Mail.com` and `ravi@mail.com` are the same email. Lower-case it on the server.
- **A `+` in the email:** many Angular versions left `+` unencoded in `HttpParams`, so the server read a space. Angular 22 encodes it. Test such an email on your version.
- **Privacy:** a public "is this email taken" API lets anyone test emails. Mention rate limiting on the API.
- **Check only on blur:** use `{ validators: [...], asyncValidators: [...], updateOn: 'blur' }` to cut calls even more.

## Follow-up versions

- **.NET side:** `GET /api/users/email-taken?email=` returns `bool`. Query with `AnyAsync(u => u.Email == email)`. Put a unique index on `Email` in SQL Server, because two users can still race.
- **Angular 2 to 13:** the same code works. The validator can also return a `Promise`.
- **Older RxJS (5.4 and earlier):** operators were chained as methods, like `timer(400).switchMap(...)`.
- "Can you write it as a class?" Make an `@Injectable` class that implements `AsyncValidator` with a `validate` method. Then inject `UserApi` in it.

## Remember this

- An async validator returns an observable that must complete.
- `timer` inside the validator works as a debounce, because Angular cancels the old check.
- Async validators run only when sync validators pass. Use `pending` to show "Checking...".

## Problem 3: Show validation errors from ASP.NET Core

The browser rules passed, but the server rejects the request. For example, the email was registered a second ago by someone else. ASP.NET Core returns `400 Bad Request` with a validation problem body. Show each message under the matching field.

## What the interviewer is checking

- Do you know the shape of ASP.NET Core's `ValidationProblemDetails` response?
- Can you map server field names to form controls?
- Do you use `setErrors` so the message clears when the user edits the field?
- Do you show a general message for errors that match no field?

## Think before you code

1. With `[ApiController]`, ASP.NET Core returns `400` with a JSON body. It has an `errors` object: each key is a field name, each value is an array of messages.
2. The keys may be `Email` (PascalCase), or have a prefix like `request.Email`. Take the last part after the dot, and lower-case the first letter. `request.Email` becomes `email`.
3. `control.setErrors({ server: message })` puts the message on that control. When the user types again, Angular runs the validators again and the server error goes away.
4. If a key matches no control, show the message at the top of the form.

## Solution

The .NET side, for context:

```csharp
// ASP.NET Core 8+: [ApiController] returns 400 with ValidationProblemDetails when ModelState is invalid
public record RegisterRequest(
    [Required, StringLength(100, MinimumLength = 3)] string FullName,
    [Required, EmailAddress] string Email,
    [Required, RegularExpression("^[6-9][0-9]{9}$")] string Mobile,
    [Required, MinLength(8)] string Password);

[HttpPost("register")]
public async Task<IActionResult> Register(RegisterRequest request)
{
    if (await _users.EmailExistsAsync(request.Email))
    {
        ModelState.AddModelError(nameof(request.Email), "This email is already registered.");
        return ValidationProblem(ModelState);   // same 400 shape as automatic validation
    }
    await _users.CreateAsync(request);
    return Ok();
}
```

The response body looks like this:

```json
{
  "title": "One or more validation errors occurred.",
  "status": 400,
  "errors": { "Email": ["This email is already registered."] }
}
```

The Angular side:

```typescript
formError = signal('');
saving = signal(false);

private save(body: RegisterBody) {
  this.saving.set(true);
  this.formError.set('');
  this.api.register(body).pipe(finalize(() => this.saving.set(false))).subscribe({
    next: () => this.router.navigate(['/welcome']),
    error: (err: HttpErrorResponse) => this.applyServerErrors(err),
  });
}

private applyServerErrors(err: HttpErrorResponse) {
  const errors = err.error?.errors as Record<string, string[]> | undefined;
  if (err.status !== 400 || !errors) {
    this.formError.set('Something went wrong. Please try again.');
    return;
  }
  for (const [key, messages] of Object.entries(errors)) {
    const last = key.split('.').pop() ?? key;                    // "request.Email" -> "Email"
    const name = last.charAt(0).toLowerCase() + last.slice(1);   // "Email" -> "email"
    const control = this.form.get(name);
    if (control) control.setErrors({ server: messages[0] });
    else this.formError.set(messages[0]);                       // not tied to one field
  }
  this.form.markAllAsTouched();
}
```

In the template, under each field and at the top:

```html
@if (formError()) { <p class="error" role="alert">{{ formError() }}</p> }

@if (form.controls.email.hasError('server')) {
  <small>{{ form.controls.email.getError('server') }}</small>
}
```

**Cost:** O(number of errors) to map them. There is no extra API call.

## Dry run

1. The user submits a valid form. The API finds the email already exists.
2. The API returns `400` with `errors: { "Email": ["This email is already registered."] }`.
3. `applyServerErrors` reads the key `Email`. There is no dot, so `last` is `Email`. `name` becomes `email`.
4. `form.get('email')` finds the control. `setErrors({ server: '...' })` marks it invalid.
5. The template shows "This email is already registered." under the email field.
6. The user changes the email. Angular runs the email validators again. They return no `server` error, so the message disappears.

## Edge cases

- **500 or network error:** no `errors` object, so show the general message. Never show a stack trace to the user.
- **Several messages for one field:** this code shows the first. Join them with a line break if the design needs all.
- **Field names that differ:** if the API calls it `MobileNumber` and the form calls it `mobile`, keep a small map of names.
- **Web API 2 on .NET Framework 4.x:** `return BadRequest(ModelState);` returns `{ "Message": "The request is invalid.", "ModelState": { "request.Email": [...] } }`. Read `err.error.ModelState` instead of `errors`. The prefix code above already handles `request.Email`.
- **A global HTTP interceptor that shows a toast for every error:** it may show a second, duplicate message. Let the form handle `400` itself.

## Follow-up versions

- **ASP.NET Core 2.1** added `[ApiController]`, which returns `400` by itself when validation fails. From 2.2, the body uses this `ValidationProblemDetails` shape. Before 2.1, you wrote `if (!ModelState.IsValid) return BadRequest(ModelState);` yourself.
- **Minimal APIs (.NET 7+):** return `Results.ValidationProblem(errors)` to get the same shape.
- **FluentValidation** on the server gives the same `errors` shape when you add its errors to `ModelState`.
- See [Model binding, validation and ProblemDetails](../05-aspnet-core/model-binding-validation-and-problemdetails.md) for the server side in detail.

## Remember this

- ASP.NET Core sends `400` with `errors: { field: [messages] }`.
- Map each key to a control: drop any prefix, lower-case the first letter, then `setErrors({ server: msg })`.
- The server error clears by itself when the user edits the field.
- Always validate on the server too. Browser rules are only for a good user experience.
