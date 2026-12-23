# Design patterns overview

> Type: A · Level: Mid · Asked in: backend, frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A teammate asks how you added logging to all command handlers. You talk for ten minutes about a class that wraps another class. Another developer says, "Oh, a decorator." Everyone understands at once.

Design patterns give a name to solutions that developers use again and again. The names save time. They also save you from solving an old problem in a worse way.

Interviewers ask about them to see how you think about design, not only syntax.

## The idea in plain words

Think of how a city handles queues. A bank uses token numbers. A railway counter uses a line. A toll plaza uses lanes. Nobody invents a new way each time. They pick a known way that fits the problem.

- The problem is "many people, few counters".
- The known way is the pattern.
- Each bank builds its own token system. So a pattern is an idea, not ready-made code.

A **design pattern** is a named, tested way to solve a common design problem in code.

The most famous list is from the 1994 book *Design Patterns*. Its four authors are called the **Gang of Four (GoF)**. The book has 23 patterns.

## How it works

The 23 patterns are in three groups. Each group answers one question.

| Group | Question it answers | How many | Patterns asked most |
| --- | --- | --- | --- |
| **Creational** | How do we create objects? | 5 | Singleton, Factory Method, Abstract Factory, Builder |
| **Structural** | How do we join classes and objects? | 7 | Adapter, Decorator, Facade, Proxy |
| **Behavioural** | How do objects talk and share work? | 11 | Strategy, Observer, Mediator, Command, Template Method, Chain of Responsibility, State |

How to choose a pattern:

1. **Say the problem first.** For example: "I must pick a payment method at run time."
2. **Ask what will change.** Here it is the payment method.
3. **Try the simplest code.** A plain `if` may be enough.
4. **If the change is real, pick the pattern** that keeps the changing part in its own class.

```mermaid
flowchart TD
    P[What is my problem?] --> A{Creating objects?}
    A -->|Many types, chosen at run time| F[Factory]
    A -->|Many optional parts| B[Builder]
    A -->|Exactly one shared object| S[Singleton]
    P --> C{Joining classes?}
    C -->|Old and new shapes do not match| AD[Adapter]
    C -->|Add work around a class| D[Decorator]
    C -->|Hide a hard subsystem| FA[Facade]
    P --> E{Sharing work?}
    E -->|Swap a rule| ST[Strategy]
    E -->|Tell many listeners| O[Observer]
    E -->|Pass a request through steps| CH[Chain of Responsibility]
```

Some patterns you will hear about are not in the GoF book. Repository, Unit of Work, CQRS and Dependency Injection are the common ones.

## Code you would write at work

**Strategy:** pick a rule at run time. This works in .NET Framework 4.x and later.

```csharp
public interface IPaymentMethod
{
    string Name { get; }
    void Pay(decimal amount);
}

public class UpiPayment : IPaymentMethod
{
    public string Name => "upi";
    public void Pay(decimal amount) { /* call the UPI provider */ }
}

public class CheckoutService
{
    private readonly IEnumerable<IPaymentMethod> _methods;
    public CheckoutService(IEnumerable<IPaymentMethod> methods) => _methods = methods;

    public void Checkout(string method, decimal amount)
    {
        var payment = _methods.SingleOrDefault(m => m.Name == method)
            ?? throw new ArgumentException("Unknown payment method: " + method);
        payment.Pay(amount); // no switch here
    }
}
```

**Adapter:** make an old class fit a new interface.

```csharp
public interface ISmsSender { void Send(string mobile, string text); }

// The vendor's class has a different shape, and you cannot change it.
public class VendorSmsAdapter : ISmsSender
{
    private readonly VendorSmsClient _client;
    public VendorSmsAdapter(VendorSmsClient client) => _client = client;

    public void Send(string mobile, string text) =>
        _client.Submit(new VendorSmsRequest { To = "+91" + mobile, Body = text });
}
```

**Observer** in Angular. One sender, many listeners, with RxJS:

```typescript
@Injectable({ providedIn: 'root' })
export class CartService {
  private itemCount = new BehaviorSubject<number>(0);
  readonly itemCount$ = this.itemCount.asObservable(); // listeners cannot push values

  add() { this.itemCount.next(this.itemCount.value + 1); } // every listener is told
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | Patterns inside the framework: `DbProviderFactory` (abstract factory), C# events (observer), HTTP modules (a pipeline of steps). | "I used patterns every day through ADO.NET, events and HTTP modules." |
| ASP.NET Core 1.0 to 10 and later | Middleware is close to chain of responsibility. `IHttpClientFactory` is a factory. `WebApplication.CreateBuilder` is a builder. DI handles singletons. | "The container replaced most of our hand-written singletons and factories." |
| Modern C# | Records with `with` make copies easy, like Prototype. `Func<>` can replace a small strategy class. | "For a tiny rule I pass a `Func`. For a real rule I write a class." |
| AngularJS (1.x) | Services are singletons. `$on` and `$broadcast` work like observer. | "We used `$broadcast` with care, because it is hard to trace." |
| Angular 2 to 22 | Observables and signals (observer idea), root services (singleton), interceptors (chain), `@Component` (TypeScript decorator syntax). | "RxJS is the observer pattern with operators." |

## Interview questions

### Q1. What is a design pattern?

**Say this first:** It is a named way to solve a common design problem. It is an idea, not code that I copy. The name also helps the team talk about design quickly.

<details>
<summary>Deeper answer</summary>

A pattern description has a name, a problem, a solution and the results, good and bad. The results matter. For example, a decorator gives you flexible code, but it adds more small classes.

A pattern is different from an **algorithm**. An algorithm gives exact steps, such as binary search. A pattern gives a structure for classes.

</details>

**Follow-ups:**
- What is an anti-pattern?
- What is the difference between a design pattern and an architecture pattern?

**Avoid saying:** "It is a library or a framework."

### Q2. What are the types of design patterns?

**Say this first:** Three types. Creational patterns create objects, like Singleton and Factory. Structural patterns join classes, like Adapter and Decorator. Behavioural patterns handle how objects work together, like Strategy and Observer.

<details>
<summary>Deeper answer</summary>

The full GoF list:

- **Creational (5):** Singleton, Factory Method, Abstract Factory, Builder, Prototype.
- **Structural (7):** Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy.
- **Behavioural (11):** Chain of Responsibility, Command, Interpreter, Iterator, Mediator, Memento, Observer, State, Strategy, Template Method, Visitor.

You do not need all 23 for an interview. Know about ten well, each with an example from your work.

</details>

**Follow-ups:**
- Is Repository a GoF pattern? (No.)
- Which group does Dependency Injection belong to? (It is not in the GoF book.)

**Avoid saying:** "MVC is one of the 23 patterns." MVC is an architecture pattern for user interfaces.

### Q3. Which design patterns have you used in your project?

**Say this first:** I used repository for data access, strategy for discount rules, and a factory to create the right export class. I also used decorator for caching. Let me explain the strategy one, because it solved a real problem.

<details>
<summary>Deeper answer</summary>

Name three or four, then go deep on one. Use this order:

1. The problem: a `switch` with nine cases that changed every month.
2. The pattern: one class per rule behind `IDiscountRule`.
3. The result: a new rule is one new file, with its own test.
4. The cost: more files, so I put them in one folder with clear names.

Pick only patterns that you can draw and code. The next question is always "show me".

</details>

**Follow-ups:**
- Can you write that code now?
- What would you do differently today?

**Avoid saying:** a list of ten names. The interviewer will pick the one you know least.

### Q4. Which patterns do you see inside .NET?

**Say this first:** Many. `foreach` uses Iterator. Events are Observer. `Stream` classes use Decorator, because `GZipStream` wraps another stream. ASP.NET Core middleware works like Chain of Responsibility.

<details>
<summary>Deeper answer</summary>

| Pattern | Where in .NET |
| --- | --- |
| Iterator | `IEnumerable<T>` and `foreach` |
| Observer | `event`, `IObservable<T>` |
| Decorator | `BufferedStream`, `GZipStream`, `CryptoStream` around a stream |
| Builder | `StringBuilder`, `WebApplicationBuilder`, `IConfigurationBuilder` |
| Factory | `IHttpClientFactory`, `ILoggerFactory` |
| Abstract Factory | `DbProviderFactory` |
| Strategy | `IComparer<T>` passed to `List<T>.Sort` |
| Proxy | EF lazy loading proxies, Castle DynamicProxy in Moq |

`StringBuilder` builds text step by step. Some people do not count it as a full GoF Builder. Say this if they ask.

</details>

**Follow-ups:**
- Which pattern does `DbContext` follow? (Unit of Work, and `DbSet` is like a repository.)
- What pattern is a SignalR hub close to?

**Avoid saying:** "The framework does not use GoF patterns."

### Q5. What is the difference between Decorator, Proxy and Adapter?

**Say this first:** All three wrap another object. Adapter changes the interface. Decorator keeps the interface and adds work. Proxy keeps the interface and controls access.

<details>
<summary>Deeper answer</summary>

- **Adapter:** the vendor has `Submit`, but your code needs `Send`.
- **Decorator:** `CachedProductRepository` wraps `SqlProductRepository` and adds caching. You can stack several.
- **Proxy:** an EF lazy loading proxy loads the related data only when you touch the property. A remote proxy, like a WCF client, hides a network call.

The code of a decorator and a proxy can look the same. The difference is the purpose.

</details>

**Follow-ups:**
- Where does Facade fit? (It gives one simple interface over many classes.)
- Can you write a logging decorator?

**Avoid saying:** "They are the same because they all wrap a class."

### Q6. What is the difference between Strategy and State?

**Say this first:** Both use an interface with many classes. In Strategy, the caller picks the rule, and it does not change by itself. In State, the object moves from one state to the next as work happens.

<details>
<summary>Deeper answer</summary>

- **Strategy:** the customer picks UPI or card. The two classes do not know each other.
- **State:** an order goes from Placed to Shipped to Delivered. The `PlacedState` class knows that the next state is Shipped. `Cancel` works in Placed, but not in Delivered.

</details>

**Follow-ups:**
- How would you model order status?
- When is an enum with a `switch` enough?

**Avoid saying:** "There is no difference." The class diagram is close, but the purpose is not.

### Q7. When should you not use a design pattern?

**Say this first:** When plain code solves the problem. A pattern adds classes and steps for the reader. If nothing is going to change there, the pattern is only a cost.

<details>
<summary>Deeper answer</summary>

Signs of too many patterns:

- An abstract factory that creates one class.
- A mediator between two classes that could call each other.
- You need to open eight files to follow one request.

Start simple, then refactor to a pattern when you see the need. This follows KISS and YAGNI.

</details>

**Follow-ups:**
- Tell me about a pattern you removed.
- How do you say this in a code review?

**Avoid saying:** "More patterns make better code."

### Q8. What is an anti-pattern? Give some examples.

**Say this first:** It is a common solution that looks good but causes trouble later. Examples are the god class, the service locator, and copy-paste code. In async code, blocking with `.Result` is another one.

<details>
<summary>Deeper answer</summary>

| Anti-pattern | Why it hurts | Better way |
| --- | --- | --- |
| God class | One class does everything | Split by responsibility |
| Service locator | Hides what a class needs | Constructor injection |
| Anemic domain model | Classes hold only data, and rules are spread in services | Put rules near the data when rules are complex |
| Sync over async (`.Result`) | Deadlocks and blocked threads | Use `await` all the way |
| Golden hammer | One favourite tool for every problem | Choose by the problem |

Some of these are open to debate. For a small CRUD app, plain data classes with services are fine.

</details>

**Follow-ups:**
- Is Singleton an anti-pattern?
- Which one did you fix in your project?

**Avoid saying:** "Anti-pattern means a pattern that is old."

### Q9. What is the Template Method pattern? How is it different from Strategy?

**Say this first:** A base class fixes the steps of a job, and child classes fill in some of the steps. Strategy does the same kind of swap with composition: you pass in an object that does the work.

<details>
<summary>Deeper answer</summary>

```csharp
public abstract class ReportJob
{
    public void Run()                 // the fixed order of steps
    {
        var rows = LoadRows();
        var text = Format(rows);
        Save(text);
    }

    protected abstract IReadOnlyList<string> LoadRows();
    protected virtual string Format(IReadOnlyList<string> rows) => string.Join("\n", rows);
    protected abstract void Save(string text);
}
```

Template Method ties the child to the base class. A class has only one base class in C#. Strategy can be changed at run time and is easy to test alone. Choose Template Method when the order of steps must never change.

`BackgroundService.ExecuteAsync` in ASP.NET Core is close to this idea. The base class controls start and stop, and you write the work.

</details>

**Follow-ups:**
- Why is `Run` not marked `virtual`?
- What does "favour composition over inheritance" mean?

**Avoid saying:** "Template Method and Strategy are the same." One uses inheritance, the other uses composition.

### Q10. What are the Command and Chain of Responsibility patterns?

**Say this first:** A command puts a request into an object, so you can queue it, log it or undo it. A chain of responsibility passes a request along a line of handlers. Each handler can handle it, change it or pass it on.

<details>
<summary>Deeper answer</summary>

**Command:** `ICommand` in WPF and MVVM binds a button to an action. A job placed on a queue is a command too. Because the request is an object, you can store it and run it later.

**Chain of Responsibility:** ASP.NET Core middleware is the everyday example. Each middleware calls `await next()` to pass the request on. It can also stop there, for example by returning 401. Angular HTTP interceptors and `HttpClient` delegating handlers work the same way.

The order matters in a chain. Error handling must sit first, so it can catch errors from everything after it.

</details>

**Follow-ups:**
- How does MediatR relate to the Command pattern? (A request object plus one handler.)
- What happens if a middleware never calls `next`? (The pipeline stops, and later middleware never runs.)

**Avoid saying:** "Middleware is the Decorator pattern only." It wraps the next step, but the key idea is a chain that can stop early.

## Mistakes in real projects

1. **Choosing the pattern before the problem.** Fix: write the problem in one sentence first.
2. **Class names that only show the pattern.** `OrderStrategyFactoryManager` tells nothing. Fix: name the business job first, like `DiscountSelector`.
3. **Writing a singleton by hand in an app with DI.** Fix: use `AddSingleton`.
4. **A generic repository over EF Core that adds nothing.** Fix: use `DbContext` directly, or write a repository with real query methods.
5. **Mixing up C# attributes, TypeScript decorators and the Decorator pattern.** Fix: remember that `@Component` is language syntax that adds metadata. The GoF Decorator wraps an object.

## Compare with

| | Design pattern | Design principle | Architecture pattern |
| --- | --- | --- | --- |
| What it is | A known solution to one problem | A general rule | A structure for the whole app |
| Size | A few classes | Any size | Projects and services |
| Examples | Strategy, Decorator | SOLID, DRY | Clean architecture, microservices |
| Use | When you have that problem | All the time | At the start, and when the app grows |

Read next: [Singleton](singleton.md) and [Factory, Abstract Factory and Builder](factory-abstract-factory-and-builder.md).

## Where I used this

- Which three patterns can you draw and code from your own project?
- Which part of your code changed often? Which pattern did you use, or would you use now?
- Did you wrap an old library or vendor API with an adapter?
- Did you ever remove a pattern because it was too much?

## Remember this

- Three groups: creational (create), structural (join), behavioural (work together).
- GoF has 23 patterns: 5, 7 and 11.
- Adapter changes the interface. Decorator adds work. Proxy controls access.
- Repository, CQRS and DI are not GoF patterns.
- Say the problem first, then the pattern, then the cost.
