# Strategy and Observer

> Type: A · Level: Mid · Asked in: backend, frontend, full stack · Checked on: 2026-12-22

## Why this exists

A payment method has a long `switch`. It has one case for UPI, one for card and one for net banking. Each new payment type means you edit the same 400-line method. One wrong edit breaks card payments for everyone.

There is a second problem in the same code. After a payment, the method sends an email, updates stock and writes an audit row. Every new team adds one more line to it. The payment code now knows about email, stock and audit.

**Strategy** fixes the first problem. **Observer** fixes the second.

## The idea in plain words

**Strategy** is like choosing how to travel to the office. You can take the metro, a cab or your scooter. The goal is the same: reach the office. You pick one way each morning. Adding a new way, like a company bus, does not change the others.

**Observer** is like a housing society WhatsApp group. The secretary posts one message: "No water from 2 PM." Everyone in the group gets it. The secretary does not call each flat. People can join or leave the group at any time.

- **Strategy pattern:** put each way of doing a job in its own class behind one interface, and choose one at run time.
- **Observer pattern:** one object announces that something happened, and all objects that subscribed get told.

The object that announces is the **subject** (or publisher). The objects that listen are the **observers** (or subscribers).

## How it works

**Strategy**, step by step:

1. Write one interface for the job, like `IPaymentStrategy`.
2. Write one class for each way: `UpiPayment`, `CardPayment`, `NetBankingPayment`.
3. The main class, called the **context**, holds the interface and not a concrete class.
4. Something picks the right strategy: a dictionary, a factory or the DI container.

```mermaid
flowchart LR
    C[CheckoutService] -->|uses| I[IPaymentStrategy]
    I --> U[UpiPayment]
    I --> K[CardPayment]
    I --> N[NetBankingPayment]
```

**Observer**, step by step:

1. The subject keeps a list of subscribers.
2. An observer subscribes. It gives the subject a method to call.
3. Something happens. The subject calls every subscriber in the list.
4. An observer that no longer cares must unsubscribe.

```mermaid
flowchart LR
    P[PaymentService - subject] -->|PaymentCompleted| E[Email sender]
    P -->|PaymentCompleted| S[Stock updater]
    P -->|PaymentCompleted| A[Audit writer]
```

In C#, the `event` keyword is Observer built into the language. In Angular, an RxJS `Observable` or `Subject` does the same job.

## Code you would write at work

Strategy with DI (ASP.NET Core 6 and later):

```csharp
public interface IPaymentStrategy
{
    string Method { get; }                       // the key we choose by
    Task<PaymentResult> PayAsync(decimal amount, CancellationToken ct);
}

public class UpiPayment : IPaymentStrategy
{
    public string Method => "UPI";
    public Task<PaymentResult> PayAsync(decimal amount, CancellationToken ct) =>
        Task.FromResult(new PaymentResult(true));  // a real class calls the UPI provider here
}

public class CheckoutService
{
    private readonly Dictionary<string, IPaymentStrategy> _byMethod;

    // DI passes every registered strategy. No switch is needed.
    public CheckoutService(IEnumerable<IPaymentStrategy> strategies) =>
        _byMethod = strategies.ToDictionary(s => s.Method, StringComparer.OrdinalIgnoreCase);

    public Task<PaymentResult> PayAsync(string method, decimal amount, CancellationToken ct) =>
        _byMethod.TryGetValue(method, out var strategy)
            ? strategy.PayAsync(amount, ct)
            : throw new NotSupportedException($"Payment method '{method}' is not supported.");
}

public record PaymentResult(bool Success);
```

```csharp
// Program.cs. A new method means one new class and one new line here.
builder.Services.AddScoped<IPaymentStrategy, UpiPayment>();
builder.Services.AddScoped<IPaymentStrategy, CardPayment>();
builder.Services.AddScoped<CheckoutService>();
```

Observer with a C# event (works on .NET Framework 4.x and on modern .NET):

```csharp
public class PaymentCompletedEventArgs : EventArgs
{
    public int OrderId { get; set; }
}

public class PaymentService
{
    public event EventHandler<PaymentCompletedEventArgs> PaymentCompleted;

    public void Complete(int orderId)
    {
        // ... save the payment first ...
        // ?. is needed because the event is null when nobody has subscribed.
        PaymentCompleted?.Invoke(this, new PaymentCompletedEventArgs { OrderId = orderId });
    }
}

public class AuditWriter : IDisposable
{
    private readonly PaymentService _payments;

    public AuditWriter(PaymentService payments)
    {
        _payments = payments;
        _payments.PaymentCompleted += OnPaid;      // subscribe
    }

    private void OnPaid(object sender, PaymentCompletedEventArgs e) =>
        Console.WriteLine($"Audit: order {e.OrderId} paid");

    public void Dispose() => _payments.PaymentCompleted -= OnPaid; // unsubscribe, or it leaks
}
```

Observer in Angular with an RxJS `Subject`:

```typescript
@Injectable({ providedIn: 'root' })
export class CartEvents {
  private readonly itemAdded = new Subject<number>();
  readonly itemAdded$ = this.itemAdded.asObservable(); // others can listen but not send

  notifyAdded(productId: number): void {
    this.itemAdded.next(productId); // every subscriber gets this value
  }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 2.0 to 3.5 | Strategy through interfaces or delegates. Observer through events. The `Func` delegates came in 3.5. | "Events are the Observer pattern built into C#." |
| .NET Framework 4.x | Added `IObservable<T>` and `IObserver<T>` in 4.0. Strategies come from Autofac, Unity or a factory. | "We injected all strategies through our container, or used a dictionary in a factory." |
| ASP.NET Core 1.0 to 7 | Inject `IEnumerable<IStrategy>` and pick by a key property. | "The built-in container gives me all the implementations." |
| .NET 8 to 10 and later | **Keyed services** can pick a strategy by key: `AddKeyedScoped<IPaymentStrategy, UpiPayment>("UPI")`. | "Since .NET 8 I can use keyed services for this." |
| AngularJS 1.x | `$broadcast`, `$emit` and `$on` on scopes work as Observer. | "Scope events were Observer, but they were hard to trace." |
| Angular 2 and later | RxJS `Subject`, `Observable`, and `output()` or `@Output()`. Signals (stable in 17) also tell their readers about changes. | "In Angular I use a Subject in a service, or a signal for state." |

## Interview questions

### Q1. What is the Strategy pattern? Give an example from your project.

**Say this first:** Strategy puts each way of doing a job in its own class behind one interface. The calling code picks one at run time. In my project we used it for payment methods, so adding UPI did not touch the card code.

<details>
<summary>Deeper answer</summary>

It has three parts. The **strategy interface** says what the job is. The **concrete strategies** do the job in different ways. The **context** uses the interface and does not know which class it has.

You already use it in .NET. `list.Sort(IComparer<T>)` takes a comparison strategy. `IPasswordHasher<TUser>` in ASP.NET Core Identity is also one. You can give Identity a different way to hash.

Strategy supports the open-closed principle. You add a class. You do not edit the old ones.

</details>

**Follow-ups:**
- How do you choose the strategy at run time?
- Which SOLID principle does it support?

**Avoid saying:** "Strategy means replacing every `if` with a class." Two small branches that never grow are fine as an `if`.

### Q2. How do you remove a big switch statement with Strategy and DI?

**Say this first:** I make one class per case and register all of them for the same interface. I inject `IEnumerable` of that interface and build a dictionary by key. Then the switch becomes one dictionary lookup.

<details>
<summary>Deeper answer</summary>

Give each strategy a key property such as `Method`. The context turns the list into a dictionary. An unknown key must give a clear error, not a null reference.

On .NET 8 and later you can use keyed services in place of the dictionary:

```csharp
builder.Services.AddKeyedScoped<IPaymentStrategy, UpiPayment>("UPI");

// At run time, when the key comes from the request:
var strategy = provider.GetRequiredKeyedService<IPaymentStrategy>(method);
```

When the key is known at compile time, use `[FromKeyedServices("UPI")]` on the parameter.

If each case is one line, use a dictionary of `Func` delegates. A full class for one line is too much.

</details>

**Follow-ups:**
- What if two strategies have the same key? (`ToDictionary` throws, which is good. You find the bug early.)
- What if creating every strategy is slow? (Use keyed services, so only one is created.)

**Avoid saying:** "I move the switch into a factory, so it is gone." The switch is only in a new place. That may be fine, but say so.

### Q3. What is the difference between Strategy and State?

**Say this first:** The code looks the same, but the purpose is different. In Strategy, the caller picks the way to do a job, and it stays the same. In State, the object changes its own behaviour as its state changes.

<details>
<summary>Deeper answer</summary>

Take an order. It can be Placed, Shipped or Delivered. `Cancel()` works in Placed but not in Delivered. With the State pattern, each state is a class, and `Ship()` moves the order to the next state. The states know about each other.

Strategies do not know about each other. `UpiPayment` never turns into `CardPayment`.

</details>

**Follow-ups:**
- What is the difference between Strategy and Factory? (Factory creates an object. Strategy is how the object does its work. They are often used together.)
- What is the difference between Strategy and Template Method? (Template Method uses inheritance. Strategy uses composition.)

**Avoid saying:** "They are the same pattern." The class diagram is close, but the intent is not.

### Q4. What is the Observer pattern, and where is it in .NET?

**Say this first:** One object announces a change, and all subscribers get told. The publisher does not know who they are. In C#, events are Observer built into the language. In Angular, RxJS does this.

<details>
<summary>Deeper answer</summary>

Places you see it:

- C# `event` with `EventHandler<T>`: button clicks in WebForms and WinForms.
- `INotifyPropertyChanged` in WPF: the screen updates when a property changes.
- `IObservable<T>` and `IObserver<T>`: the base of Rx.NET.
- `IOptionsMonitor<T>.OnChange` in ASP.NET Core: tells you when configuration changes.
- RxJS `Subject` in Angular.

</details>

**Follow-ups:**
- What is the difference between a delegate and an event?
- How is `IObserver<T>` different from an event? (It has `OnNext`, `OnError` and `OnCompleted`.)

**Avoid saying:** "Observer runs the subscribers in the background." C# events call each handler one by one, on the same thread.

### Q5. How can events cause a memory leak?

**Say this first:** The publisher holds a reference to each subscriber. If a short-lived object subscribes to a long-lived publisher and never unsubscribes, it stays in memory. The fix is to use `-=` when the subscriber is done.

<details>
<summary>Deeper answer</summary>

Say a singleton has an event. A per-request object subscribes with `+=`. The request ends, but the singleton still points to the object. The garbage collector cannot free it. After a million requests you have a million objects, and all of them still run when the event fires.

Fixes: unsubscribe in `Dispose`, make both objects live for the same time, or use a weak event pattern in WPF. In Angular the same bug comes from a missing unsubscribe. Use `takeUntilDestroyed()` or the `async` pipe. See [unsubscribing and memory leaks](../07-angular/unsubscribing-and-memory-leaks.md).

A lambda is hard to unsubscribe. `x.Done -= (s, e) => ...` creates a new delegate, so nothing is removed. Keep the handler in a method or a variable.

</details>

**Follow-ups:**
- Is it a leak if the publisher dies first? (No. The reference goes away with the publisher.)
- How do you find this leak? (Take a memory dump and look at what holds the object.)

**Avoid saying:** "The garbage collector handles it." It cannot free an object that something still points to.

### Q6. What happens if one event handler throws an exception?

**Say this first:** The handlers after it do not run. The exception goes back to the code that raised the event. So one bad subscriber can break the others and the publisher.

<details>
<summary>Deeper answer</summary>

If each handler must get its chance, call them one by one:

```csharp
foreach (EventHandler<PaymentCompletedEventArgs> handler in
         PaymentCompleted?.GetInvocationList() ?? Array.Empty<Delegate>())
{
    try { handler(this, args); }
    catch (Exception ex) { _logger.LogError(ex, "Payment handler failed"); } // others still run
}
```

Be careful with `async void` handlers. The publisher does not wait for them. An exception after the first `await` cannot be caught by the publisher.

</details>

**Follow-ups:**
- In what order do handlers run? (In the order they subscribed, but do not depend on it.)
- Is raising an event thread-safe? (`?.Invoke` avoids a null race. The handler code must still be safe.)

**Avoid saying:** "Each handler is separate, so the others still run." They do not, unless you write the loop.

### Q7. When would you use a message queue in place of events?

**Say this first:** C# events live inside one process. If the process stops, the event is lost. When the listener is another service, or the work must not be lost, I use a queue or topic such as Azure Service Bus.

<details>
<summary>Deeper answer</summary>

Publish and subscribe through a broker is the same idea as Observer, but across processes. A **broker** is a server that stores messages and passes them on. It adds storage, retries and a dead-letter queue. It also adds cost, delay and duplicate messages.

A good middle step is in-process domain events. One handler per reaction, all in the same database transaction. Move to a queue when a reaction is slow or belongs to another service.

</details>

**Follow-ups:**
- What is a Service Bus topic?
- How do you avoid losing a message after you save to the database? (the outbox pattern)

**Avoid saying:** "Events and Service Bus are the same." One is a method call in memory. The other is a stored message.

## Mistakes in real projects

1. **Strategy for two fixed cases.** You get five files for one `if`. Fix: wait until a third case comes, or until the cases grow.
2. **No default for an unknown key.** The user sends "upi " with a space and gets a 500 error. Fix: check the input and return a clear 400.
3. **Strategies that keep data in fields.** A singleton strategy with a `_total` field mixes two users' data. Fix: pass data as parameters.
4. **Forgetting to unsubscribe.** Memory grows until the app pool restarts. Fix: `-=` in `Dispose`, or `takeUntilDestroyed()` in Angular.
5. **Important work in an event handler.** Someone removes the subscriber and stock never updates. Fix: call required work directly. Use events for side effects.

## Compare with

| | Strategy | Observer | Mediator |
| --- | --- | --- | --- |
| Problem it solves | Many ways to do one job | Many listeners for one change | Many objects talk to each other |
| How many classes run | One, the chosen one | All subscribers | The handler the mediator finds |
| Who chooses | The caller or DI | Each observer subscribes itself | The mediator |
| Seen in .NET as | `IComparer<T>` | `event`, `IObservable<T>` | MediatR, SignalR hub |
| Main risk | Too many small classes | Memory leaks, hidden flow | Hard to follow the code |

## Where I used this

- Which `switch` in your project grew with every release? Did you split it, or would you now?
- Name one job with many ways in your app: tax rules, report formats, payment types or file parsers.
- Where do you use events today? Think of WebForms controls, `INotifyPropertyChanged` or RxJS subjects.
- Did you ever find a memory leak from an event or a subscription? How did you find it?

## Remember this

- Strategy: one job, many ways, pick one at run time.
- Observer: one change, many listeners, all of them get told.
- Strategy with DI: inject `IEnumerable<T>` and build a dictionary, or use keyed services in .NET 8 and later.
- C# events run in order on the same thread. One exception stops the rest.
- Always unsubscribe when the publisher lives longer than the subscriber.
