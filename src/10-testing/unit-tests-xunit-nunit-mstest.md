# Unit tests: xUnit, NUnit, MSTest

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A developer changes the GST rule in an invoice service. They test one invoice by hand in the browser. It looks fine. Next week, finance finds that invoices with a discount now have the wrong tax.

One small unit test for "discount plus GST" would have failed in a second. Unit tests let you change code without fear. Interviewers ask about them in almost every .NET round.

## The idea in plain words

Think of a quality check at a pressure cooker factory. Before the cooker is assembled, a worker tests one part alone, like the whistle or the safety valve. They use a test rig, not a real kitchen. Each check is quick, and it tells you exactly which part is bad.

A **unit test** is a small piece of code that calls one method of one class and checks the result. It runs alone, in milliseconds, without a database, network or web server.

A **test framework** gives you the attributes and asserts to write tests. In .NET, the three main ones are **xUnit**, **NUnit** and **MSTest**. A **test runner** finds and runs the tests. In Visual Studio this is Test Explorer. From the command line it is `dotnet test`.

## How it works

1. **Create a test project.** It sits next to your app project and references it. For example, `dotnet new xunit -n Billing.Tests`, then `dotnet add reference ../Billing`.
2. **Mark test methods.** You put an attribute on each test, like `[Fact]` in xUnit, `[Test]` in NUnit or `[TestMethod]` in MSTest.
3. **Write each test in three parts: Arrange, Act, Assert (AAA).** Arrange sets up the object and data. Act calls the method once. Assert checks the result.
4. **Run.** The runner loads the test project, finds the attributes, creates the test class, runs each test, and reports pass or fail.
5. **Run in CI.** In Azure DevOps, `dotnet test` or the `VSTest@2` task runs the same tests on every pull request.

The packages you need:

| Framework | Packages | Template |
| --- | --- | --- |
| xUnit | `xunit`, `xunit.runner.visualstudio`, `Microsoft.NET.Test.Sdk` | `dotnet new xunit` |
| NUnit | `NUnit`, `NUnit3TestAdapter`, `Microsoft.NET.Test.Sdk` | `dotnet new nunit` |
| MSTest | `MSTest.TestFramework`, `MSTest.TestAdapter`, `Microsoft.NET.Test.Sdk` | `dotnet new mstest` |

The **test adapter** package is the bridge that lets Visual Studio and `dotnet test` find tests of that framework.

### The same ideas in each framework

| What you want | xUnit | NUnit | MSTest |
| --- | --- | --- | --- |
| Mark the class | nothing needed | `[TestFixture]` (optional) | `[TestClass]` (required) |
| One test | `[Fact]` | `[Test]` | `[TestMethod]` |
| Same test, many inputs | `[Theory]` + `[InlineData]` | `[TestCase]` | `[TestMethod]` + `[DataRow]` |
| Inputs from a method | `[MemberData]` | `[TestCaseSource]` | `[DynamicData]` |
| Run before each test | constructor | `[SetUp]` | `[TestInitialize]` |
| Run after each test | `Dispose()` | `[TearDown]` | `[TestCleanup]` |
| Run once per class | `IClassFixture<T>` | `[OneTimeSetUp]`, `[OneTimeTearDown]` | `[ClassInitialize]`, `[ClassCleanup]` (static) |
| Skip a test | `[Fact(Skip = "reason")]` | `[Ignore("reason")]` | `[Ignore]` |
| Group tests | `[Trait("Category", "Slow")]` | `[Category("Slow")]` | `[TestCategory("Slow")]` |
| Check equal | `Assert.Equal(expected, actual)` | `Assert.That(actual, Is.EqualTo(expected))` | `Assert.AreEqual(expected, actual)` |
| Print to test output | `ITestOutputHelper` | `TestContext.WriteLine` | `TestContext.WriteLine` |

### The biggest difference: one object per test, or one per class

- **xUnit** creates a **new instance of the test class for every test**. So fields are fresh each time, and tests cannot leak state into each other.
- **NUnit** by default creates **one instance for the whole class**. Fields keep their values between tests, so you reset them in `[SetUp]`. NUnit 3.13 and later can change this with `[FixtureLifeCycle(LifeCycle.InstancePerTestCase)]`.
- **MSTest** creates a new instance for each test, like xUnit.

### Running in parallel

- **xUnit** runs test classes in parallel by default. Tests inside one class run one after another.
- **NUnit** runs tests one after another unless you add `[Parallelizable]`.
- **MSTest** runs one after another unless you add `[assembly: Parallelize]`.

## Code you would write at work

The class under test. It works on .NET Framework 4.6.1 and on modern .NET:

```csharp
public class InvoiceCalculator
{
    public decimal Total(decimal amount, decimal discountPercent)
    {
        if (amount < 0) throw new ArgumentOutOfRangeException(nameof(amount));
        var afterDiscount = amount - (amount * discountPercent / 100);
        return Math.Round(afterDiscount * 1.18m, 2);   // 18% GST after the discount
    }
}
```

**xUnit.** `[Theory]` runs the same test once per data row. C# attributes cannot hold `decimal` values, so this example gives the rows with `TheoryData`:

```csharp
public class InvoiceCalculatorTests
{
    private readonly InvoiceCalculator _calculator = new InvoiceCalculator(); // fresh for every test

    public static TheoryData<decimal, decimal, decimal> Cases => new TheoryData<decimal, decimal, decimal>
    {
        { 1000m, 0m, 1180m },
        { 1000m, 10m, 1062m },   // 900 after discount, then GST
    };

    [Theory]
    [MemberData(nameof(Cases))]
    public void Total_AddsGstAfterDiscount(decimal amount, decimal discount, decimal expected)
    {
        var total = _calculator.Total(amount, discount);

        Assert.Equal(expected, total);
    }

    [Fact]
    public void Total_Throws_WhenAmountIsNegative()
    {
        Assert.Throws<ArgumentOutOfRangeException>(() => _calculator.Total(-1, 0));
    }
}
```

**NUnit.** Same tests, constraint-style asserts. NUnit converts the `int` values in `[TestCase]` to `decimal` for you:

```csharp
[TestFixture]
public class InvoiceCalculatorTests
{
    private InvoiceCalculator _calculator;

    [SetUp]                                   // one object for the class, so reset before each test
    public void SetUp() => _calculator = new InvoiceCalculator();

    [TestCase(1000, 0, 1180)]
    [TestCase(1000, 10, 1062)]
    public void Total_AddsGstAfterDiscount(decimal amount, decimal discount, decimal expected)
    {
        Assert.That(_calculator.Total(amount, discount), Is.EqualTo(expected));
    }

    [Test]
    public void Total_Throws_WhenAmountIsNegative()
    {
        Assert.Throws<ArgumentOutOfRangeException>(() => _calculator.Total(-1, 0));
    }
}
```

**MSTest.** Common in older Visual Studio projects:

```csharp
[TestClass]
public class InvoiceCalculatorTests
{
    [TestMethod]                              // very old code uses [DataTestMethod] here
    [DataRow(1000.0, 0.0, 1180.0)]            // attribute arguments cannot be decimal, so use double
    [DataRow(1000.0, 10.0, 1062.0)]
    public void Total_AddsGstAfterDiscount(double amount, double discount, double expected)
    {
        var total = new InvoiceCalculator().Total((decimal)amount, (decimal)discount);
        Assert.AreEqual((decimal)expected, total);
    }
}
```

Here the rows hold `double` values, and the test casts them to `decimal`. This keeps the example safe on every MSTest version.

**Async test** (any framework). Return `Task`, never `async void`:

```csharp
[Fact]
public async Task GetInvoice_ReturnsNull_WhenNotFound()
{
    var service = new InvoiceService(new FakeInvoiceRepository()); // a hand-written fake

    var invoice = await service.GetAsync(999);

    Assert.Null(invoice);
}
```

**Shared expensive setup in xUnit.** The fixture is created once and shared by all tests in the class:

```csharp
public class TaxRatesFixture : IDisposable
{
    public TaxRateTable Rates { get; } = TaxRateTable.LoadFromFile("rates.json"); // slow, so load once
    public void Dispose() { /* release files or connections */ }
}

public class TaxTests : IClassFixture<TaxRatesFixture>
{
    private readonly TaxRatesFixture _fixture;
    public TaxTests(TaxRatesFixture fixture) => _fixture = fixture; // xUnit passes the shared fixture

    [Fact]
    public void Rate_ForFood_IsFivePercent() => Assert.Equal(5m, _fixture.Rates.For("Food"));
}
```

**Run in Azure DevOps** and publish results:

```yaml
- task: DotNetCoreCLI@2
  inputs:
    command: test
    projects: '**/*.Tests.csproj'
    arguments: '--configuration Release --filter "Category!=Integration"'
  # The task publishes test results to the pipeline run by default.
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x (old-style .csproj) | MSTest v1 came inside Visual Studio. MSTest v2, NUnit 3 and xUnit 2 come from NuGet. Tests run in Test Explorer, and in Azure DevOps with the `VSTest@2` task on a Windows agent. | "On our 4.6.1 project we used NUnit 3 from NuGet and ran it with the VSTest task in Azure DevOps." |
| .NET Framework 4.6.1 with newer packages | Newer versions of test frameworks and adapters often drop old .NET Framework targets. You may need to pin an older version. | "Before upgrading test packages, I check the supported frameworks on NuGet." |
| .NET Core 1.0 and later | `dotnet new xunit`, `nunit` and `mstest` templates. `dotnet test` runs tests from the command line. xUnit is used in the ASP.NET Core repos and is very common in new projects. | "In .NET Core projects we used xUnit and ran `dotnet test` in the pipeline." |
| NUnit 4 (2023) | Classic asserts like `Assert.AreEqual` moved to `ClassicAssert` in the `NUnit.Framework.Legacy` namespace. `Assert.That` is the main style. Support for old .NET Framework versions was dropped. | "In NUnit 4 we use `Assert.That`. Old `Assert.AreEqual` code needs `ClassicAssert`." |
| MSTest v3 and later | `[TestMethod]` with `[DataRow]` is enough. New Roslyn analyzers warn about common mistakes. | "MSTest is modern again. It is a fair choice, not only for old projects." |
| MSTest 4 | `Assert.ThrowsException` and `[ExpectedException]` were removed. `[DataTestMethod]` is obsolete. | "In MSTest 4 we use `Assert.ThrowsExactly` and `[TestMethod]`." |
| xUnit v3 | New major version, package `xunit.v3`. Test projects build as executables. `IAsyncLifetime` returns `ValueTask`. It has `TestContext.Current`, for example to get a cancellation token. | "xUnit v3 is the newer version. The ideas are the same. Some setup and async types changed." |
| Assertion libraries | FluentAssertions 8 and later needs a paid licence for commercial use. Many teams stay on version 7 or move to Shouldly. | "We use built-in asserts, or Shouldly. I check the licence before adding FluentAssertions 8." |

## Interview questions

### Q1. What is a unit test, and what makes it good?

**Say this first:** A unit test checks one small piece of code, usually one method, alone and fast. A good test checks one behaviour, has a clear name, and gives the same result every time. It follows Arrange, Act, Assert.

<details>
<summary>Deeper answer</summary>

A good unit test is **FIRST**: Fast, Independent, Repeatable, Self-validating and Timely. It does not touch the real database, file system, network or clock. Those make a test slow and non-repeatable.

Name tests so a failure reads like a bug report. A common pattern is `Method_Scenario_ExpectedResult`, for example `Total_Throws_WhenAmountIsNegative`.

</details>

**Follow-ups:**
- What do you do with a dependency like a repository? (fake it, see the mocking page)
- Should you test private methods?

**Avoid saying:** "A unit test is any test written in xUnit." A test that calls a real database is an integration test, in any framework.

### Q2. What is the difference between xUnit, NUnit and MSTest?

**Say this first:** All three do the same job. The main differences are attribute names and lifecycle. xUnit creates a new test class object for every test and uses the constructor for setup. NUnit and MSTest use setup attributes, and NUnit shares one object per class by default.

<details>
<summary>Deeper answer</summary>

- **xUnit:** `[Fact]` and `[Theory]`. No `[SetUp]`; use the constructor and `IDisposable`. Share expensive setup with `IClassFixture<T>` or `ICollectionFixture<T>`. Runs classes in parallel by default. It was written by an original author of NUnit, and it is used in the .NET and ASP.NET Core repos.
- **NUnit:** `[Test]`, `[TestCase]`, `[SetUp]`, `[OneTimeSetUp]`. Rich constraint asserts like `Assert.That(list, Has.Count.EqualTo(3))`. Very common in older enterprise projects.
- **MSTest:** `[TestClass]`, `[TestMethod]`, `[DataRow]`. Built by Microsoft. Common in projects made from old Visual Studio templates.

I would pick the one the team already uses. For a new project I would pick xUnit, because it is the most common in modern .NET.

</details>

**Follow-ups:**
- Which one did you use, and why?
- How do you run only some tests? (`dotnet test --filter`)

**Avoid saying:** "xUnit is better because it is faster." Speed differences are small. The design and lifecycle are the real differences.

### Q3. What is the difference between Fact and Theory in xUnit?

**Say this first:** `[Fact]` is a test with no inputs that must always be true. `[Theory]` is a test that takes parameters and runs once for each data row. You give the rows with `[InlineData]`, `[MemberData]` or `[ClassData]`.

<details>
<summary>Deeper answer</summary>

Use `[InlineData]` for simple constant values, like strings, numbers and booleans:

```csharp
[Theory]
[InlineData("560001", true)]     // Bengaluru PIN code
[InlineData("56000", false)]     // too short
[InlineData("", false)]
public void IsValidPinCode_ChecksSixDigits(string pin, bool expected) =>
    Assert.Equal(expected, PinCode.IsValid(pin));
```

Use `[MemberData]` when the data is objects, decimals or is built in code. `TheoryData<T1, T2>` gives typed rows:

```csharp
public static TheoryData<Order, bool> Orders => new TheoryData<Order, bool>
{
    { new Order { Amount = 500m }, false },
    { new Order { Amount = 5000m }, true },
};

[Theory]
[MemberData(nameof(Orders))]
public void NeedsApproval_ForLargeOrders(Order order, bool expected) =>
    Assert.Equal(expected, order.NeedsApproval());
```

Each row shows as its own test in Test Explorer. So you see exactly which input failed.

</details>

**Follow-ups:**
- What are the NUnit and MSTest versions of Theory?
- What is `[ClassData]`? (rows come from a class that implements `IEnumerable<object[]>`)

**Avoid saying:** "Theory is for tests that might fail." It means data-driven, not unsure.

### Q4. How do you do setup and teardown in xUnit?

**Say this first:** Put per-test setup in the constructor and per-test cleanup in `Dispose`. xUnit creates a new class object for every test, so each test gets fresh setup. For expensive setup shared by many tests, use `IClassFixture<T>` or a collection fixture.

<details>
<summary>Deeper answer</summary>

- **Constructor and `IDisposable`:** before and after each test.
- **`IClassFixture<T>`:** one `T` for all tests in one class. Good for a loaded file or a test server.
- **`ICollectionFixture<T>` with `[CollectionDefinition]` and `[Collection]`:** one `T` shared by several classes. Tests in one collection do not run in parallel.
- **`IAsyncLifetime`:** async setup and cleanup, for example starting a Docker container. It has `InitializeAsync` and `DisposeAsync`.

</details>

**Follow-ups:**
- Why does xUnit not have `[SetUp]`?
- How do you stop two test classes that share a database from running in parallel?

**Avoid saying:** "Use a static field to share data between tests." Static state makes tests depend on each other.

### Q5. How do you test that a method throws an exception?

**Say this first:** Use the framework's throws assert. In xUnit and NUnit it is `Assert.Throws<T>`. For async code in xUnit, use `await Assert.ThrowsAsync<T>`. In MSTest 3.8 and later it is `Assert.ThrowsExactly<T>`. Older MSTest code uses `Assert.ThrowsException<T>` or the `[ExpectedException]` attribute.

<details>
<summary>Deeper answer</summary>

`Assert.Throws<T>` returns the exception, so you can check its message or parameter name:

```csharp
var ex = Assert.Throws<ArgumentOutOfRangeException>(() => _calculator.Total(-1, 0));
Assert.Equal("amount", ex.ParamName);
```

`Assert.Throws<T>` needs the **exact** type. In xUnit, `Assert.ThrowsAny<T>` also accepts derived types. In NUnit, `Assert.Catch<T>` does the same.

Avoid `[ExpectedException]`. It passes if **any** line in the test throws, even the Arrange part. MSTest 4 removed it, together with `Assert.ThrowsException<T>`. Use `Assert.ThrowsExactly<T>` for the exact type and `Assert.Throws<T>` to also accept derived types.

</details>

**Follow-ups:**
- What is wrong with try/catch in a test with `Assert.Fail` in the try?
- How do you test an async method that should throw?

**Avoid saying:** "I wrap the call in try/catch and do nothing in catch." That test passes even when nothing throws.

### Q6. How do you test code that uses DateTime.Now or random numbers?

**Say this first:** I do not call `DateTime.Now` inside the logic. I inject a clock instead. In .NET 8 and later I inject `TimeProvider` and use `FakeTimeProvider` in tests. On .NET Framework I write a small `IClock` interface.

<details>
<summary>Deeper answer</summary>

```csharp
// .NET Framework or any version
public interface IClock { DateTime UtcNow { get; } }

public class OfferService
{
    private readonly IClock _clock;
    public OfferService(IClock clock) => _clock = clock;
    public bool IsDiwaliSaleOn() => _clock.UtcNow.Month == 11; // simplified rule
}

// In the test, a fake clock returns a fixed date
class FixedClock : IClock { public DateTime UtcNow { get; set; } }
```

`FakeTimeProvider` is in the `Microsoft.Extensions.TimeProvider.Testing` package. It lets you set the time and move it forward. Random numbers work the same way: inject the source of randomness, or pass a seed.

</details>

**Follow-ups:**
- What about static methods you cannot change? (wrap them, or use Microsoft Fakes shims on old code)
- How do you test code that reads `ConfigurationManager.AppSettings`?

**Avoid saying:** "I make the test wait until the right time." Tests must not depend on the real clock.

### Q7. Should you test private methods?

**Say this first:** No. I test private methods through the public methods that call them. If a private method is big enough to need its own tests, it usually belongs in its own class.

<details>
<summary>Deeper answer</summary>

Tests should check behaviour, not internal steps. If tests call private methods by reflection, every refactor breaks them. For `internal` classes, you can let the test project see them with `[assembly: InternalsVisibleTo("Billing.Tests")]`. In SDK-style projects you can also add `<InternalsVisibleTo Include="Billing.Tests" />` in the `.csproj`.

</details>

**Follow-ups:**
- What is the difference between testing behaviour and testing implementation?
- When is `InternalsVisibleTo` fine to use?

**Avoid saying:** "I make the method public so I can test it." It changes your design only for tests.

### Q8. Why should a test not be async void?

**Say this first:** An `async void` method gives the caller no `Task` to wait for. The runner may finish the test before the code runs, and exceptions can be lost. Always write `async Task`. NUnit refuses `async void` tests.

<details>
<summary>Deeper answer</summary>

The same rule applies to app code. `async void` is only for event handlers. In tests, also avoid `.Result` and `.Wait()`. They can deadlock in old frameworks that have a synchronization context, and they hide the real exception inside an `AggregateException`.

</details>

**Follow-ups:**
- Where is `async void` acceptable?
- What is `ConfigureAwait(false)`, and does it matter in tests?

**Avoid saying:** "async void is fine because the test passes." It can pass while the real code failed.

## Mistakes in real projects

1. **Tests that depend on run order.** Test B passes only after test A creates data. Fix: each test sets up its own data.
2. **Shared mutable fields in NUnit.** One object serves the whole class, so a list keeps items from the last test. Fix: create objects in `[SetUp]`, or use `InstancePerTestCase`.
3. **Many unrelated asserts in one test.** When it fails, you do not know which rule broke. Fix: one behaviour per test. Use `[Theory]` for many inputs.
4. **Real clock, file system or database in "unit" tests.** Tests are slow and fail on the build agent. Fix: inject an interface and use a fake.
5. **Tests with no assert.** They only raise coverage. Fix: every test checks a result or a call.

## Compare with

| | xUnit | NUnit | MSTest |
| --- | --- | --- | --- |
| Class object | new one per test | one per class by default | new one per test |
| Setup style | constructor, fixtures | `[SetUp]`, `[OneTimeSetUp]` | `[TestInitialize]`, `[ClassInitialize]` |
| Data tests | `[Theory]` | `[TestCase]` | `[DataRow]` |
| Parallel by default | yes, between classes | no | no |
| Typical home | modern .NET, open source | enterprise, older projects | Visual Studio templates, Microsoft shops |

## Where I used this

- Which test framework did your .NET Framework 4.6.1 project use? Who chose it?
- Name one bug a unit test caught before it reached QA.
- How did you run tests in Azure DevOps, and did failing tests block the pull request?
- Did you ever fix a test that failed only on the build agent? What was the cause?

## Remember this

- AAA: Arrange, Act, Assert. One behaviour per test.
- xUnit: `[Fact]`, `[Theory]`, constructor for setup, new object per test.
- NUnit: `[Test]`, `[TestCase]`, `[SetUp]`, one object per class by default.
- MSTest: `[TestClass]`, `[TestMethod]`, `[DataRow]`, `[TestInitialize]`.
- Never `async void` tests. Inject the clock instead of `DateTime.Now`.
