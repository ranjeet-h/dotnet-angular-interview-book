# Abstraction

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A checkout page needs to take payment. The developer writes the payment gateway's calls right inside `CheckoutService`: create a token, sign the request, retry on timeout, read the reply. It works.

Six months later the business adds a second gateway for UPI. Now `CheckoutService` is full of `if (gateway == "A") ... else ...`. Every change to one gateway risks breaking checkout. The checkout code knows too much about how payment is done.

**Abstraction** fixes this. Checkout should only know "pay this amount for this order". How it is paid lives somewhere else.

## The idea in plain words

Think of driving a car. You use the steering wheel, the brake and the accelerator. You do not need to know how fuel injection or the gearbox works. You can drive a petrol car, a diesel car or an electric car with the same three controls.

- The controls are the **abstraction**: an interface or an abstract class.
- The engine is the **implementation**: the class that does the real work.
- The driver is the **caller**: the code that uses the abstraction.
- The car company can change the engine without teaching you to drive again.

**Abstraction** means showing only what the caller needs and hiding how the work is done. In C#, you build it with **interfaces** and **abstract classes**.

## How it works

1. **Find what the caller needs.** For checkout, that is "pay an amount for an order and get a result". This is the "what".
2. **Write it down as an abstraction.** Use an interface, like `IPaymentGateway`, or an abstract class.
3. **Write classes that do the "how".** For example, `CardGateway` and `UpiGateway`. Each one hides its own details.
4. **Make callers depend only on the abstraction.** `CheckoutService` takes `IPaymentGateway` in its constructor. It never names `CardGateway`.
5. **Choose the real class in one place.** Usually this is the DI container. See [Dependency injection](../05-aspnet-core/dependency-injection.md).

Two C# tools give you abstraction:

- An **interface** is a contract. It lists members, and a class that implements it must provide them.
- An **abstract class** is a base class that cannot be created with `new`. It can hold shared code and also **abstract members**, which have no body and must be written by child classes.

```mermaid
flowchart LR
    C[CheckoutService] -->|knows only| I[IPaymentGateway]
    I -.->|implemented by| A[CardGateway]
    I -.->|implemented by| B[UpiGateway]
    A --> X[Card network API]
    B --> Y[UPI provider API]
```

## Code you would write at work

An interface for the "what", and a caller that knows nothing else. This works on .NET Framework 4.6.1 and on modern .NET:

```csharp
public interface IPaymentGateway
{
    Task<PaymentResult> PayAsync(decimal amount, string orderId);
}

public class CheckoutService
{
    private readonly IPaymentGateway _gateway;

    // Checkout does not know if this is card or UPI. It does not need to.
    public CheckoutService(IPaymentGateway gateway) => _gateway = gateway;

    public Task<PaymentResult> CompleteAsync(Order order) =>
        _gateway.PayAsync(order.Total, order.Id);
}
```

An abstract class for shared steps, with one step each child must write. This is the **template method pattern**: the base class fixes the order of steps.

```csharp
public abstract class NotificationSender
{
    // The order of steps is fixed here, once, for every kind of sender.
    public void Send(string to, string message)
    {
        if (string.IsNullOrWhiteSpace(to))
            throw new ArgumentException("Recipient is required.", nameof(to));
        Deliver(to, Format(message));
    }

    protected virtual string Format(string message) => message.Trim(); // children may change this
    protected abstract void Deliver(string to, string body);           // children must write this
}

public class SmsSender : NotificationSender
{
    protected override string Format(string message) =>
        message.Length > 160 ? message.Substring(0, 160) : message; // SMS length limit

    protected override void Deliver(string to, string body)
    {
        // call the SMS provider here
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x (C# up to 7.3) | Interfaces hold only signatures. Abstract classes hold shared code and abstract members. | "In .NET Framework, interfaces were pure contracts. Shared code went into an abstract base class." |
| .NET Core 3.0 and later (C# 8) | Interfaces can have **default method bodies**, static members and private helpers. Needs the newer runtime, so not on .NET Framework. | "Since C# 8, an interface can give a default body, so adding a method does not break old classes." |
| .NET 7 and later (C# 11) | Interfaces can have **static abstract** members. .NET uses this for generic math, like `INumber<T>`. | "Static abstract members let a generic method call a static member on `T`." |
| .NET 8 to .NET 10 and later | The idea itself has not changed. | "The concept is the same. Only the interface features grew." |

## Interview questions

### Q1. What is abstraction?

**Say this first:** Abstraction means showing only what the caller needs and hiding how the work is done. The caller works with a simple contract, like `IPaymentGateway.PayAsync`. The details stay inside the class that implements it.

<details>
<summary>Deeper answer</summary>

Abstraction helps in three ways. Callers become simpler, because they see fewer details. Code becomes easy to change, because you can swap one implementation for another. Code becomes easy to test, because you can pass a fake implementation in a unit test.

In C#, you get abstraction mainly through interfaces and abstract classes. A well-named method is also a small abstraction. `SendInvoiceEmail()` hides twenty lines of SMTP code.

</details>

**Follow-ups:**
- How do you achieve abstraction in C#?
- How is it different from encapsulation?

**Avoid saying:** "Abstraction means using the `abstract` keyword." The keyword is one tool. The idea is about hiding details.

### Q2. How do you achieve abstraction in C#?

**Say this first:** With interfaces and abstract classes. An interface gives a pure contract. An abstract class gives a contract plus shared code. Callers depend on the interface or base class, not on the concrete class.

<details>
<summary>Deeper answer</summary>

Use an **interface** when different classes share only "what they can do", like `ILogger` or `IRepository<T>`. A class can implement many interfaces.

Use an **abstract class** when the children also share code or state, like the `NotificationSender` example. A class can inherit only one class.

Then wire the real class through dependency injection. The caller receives the abstraction in its constructor.

</details>

**Follow-ups:**
- When do you choose an interface over an abstract class?
- What is the dependency inversion principle?

**Avoid saying:** "Only abstract classes give abstraction." Interfaces are the more common tool.

### Q3. What is the difference between abstraction and encapsulation?

**Say this first:** Abstraction hides complexity: it decides what the caller sees. Encapsulation hides data: it protects the object's state with private fields and rules. Abstraction is about design. Encapsulation is about protection.

<details>
<summary>Deeper answer</summary>

| | Abstraction | Encapsulation |
| --- | --- | --- |
| Hides | How the work is done | The data inside the object |
| C# tools | Interfaces, abstract classes | Access modifiers, properties |
| Question it answers | "What does the caller need?" | "Who may change this data?" |

In a car, the steering wheel is abstraction. The locked bonnet is encapsulation. See [Encapsulation and properties](encapsulation-and-properties-get-set-init-required.md).

</details>

**Follow-ups:**
- Can you have one without the other?
- Give an example from your project.

**Avoid saying:** "Abstraction is hiding data." That is encapsulation.

### Q4. What is an abstract class? Can it have a constructor?

**Say this first:** An abstract class is marked `abstract` and cannot be created with `new`. It can have fields, normal methods, properties and constructors. It can also have abstract members, which child classes must override.

<details>
<summary>Deeper answer</summary>

Yes, it can have a constructor. The constructor runs when a child object is created, because every child constructor calls a base constructor first. Make it `protected`, since only children can call it.

```csharp
public abstract class Report
{
    protected Report(string title) => Title = title; // children pass the title up
    public string Title { get; }
    public abstract byte[] Render();
}

public class SalesReport : Report
{
    public SalesReport() : base("Sales") { }
    public override byte[] Render() => new byte[0]; // real rendering here
}
```

</details>

**Follow-ups:**
- Can an abstract class have no abstract methods? (Yes.)
- Can you declare a variable of an abstract type? (Yes: `Report r = new SalesReport();`.)

**Avoid saying:** "An abstract class cannot have a constructor because you cannot create it." You cannot create it directly, but its children run its constructor.

### Q5. What are the rules for abstract members?

**Say this first:** An abstract member has no body. It can exist only in an abstract class. Every non-abstract child must override it. It cannot be `private`, `static` or `sealed`, because the child must be able to override it.

<details>
<summary>Deeper answer</summary>

- An abstract method is **virtual** without saying so. You do not write `virtual` on it.
- A child that is also abstract may leave it unimplemented. The first concrete child must write it.
- Properties, indexers and events can also be abstract.
- In C# 11 and later, interfaces can have `static abstract` members. That is a separate feature for generic code.

</details>

**Follow-ups:**
- What is the difference between `abstract` and `virtual`?
- Can a child call an abstract method with `base`? (No, there is no body to call.)

**Avoid saying:** "An abstract method can have a default body." That is a `virtual` method.

### Q6. Give a real example of abstraction from your project.

**Say this first:** In our project, services used an `IEmailSender` interface. In production it sent mail through SMTP. In tests and on developer machines, a fake wrote the mail to a log. The services never changed when we switched.

<details>
<summary>Deeper answer</summary>

Other common examples you can use:

- A repository interface, like `IOrderRepository`, in front of EF or ADO.NET.
- `ILogger<T>` in ASP.NET Core, which hides whether logs go to the console, a file or Azure Application Insights.
- An `IFileStorage` interface with one class for local disk and one for Azure Blob Storage.
- On the Angular side, a service like `OrderService` hides `HttpClient` calls from components.

Say what changed and what did not. "We moved files from local disk to Azure Blob Storage. We wrote one new class. No controller changed."

</details>

**Follow-ups:**
- How did you test it?
- How did you choose which class to use at run time?

**Avoid saying:** A textbook example like "Shape and Circle" when the question asks about your project.

### Q7. What is a leaky abstraction?

**Say this first:** It is an abstraction that lets its hidden details come out to the caller. Then the caller starts to depend on those details. A common case is a repository that returns `IQueryable<T>`, so callers write EF-specific queries.

<details>
<summary>Deeper answer</summary>

Signs of a leak:

- The interface uses types from the hidden layer, like `SqlException`, `DbSet<T>` or `HttpResponseMessage`.
- Callers must know the order to call methods in, or the abstraction breaks.
- A query works with one implementation and throws with another.

The fix is to keep the interface in the caller's language. Return `Task<IReadOnlyList<Order>>`, not `IQueryable<Order>`. Catch low-level errors inside and throw your own exception types. Some leaks are fine if the team agrees. Returning `IQueryable` from a small app can be a fair trade.

</details>

**Follow-ups:**
- Should a repository return `IQueryable` or `IEnumerable`?
- Is the repository pattern needed on top of EF Core?

**Avoid saying:** "Abstractions never leak if you design them well." Every abstraction leaks a little. The goal is to keep it small.

## Mistakes in real projects

1. **An interface for every class "just in case".** You get `IFooService` with one `FooService` and no tests. Fix: add an interface when you need a second implementation, a test fake or a module boundary.
2. **Leaking details.** The interface returns `DbSet<T>` or throws `SqlException`. Fix: use types that belong to the caller's world.
3. **One huge interface.** `IUserService` has 40 methods, and each class uses three. Fix: split it into small, focused interfaces. This is the **interface segregation principle**.
4. **Abstract base classes with flags.** The base class has `if (IsSpecialCase)` checks for one child. Fix: move that logic into the child's override.

## Compare with

| | Abstraction | Encapsulation |
| --- | --- | --- |
| Main question | What does the caller need to see? | Who may change this data? |
| Hides | Complexity and the "how" | Fields and internal state |
| C# tools | Interface, abstract class | `private`, properties, methods with rules |
| Example | `IPaymentGateway.PayAsync` | `private decimal _balance` with `Withdraw()` |

## Where I used this

- Which interface in your project has more than one implementation? Why?
- Did you ever swap one implementation, like local files to Azure Blob Storage? What did the callers need to change?
- Did you ever write a fake class for a unit test? Which interface made that possible?
- Did an abstraction ever leak in your project? How did you notice?

## Remember this

- Abstraction = show the "what", hide the "how".
- Tools: interfaces (pure contract) and abstract classes (contract plus shared code).
- Abstract class: no `new`, can have a constructor, children must override abstract members.
- Abstraction hides complexity. Encapsulation hides data.
- Keep abstractions in the caller's language, so details do not leak.
