# Model binding and validation in MVC 5

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A registration form posts ten fields. Without help, the action would read `Request.Form["Email"]`, convert each string to the right type, and check each rule by hand. That is a lot of repeated, error-prone code.

There is also a security risk. An attacker can add an extra field like `IsAdmin=true` to the form. If the code copies every posted field into the user object, the attacker becomes an admin. **Model binding** and **validation** handle the copying and the checks, and help you block such fields.

## The idea in plain words

Think of a passport office counter. You give a filled form. The clerk copies each box into the right field in the computer. Then a checker looks at the rules: photo size, date of birth, signature present. If something is wrong, you get the form back with notes in red.

- Copying boxes into fields is **model binding**.
- The list of rules is the **data annotations** on your class.
- The notes in red are **ModelState** errors, shown next to each field.
- A quick check at the counter before you queue is **client-side validation**. The final check inside is **server-side validation**, which always happens.

**Model binding** is MVC turning request data (form, route, query string) into action parameters and objects. **Validation** is checking those values against rules and recording errors in `ModelState`.

## How it works

1. **The action needs parameters.** For example `Register(RegisterViewModel vm)`.
2. **Value providers collect data.** A value provider reads one source of request data. MVC 5 has providers for child action values, form fields, JSON bodies, route values, the query string and posted files.
3. **The model binder matches names.** `DefaultModelBinder` creates `RegisterViewModel`. For each property, it asks the value providers for a value with that name, like `Email`. Nested and list properties use names like `Address.City` and `Items[0].Qty`.
4. **Convert types.** The binder converts strings to `int`, `DateTime`, `bool` and so on. If a conversion fails, like "abc" for an `int`, the binder adds an error to **ModelState**. ModelState is a dictionary of field values and their errors.
5. **Validate.** After binding a property, MVC runs its validation attributes, like `[Required]`. Then it runs model-level checks, such as `IValidatableObject`. Errors go into ModelState.
6. **The action decides.** The action checks `ModelState.IsValid`. If it is false, it returns the same view. HTML helpers then show the errors and the values the user typed.
7. **Client side, before all this.** Helpers write `data-val-*` attributes. jQuery Validate with the unobtrusive library reads them and checks the form in the browser first.

```mermaid
flowchart LR
    R[Request: form, route, query] --> VP[Value providers]
    VP --> MB[DefaultModelBinder]
    MB --> M[RegisterViewModel]
    MB -->|conversion errors| MS[ModelState]
    M --> V[Validation attributes and IValidatableObject]
    V -->|rule errors| MS
    MS --> A{ModelState.IsValid?}
    A -->|no| VW[Return view with errors]
    A -->|yes| S[Save and redirect]
```

## Code you would write at work

A view model with data annotations (ASP.NET MVC 5, .NET Framework 4.5+):

```csharp
using System.ComponentModel.DataAnnotations;
using System.Web.Mvc;

public class RegisterViewModel : IValidatableObject
{
    [Required, EmailAddress, Display(Name = "Email address")]
    [Remote("IsEmailFree", "Account", ErrorMessage = "This email is already registered")]
    public string Email { get; set; }

    [Required, StringLength(100, MinimumLength = 8)]
    [DataType(DataType.Password)]
    public string Password { get; set; }

    [System.ComponentModel.DataAnnotations.Compare("Password", ErrorMessage = "Passwords do not match")]
    public string ConfirmPassword { get; set; }

    [Range(18, 100)] public int Age { get; set; }
    [RegularExpression(@"^\d{6}$", ErrorMessage = "Enter a 6-digit PIN code")] public string PinCode { get; set; }

    public DateTime? JoinDate { get; set; }

    // Rules that need more than one field
    public IEnumerable<ValidationResult> Validate(ValidationContext context)
    {
        if (JoinDate > DateTime.Today)
            yield return new ValidationResult("Join date cannot be in the future", new[] { nameof(JoinDate) });
    }
}
```

The controller, with server checks and the remote check action:

```csharp
[HttpPost, ValidateAntiForgeryToken]
public ActionResult Register(RegisterViewModel vm)
{
    // Remote validation runs only in the browser, so check again here
    if (_users.EmailExists(vm.Email))
        ModelState.AddModelError(nameof(vm.Email), "This email is already registered");

    if (!ModelState.IsValid) return View(vm); // shows errors and typed values

    _users.Create(vm.Email, vm.Password);
    return RedirectToAction("Welcome");
}

[HttpGet]
public JsonResult IsEmailFree(string email) =>
    Json(!_users.EmailExists(email), JsonRequestBehavior.AllowGet); // true = valid
```

Turning on client-side validation, in `Web.config` and the view:

```xml
<appSettings>
  <add key="ClientValidationEnabled" value="true" />
  <add key="UnobtrusiveJavaScriptEnabled" value="true" />
</appSettings>
```

```cshtml
@section scripts {
    @Scripts.Render("~/bundles/jqueryval") @* jquery.validate + jquery.validate.unobtrusive *@
}
```

Binding only safe fields, when you must bind to an entity:

```csharp
public ActionResult Edit([Bind(Include = "Id,FullName,Phone")] Customer customer)
{
    // IsAdmin, CreditLimit and other posted fields are ignored
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET MVC 1 and 2 | `DefaultModelBinder`. Data annotations validation arrives in MVC 2. | "Data annotations have been the standard since early MVC." |
| ASP.NET MVC 3 to 5 | Unobtrusive client validation with jQuery Validate. `[Remote]`, `IValidatableObject`, `IClientValidatable` for custom client rules. JSON bodies bind through `JsonValueProviderFactory`. | "In MVC 5 we used data annotations, unobtrusive validation and `[Remote]` for unique checks." |
| ASP.NET Web API 2 | Simple types bind from the URL and complex types from the body by default. `[FromUri]` and `[FromBody]` change that. Formatters read JSON. | "Web API binding is different: one body parameter, read by a formatter." |
| ASP.NET Core 1.0 to 2.0 | One binding system for MVC and APIs. `[FromBody]`, `[FromQuery]`, `[FromRoute]`, `[FromForm]`, `[FromServices]`. `[Bind]` takes a list of names. `IClientModelValidator` for custom client rules. | "Core uses source attributes, and `[Bind]` no longer has Exclude." |
| ASP.NET Core 2.1 to 10 and later | `[ApiController]` returns 400 on invalid ModelState for you. `[BindRequired]`, `[BindNever]`. Many teams use FluentValidation. .NET 10 adds built-in validation for minimal APIs. | "With `[ApiController]`, invalid models return a 400 problem details response on their own." |

## Interview questions

### Q1. What is model binding, and how does it work in MVC 5?

**Say this first:** Model binding turns request data into action parameters. `DefaultModelBinder` asks value providers for each parameter and property by name. It reads form fields, route values, the query string and more. Then it converts the strings to the right types.

<details>
<summary>Deeper answer</summary>

For a complex type, the binder creates the object with its parameterless constructor and fills each public settable property. It looks for names with a prefix, like `vm.Email`, and falls back to `Email` without a prefix. Form values are checked before route values and the query string. So a form field `id` wins over a route `id`. Form values are converted with the server's current culture. Route and query string values use the invariant culture. So a date like `05/06/2024` can mean May or June. Many teams post dates as `yyyy-MM-dd` to avoid this.

</details>

**Follow-ups:**
- Which value providers does MVC 5 have?
- How does `[Bind(Prefix = "...")]` help?

**Avoid saying:** "Model binding reads only the form." It reads route data, the query string, JSON and files too.

### Q2. How do you bind a list or a collection from a form?

**Say this first:** Give the inputs indexed names, like `Items[0].ProductId` and `Items[1].ProductId`. The binder builds a `List<T>` from them. With `for` loops and `TextBoxFor(m => m.Items[i].Qty)`, the helpers write these names for us.

<details>
<summary>Deeper answer</summary>

Indexes must start at 0 and have no gaps. If the user deletes row 1 in JavaScript, binding stops at 0. To allow gaps, add a hidden `Items.Index` field for each row with any unique value. Then use that value in the brackets. A `foreach` loop with `TextBoxFor(m => item.Qty)` writes the wrong names, so binding fails. Use a `for` loop or an editor template.

</details>

**Follow-ups:**
- Why does `foreach` not work for list binding?
- How do you bind a dictionary?

**Avoid saying:** "MVC binds any list automatically." The names must follow the index format.

### Q3. What is overposting, and how do you prevent it?

**Say this first:** Overposting, also called **mass assignment**, is when an attacker posts extra fields, like `IsAdmin=true`. The binder sets them on our object. The best fix is a view model with only the editable fields. Other fixes are `[Bind(Include = ...)]` or `TryUpdateModel` with a list of allowed properties.

<details>
<summary>Deeper answer</summary>

- **View model:** the class has no `IsAdmin` property, so there is nothing to set. This is the cleanest fix.
- **`[Bind(Include = "Id,Name")]`** on the parameter: only listed properties are bound. `Exclude` exists in MVC 5, but an allow list is safer than a block list.
- **`TryUpdateModel(entity, new[] { "Name", "Phone" })`:** load the entity from the database, then update only the listed fields.

Hidden fields are not protection. A user can change any hidden value with browser tools.

</details>

**Follow-ups:**
- What is the difference between `UpdateModel` and `TryUpdateModel`? (the first throws on errors)
- How does EF make overposting worse? (it saves all changed properties)

**Avoid saying:** "We use hidden fields, so users cannot change them."

### Q4. What is ModelState? What does `ModelState.IsValid` check?

**Say this first:** ModelState is a dictionary of every bound field, with its raw value and its errors. `IsValid` is true only if no field has an error. Errors come from failed conversions and from validation rules.

<details>
<summary>Deeper answer</summary>

When you return the view with an invalid model, helpers like `TextBoxFor` read the value from ModelState first, not from the model. So the user sees what they typed, even "abc" for a number. This also surprises people. If you change `vm.Name` in a POST action and return the view, the old posted value still shows. Call `ModelState.Remove("Name")` or `ModelState.Clear()` first. Add your own errors with `ModelState.AddModelError("Email", "...")`. Use an empty key `""` for errors that belong to the whole form.

</details>

**Follow-ups:**
- Why does my changed value not show in the text box?
- How do you show only form-level errors? (`ValidationSummary(true)`)

**Avoid saying:** "IsValid runs the validation." Validation already ran during binding. `IsValid` only reads the result.

### Q5. How does client-side validation work? Do we still need server-side validation?

**Say this first:** HTML helpers turn data annotations into `data-val-*` attributes. jQuery Validate with the unobtrusive script reads them and checks the form before submit. Yes, server validation is always needed. Users can turn off JavaScript or call the URL directly.

<details>
<summary>Deeper answer</summary>

For `[Required]` on `Email`, `TextBoxFor` writes `data-val="true"` and `data-val-required="The Email field is required."`. The word "unobtrusive" means the rules are in data attributes, not in inline script. You need `ClientValidationEnabled` and `UnobtrusiveJavaScriptEnabled` set to `true`, and both scripts on the page. Client validation is for a fast, friendly user experience. Server validation is for security and correctness.

</details>

**Follow-ups:**
- Why does client validation not work on a form loaded by AJAX? (call `$.validator.unobtrusive.parse(form)` after adding it)
- Which attributes have client-side rules built in?

**Avoid saying:** "Client validation is enough because the form checks everything."

### Q6. How do you write a custom validation attribute?

**Say this first:** Derive from `ValidationAttribute` and override `IsValid`. Return `ValidationResult.Success` or a `ValidationResult` with the message. For a browser check too, implement `IClientValidatable` and add a small jQuery unobtrusive adapter.

<details>
<summary>Deeper answer</summary>

```csharp
public class NotWeekendAttribute : ValidationAttribute, IClientValidatable
{
    protected override ValidationResult IsValid(object value, ValidationContext context)
    {
        if (value is DateTime d && (d.DayOfWeek == DayOfWeek.Saturday || d.DayOfWeek == DayOfWeek.Sunday))
            return new ValidationResult(ErrorMessage ?? "Pick a working day");
        return ValidationResult.Success; // null values pass; use [Required] for those
    }

    public IEnumerable<ModelClientValidationRule> GetClientValidationRules(
        ModelMetadata metadata, ControllerContext context)
    {
        yield return new ModelClientValidationRule
        { ValidationType = "notweekend", ErrorMessage = ErrorMessage ?? "Pick a working day" };
    }
}
```

On the client, register `notweekend` with `$.validator.addMethod` and `$.validator.unobtrusive.adapters.addBool("notweekend")`.

</details>

**Follow-ups:**
- When would you use `IValidatableObject` instead?
- How does this change in Core? (`IClientModelValidator`)

**Avoid saying:** "Custom rules can only be checked on the server."

### Q7. What is remote validation?

**Say this first:** `[Remote("IsEmailFree", "Account")]` makes the browser call an action while the user types. The action returns `true` if the value is valid, or `false` or an error message if not. It is good for checks like "is this email already taken?"

<details>
<summary>Deeper answer</summary>

The action must return JSON with `JsonRequestBehavior.AllowGet`, because the check uses GET. `AdditionalFields = "Id"` sends other fields too. That helps on edit forms, so a user's own email does not count as taken. Remote validation runs only in the browser. The server does not call it when the form posts. So the POST action must check the rule again, as the code above does. Also add a unique index in SQL Server. Two users could pass the check at the same moment.

</details>

**Follow-ups:**
- What is `AdditionalFields`?
- How do you stop two users registering the same email at the same time? (unique index, and catch the error)

**Avoid saying:** "Remote validation also runs on the server, so no other check is needed."

### Q8. What is the difference between validation attributes and `IValidatableObject`?

**Say this first:** Attributes check one property at a time, like `[Required]` or `[Range]`. `IValidatableObject` has a `Validate` method on the class itself, for rules across many fields. An example is "end date must be after start date".

<details>
<summary>Deeper answer</summary>

Attributes are reusable and can have client-side rules. `IValidatableObject` is server-only. In MVC 5, the class-level `Validate` usually runs only when the property-level checks pass. So the user may see some errors first, and the cross-field error after fixing them. For complex rules, many teams use FluentValidation instead, which keeps rules out of the model class.

</details>

**Follow-ups:**
- Why did my `Validate` method not run? (a property error stopped it)
- What is FluentValidation?

**Avoid saying:** "`IValidatableObject` runs in the browser."

### Q9. How do you write a custom model binder?

**Say this first:** Implement `IModelBinder` and its `BindModel` method. Read the raw value from `bindingContext.ValueProvider` and return the object. Register it with `ModelBinders.Binders.Add` in `Application_Start`, or with `[ModelBinder]` on a parameter.

<details>
<summary>Deeper answer</summary>

```csharp
public class IndianDateBinder : IModelBinder
{
    public object BindModel(ControllerContext controllerContext, ModelBindingContext bindingContext)
    {
        var raw = bindingContext.ValueProvider.GetValue(bindingContext.ModelName)?.AttemptedValue;
        if (string.IsNullOrEmpty(raw)) return null;
        if (DateTime.TryParseExact(raw, "dd-MM-yyyy", CultureInfo.InvariantCulture, DateTimeStyles.None, out var d))
            return d;
        bindingContext.ModelState.AddModelError(bindingContext.ModelName, "Use dd-MM-yyyy");
        return null;
    }
}
// Application_Start: ModelBinders.Binders.Add(typeof(DateTime?), new IndianDateBinder());
```

Use a custom binder for formats the default binder cannot read. Do not use it for business rules. Those belong in validation.

</details>

**Follow-ups:**
- What is a value provider, and when would you write one?
- How does this work in Core? (`IModelBinder` with `BindModelAsync`, plus a binder provider)

**Avoid saying:** "Custom binders are the place to check the database."

## Mistakes in real projects

1. **Only client-side checks.** A direct POST skips them. Fix: always check `ModelState.IsValid` on the server.
2. **Binding forms straight to EF entities.** Overposting can change fields like `Role`. Fix: use view models or `[Bind(Include = ...)]`.
3. **Using `foreach` for list inputs.** Field names have no index, so the list binds as empty. Fix: use a `for` loop or an editor template.
4. **Changing a model value in POST and expecting the view to show it.** ModelState keeps the posted value. Fix: `ModelState.Remove("Field")` before returning the view.
5. **Remote validation as the only unique check.** Two users can register the same email. Fix: check again on POST and add a unique index in SQL Server.

## Compare with

| | Client-side validation | Server-side validation |
| --- | --- | --- |
| Where it runs | Browser, jQuery Validate | Server, during model binding |
| Can be skipped | Yes, by turning off JS or calling the URL | No |
| Main purpose | Fast feedback for users | Security and correct data |
| Rules come from | `data-val-*` attributes from helpers | Data annotations, `IValidatableObject`, your code |
| Needs | Both scripts and `Web.config` settings | `ModelState.IsValid` check in the action |

## Where I used this

- Which validation attributes did you use most? Did you write a custom one?
- Did your project use `[Remote]`? What did it check?
- Did you ever find an overposting risk? How did you fix it?
- Did you bind dynamic lists, like order rows added with JavaScript? How did you name the fields?

## Remember this

- Model binding matches names from form, route, query string and JSON to parameters.
- Validation errors and conversion errors both go into ModelState. Always check `ModelState.IsValid`.
- Prevent overposting with view models or `[Bind(Include = ...)]`.
- Client validation = `data-val-*` + jQuery Validate unobtrusive. Server validation is always needed.
- `[Remote]` runs only in the browser; check again on the server.
