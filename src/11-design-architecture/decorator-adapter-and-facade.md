# Decorator, Adapter and Facade

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your `ProductRepository` works well. Then the team asks for caching. You add cache code inside it. Next month they ask for timing logs. You add that too. Now the class does data, cache and logs, and nobody wants to touch it.

In the same month you must use a courier company's library. Its method names and types do not match your code. Another screen needs six service calls just to place one order.

These are three different problems. Decorator adds features, Adapter fixes a mismatch, and Facade hides many steps.

## The idea in plain words

All three patterns **wrap** an object. To wrap means one class holds another class and stands in front of it. The reason for wrapping is different each time.

- **Decorator** is a phone cover. The phone still works as a phone. The cover adds protection. You can add a second cover on top.
- **Adapter** is a travel plug. Your Indian plug does not fit a UK socket. The adapter changes the shape. It adds no new feature.
- **Facade** is a travel agent. You say, "Book my Goa trip." The agent books the train, the hotel and the taxi. You talk to one person.

In one line each:

- **Decorator:** same interface, more behaviour.
- **Adapter:** changes one interface into the one your code expects.
- **Facade:** one simple interface over many classes.

## How it works

**Decorator:**

1. The decorator class implements the same interface as the real class.
2. It takes that interface in its constructor. This is the **inner** object.
3. It does its extra work, then calls the inner object.
4. The caller sees only the interface. It does not know it got a wrapper.

**Adapter:**

1. Your code defines the interface it wants.
2. The adapter implements that interface.
3. Inside, it calls the outside library and converts the data types.

**Facade:**

1. You write one class with a clear method, like `PlaceOrderAsync`.
2. That method calls the smaller services in the right order.
3. Callers use the facade. They can still use the small services if they need to.

```mermaid
flowchart TD
    subgraph Decorator
        A1[Caller] --> L[LoggingRepository] --> CA[CachingRepository] --> R[SqlRepository]
    end
    subgraph Adapter
        A2[Caller] --> AD[CourierAdapter] --> X[Courier company library]
    end
    subgraph Facade
        A3[Caller] --> F[OrderFacade]
        F --> S1[Stock]
        F --> S2[Payment]
        F --> S3[Email]
    end
```

## Code you would write at work

Decorator: add a cache without touching the real repository (ASP.NET Core 6 and later).

```csharp
public interface IProductRepository
{
    Task<Product?> GetAsync(int id, CancellationToken ct);
}

public class CachingProductRepository : IProductRepository
{
    private readonly IProductRepository _inner;   // the real one, or another decorator
    private readonly IMemoryCache _cache;

    public CachingProductRepository(IProductRepository inner, IMemoryCache cache)
    {
        _inner = inner;
        _cache = cache;
    }

    public Task<Product?> GetAsync(int id, CancellationToken ct) =>
        _cache.GetOrCreateAsync($"product:{id}", entry =>
        {
            entry.AbsoluteExpirationRelativeToNow = TimeSpan.FromMinutes(5);
            return _inner.GetAsync(id, ct);       // runs only when the cache is empty
        });
}
```

The [built-in container](../05-aspnet-core/dependency-injection.md) has no decorator method. So you register it with a factory:

```csharp
// Program.cs
builder.Services.AddMemoryCache();
builder.Services.AddScoped<SqlProductRepository>();           // the real class, by its own type
builder.Services.AddScoped<IProductRepository>(sp =>
    new CachingProductRepository(
        sp.GetRequiredService<SqlProductRepository>(),        // inner
        sp.GetRequiredService<IMemoryCache>()));
```

Adapter: your code never sees the courier library's types.

```csharp
public interface IShippingService            // the shape our code wants
{
    Task<string> BookAsync(Order order);     // returns a tracking number
}

public class FastCourierAdapter : IShippingService
{
    private readonly FastCourierClient _client;  // third-party class. We cannot change it.
    public FastCourierAdapter(FastCourierClient client) => _client = client;

    public async Task<string> BookAsync(Order order)
    {
        // Convert our type to theirs. Their API wants grams, and we store kilograms.
        var request = new FcShipment { Pin = order.PinCode, Grams = (int)(order.WeightKg * 1000) };
        var response = await _client.CreateShipmentAsync(request);
        return response.AwbNo;               // convert their name to ours
    }
}
```

Facade: one method for the controller, many steps behind it.

```csharp
public class CheckoutFacade
{
    private readonly IStockService _stock;
    private readonly IPaymentService _payment;
    private readonly IShippingService _shipping;

    public CheckoutFacade(IStockService stock, IPaymentService payment, IShippingService shipping)
        => (_stock, _payment, _shipping) = (stock, payment, shipping);

    public async Task<string> CheckoutAsync(Order order)
    {
        await _stock.ReserveAsync(order);      // the order of these steps matters,
        await _payment.ChargeAsync(order);     // so it lives in one place
        return await _shipping.BookAsync(order);
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 1.0 to 4.x | `Stream` classes are decorators: `GZipStream` wraps `FileStream`. `SqlDataAdapter` works as an adapter between `DataSet` and SQL Server. | "The Stream classes are the best known decorators in .NET." |
| .NET Framework 4.x with Autofac | `RegisterDecorator` adds a wrapper in one line. | "We used Autofac's RegisterDecorator for logging and caching." |
| Web API 2 and `HttpClient` | `DelegatingHandler` wraps the next handler. It works like a decorator chain. | "I added a correlation id with a DelegatingHandler." |
| ASP.NET Core 1.0 to 10 and later | The built-in container has no decorator support. Use a factory, or the Scrutor package with `services.Decorate<TService, TDecorator>()`. | "I use Scrutor's Decorate, or a factory registration when we want no extra package." |
| Angular 4.3 and later | `HttpInterceptor` wraps each HTTP call. A facade service hides the store and API calls from components. | "Our components talk to a facade service, not to NgRx directly." |

## Interview questions

### Q1. What is the Decorator pattern? Give a .NET example.

**Say this first:** A decorator wraps an object, has the same interface, and adds behaviour. The original class does not change. In .NET, `GZipStream` around a `FileStream` is a decorator. In my project I used one to add caching to a repository.

<details>
<summary>Deeper answer</summary>

```csharp
// Each stream wraps the one before it. All of them are Streams.
using var file = File.Create("data.gz");
using var gzip = new GZipStream(file, CompressionMode.Compress);
using var writer = new StreamWriter(gzip);
writer.WriteLine("hello");
```

`FileStream` and `GZipStream` share the base class `Stream`, so `GZipStream` is a true decorator. `StreamWriter` is a `TextWriter`, not a `Stream`. It wraps a stream but gives a different interface, so it is closer to an adapter. Interviewers like this detail.

</details>

**Follow-ups:**
- How do you register a decorator in the built-in DI container?
- Does the order of decorators matter? (Yes. Logging outside the cache logs every call. Logging inside it logs only the misses.)

**Avoid saying:** "A decorator is the same as a C# attribute." An attribute is only data on a class. It does not wrap anything.

### Q2. Why use a decorator and not inheritance?

**Say this first:** Inheritance is fixed at compile time and grows fast. With logging, caching and retry, you need a subclass for every mix. Decorators can be mixed freely, one on top of another.

<details>
<summary>Deeper answer</summary>

Three features need up to seven subclasses to cover every mix. Three decorators cover all of them.

A decorator also works on a `sealed` class, because it needs only the interface. Each decorator has one job, so it follows the single responsibility principle. You add a feature with no edit to old code, so it follows the open-closed principle too.

The cost: an interface with 20 methods means 20 pass-through methods in each decorator. Keep interfaces small.

</details>

**Follow-ups:**
- What is "composition over inheritance"?
- When is inheritance still the better choice?

**Avoid saying:** "Decorators are always better." For one fixed change to a class you own, a subclass can be fine.

### Q3. What is the Adapter pattern? Where did you use it?

**Say this first:** An adapter changes one interface into another that my code expects. I use it around third-party libraries, such as an SMS or courier API. If we change the vendor, I write one new adapter and the business code stays the same.

<details>
<summary>Deeper answer</summary>

An adapter converts three things: method names, data types and errors. Turn a vendor exception into your own exception, so the vendor's types stay inside the adapter.

It also makes tests easy. You fake `IShippingService` and never call the real courier.

Another good use is migration. You have old code on .NET Framework that returns a `DataTable`. An adapter turns it into a list of objects, so new code never sees the `DataTable`.

</details>

**Follow-ups:**
- What is an anti-corruption layer? (A set of adapters that keeps another system's model out of yours.)
- What is the difference between an object adapter and a class adapter? (Composition or inheritance. In C# we use the object adapter.)

**Avoid saying:** "An adapter adds new features." It only converts. If it adds features, it is a decorator.

### Q4. What is the Facade pattern?

**Say this first:** A facade gives one simple method over many classes. The controller calls `CheckoutAsync`, and the facade calls stock, payment and shipping in the right order. It hides the steps and keeps controllers thin.

<details>
<summary>Deeper answer</summary>

A facade does not block access to the smaller classes. It is an easy way in for the common case.

Examples you know: `File.ReadAllText` hides opening a stream, reading and closing it. `WebApplication.CreateBuilder` hides the set-up of configuration, logging and Kestrel. In Angular, a facade service hides an NgRx store behind simple methods.

An application service in a layered app is often a facade.

</details>

**Follow-ups:**
- How is a facade different from an API gateway? (The idea is the same. The gateway is a separate server.)
- When does a facade become a God class?

**Avoid saying:** "A facade is a wrapper for one class." A facade covers many classes. That is its reason to exist.

### Q5. What is the difference between Decorator, Adapter, Facade and Proxy?

**Say this first:** All four wrap something. Decorator keeps the interface and adds behaviour. Adapter changes the interface. Facade makes many classes simple. Proxy keeps the interface and controls access.

<details>
<summary>Deeper answer</summary>

A **proxy** stands in for the real object. It decides if and when the real object is used. Examples: EF lazy loading proxies, a WCF client proxy, and Moq, which builds a proxy of your interface.

Decorator and proxy look the same in code. The caller often stacks decorators and knows why. A proxy often creates or finds the real object by itself.

Ask one question to tell them apart: "Why am I wrapping this?"

- To add something: decorator.
- To make it fit: adapter.
- To make it simple: facade.
- To control it: proxy.

</details>

**Follow-ups:**
- Is a caching wrapper a decorator or a proxy? (People use both names. Say why you chose one.)
- Is middleware a decorator? (It is closer to Chain of Responsibility, but the wrapping idea is the same.)

**Avoid saying:** "They are different names for a wrapper." The intent is what the interviewer wants to hear.

### Q6. How would you add caching and logging to a service without changing it?

**Say this first:** I write two decorators for the same interface, one for logs and one for the cache. I register them around the real class. The service and its callers do not change.

<details>
<summary>Deeper answer</summary>

With the Scrutor package:

```csharp
builder.Services.AddScoped<IProductRepository, SqlProductRepository>();
builder.Services.Decorate<IProductRepository, CachingProductRepository>();
builder.Services.Decorate<IProductRepository, LoggingProductRepository>(); // outermost
```

The last one you add is the outermost. So a call goes to logging, then cache, then SQL.

The interviewer may ask for other ways. An action filter works for controllers. MediatR pipeline behaviours work for handlers. A `DelegatingHandler` works for `HttpClient` calls.

</details>

**Follow-ups:**
- How do you clear the cache when a product changes? (The decorator's update method removes the key after the inner update.)
- What about retry on `HttpClient`? (Use the resilience handler, not your own loop.)

**Avoid saying:** "I would add the cache code inside the repository." It works, but it mixes two jobs in one class.

## Mistakes in real projects

1. **The decorator injects itself.** `AddScoped<IProductRepository, CachingProductRepository>()` asks for `IProductRepository` and gets itself. The container reports a circular dependency. Fix: use a factory or Scrutor.
2. **Wrong order.** The logging decorator sits inside the cache. Cache hits never show in the logs, and the team thinks nobody uses the API. Fix: write the order in a comment and test it.
3. **A leaking adapter.** The adapter returns the vendor's `FcShipment` type. Now the whole app depends on the vendor. Fix: return only your own types.
4. **A facade that grows forever.** `OrderFacade` has 40 methods. Fix: one facade for each use case or feature.
5. **Caching a null.** The decorator stores "not found" for an hour, and the new product never shows. Fix: do not cache nulls, or cache them for a short time.

## Compare with

| | Decorator | Adapter | Facade | Proxy |
| --- | --- | --- | --- | --- |
| Interface | Same as inner | Different from inner | New and simpler | Same as inner |
| Wraps | One object | One object or library | Many objects | One object |
| Purpose | Add behaviour | Make it fit | Make it simple | Control access |
| .NET example | `GZipStream` | Your wrapper on a vendor SDK | `File.ReadAllText` | EF lazy loading proxy |

## Where I used this

- Which vendor library does your project call directly? Would an adapter help you change it?
- Where did you add logging, caching or retry? Was it inside the class or around it?
- Name one controller action that calls many services. Could a facade make it shorter?
- Did you replace an SMS, email or payment vendor? How much code changed?

## Remember this

- Decorator adds. Adapter converts. Facade simplifies. Proxy controls.
- A decorator has the same interface as the object it wraps.
- The built-in container has no decorator method. Use a factory or Scrutor's `Decorate`.
- An adapter must never return the vendor's types.
- `GZipStream` over `FileStream` is the classic .NET decorator.
