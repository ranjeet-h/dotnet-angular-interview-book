# DRY, KISS and YAGNI

> Type: A · Level: Basic · Asked in: backend, frontend, full stack · Checked on: 2026-12-22

## Why this exists

The GST rule is written in three places: the Angular form, the API and a stored procedure. The rate changes. You update two of them and forget the third. Now the invoice and the screen show different totals.

In another project, the opposite happens. A developer builds a "generic rule engine" for one small discount. Nobody else can read it, and the second discount never comes.

Both teams lose time. DRY, KISS and YAGNI are three short rules that help you avoid both problems.

## The idea in plain words

Think of a family kitchen.

- **DRY:** keep one spice box. If every room has its own salt, you never know which one is empty.
- **KISS:** make dal in one pot. You do not need five machines for it.
- **YAGNI:** do not buy a 50-litre pot today because you may host a wedding one day.

The one-line meanings:

- **DRY (Don't Repeat Yourself):** each piece of knowledge has one home in the system.
- **KISS (Keep It Simple, Stupid):** choose the simplest design that solves the problem.
- **YAGNI (You Aren't Gonna Need It):** do not build a feature until you really need it.

## How it works

Use the rules as questions while you code.

1. **YAGNI first.** Does anyone need this today? If not, stop.
2. **KISS next.** What is the simplest code that works and that a new team member can read?
3. **DRY last.** Is the same rule already written somewhere? If yes, use it from one place.

DRY needs care. Two pieces of code can look the same and still mean different things.

```mermaid
flowchart TD
    A[Two blocks of code look the same] --> B{Same business rule?}
    B -->|No| C[Leave them separate]
    B -->|Yes| D{Seen three times, or is it a risky rule?}
    D -->|No| E[Wait. Two copies are fine for now]
    D -->|Yes| F[Move it to one place]
```

The **rule of three** says: the first time, write it. The second time, copy it. The third time, share it. For risky rules such as tax or security, share it at once.

## Code you would write at work

DRY: a tax rule with one home. This works in any .NET version.

```csharp
// Before: the number 0.18 is in many files. After: one place to change it.
public static class Gst
{
    private const decimal StandardRate = 0.18m;

    public static decimal AddTo(decimal amount) =>
        Math.Round(amount * (1 + StandardRate), 2, MidpointRounding.AwayFromZero);
}
```

False DRY: one method that tries to serve everyone.

```csharp
// Hard to read, and each caller is afraid to change it.
public string FormatName(User u, bool isInvoice, bool isEmail, bool shortForm, bool upper)
{
    var name = shortForm ? u.FirstName : u.FirstName + " " + u.LastName;
    if (isInvoice) name = u.Title + " " + name;
    if (isEmail) name = "Dear " + name;
    return upper ? name.ToUpperInvariant() : name;
}

// Better: small methods with clear names. A little repeated code is fine.
public string InvoiceName(User u) => $"{u.Title} {u.FirstName} {u.LastName}";
public string EmailGreeting(User u) => $"Dear {u.FirstName}";
```

KISS: pick the clear version.

```csharp
// Clever: the reader must stop and think.
var label = count == 0 ? "None" : count == 1 ? "One" : count < 5 ? "Few" : "Many";

// Clear: each case is on its own line.
string GetLabel(int count)
{
    if (count == 0) return "None";
    if (count == 1) return "One";
    if (count < 5) return "Few";
    return "Many";
}
```

DRY in Angular: a pipe holds one format rule for all templates.

```typescript
@Pipe({ name: 'inr', standalone: true }) // Angular 14 and later
export class InrPipe implements PipeTransform {
  private format = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' });
  transform(value: number): string { return this.format.format(value); } // 150000 -> ₹1,50,000.00
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: WebForms, MVC 5 | Shared code goes into class libraries, user controls, partial views and base classes. | "We kept shared rules in a class library, not in code-behind." |
| ASP.NET Core 1.0 to 10 and later | Middleware, filters, tag helpers and extension methods remove repeated code. | "Error handling is in one middleware, not in every action." |
| SDK-style projects (.NET Core and later) | `Directory.Build.props` holds common project settings. Central package management holds NuGet versions in one file. | "One file has our package versions, so projects do not drift." |
| Angular 2 to 22 | Services, pipes, directives and interceptors hold shared code. | "The token is added in one interceptor." |

The three rules are not tied to any version.

## Interview questions

### Q1. What is DRY?

**Say this first:** DRY means Don't Repeat Yourself. Each business rule should live in one place. When the rule changes, I change one file, and no copy is left behind.

<details>
<summary>Deeper answer</summary>

The idea comes from the book *The Pragmatic Programmer*. It talks about **knowledge**, not only about lines of code. The same tax rule in C#, TypeScript and SQL is repeated knowledge, even when the code looks different.

DRY also covers settings, database schema and documents.

</details>

**Follow-ups:**
- Is all repeated code bad?
- How do you share validation between Angular and .NET?

**Avoid saying:** "DRY means never write the same line twice." It is about rules, not lines.

### Q2. When is repeated code acceptable?

**Say this first:** When two blocks look the same today but change for different reasons. If I join them, the next change for one will break the other. Then I need flags and special cases.

<details>
<summary>Deeper answer</summary>

Example: customer address and warehouse address have the same fields today. Next month, the warehouse needs loading hours. If both use one class, the customer form gets a field it does not need.

A known line by Sandi Metz says: "duplication is far cheaper than the wrong abstraction". A wrong shared method is used in many places, so it is hard to undo. Two copies are easy to join later.

Test code is another case. A little repeated setup makes each test easy to read.

</details>

**Follow-ups:**
- What is the rule of three?
- How do you undo a wrong abstraction?

**Avoid saying:** "Never, duplication is always bad."

### Q3. What is KISS? Give an example from your work.

**Say this first:** KISS means keep it simple. I choose the design that solves today's problem and that the team can read. For example, I used a scheduled SQL job for one nightly report, instead of a message queue and three services.

<details>
<summary>Deeper answer</summary>

Simple does not mean careless. You still need error handling, logs and tests. Simple means fewer moving parts.

Good signs of simple code:

- A new person understands it in one reading.
- It uses features of the framework instead of custom ones.
- You can delete it with little work.

</details>

**Follow-ups:**
- How do you argue for a simple design in a review?
- When is a complex design right?

**Avoid saying:** "Simple means fewer lines." A one-line LINQ query can be very hard to read.

### Q4. What is YAGNI?

**Say this first:** YAGNI means You Aren't Gonna Need It. I do not build something because we may need it one day. I build it when there is a real need.

<details>
<summary>Deeper answer</summary>

The idea comes from Extreme Programming, an agile method. Code for a guess costs you in four ways:

1. Time to build it.
2. Delay for the work people need now.
3. More code to read, test and fix.
4. The guess is often wrong, so you build it again.

Example: a repository layer that supports "any database", in an app that will only ever use SQL Server.

</details>

**Follow-ups:**
- How is YAGNI different from bad planning?
- What do you design early, even with YAGNI?

**Avoid saying:** "YAGNI means no design." It means no features on a guess.

### Q5. What should you still plan early?

**Say this first:** Things that are costly to change later. For me these are security, the public API contract, the database keys, logging and tenant separation. YAGNI is for features, not for these basics.

<details>
<summary>Deeper answer</summary>

Ask one question: "How hard is it to add this later?" A new filter on a page is easy to add later. So wait. Data for many companies in one database without a `TenantId` column is very hard to fix later. So plan it now.

A choice that is hard to undo is called a **one-way door**. Spend your design time there.

</details>

**Follow-ups:**
- Would you plan for API versions from day one?
- What about tests and CI?

**Avoid saying:** "We add security later because of YAGNI."

### Q6. Do these rules conflict with SOLID?

**Say this first:** They can pull in different ways. SOLID can push me to add interfaces and classes. KISS and YAGNI ask if I need them now. I use SOLID where change is real, and keep the rest simple.

<details>
<summary>Deeper answer</summary>

Example: one payment provider today. SOLID thinking says to add `IPaymentGateway`. That is useful, because it is a border with an outside system and tests need a fake. A plug-in loader that reads payment DLLs from a folder is too much.

DRY and KISS can also conflict. A shared base class removes ten repeated lines but adds a new idea to learn. Count the total cost, not only the lines.

</details>

**Follow-ups:**
- What would you say if a teammate wants an interface for every class?
- How do you know that a design is over-engineered?

**Avoid saying:** "SOLID is always more important."

### Q7. How do you avoid writing the same validation in Angular and .NET?

**Say this first:** The server must always validate, because a user can skip the browser. The client validates for a good user experience. I reduce the repeated part by generating TypeScript models from OpenAPI and by showing the server's errors on the form.

<details>
<summary>Deeper answer</summary>

Options:

- Generate the TypeScript types and API client from the **OpenAPI** document. This is a file that describes your API.
- Keep only simple checks on the client, such as required and length.
- Keep business rules, like the credit limit, only on the server. Return `ValidationProblemDetails`, and map each error to its form field.

Some repetition stays. It is a fair price, because the two checks have different jobs.

</details>

**Follow-ups:**
- Why is client validation alone not safe?
- Which tools generate a TypeScript client? (NSwag, OpenAPI Generator)

**Avoid saying:** "We validate only in Angular, so there is no duplication." Anyone can call the API directly.

## Mistakes in real projects

1. **A shared `Common` library that everyone depends on.** A small change makes ten apps test again. Fix: share only stable code, and keep it small.
2. **A base controller or base component with everything in it.** Fix: use services, filters or small helpers.
3. **Boolean flags to serve two callers.** Fix: split into two methods with clear names.
4. **Magic numbers and strings in many files.** Fix: use constants, enums or configuration.
5. **Building for "millions of users" on day one.** Fix: measure first, then scale the slow part.

## Compare with

| | DRY | KISS | YAGNI |
| --- | --- | --- | --- |
| Meaning | One home for each rule | Simplest design that works | Build only what is needed now |
| Fights against | Copies that drift apart | Clever or heavy code | Features built on a guess |
| Used too much | Wrong shared code with many flags | Skipping needed structure | Ignoring choices that are hard to change |
| Question to ask | "Is this the same rule?" | "Can a new person read this?" | "Who needs this today?" |

See also [single responsibility principle](single-responsibility-principle.md) and [open-closed principle](open-closed-principle.md).

## Where I used this

- Which business rule was in two or three places in your project? Did the copies ever differ?
- When did you remove code or a feature that nobody used?
- Did you ever undo a shared method because it had too many flags?
- When did you choose a simple solution over a popular tool? What was the result?

## Remember this

- DRY is about one home for each rule, not about equal lines.
- KISS: the simplest design that a new person can read.
- YAGNI: no features on a guess. Still plan what is hard to change.
- Rule of three: share on the third copy, but share risky rules at once.
- A wrong shared method costs more than two copies.
