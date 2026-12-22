# Test-driven development in practice

> Type: A · Level: Mid · Asked in: backend, frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A developer writes a refund calculation. It is 200 lines long. The tests are planned "for later". Later comes, and the class is hard to test. It reads the clock and calls the database in the middle of the maths.

So the tests are skipped. A month later, a customer gets a full refund for a ticket cancelled one hour before travel. Nobody knows which rule is wrong.

Test-driven development changes the order. You write one small test first. Then you write the code that makes it pass. The code is testable from the first minute.

## The idea in plain words

Think of a tailor who stitches a blouse. Before cutting the cloth, the tailor writes down the measurements. After each step, they check the piece against those numbers. They do not stitch everything and hope that it fits.

- The measurements are the **tests**.
- The stitching is the **code**.
- Checking after every step is **running the tests**.
- Neatening the seams without changing the size is **refactoring**.

**Test-driven development (TDD)** means you write a failing test, write just enough code to pass it, and then clean up the code. You repeat this in small steps.

**Refactoring** means changing the shape of the code without changing what it does.

## How it works

The cycle is called **red, green, refactor**.

1. **List.** Write a short list of the cases you need. For example: "early cancel", "late cancel", "very late cancel".
2. **Red.** Pick one case. Write a test for it. Run it and see it fail.
3. **Green.** Write the smallest code that makes the test pass. It may look ugly for now.
4. **Refactor.** Clean the names, remove repeated code, and run all tests again. They must stay green.
5. **Repeat** with the next case on the list.

```mermaid
flowchart LR
    L[List the cases] --> R[Red: write one failing test]
    R --> G[Green: smallest code that passes]
    G --> F[Refactor: clean up, tests stay green]
    F -->|next case| R
    F -->|list is empty| D[Done]
```

Why must you see the test fail? A test that never failed may be checking nothing. The red step proves that the test can catch the problem.

One cycle should take a few minutes. If you are stuck on red for an hour, the step is too big. Take a smaller case.

### Two styles of TDD

- **Inside-out**, also called the classic or Detroit style. You start with small classes and build up. You use real objects where you can.
- **Outside-in**, also called the London style. You start at the edge, such as a controller or service. You mock the parts that do not exist yet.

Most teams mix both. Use inside-out for rules and calculations. Use outside-in for a feature that crosses many classes.

### Related words

- **BDD** (behaviour-driven development) describes behaviour in business words: Given, When, Then. In .NET, teams used SpecFlow. Reqnroll is its community successor.
- **ATDD** (acceptance test-driven development) starts from an acceptance test that the business agrees on.
- **Test-first** means only that the test is written first. TDD also needs the small steps and the refactoring.

## Code you would write at work

The rule: a ticket cancelled 48 hours or more before travel gets a full refund. From 12 hours up to 48 hours, it gets half. Below 12 hours, it gets nothing.

**Cycle 1, red.** The class does not exist yet, so this does not even compile. That counts as red.

```csharp
// xUnit, works on .NET Framework 4.6.1 and on modern .NET
public class RefundCalculatorTests
{
    [Fact]
    public void Refund_IsFull_When48HoursOrMoreRemain()
    {
        var calculator = new RefundCalculator();

        var refund = calculator.Calculate(fare: 1000m, hoursLeft: 48);

        Assert.Equal(1000m, refund);
    }
}
```

**Cycle 1, green.** The smallest code that passes:

```csharp
public class RefundCalculator
{
    public decimal Calculate(decimal fare, int hoursLeft)
    {
        return fare; // enough for now; the next test will force the real rule
    }
}
```

**Cycle 2, red then green.** A new test asks for half the fare at 24 hours. It fails, because the code returns 1000. Now you add the rule:

```csharp
[Fact]
public void Refund_IsHalf_When24HoursRemain()
{
    var refund = new RefundCalculator().Calculate(1000m, 24);

    Assert.Equal(500m, refund);
}

// In RefundCalculator:
public decimal Calculate(decimal fare, int hoursLeft)
{
    if (hoursLeft >= 48) return fare;
    return fare * 0.5m; // still wrong below 12 hours, but no test asks for that yet
}
```

**Cycle 3 and refactor.** A test for 11 hours expects 0. You add that rule. Then you name the magic numbers and join the tests into one table:

```csharp
public class RefundCalculator
{
    private const int FullRefundHours = 48; // names explain the business rule
    private const int HalfRefundHours = 12;

    public decimal Calculate(decimal fare, int hoursLeft)
    {
        if (hoursLeft >= FullRefundHours) return fare;
        if (hoursLeft >= HalfRefundHours) return fare * 0.5m;
        return 0m;
    }
}

public class RefundCalculatorTests
{
    [Theory]
    [InlineData(48, 1000)] // exactly on the limit
    [InlineData(47, 500)]  // just below it
    [InlineData(12, 500)]
    [InlineData(11, 0)]
    public void Refund_DependsOnHoursLeft(int hoursLeft, int expected)
    {
        var refund = new RefundCalculator().Calculate(1000m, hoursLeft);

        Assert.Equal((decimal)expected, refund); // attributes cannot hold decimal values
    }
}
```

**Fixing a bug with TDD.** A user reports that cancelling after departure throws no error. First write a test that shows the bug. Then fix it:

```csharp
[Fact]
public void Calculate_Throws_WhenTheTrainHasLeft()
{
    var calculator = new RefundCalculator();

    // Red today: the current code returns 0 and hides the mistake.
    Assert.Throws<ArgumentOutOfRangeException>(() => calculator.Calculate(1000m, -1));
}

// The fix, as the first line of Calculate:
if (hoursLeft < 0) throw new ArgumentOutOfRangeException(nameof(hoursLeft));
```

This test stays forever. The same bug cannot come back without a red test.

**Keep the tests running while you type:**

```bash
dotnet watch test    # runs the tests again after every save (.NET SDK)
ng test              # Angular: watch mode is on by default on your machine
```

## Version notes

The TDD cycle is the same in every version. Only the tools change.

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | xUnit, NUnit or MSTest in Visual Studio Test Explorer. Live Unit Testing needs Visual Studio Enterprise. Static calls like `HttpContext.Current` make TDD hard. | "On our 4.6.1 app I used TDD for business rules. I kept `HttpContext` out of those classes." |
| .NET Core and .NET 5 and later | Same test frameworks. `dotnet test` and `dotnet watch test` give a fast loop from the command line. | "I keep `dotnet watch test` open while I code." |
| .NET 8 and later | `TimeProvider` is built in, so time rules are easy to test. | "I inject `TimeProvider` and use a fake clock in tests." |
| AngularJS and older Angular | Jasmine with Karma in watch mode. | "I used TDD mostly for services and pipes." |
| Angular 21 and later | New projects use Vitest. The test loop is faster. | "Vitest gives quick feedback, so small TDD steps feel natural." |

## Interview questions

### Q1. What is TDD? Explain the cycle.

**Say this first:** TDD means I write a small failing test before the code. Then I write just enough code to pass it, and then I clean up. The cycle is called red, green, refactor.

<details>
<summary>Deeper answer</summary>

- **Red:** the test fails. This proves that the test can catch the missing behaviour.
- **Green:** the smallest code that passes. No extra features.
- **Refactor:** better names and no repeated code. The tests stay green, so I know that nothing broke.

Each cycle takes a few minutes. At the end I have the code and a set of tests for it.

</details>

**Follow-ups:**
- Why should you see the test fail first?
- What happens if you skip the refactor step?

**Avoid saying:** "TDD means writing all the tests before all the code." You write one test at a time.

### Q2. What are the benefits of TDD, and what does it cost?

**Say this first:** It gives me testable code, quick feedback and a safety net for changes. The cost is a slower start and a learning curve. I find that the time comes back later, because there are fewer bugs and less debugging.

<details>
<summary>Deeper answer</summary>

Benefits:

- The test is the first user of the class. A hard test warns you about a bad design early.
- You think about edge cases before you code.
- The tests show how the code is meant to be used.
- You can refactor without fear.

Costs:

- The first version takes longer.
- Tests need care too. Badly written tests break on every refactor.
- The team needs practice before it feels natural.

</details>

**Follow-ups:**
- How do you convince a manager who says there is no time for tests?
- Does TDD remove the need for QA?

**Avoid saying:** "TDD means no bugs." It only covers the cases you thought of.

### Q3. Do you use TDD on every task?

**Say this first:** No. I use it where the rules are clear and mistakes are costly, like pricing, validation and bug fixes. I do not use it for throwaway trials or simple screens. There I write tests after, or use another kind of test.

<details>
<summary>Deeper answer</summary>

| Good fit | Weak fit |
| --- | --- |
| Business rules and calculations | Page layout and styling |
| Parsing and data conversion | A quick trial to learn a new library |
| Bug fixes | Code that only passes data through |
| State changes, such as order status | Simple setup code in `Program.cs` |

For a new library, I first do a **spike**. A spike is short trial code that you throw away. Then I write the real code with tests.

An honest answer works well here. Many interviewers do not believe "I use TDD 100% of the time".

</details>

**Follow-ups:**
- Tell me about a feature you built with TDD.
- What is a spike?

**Avoid saying:** "Always, for everything." It sounds learned from a book.

### Q4. What is the difference between TDD and writing unit tests after the code?

**Say this first:** Both give unit tests. In TDD, the test comes first and shapes the design. When tests come after, the design is fixed already, and the tests often only confirm what the code does.

<details>
<summary>Deeper answer</summary>

Tests written after have two common problems:

1. The code may be hard to test. People then skip the test or use too many mocks.
2. The developer reads the code and copies its result into the test. If the code is wrong, the test is wrong too.

Tests written after are still much better than no tests. To check such a test, break the code on purpose. The test should turn red.

</details>

**Follow-ups:**
- How do you know that a test written later is a good one?
- What is mutation testing? (a tool, such as Stryker.NET, changes your code and checks that a test fails)

**Avoid saying:** "TDD is just another name for unit testing." Unit testing is a kind of test. TDD is a way of working.

### Q5. How do you do TDD when the code needs a database or an API?

**Say this first:** I split the rule from the outside call. The rule goes into a plain class, and I use TDD there. For the service, I pass a fake repository. For the real database code, I write an integration test.

<details>
<summary>Deeper answer</summary>

```csharp
public class CancelTicketService
{
    private readonly ITicketRepository _tickets;
    private readonly RefundCalculator _calculator; // plain class, no need to mock it

    public CancelTicketService(ITicketRepository tickets, RefundCalculator calculator)
    {
        _tickets = tickets;
        _calculator = calculator;
    }

    // "now" is passed in, so a test can choose any time.
    public async Task<decimal> CancelAsync(int ticketId, DateTime now)
    {
        var ticket = await _tickets.GetAsync(ticketId);
        var hoursLeft = (int)(ticket.DepartsAt - now).TotalHours;
        return _calculator.Calculate(ticket.Fare, hoursLeft);
    }
}
```

The test gives a fake `ITicketRepository` and a fixed `now`. No database is needed.

For mocks, see [Mocking: Moq and NSubstitute](mocking-moq-and-nsubstitute.md). For real databases, see [Integration tests: WebApplicationFactory and Testcontainers](integration-tests-webapplicationfactory-and-testcontainers.md).

</details>

**Follow-ups:**
- When do mocks make TDD worse?
- How would you test the SQL query itself?

**Avoid saying:** "TDD is not possible with a database." You only need to separate the parts.

### Q6. Can you use TDD on old code with no tests?

**Say this first:** Yes, but I first need a safety net. I write tests that record what the code does today. Then I make a small opening for a fake, and I use TDD for the new change only.

<details>
<summary>Deeper answer</summary>

Tests that record today's behaviour are called **characterization tests**. They do not say what is right. They say what happens now.

Steps:

1. Find the part you must change.
2. Write characterization tests around it.
3. Move the new logic into a new small class. Build that class with TDD.
4. Call the new class from the old code.

Step 3 is called **sprout class**. Michael Feathers describes it in *Working Effectively with Legacy Code*. See [Testing classic MVC 5 and Web API 2 code](testing-classic-mvc-5-and-web-api-2-code.md) for full examples.

</details>

**Follow-ups:**
- How do you test a method that uses `HttpContext.Current`?
- Would you stop feature work to add tests to old code?

**Avoid saying:** "First we should rewrite it." A rewrite without tests is a big risk.

### Q7. What is the difference between TDD and BDD?

**Say this first:** TDD is a developer practice with small code-level tests. BDD describes behaviour in business language, with Given, When and Then. BDD is about a shared understanding between business, QA and developers.

<details>
<summary>Deeper answer</summary>

A BDD scenario in Gherkin, a plain-text format:

```gherkin
Scenario: Late cancellation gets half the fare
  Given a ticket with a fare of 1000 rupees
  When I cancel it 24 hours before departure
  Then I get a refund of 500 rupees
```

A tool such as SpecFlow or Reqnroll links each line to a C# method. Use this only if business people really read the scenarios. If only developers read them, normal tests are cheaper.

You can use both. A BDD scenario describes the feature. TDD builds the classes behind it.

</details>

**Follow-ups:**
- Have you used SpecFlow or Cucumber?
- Who should write the scenarios?

**Avoid saying:** "BDD is TDD with a different tool." The aim and the audience are different.

### Q8. In a live coding round, how would you use TDD?

**Say this first:** I ask about the rules, and I write a short list of cases. Then I write one test, make it pass and move to the next. I say aloud what I am doing, and I refactor when the tests are green.

<details>
<summary>Deeper answer</summary>

Common TDD exercises are called **katas**. Popular ones are FizzBuzz, String Calculator, Bowling Game and Roman Numerals.

A good order for String Calculator, which adds numbers in a text:

1. An empty string returns 0.
2. `"5"` returns 5.
3. `"1,2"` returns 3.
4. Many numbers work.
5. A negative number throws an error.

Start with the easiest case. Finish with the errors. Run the tests often, so the interviewer sees each step.

</details>

**Follow-ups:**
- Your test passed the first time. What do you do? (check that it can fail)
- When do you stop adding tests?

**Avoid saying:** nothing for ten minutes. In this round, the interviewer checks how you think.

## Mistakes in real projects

1. **Skipping the refactor step.** The code passes but gets messy. Fix: look at names and repeated code each time the tests are green.
2. **Steps that are too big.** One test needs 100 lines of code. Fix: choose a smaller case first.
3. **Testing how instead of what.** The test checks that a private helper was called. Every refactor breaks it. Fix: check the result or the visible effect.
4. **Mocking every class.** The tests pass, but the parts do not work together. Fix: use real objects for plain logic. Mock only the slow or outside parts.
5. **Forcing TDD by a coverage number.** People write weak tests to reach the target. Fix: review the tests, and start with risky code.

## Compare with

| | TDD | Tests after the code | BDD |
| --- | --- | --- | --- |
| When the test is written | Before the code, one at a time | After the code | Before the feature |
| Main aim | Good design and a safety net | Check what was built | Shared understanding |
| Language | Code | Code | Given, When, Then |
| Who takes part | Developers | Developers | Business, QA, developers |
| Main risk | Slow start for a new team | Tests are skipped or weak | Scenarios that nobody reads |

## Where I used this

- Name one business rule you built, or could have built, test-first. What were the edge cases?
- Which bug did you fix by writing a failing test first?
- When did a hard test show you that a class was doing too much?
- Did your team agree on when to use TDD and when not to?

## Remember this

- Red, green, refactor. One small test at a time.
- See the test fail first. This proves that it can catch the bug.
- Write the smallest code that passes, then clean it.
- For every bug, write a failing test before the fix.
- TDD fits business rules best. Say honestly that you do not use it everywhere.
