# Open-closed principle

> Type: A · Level: Mid · Asked in: backend, frontend, full stack · Checked on: 2026-12-22

## Why this exists

A `DiscountCalculator` has a `switch` on customer type: Regular, Gold, Employee. It is tested and live. Then marketing asks for a Diwali discount. You open the same method and add a new `case`.

Next month they want a student discount. You open it again. One day a small mistake in the new `case` breaks the Gold discount, which worked for two years.

The open-closed principle helps you add the new discount without touching the old, tested code.

## The idea in plain words

Think of an extension board at home. You want to charge a new phone. You do not cut the wall and change the wiring. You plug the charger into a free socket.

- The wiring is your tested code.
- The socket shape is an **interface**. It is a contract that says how things connect.
- Each charger or lamp is a new class.
- Adding a new device does not change the wiring.

**Open-closed principle (OCP):** a class should be open for extension but closed for modification. You add new behaviour by adding new code, not by editing old code that works.

- **Open for extension** means you can add new behaviour.
- **Closed for modification** means you do not edit the existing class to do it.

Bertrand Meyer named this rule in 1988. It is the "O" in SOLID.

## How it works

1. **Find the part that keeps changing.** Here it is the discount rule.
2. **Put an interface around it.** For example, `IDiscountRule`.
3. **Move each case into its own class.** Each class implements the interface.
4. **Let the main class use only the interface.** It loops over the rules or picks one.
5. **Register the classes in one place.** A new rule is one new class and one new line of registration.

```mermaid
flowchart LR
    P[PriceService - closed] --> I[IDiscountRule - the socket]
    I --> G[GoldDiscount]
    I --> E[EmployeeDiscount]
    I --> D[DiwaliDiscount - new class]
```

The registration line does change. That is fine. OCP protects the tested business code, not every file in the project.

## Code you would write at work

Before: every new customer type means editing this method.

```csharp
public class PriceService
{
    public decimal GetDiscount(Order order)
    {
        switch (order.CustomerType)
        {
            case CustomerType.Gold:     return order.Total * 0.10m;
            case CustomerType.Employee: return order.Total * 0.20m;
            default:                    return 0m; // a new type means a new case here
        }
    }
}
```

After: each rule is a class. This works in .NET Framework 4.x and in modern .NET.

```csharp
public interface IDiscountRule
{
    bool AppliesTo(Order order);
    decimal Calculate(Order order);
}

public class GoldDiscount : IDiscountRule
{
    public bool AppliesTo(Order order) => order.CustomerType == CustomerType.Gold;
    public decimal Calculate(Order order) => order.Total * 0.10m;
}

public class DiwaliDiscount : IDiscountRule // new feature, new file
{
    public bool AppliesTo(Order order) => order.IsFestivalSale;
    public decimal Calculate(Order order) => order.Total * 0.15m;
}

public class PriceService
{
    private readonly IEnumerable<IDiscountRule> _rules;
    public PriceService(IEnumerable<IDiscountRule> rules) => _rules = rules;

    // Business rule: give the customer the best single discount, or zero.
    public decimal GetDiscount(Order order) =>
        _rules.Where(r => r.AppliesTo(order))
              .Select(r => r.Calculate(order))
              .DefaultIfEmpty(0m)
              .Max();
}
```

Registration in ASP.NET Core 6 and later:

```csharp
builder.Services.AddScoped<IDiscountRule, GoldDiscount>();
builder.Services.AddScoped<IDiscountRule, DiwaliDiscount>(); // the only old file you touch
builder.Services.AddScoped<PriceService>();                  // gets all rules as IEnumerable
```

The same idea in Angular. You add an interceptor without editing the services that call the API:

```typescript
// app.config.ts, Angular 15 and later
export const appConfig: ApplicationConfig = {
  providers: [
    // Add a function to the list. HttpClient and your API services stay the same.
    provideHttpClient(withInterceptors([authInterceptor, loggingInterceptor])),
  ],
};
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: WebForms | You extend with HTTP modules, custom controls and base pages. | "I added an HTTP module for logging, so no page had to change." |
| .NET Framework 4.x: MVC 5, Web API 2 | Extension points: action filters, model binders, message handlers. A container such as Autofac can inject `IEnumerable<T>`. | "We added filters and new rule classes, and the controllers stayed the same." |
| ASP.NET Core 1.0 to 10 and later | Extension points: middleware, filters, options and DI. The built-in container injects `IEnumerable<T>`. | "I register a new implementation, and the service picks it up." |
| AngularJS (1.x) | `$http` interceptors, decorators and directives. | "We added an `$http` interceptor for the token." |
| Angular 2 to 22 | Interceptors, directives, content projection and multi providers. | "New behaviour goes into a directive or interceptor, not into every component." |

The principle has not changed. Each framework gives you more places to plug in.

## Interview questions

### Q1. What is the open-closed principle?

**Say this first:** Code should be open for extension but closed for modification. When a new requirement comes, I add a new class. I do not edit the old class that is tested and live.

<details>
<summary>Deeper answer</summary>

You get this with an **abstraction**: an interface or a base class. The main code talks to the abstraction. New behaviour is a new class behind it. The gain is lower risk, because old code and its tests stay the same.

It does not mean you can never edit a class. Bug fixes are normal edits.

</details>

**Follow-ups:**
- Can you show it with a small example?
- Does fixing a bug break the open-closed principle? (No.)

**Avoid saying:** "You must never change a class after release." The rule is about adding new behaviour, not about bug fixes.

### Q2. How do you remove a big switch statement?

**Say this first:** I create an interface and one class for each case. Then I inject all of them and pick the one that matches. This is the **strategy pattern**.

<details>
<summary>Deeper answer</summary>

There are three common ways to pick the class:

- Each class has an `AppliesTo` method, and you loop over the list.
- You keep a `Dictionary<PaymentType, IPayment>` and look up by key.
- In .NET 8 and later, you use keyed services.

First check that the `switch` really grows. If it has three fixed cases, leave it as it is.

</details>

**Follow-ups:**
- What happens if no class matches?
- Is every `switch` a problem?

**Avoid saying:** "Every if-else must become a class." That gives too many files for no gain.

### Q3. Which design patterns help you follow the open-closed principle?

**Say this first:** Strategy is the main one. Decorator, template method, factory and observer also help. All of them let you add a class instead of editing one.

<details>
<summary>Deeper answer</summary>

- **Strategy:** swap one rule or algorithm for another.
- **Decorator:** wrap a class to add work such as caching or logging.
- **Template method:** a base class fixes the steps, and child classes fill in some of them.
- **Factory:** one place decides which class to create.
- **Observer:** add a new listener without changing the sender.

</details>

**Follow-ups:**
- How would you add caching to a repository without editing it? (decorator)
- What is the difference between strategy and template method?

**Avoid saying:** "Only inheritance gives you the open-closed principle." Interfaces and composition are used more today.

### Q4. How do you add caching to a repository without changing it?

**Say this first:** I write a decorator. It implements the same interface, holds the real repository inside, and checks the cache first. Then I change only the registration.

<details>
<summary>Deeper answer</summary>

```csharp
public class CachedProductRepository : IProductRepository
{
    private readonly IProductRepository _inner;
    private readonly IMemoryCache _cache;

    public CachedProductRepository(IProductRepository inner, IMemoryCache cache)
    {
        _inner = inner;
        _cache = cache;
    }

    public Task<Product> GetAsync(int id) =>
        _cache.GetOrCreateAsync("product:" + id, entry =>
        {
            entry.AbsoluteExpirationRelativeToNow = TimeSpan.FromMinutes(5);
            return _inner.GetAsync(id); // runs only when the cache is empty
        });
}

// Program.cs: the real repository stays as it was
builder.Services.AddMemoryCache();
builder.Services.AddScoped<SqlProductRepository>();
builder.Services.AddScoped<IProductRepository>(sp => new CachedProductRepository(
    sp.GetRequiredService<SqlProductRepository>(),
    sp.GetRequiredService<IMemoryCache>()));
```

The controller still asks for `IProductRepository`. It does not know about the cache.

</details>

**Follow-ups:**
- How do you clear the cache after an update?
- What does the Scrutor library do? (It adds `Decorate` for the built-in container.)

**Avoid saying:** "I would add an `if (useCache)` inside the repository." That edits tested code and mixes two jobs.

### Q5. Where does ASP.NET Core itself follow this principle?

**Say this first:** The middleware pipeline is the best example. I add my own middleware, and the framework code does not change. Filters, model binders and logging providers work the same way.

<details>
<summary>Deeper answer</summary>

Microsoft cannot edit its framework for each customer. So it gives interfaces such as `IMiddleware`, `IActionFilter`, `IModelBinder` and `ILoggerProvider`. You write a class and register it. In MVC 5 the same idea exists with `IActionFilter`, `IModelBinder` and `IHttpModule`.

</details>

**Follow-ups:**
- When do you use a filter and when do you use middleware?
- Which Angular features are extension points?

**Avoid saying:** "I only used it in my own classes." You use it each time you add middleware or a filter.

### Q6. Can you apply the open-closed principle too early?

**Say this first:** Yes. If I add an interface for a change that never comes, I only add extra files. I wait until the second or third change shows me what really varies.

<details>
<summary>Deeper answer</summary>

You cannot protect a class from every change. You choose the kind of change that is likely. A good sign is history: the same method was edited for the same reason many times.

The first version can be a plain `if`. When the second or third case comes, refactor to an interface. **Refactor** means to improve the structure without changing what the code does.

</details>

**Follow-ups:**
- How does this fit with YAGNI?
- How do you decide what will vary?

**Avoid saying:** "I make everything pluggable from day one."

### Q7. What is the difference between extending with inheritance and with interfaces?

**Say this first:** With inheritance, a child class overrides a virtual method of the base class. With interfaces, I write a separate class and plug it in. I prefer interfaces because the classes are less tied to each other.

<details>
<summary>Deeper answer</summary>

A child class depends on how the base class works inside. A change in the base can break all children. This is called the **fragile base class** problem. C# also allows only one base class, but many interfaces.

Inheritance is still fine when the steps are fixed and only one step changes. That is the template method pattern.

</details>

**Follow-ups:**
- What does "composition over inheritance" mean?
- Why must you mark a method `virtual` in C#?

**Avoid saying:** "They are the same." The link between classes is much tighter with inheritance.

## Mistakes in real projects

1. **A new `case` in five files.** The same `switch` on type is copied in price, email and report code. Fix: put that behaviour in one class per type.
2. **Interfaces for things that never change.** Fix: wait for a real second case.
3. **Type checks inside the "open" code.** The loop has `if (rule is GoldDiscount)`. Fix: move that logic into the rule class.
4. **Forgetting to register the new class.** The code compiles, but the rule never runs. Fix: add a test that checks the container returns all rules.
5. **Two rules match, and the order decides.** Fix: write down the business rule, such as "take the biggest discount", and test it.

## Compare with

| | Open-closed (OCP) | Single responsibility (SRP) |
| --- | --- | --- |
| Main question | "Can I add behaviour without editing this class?" | "Does this class have one reason to change?" |
| Main tool | An interface with many implementations | Splitting a class |
| Typical sign of a problem | A `switch` that grows every month | One long class with many jobs |
| Typical pattern | Strategy, decorator | Service classes, thin controllers |

See also [single responsibility principle](single-responsibility-principle.md) and [dependency inversion principle](dependency-inversion-principle.md).

## Where I used this

- Which `switch` or `if-else` in your project grows with every release? What would you put behind an interface?
- Did you add a filter, HTTP module or middleware instead of editing many controllers?
- Did you use an Angular interceptor to add something to all API calls?
- What did the change do to testing and release risk?

## Remember this

- OCP: add new code; do not edit old code that works.
- An interface is the socket. New classes plug into it.
- Strategy replaces a growing `switch`. Decorator adds work around a class.
- Middleware, filters and interceptors are OCP in the framework.
- Do not do it too early. Wait for the second or third real case.
