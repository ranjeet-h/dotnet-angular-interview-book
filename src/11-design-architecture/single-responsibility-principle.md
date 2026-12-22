# Single responsibility principle

> Type: A · Level: Mid · Asked in: backend, frontend, full stack · Checked on: 2026-12-22

## Why this exists

An `OrderController` in an MVC 5 app has 900 lines. It checks the input, works out the discount, saves to SQL Server, builds a PDF invoice and sends an email. The finance team asks for a new GST rule. You change the discount code, and the email stops working.

Two developers also edit the same file every week. They get merge conflicts all the time. Nobody can write a unit test, because every test needs a database and a mail server.

The single responsibility principle tells you how to split such a class.

## The idea in plain words

Think of a wedding in India. One person does not do the catering, the decoration, the photos and the music. The caterer changes the menu when the family asks. The photographer changes the album when the couple asks. A change in the menu never breaks the photos.

- Each worker is one class.
- Each person who asks for changes is an **actor**. An actor is a person or group who can ask for a change.
- One worker answers to one actor.

**Single responsibility principle (SRP):** a class should have only one reason to change. Robert C. Martin later put it more exactly: a module should answer to one actor.

SRP is the "S" in **SOLID**. SOLID is a group of five design rules for classes. The other four are open-closed, Liskov substitution, interface segregation and dependency inversion.

## How it works

You apply SRP in four steps.

1. **List the reasons to change.** For each line, ask who would ask you to change it. Write down each actor: finance, the UI team, the DBA, the support team.
2. **Group the code by actor.** Discount code belongs to finance. SQL code belongs to the data layer. Email text belongs to support.
3. **Move each group into its own class.** Give each class a name that says its one job, like `DiscountCalculator` or `InvoiceEmailSender`.
4. **Let one class coordinate.** A small service calls the other classes in order. It holds no business rules of its own.

```mermaid
flowchart LR
    C[OrdersController] --> S[OrderService - coordinates]
    S --> V[OrderValidator]
    S --> D[DiscountCalculator - finance rules]
    S --> R[OrderRepository - SQL Server]
    S --> E[InvoiceEmailSender - email]
```

SRP does not mean "one method per class". A class can have many methods. They should all change for the same reason.

## Code you would write at work

Before: one class with four reasons to change. This compiles on .NET Framework 4.6.1 with C# 7.3.

```csharp
public class OrderService
{
    public void PlaceOrder(Order order)
    {
        if (order.Lines.Count == 0) throw new ArgumentException("Empty order");   // validation rules
        order.Total = order.Lines.Sum(l => l.Price * l.Qty) * 0.9m;              // finance rules
        using (var conn = new SqlConnection("...")) { /* INSERT INTO Orders */ }  // data access
        new SmtpClient("smtp.company.com").Send("shop@company.com",               // email
            order.CustomerEmail, "Order placed", "Thank you");
    }
}
```

After: each job is in its own class. `OrderService` only coordinates. It works the same on .NET Framework and .NET 10.

```csharp
public class OrderService
{
    private readonly IOrderValidator _validator;
    private readonly IDiscountCalculator _discounts;
    private readonly IOrderRepository _repository;
    private readonly IOrderNotifier _notifier;

    public OrderService(IOrderValidator validator, IDiscountCalculator discounts,
        IOrderRepository repository, IOrderNotifier notifier)
    {
        _validator = validator;
        _discounts = discounts;
        _repository = repository;
        _notifier = notifier;
    }

    public void PlaceOrder(Order order)
    {
        _validator.Validate(order);                 // changes when input rules change
        order.Total = _discounts.Apply(order);      // changes when finance changes a rule
        _repository.Add(order);                     // changes when the table changes
        _notifier.OrderPlaced(order);               // changes when the email changes
    }
}
```

Now a GST change touches only `DiscountCalculator`. You can unit test it with no database.

SRP in Angular. The component shows data. A service talks to the API.

```typescript
// Angular 14+ (inject function). The component only handles the screen.
@Component({ selector: 'app-orders', templateUrl: './orders.component.html' })
export class OrdersComponent {
  private ordersApi = inject(OrdersApiService);   // HTTP lives in the service
  orders$ = this.ordersApi.getOrders();           // the template uses the async pipe
}

@Injectable({ providedIn: 'root' })
export class OrdersApiService {
  private http = inject(HttpClient);
  getOrders() { return this.http.get<Order[]>('/api/orders'); } // changes only when the API changes
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: WebForms | Logic often sits in code-behind (`Page_Load`, button click handlers). One page does UI, rules and SQL. | "In WebForms I moved rules out of code-behind into service classes, so the page only handled UI events." |
| .NET Framework 4.x: MVC 5, Web API 2 | "Fat controllers" are common. No built-in DI container, so teams add Unity or Autofac to pass the split classes in. | "I kept controllers thin and moved logic into services, wired with Autofac." |
| ASP.NET Core 1.0 to 10 and later | Built-in DI makes small classes cheap to wire. Middleware and filters take cross-cutting jobs like logging and errors out of controllers. | "Built-in DI and middleware make SRP easier. Logging and error handling live in middleware, not in every action." |
| AngularJS (1.x) | Big controllers with `$http` calls inside. Services and factories existed but were often skipped. | "In AngularJS we moved `$http` calls from controllers into services." |
| Angular 2 to 22 | Components for the screen, services for data and rules. Standalone components (default since Angular 19) keep each piece small. | "Components show data. Services fetch it and hold the rules." |

The principle itself has not changed. Only the tools that help you follow it changed.

## Interview questions

### Q1. What is the single responsibility principle?

**Say this first:** A class should have only one reason to change. In other words, it should answer to one group of people who ask for changes. So I keep validation, business rules, data access and email in separate classes.

<details>
<summary>Deeper answer</summary>

Robert C. Martin first said "one reason to change". Later he made it clearer: "a module should be responsible to one, and only one, actor". An actor is a group of users or stakeholders. For example, finance owns the discount rules and the DBA owns the table design. If both live in one class, a change for finance can break the DBA's code.

SRP gives you smaller classes, fewer merge conflicts and easy unit tests.

</details>

**Follow-ups:**
- How do you find the responsibilities in an existing class?
- Does SRP apply to methods and modules too?

**Avoid saying:** "A class should have only one method." A class can have many methods if they share one reason to change.

### Q2. How do you know a class breaks SRP?

**Say this first:** I look for a few signs. The class name has "And" or "Manager" in it. It is very long. Its constructor takes many dependencies. Different teams edit it for different reasons.

<details>
<summary>Deeper answer</summary>

Other signs:

- Unit tests need a lot of setup, like a database, a file system and a mail server, for one test.
- The class has `using` lines for very different areas: `System.Data.SqlClient`, `System.Net.Mail` and `System.Drawing`.
- Git history shows the file changes in almost every pull request.
- You cannot describe what the class does in one sentence without the word "and".

</details>

**Follow-ups:**
- What is a "god class"?
- How many constructor parameters is too many?

**Avoid saying:** "If the file has more than 200 lines, it breaks SRP." Size is a hint, not the rule.

### Q3. Can you give a real example where you applied SRP?

**Say this first:** In our order module, one service validated, priced, saved and emailed. I split it into a validator, a price calculator, a repository and a notifier. After that, a GST rule change touched only one class, and we could unit test pricing with no database.

<details>
<summary>Deeper answer</summary>

Tell it as a short story:

1. The problem: a bug in email code broke order saving, or tests were impossible.
2. What you did: you listed the reasons to change and moved each into its own class behind an interface.
3. How you wired it: Autofac in MVC 5, or the built-in container in ASP.NET Core.
4. The result: fewer bugs in that area, faster reviews, and tests that run in milliseconds.

</details>

**Follow-ups:**
- Did the split make the code harder to follow?
- How did you test the coordinator class?

**Avoid saying:** "I split every class into tiny classes." Too many tiny classes is also a problem.

### Q4. Can SRP be overdone?

**Say this first:** Yes. If you split too much, you get many tiny classes that each do one line. The flow becomes hard to follow. I split only when two parts really change for different reasons.

<details>
<summary>Deeper answer</summary>

A class with one public method and a 3-line body is often a sign of over-splitting. Each extra class adds an interface, a DI registration and a file to open while debugging. Keep code together when it always changes together. This is the balance between SRP and the KISS rule ("keep it simple").

</details>

**Follow-ups:**
- How do you decide where to draw the line?
- What is the difference between cohesion and coupling?

**Avoid saying:** "More classes always means better design."

### Q5. How does SRP relate to cohesion and coupling?

**Say this first:** SRP gives high cohesion: everything inside a class belongs together. It also lowers coupling: a change in one class does not ripple into others. High cohesion and low coupling are what we want.

<details>
<summary>Deeper answer</summary>

- **Cohesion** means how closely the code inside one class belongs together. High is good.
- **Coupling** means how much one class depends on the details of another. Low is good.

A class that saves orders and sends emails has low cohesion. Its two halves have nothing in common. Splitting it raises cohesion. Putting the new classes behind interfaces lowers coupling.

</details>

**Follow-ups:**
- Which SOLID principle mainly reduces coupling? (dependency inversion)
- How do you measure coupling in a real project?

**Avoid saying:** "Cohesion and coupling are the same thing."

### Q6. How do you apply SRP in Angular?

**Say this first:** A component handles the screen: showing data and reacting to clicks. A service calls the API and holds shared rules. I also split big components into smaller child components, each with one job.

<details>
<summary>Deeper answer</summary>

Common splits:

- **Smart and presentational components.** A smart (container) component gets data from services. A presentational component only takes `@Input()` values (or `input()` signals in newer Angular) and emits events.
- **HTTP interceptors** for cross-cutting jobs like adding the auth token, so no service repeats it.
- **Pipes** for formatting, like dates or currency.

</details>

**Follow-ups:**
- What is the difference between a smart and a dumb component?
- Where would you put form validation logic?

**Avoid saying:** "Components can call `HttpClient` directly, it is fine." It works, but the component then has two reasons to change.

### Q7. Does SRP apply to microservices?

**Say this first:** Yes, at a bigger scale. Each service should own one business area, like orders or payments. Then one team can change and deploy it without touching other services.

<details>
<summary>Deeper answer</summary>

The same idea works at every level: methods, classes, projects and services. In domain-driven design, a service usually matches one **bounded context**. A bounded context is one business area with its own words and rules. If two teams must always deploy two services together, the split is wrong.

</details>

**Follow-ups:**
- How would you split a monolith into services?
- What problems come from splitting too early?

**Avoid saying:** "SRP is only for classes."

## Mistakes in real projects

1. **Fat controllers.** The action has validation, rules and SQL. Fix: keep the action to a few lines that call a service.
2. **Helper and Utils classes.** A `CommonHelper` class collects unrelated methods for years. Fix: move each method next to the code that uses it, or into a small class with a clear name.
3. **Over-splitting.** Ten classes, one line each, for a simple feature. Fix: merge code that always changes together.
4. **Mixing logging and error handling into every method.** Fix: use middleware, filters or an Angular interceptor for cross-cutting jobs.
5. **Splitting by technical layer only.** The "service" still does five business jobs. Fix: split by reason to change, not just by layer.

## Compare with

| | Single responsibility (SRP) | Interface segregation (ISP) |
| --- | --- | --- |
| Looks at | The class that does the work | The interface that callers use |
| Question it asks | "Does this class have one reason to change?" | "Does each caller use every method of this interface?" |
| Fix | Split the class | Split the interface |
| Typical sign | A long class with many unrelated dependencies | Classes that throw `NotImplementedException` |

See also [interface segregation principle](interface-segregation-principle.md) and [open-closed principle](open-closed-principle.md).

## Where I used this

- Which class in your current .NET Framework 4.6.1 project is the biggest? List its reasons to change.
- Did a change in one area ever break another area in the same class? What did you split?
- Which Angular component did you break into smaller child components, and why?
- How did the split change your unit tests?

## Remember this

- SRP: one reason to change, one actor to answer to.
- Not "one method per class". Group code that changes together.
- Signs: long class, many dependencies, "And" or "Manager" in the name.
- Thin controllers and components; logic in services.
- Do not over-split. Merge code that always changes together.
