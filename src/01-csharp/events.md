# Events

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

When an order is placed, three things must happen. An email goes to the customer, stock is reduced, and a report is updated. If `OrderService` calls all three directly, it must know about email, stock and reports. Every new feature means changing `OrderService` again.

A better way is for `OrderService` to announce, "An order was placed." Anyone who cares can listen. `OrderService` does not need to know who is listening. In C#, that announcement is an **event**. You also meet events in WebForms (`Button.Click`, `Page_Load`), WinForms, WPF and many libraries.

## The idea in plain words

Think of a **society WhatsApp group** run by the secretary.

- The secretary is the **publisher**. Only the secretary can post a notice, like "Water supply off tomorrow".
- Residents who join the group are **subscribers**. They can join (`+=`) or leave (`-=`) on their own.
- A resident cannot post as the secretary, and cannot remove everyone else from the group.
- The secretary does not need to know what each resident does with the notice.

An **event** is a member of a class that lets other code subscribe to a notification. Only the class that declares the event can raise it. Inside, an event is a **delegate** (a reference to one or more methods) with this protection added.

## How it works

1. The publisher declares an event: `public event EventHandler<OrderPlacedEventArgs> OrderPlaced;`.
2. `EventHandler<T>` is a built-in delegate type. Its signature is `void (object sender, T e)`. The `sender` is the object that raised the event. The `e` holds the event data.
3. A subscriber adds a handler: `service.OrderPlaced += OnOrderPlaced;`. A **handler** is the method that runs when the event is raised.
4. Outside the publisher class, code can only use `+=` and `-=`. It cannot call the event or set it to `null`.
5. The publisher raises the event with `OrderPlaced?.Invoke(this, args);`. The `?.` skips the call when nobody has subscribed.
6. All handlers run **one after another, on the same thread** as the code that raised the event. The publisher waits until all handlers finish.
7. The publisher holds a reference to each subscriber through the delegate. So a subscriber cannot be garbage collected while it is still subscribed.

```mermaid
sequenceDiagram
    participant S as OrderService (publisher)
    participant E as EmailSender (subscriber)
    participant K as StockUpdater (subscriber)
    E->>S: OrderPlaced += handler
    K->>S: OrderPlaced += handler
    S->>S: PlaceOrder() saves the order
    S->>E: OrderPlaced(sender, args)
    S->>K: OrderPlaced(sender, args)
    Note over S: Handlers run in order, on the same thread
```

## Code you would write at work

**The standard event pattern.** Works on .NET Framework 2.0 and later. The `?.` needs C# 6:

```csharp
public class OrderPlacedEventArgs : EventArgs
{
    public int OrderId { get; }
    public decimal Total { get; }
    public OrderPlacedEventArgs(int orderId, decimal total) { OrderId = orderId; Total = total; }
}

public class OrderService
{
    public event EventHandler<OrderPlacedEventArgs> OrderPlaced;

    public void PlaceOrder(Order order)
    {
        Save(order);
        OnOrderPlaced(new OrderPlacedEventArgs(order.Id, order.Total));
    }

    // protected virtual lets a child class change or extend how the event is raised
    protected virtual void OnOrderPlaced(OrderPlacedEventArgs e)
    {
        OrderPlaced?.Invoke(this, e); // reads the delegate once, so it is safe if a handler leaves meanwhile
    }
}
```

**A subscriber that unsubscribes when it is done.** This prevents memory leaks:

```csharp
public sealed class StockUpdater : IDisposable
{
    private readonly OrderService _orders;

    public StockUpdater(OrderService orders)
    {
        _orders = orders;
        _orders.OrderPlaced += OnOrderPlaced;   // subscribe
    }

    private void OnOrderPlaced(object sender, OrderPlacedEventArgs e)
    {
        ReduceStock(e.OrderId);
    }

    public void Dispose() => _orders.OrderPlaced -= OnOrderPlaced; // unsubscribe with the same method
}
```

**An event with no data.** Use plain `EventHandler` and `EventArgs.Empty`:

```csharp
public event EventHandler CacheCleared;

private void ClearCache()
{
    _items.Clear();
    CacheCleared?.Invoke(this, EventArgs.Empty); // no new object for "no data"
}
```

**Custom add and remove accessors.** Use them when you need control over subscribing:

```csharp
private EventHandler _priceChanged;

public event EventHandler PriceChanged
{
    add
    {
        _logger.LogDebug("Subscriber added");   // for example, logging or limiting subscribers
        _priceChanged += value;
    }
    remove { _priceChanged -= value; }
}

private void RaisePriceChanged() => _priceChanged?.Invoke(this, EventArgs.Empty); // raise the field
```

**WebForms events** you will meet in .NET Framework projects:

```csharp
// The designer wires these up with AutoEventWireup or in markup: OnClick="SaveButton_Click"
protected void Page_Load(object sender, EventArgs e)
{
    if (!IsPostBack) BindGrid();   // load data only on the first visit
}

protected void SaveButton_Click(object sender, EventArgs e)
{
    SaveCustomer();
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 1.0 and 1.1 | Events with custom delegate types. `EventHandler` (no data) exists. | "Old code declares a delegate type for each event." |
| .NET Framework 2.0 | Generic `EventHandler<TEventArgs>`, which needed `TEventArgs : EventArgs`. | "Since 2.0 we use `EventHandler<T>`, no custom delegate needed." |
| C# 4 (.NET Framework 4.0) | The compiler's add and remove code for field-like events became lock-free. Before, it locked on the object. | "Subscribing is thread-safe in the compiler's generated code." |
| .NET Framework 4.5 | `EventHandler<TEventArgs>` no longer requires `TEventArgs` to inherit `EventArgs`. | "Today the args class need not inherit `EventArgs`, but most teams still do it." |
| C# 6 (VS 2015, works on 4.6.1) | `Event?.Invoke(this, e)` replaces the "copy to a local, then check null" code. | "`?.Invoke` is the safe, short way to raise an event." |
| .NET Core and .NET 5 to 10 | C# events work the same. In web apps, teams often use other tools for "something happened": MediatR notifications, domain events, or Azure Service Bus. | "In ASP.NET Core we rarely use C# events across services. They live in one process and one request." |

## Interview questions

### Q1. What is an event in C#?

**Say this first:** An event lets a class tell other code that something happened. Other classes subscribe with `+=` and unsubscribe with `-=`. Only the class that declares the event can raise it. It follows the **observer pattern**.

<details>
<summary>Deeper answer</summary>

The **observer pattern** means one object (the subject) keeps a list of watchers and tells them about changes. In C#, the event is the list, and handlers are the watchers.

The standard shape is `event EventHandler<TEventArgs> Name;`. Handlers look like `void Handler(object sender, TEventArgs e)`. The publisher raises it in a `protected virtual void OnName(TEventArgs e)` method.

</details>

**Follow-ups:**
- What is the difference between an event and a delegate?
- Where did you use events in your project?

**Avoid saying:** "An event runs in the background." Handlers run on the same thread, one after another.

### Q2. What is the difference between an event and a delegate?

**Say this first:** An event is a delegate with access rules. With a public delegate field, outside code could call it, or set it to `null` and remove every handler. With an event, outside code can only use `+=` and `-=`. Only the owner class can raise it.

<details>
<summary>Deeper answer</summary>

```csharp
public Action<int> OnSavedField;          // a public delegate: anyone can do anything
public event Action<int> OnSavedEvent;    // an event: outside code can only += and -=

// From another class:
// service.OnSavedField = null;           // compiles: wipes all subscribers
// service.OnSavedField(5);               // compiles: fakes the notification
// service.OnSavedEvent = null;           // compile error
// service.OnSavedEvent(5);               // compile error
```

For a **field-like event**, the compiler makes a private delegate field. It also makes public `add` and `remove` methods. Your `+=` calls `add`.

Events can also be declared in interfaces. Fields cannot.

</details>

**Follow-ups:**
- What does the compiler generate for a field-like event?
- Can an interface declare an event? (yes)

**Avoid saying:** "An event is a different kind of type from a delegate." An event is a class member built on a delegate type.

### Q3. Why do event handlers take object sender and EventArgs e?

**Say this first:** It is the standard .NET event pattern. `sender` tells the handler which object raised the event, so one handler can serve many objects. `e` carries the event data. With one fixed shape, you can add new data later without breaking handlers.

<details>
<summary>Deeper answer</summary>

Example: ten buttons on a WebForms page share one `Click` handler. The handler checks `sender` to know which button was clicked.

If you need more data later, you add a property to your `EventArgs` class. Old handlers still compile. If the event used plain parameters, like `Action<int, string>`, adding a parameter would break every handler.

For an event with no data, use `EventHandler` and pass `EventArgs.Empty`.

</details>

**Follow-ups:**
- Must the args class inherit `EventArgs`? (not since .NET Framework 4.5, but it is the convention)
- Should `EventArgs` be mutable? (usually not; except things like `CancelEventArgs.Cancel`)

**Avoid saying:** "The sender is always this." It is whatever object raised the event. Check its type before you cast it.

### Q4. How do you raise an event safely?

**Say this first:** I write `MyEvent?.Invoke(this, e)` inside a `protected virtual OnMyEvent` method. The `?.` reads the delegate once and checks it for `null`. That avoids a `NullReferenceException` when nobody has subscribed.

<details>
<summary>Deeper answer</summary>

Before C# 6, the safe way was to copy to a local first:

```csharp
var handler = OrderPlaced;   // copy once
if (handler != null) handler(this, e);
```

Why copy? With `if (OrderPlaced != null) OrderPlaced(this, e);`, another thread could unsubscribe the last handler between the check and the call. Then the call throws. The copy, or `?.`, reads the field only once. Delegates cannot change after they are made, so the copy stays valid.

</details>

**Follow-ups:**
- Why `protected virtual`? (so child classes can raise or extend it)
- Is subscribing with `+=` thread-safe? (yes for field-like events; the compiler code handles it)

**Avoid saying:** "Check for null, then call the event directly." That has a race between the check and the call.

### Q5. How can events cause a memory leak?

**Say this first:** The publisher holds a reference to every subscriber through the delegate. If the publisher lives long, like a static class or a singleton, subscribers that never unsubscribe can never be freed. The fix is to unsubscribe with `-=`, usually in `Dispose`.

<details>
<summary>Deeper answer</summary>

Direction matters. A long-lived publisher keeps a short-lived subscriber alive. The opposite does not leak: a subscriber that points to a publisher does not stop the publisher from being freed.

Common real cases:

- A **static event**, like a global `ConfigChanged`, with handlers from screens or per-request objects.
- A singleton service in ASP.NET Core whose event is used by scoped services.
- WinForms or WPF windows that subscribe to an app-wide event and are closed, but not unsubscribed.

Fixes: unsubscribe in `Dispose`, avoid static events, or use a weak event pattern. WPF has `WeakEventManager` for this.

</details>

**Follow-ups:**
- How would you find such a leak? (a memory profiler, or a memory dump that shows what holds the object)
- Does a lambda handler make this worse? (it can, because you have no easy way to unsubscribe it)

**Avoid saying:** "The garbage collector cleans up event handlers by itself." It cannot, while the publisher still holds them.

### Q6. Why does unsubscribing a lambda not work?

**Say this first:** Each lambda creates a new delegate object. `-=` with a new lambda, even with the same code, does not match the one you added. So nothing is removed. Keep the handler in a variable, or use a named method.

<details>
<summary>Deeper answer</summary>

```csharp
service.OrderPlaced += (s, e) => Log(e.OrderId);
service.OrderPlaced -= (s, e) => Log(e.OrderId);   // removes nothing: a different delegate

EventHandler<OrderPlacedEventArgs> handler = (s, e) => Log(e.OrderId);
service.OrderPlaced += handler;
service.OrderPlaced -= handler;                    // works: the same delegate object
```

A named method works too. Two delegates for the same method on the same object are equal, so `-=` finds a match.

</details>

**Follow-ups:**
- Does `-=` throw if the handler was not subscribed? (no, it does nothing)

**Avoid saying:** "C# compares lambdas by their code." It compares the delegate's method and target.

### Q7. What happens if one event handler throws an exception?

**Say this first:** The exception goes back to the code that raised the event. The handlers after it do not run. If every handler must run, the publisher can loop over `GetInvocationList()` and catch errors for each one.

<details>
<summary>Deeper answer</summary>

```csharp
protected virtual void OnOrderPlaced(OrderPlacedEventArgs e)
{
    var handlers = OrderPlaced;
    if (handlers == null) return;

    foreach (EventHandler<OrderPlacedEventArgs> h in handlers.GetInvocationList())
    {
        try { h(this, e); }
        catch (Exception ex) { _logger.LogError(ex, "Handler failed"); } // keep going
    }
}
```

Whether to do this depends on the case. Sometimes a failing handler should stop the whole action. Decide on purpose.

</details>

**Follow-ups:**
- In what order do handlers run? (the order they subscribed)
- Should the publisher depend on that order? (no)

**Avoid saying:** "Each handler runs in its own try-catch automatically." It does not.

### Q8. Can an event handler be async?

**Say this first:** Yes, you can write `async void` handlers, and that is the one place `async void` is accepted. But the publisher does not wait for them. If the handler throws after an `await`, the exception is not caught by the publisher and can crash the process.

<details>
<summary>Deeper answer</summary>

`EventHandler` returns `void`, so the handler must be `async void`, not `async Task`. Always put a `try-catch` around the whole body of an `async void` handler.

If the publisher must wait for async work, an event is the wrong tool. Use an interface with a `Task` method, a list of `Func<..., Task>` delegates that you `await`, or a library like MediatR.

In WinForms and WPF, `async void` button handlers are normal. In ASP.NET Core, avoid them, because an unhandled exception there can stop the app.

</details>

**Follow-ups:**
- Why is `async void` dangerous elsewhere?
- How would you await all subscribers? (call each `Func<T, Task>` and use `Task.WhenAll`)

**Avoid saying:** "Async handlers make the event non-blocking and safe." They run without the publisher knowing when they finish or fail.

### Q9. When would you use C# events in a web API, and when not?

**Say this first:** C# events are good inside one process for small, quick reactions, like a library telling your code something changed. For work across services, or work that must not be lost, I use messages. In Azure, that is Service Bus or Event Grid.

<details>
<summary>Deeper answer</summary>

C# events have limits. They run in the same thread and the same request. They are lost if the app restarts. They do not reach other app instances behind a load balancer.

Inside one service, many teams use **domain events**. An entity records "OrderPlaced" in a list. After `SaveChanges`, a dispatcher sends each one to handlers, often with MediatR. For work that must happen even if the app crashes, they publish a message to **Azure Service Bus**. Some teams also use the **outbox pattern**: they save the message in the same database transaction, then send it.

</details>

**Follow-ups:**
- What is the outbox pattern?
- How is an Angular `@Output()` with `EventEmitter` similar? (a child component raises an event; the parent subscribes in the template)

**Avoid saying:** "C# events can notify other servers." They work only inside one process.

## Mistakes in real projects

1. **Never unsubscribing from a long-lived publisher.** Objects pile up in memory. Fix: unsubscribe in `Dispose`, or avoid static events.
2. **Unsubscribing with a new lambda.** Nothing is removed. Fix: store the handler in a variable, or use a named method.
3. **Raising with `if (E != null) E(...)` in multi-threaded code.** A rare `NullReferenceException`. Fix: use `E?.Invoke(this, e)`.
4. **`async void` handlers without `try-catch`.** One error can crash the app. Fix: catch everything inside, or use an awaitable design.
5. **Heavy work inside a handler.** The publisher waits for it, so the user waits too. Fix: keep handlers quick, or hand work to a queue.

## Compare with

| | C# event | Public delegate field | `IObservable<T>` (Rx) | Azure Service Bus message |
| --- | --- | --- | --- | --- |
| Who can raise it | Only the owner class | Anyone | The owner | Any sender with access |
| Who can clear subscribers | Only the owner | Anyone | Each subscriber disposes its own | Not applicable |
| Runs where | Same process, same thread | Same process | Same process; can switch threads | Other processes and servers |
| Survives a restart | No | No | No | Yes, messages are stored |
| Typical use | UI clicks, library notices | Simple callbacks | Streams of values over time | Work across services |

## Where I used this

- Did you handle WebForms events like `Page_Load` or `Button.Click`? What did you put in each one?
- Did you design your own event in a class or library? What data did your `EventArgs` carry?
- Did you ever find a memory leak caused by an event? How did you find and fix it?
- In a newer app, did you replace C# events with domain events, MediatR or Azure Service Bus? Why?

## Remember this

- Event = delegate + protection. Outside code can only `+=` and `-=`.
- Standard shape: `EventHandler<TEventArgs>`, `(object sender, TEventArgs e)`, raised in `protected virtual OnX`.
- Raise with `X?.Invoke(this, e)`. Handlers run in order, on the same thread.
- The publisher keeps subscribers alive. Unsubscribe, or you leak memory.
- One throwing handler stops the rest. `async void` handlers need their own `try-catch`.
