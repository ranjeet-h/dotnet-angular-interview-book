# Mocking: Moq and NSubstitute

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

`OrderService.ConfirmAsync` loads an order from SQL Server, then sends an email to the customer. You want a unit test for it. But the test should not need a database. It must never send a real email to a real customer.

You also want to test the failure path: "what if the database times out?" You cannot make a real SQL Server time out on demand. A **mock** solves all three problems. It stands in for the real dependency, and you decide how it behaves.

## The idea in plain words

Think of training for new bank cashiers. The trainer does not use real customers. An actor plays the customer. The actor follows a script, such as asking to withdraw ₹5,000. The trainer also writes down what the cashier did. Did the cashier check the ID? Did they check it once?

- The actor following a script is a **stub**. It returns the answers you set up.
- The trainer's notes are **verification**. They check which calls were made.
- An object that does both is a **mock**.

A **mock** is a fake object that implements the same interface as the real dependency. You tell it what to return, and later you check how it was called. **Moq** and **NSubstitute** are libraries that create these fakes for you at runtime, so you do not write fake classes by hand.

## How it works

1. **Your class depends on an interface.** For example, `OrderService` asks for `IOrderRepository` and `IEmailSender` in its constructor. This is dependency injection.
2. **The library creates a class at runtime.** Both Moq and NSubstitute use Castle DynamicProxy. It builds a new type in memory that implements your interface, or subclasses your class.
3. **You set up answers.** "When `GetAsync(42)` is called, return this order."
4. **You pass the fake to the class under test** and call the method.
5. **You check the result, or the calls.** "Was `SendAsync` called once, with this email address?"

Because the library builds a new type at runtime, it can only replace members it can override:

| Can be mocked | Cannot be mocked (with Moq or NSubstitute) |
| --- | --- |
| Interfaces | Static methods, like `DateTime.Now` or `File.ReadAllText` |
| Abstract classes | Sealed classes |
| `virtual` and `abstract` members of a class | Non-virtual members of a class |
| Delegates | Extension methods, like `ILogger.LogError` |

### The family of test doubles

A **test double** is any object that stands in for a real one in a test. Gerard Meszaros named five kinds in his book *xUnit Test Patterns*:

| Kind | What it does | Example |
| --- | --- | --- |
| Dummy | Only fills a parameter. It is never used. | `null` or an empty logger |
| Stub | Returns fixed answers. | A repository that always returns one order |
| Spy | Records calls so you can check them later. | An email sender that keeps a list of sent emails |
| Mock | Has expected calls set up, and you verify them. | `email.Verify(..., Times.Once)` |
| Fake | A small working version. | An in-memory repository using a `List<T>` |

In daily talk, people call all of these "mocks". In an interview, show that you know the difference.

## Code you would write at work

The class under test (any .NET version):

```csharp
public class OrderService
{
    private readonly IOrderRepository _orders;
    private readonly IEmailSender _email;

    public OrderService(IOrderRepository orders, IEmailSender email)
    {
        _orders = orders;
        _email = email;
    }

    public async Task<bool> ConfirmAsync(int orderId)
    {
        var order = await _orders.GetAsync(orderId);
        if (order == null) return false;                   // unknown order: send nothing

        await _email.SendAsync(order.CustomerEmail, $"Order {order.Id} confirmed");
        return true;
    }
}
```

**Moq** (version 4). Set up a return value, then verify a call:

```csharp
[Fact]
public async Task ConfirmAsync_SendsOneEmail_WhenOrderExists()
{
    var orders = new Mock<IOrderRepository>();
    orders.Setup(o => o.GetAsync(42))
          .ReturnsAsync(new Order { Id = 42, CustomerEmail = "asha@example.com" });
    var email = new Mock<IEmailSender>();
    var service = new OrderService(orders.Object, email.Object);   // .Object is the fake itself

    var result = await service.ConfirmAsync(42);

    Assert.True(result);
    email.Verify(e => e.SendAsync("asha@example.com", It.Is<string>(s => s.Contains("42"))),
                 Times.Once);                                      // exactly one email, to the right person
}
```

**NSubstitute.** The same test. There is no `.Object` and no lambda in setup:

```csharp
[Fact]
public async Task ConfirmAsync_SendsNoEmail_WhenOrderIsMissing()
{
    var orders = Substitute.For<IOrderRepository>();
    orders.GetAsync(Arg.Any<int>()).Returns(Task.FromResult<Order>(null)); // no such order
    var email = Substitute.For<IEmailSender>();
    var service = new OrderService(orders, email);                 // the substitute is the fake

    var result = await service.ConfirmAsync(7);

    Assert.False(result);
    await email.DidNotReceive().SendAsync(Arg.Any<string>(), Arg.Any<string>());
}
```

**Test the failure path.** Make the fake throw, like a database timeout:

```csharp
// Moq
orders.Setup(o => o.GetAsync(It.IsAny<int>())).ThrowsAsync(new TimeoutException());

// NSubstitute: Task.FromException works on .NET Framework 4.6 and later
orders.GetAsync(Arg.Any<int>()).Returns(Task.FromException<Order>(new TimeoutException()));
```

**Capture what was passed in**, then assert on it:

```csharp
// Moq: Callback runs when the method is called
Order saved = null;
orders.Setup(o => o.SaveAsync(It.IsAny<Order>()))
      .Callback<Order>(o => saved = o)
      .Returns(Task.CompletedTask);

// ... act ...
Assert.Equal(OrderStatus.Confirmed, saved.Status);
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 3.5 to 4.x | Moq 4, NSubstitute and FakeItEasy are common. Rhino Mocks was popular earlier but is no longer maintained. **Microsoft Fakes** (Visual Studio Enterprise) adds **shims**, which can replace static and non-virtual methods like `DateTime.Now`. | "On our old code we used Moq. For a few static calls we wrapped them in interfaces instead of using shims." |
| .NET Framework 4.6.1 and new package versions | New versions of Moq and NSubstitute may drop old Framework targets. | "I check the supported frameworks on NuGet before upgrading the mocking library." |
| Moq 4.20 (August 2023) | Version 4.20.0 included a tool called SponsorLink. It read the developer's git email address and sent a hashed form of it. After complaints, version 4.20.2 removed it. Some companies moved to NSubstitute. | "We pinned a safe Moq version. Some teams switched to NSubstitute after the SponsorLink issue." |
| .NET 8 and later | New built-in test helpers reduce mocking. `FakeLogger` (package `Microsoft.Extensions.Diagnostics.Testing`) records log entries. `FakeTimeProvider` (package `Microsoft.Extensions.TimeProvider.Testing`) controls time. | "For logs and time, I use the fake classes from Microsoft instead of mocking." |
| Mocking ideas in general | Stable for many years. The syntax above works in current Moq 4 and NSubstitute 5. | "The concepts have not changed. Only the tool choice has." |

## Interview questions

### Q1. What is the difference between a mock, a stub and a fake?

**Say this first:** A stub returns fixed answers so the code under test can run. A mock also checks how it was called, for example "send was called once". A fake is a small working version, like an in-memory repository.

<details>
<summary>Deeper answer</summary>

A simple way to tell them apart: **stubs help you check state, mocks help you check behaviour.**

- With a stub, you assert on the **result**: "the method returned false".
- With a mock, you assert on the **call**: "the email sender was called once with this address".

In Moq, the same `Mock<T>` can act as both. `Setup(...).Returns(...)` makes it a stub. `Verify(...)` makes it a mock. A **spy** records calls for later checks. A **dummy** only fills a parameter.

</details>

**Follow-ups:**
- When would you write a fake by hand instead of using Moq?
- What is state-based versus interaction-based testing?

**Avoid saying:** "They are all the same thing." In daily talk yes, but the interviewer wants to see you know the difference.

### Q2. How does Moq work, and what can it not mock?

**Say this first:** Moq uses Castle DynamicProxy to build a class at runtime that implements your interface or overrides virtual members. So it can mock interfaces, abstract classes and virtual members. It cannot mock static methods, sealed classes, non-virtual members or extension methods.

<details>
<summary>Deeper answer</summary>

If you set up a non-virtual method, Moq throws an error that says non-overridable members cannot be used in setup. NSubstitute is more dangerous here. The real method may run quietly, and your test passes for the wrong reason. The **NSubstitute.Analyzers** package warns about this at compile time.

For statics, wrap them. `DateTime.Now` becomes an `IClock` or, in .NET 8 and later, `TimeProvider`. `File.ReadAllText` becomes an `IFileReader`. For legacy code you cannot change, Microsoft Fakes shims can replace statics, but they need Visual Studio Enterprise.

</details>

**Follow-ups:**
- How would you test a class that calls a static helper?
- Why should classes depend on interfaces?

**Avoid saying:** "Moq can mock anything." It cannot mock statics or non-virtual members.

### Q3. What is the difference between Moq and NSubstitute?

**Say this first:** Both do the same job. Moq wraps the fake in a `Mock<T>`: you call `Setup` and `Verify`, and pass `.Object`. NSubstitute gives you the fake directly: you call the method and add `.Returns`, and check with `Received()`. NSubstitute reads shorter. Moq has a strict mode.

<details>
<summary>Deeper answer</summary>

| Task | Moq | NSubstitute |
| --- | --- | --- |
| Create | `var m = new Mock<IRepo>();` then `m.Object` | `var s = Substitute.For<IRepo>();` |
| Return a value | `m.Setup(x => x.Get(1)).Returns(order)` | `s.Get(1).Returns(order)` |
| Any argument | `It.IsAny<int>()` | `Arg.Any<int>()` |
| Argument rule | `It.Is<int>(i => i > 0)` | `Arg.Is<int>(i => i > 0)` |
| Check a call | `m.Verify(x => x.Send(...), Times.Once)` | `s.Received(1).Send(...)` |
| Check no call | `Times.Never` | `s.DidNotReceive().Send(...)` |
| Throw | `.Throws(ex)` | `.Throws(ex)` from `NSubstitute.ExceptionExtensions` |
| Capture argument | `.Callback<T>(...)` | `Arg.Do<T>(...)` or `When(...).Do(...)` |
| Strict mode | `new Mock<T>(MockBehavior.Strict)` | not available |

I would follow the team's choice. On a new project I am happy with either.

</details>

**Follow-ups:**
- What is FakeItEasy?
- Have you heard about the Moq SponsorLink issue?

**Avoid saying:** "NSubstitute is a wrapper over Moq." They are separate libraries.

### Q4. What is the difference between loose and strict mocks?

**Say this first:** A **loose** mock returns default values for any call you did not set up, like null, zero or an empty list. A **strict** mock throws an error for any call you did not set up. Moq is loose by default. NSubstitute is always loose.

<details>
<summary>Deeper answer</summary>

```csharp
var strict = new Mock<IOrderRepository>(MockBehavior.Strict);
// Any call without a Setup now throws a MockException.
```

Strict mocks catch surprise calls, but they make tests fragile. A small refactor that adds a harmless call breaks many tests. Most teams use loose mocks and verify only the calls that matter. Moq also has `VerifyNoOtherCalls()` if you want to check that nothing else was called.

</details>

**Follow-ups:**
- When would you use a strict mock?
- What does a loose mock return for a method that returns `Task<T>`?

**Avoid saying:** "Strict is always better because it is safer." It ties tests to implementation details.

### Q5. How do you mock HttpClient?

**Say this first:** You do not mock `HttpClient` itself, because its methods are not virtual. You fake the `HttpMessageHandler` it uses. Either write a small handler class, or mock `SendAsync` with Moq's `Protected()` setup. Then pass `new HttpClient(handler)` to your class.

<details>
<summary>Deeper answer</summary>

A hand-written handler is clear and works on every version:

```csharp
public class StubHandler : HttpMessageHandler
{
    private readonly HttpResponseMessage _response;
    public StubHandler(HttpResponseMessage response) => _response = response;

    protected override Task<HttpResponseMessage> SendAsync(
        HttpRequestMessage request, CancellationToken cancellationToken) =>
        Task.FromResult(_response);                         // every call gets this response
}

var client = new HttpClient(new StubHandler(new HttpResponseMessage(HttpStatusCode.OK)
{
    Content = new StringContent("{\"rate\":83.2}")
})) { BaseAddress = new Uri("https://rates.example.com/") };
```

With Moq, `SendAsync` is protected, so you need `using Moq.Protected;`:

```csharp
var handler = new Mock<HttpMessageHandler>();
handler.Protected()
       .Setup<Task<HttpResponseMessage>>("SendAsync",
           ItExpr.IsAny<HttpRequestMessage>(), ItExpr.IsAny<CancellationToken>())
       .ReturnsAsync(new HttpResponseMessage(HttpStatusCode.InternalServerError));
```

For a real HTTP check of the whole API, use an integration test instead.

</details>

**Follow-ups:**
- How do you test Polly retry logic?
- What is `IHttpClientFactory`, and does it make testing easier?

**Avoid saying:** "I call the real API in the unit test." It is slow, flaky and may cost money.

### Q6. Should you mock DbContext?

**Say this first:** Usually no. Mocking `DbContext` and `DbSet` is hard, and a LINQ query that works on a mocked list may fail on real SQL Server. I mock a repository interface in unit tests, and I test real EF Core queries in integration tests against SQL Server.

<details>
<summary>Deeper answer</summary>

In EF6 on .NET Framework, `DbSet` members are virtual, so you can mock them. You set up `IQueryable` members to return a `List<T>.AsQueryable()`. Async queries also need a fake `IDbAsyncQueryProvider`. This is a lot of code, and it still runs LINQ to Objects, not SQL.

The EF Core docs also advise against mocking `DbContext`. The EF Core in-memory provider is not a real database. It has no SQL translation, no constraints and no real transactions. Better options:

- Hide queries behind a repository interface and mock that.
- Test the repository with a real SQL Server in Docker, using Testcontainers.

</details>

**Follow-ups:**
- What bugs does a mocked `DbSet` miss?
- What is SQLite in-memory mode, and is it a good replacement?

**Avoid saying:** "The in-memory provider is the same as SQL Server." It behaves differently in many ways.

### Q7. How do you check that something was logged?

**Say this first:** `LogError` and `LogInformation` are extension methods, so Moq cannot verify them directly. On .NET 8 and later I use `FakeLogger`, which records every entry. On older code I verify the underlying `Log` method with Moq.

<details>
<summary>Deeper answer</summary>

With `FakeLogger` (package `Microsoft.Extensions.Diagnostics.Testing`):

```csharp
var logger = new FakeLogger<OrderService>();
// ... pass logger to the service and act ...
Assert.Equal(LogLevel.Error, logger.LatestRecord.Level);
```

With Moq 4.13 and later, verify the real `ILogger.Log` method:

```csharp
logger.Verify(l => l.Log(
    LogLevel.Error,
    It.IsAny<EventId>(),
    It.IsAny<It.IsAnyType>(),                         // the message state, any type
    It.IsAny<Exception>(),
    It.IsAny<Func<It.IsAnyType, Exception, string>>()),
    Times.Once);
```

Only check logs that matter to the business, like an audit entry. Do not test every log line.

</details>

**Follow-ups:**
- Why can Moq not verify extension methods?
- Should a unit test fail because a log message text changed?

**Avoid saying:** "I verify `LogError` directly." Moq throws an error, because it is an extension method.

### Q8. What is over-mocking, and why is it a problem?

**Say this first:** Over-mocking is when a test mocks so much that it only checks your setup, not real behaviour. Tests break on every refactor, yet real bugs still pass. I mock only things outside my code, like databases, email, HTTP and time.

<details>
<summary>Deeper answer</summary>

Signs of over-mocking:

- The test has ten `Setup` lines and one tiny act line.
- You mock simple value classes or your own small helpers.
- The test verifies every call in order, so any change breaks it.

A good rule: **do not mock types you do not own** without a wrapper, and do not mock plain data objects. Use real objects where they are fast and simple. Cover the wiring with integration tests.

</details>

**Follow-ups:**
- Would you mock a mapper, like AutoMapper?
- How many mocks are too many in one test?

**Avoid saying:** "Every dependency must be mocked in a unit test." Simple, fast collaborators can be real.

## Mistakes in real projects

1. **Setting up a non-virtual method.** Moq throws, or NSubstitute runs the real code. Fix: depend on an interface, or make the member virtual.
2. **Verifying calls that do not matter.** Tests break on every refactor. Fix: verify only calls with a business effect, like "email sent" or "payment charged".
3. **Mocking `DbContext` and trusting it.** LINQ runs on a list, not SQL. Fix: test queries against real SQL Server in an integration test.
4. **Forgetting `.Object` in Moq.** Passing the `Mock<T>` instead of the fake causes a compile error. Fix: pass `mock.Object`.
5. **A null `Task` from an async fake.** If a setup returns a null `Task`, the `await` throws `NullReferenceException`. Fix: use `ReturnsAsync(...)` in Moq or `Task.FromResult(...)` in NSubstitute.

## Compare with

| | Mocking library (Moq, NSubstitute) | Hand-written fake | Real dependency in an integration test |
| --- | --- | --- | --- |
| Setup effort | small, per test | one class, reused | larger, once per suite |
| Checks real SQL or HTTP | no | no | yes |
| Speed | very fast | very fast | slower |
| Breaks on refactor | sometimes | rarely | rarely |
| Best for | unit tests of services | repeated simple fakes, like a clock | repositories, APIs, wiring |

## Where I used this

- Which mocking library did your team use? Did you ever switch, and why?
- Name a failure path you tested with a mock, like a timeout or a payment decline.
- Did you ever find a bug that passed with mocks but failed against real SQL Server?
- How did you test a class that called a third-party API?

## Remember this

- Stub returns answers. Mock checks calls. Fake is a small working version.
- Moq: `Setup`, `Returns`, `Verify`, pass `.Object`. NSubstitute: `.Returns`, `Received()`.
- Only interfaces, abstract and virtual members can be mocked.
- Fake `HttpMessageHandler`, not `HttpClient`. Do not mock `DbContext`.
- .NET 8 and later: `FakeLogger` and `FakeTimeProvider` replace many mocks.
