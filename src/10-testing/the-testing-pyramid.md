# The testing pyramid

> Type: A · Level: Mid · Asked in: backend, frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A team has 300 tests. All of them open a browser, log in and click through screens. The full run takes two hours. Every week, ten tests fail for no real reason and pass on the next run.

Developers stop trusting the tests. They merge code without waiting for the run. Bugs reach production. The testing pyramid is a simple plan to stop this. It tells you how many tests of each kind to write, and why.

## The idea in plain words

Think of a new building. The builder checks each brick and each bag of cement at the site. That is cheap and quick, so they check many. Then they check that walls and pipes join well. Last, an inspector walks through the finished flat once.

- Checking each brick is a **unit test**.
- Checking that walls and pipes join is an **integration test**.
- The final walk-through is an **end-to-end (E2E) test**.

The **testing pyramid** says: write many small, fast unit tests at the bottom. Write fewer integration tests in the middle. Write only a few slow end-to-end tests at the top.

```mermaid
flowchart TB
    E2E["End-to-end: few, slow, costly<br/>Playwright, Cypress, Selenium"]
    INT["Integration: some, medium speed<br/>WebApplicationFactory, Testcontainers"]
    UNIT["Unit: many, fast, cheap<br/>xUnit, NUnit, MSTest, Jasmine, Vitest"]
    E2E --> INT --> UNIT
```

Mike Cohn made the pyramid popular in his book *Succeeding with Agile* (2009).

## How it works

Each layer tests a bigger piece of the system. The bigger the piece, the slower and more fragile the test.

1. **Unit tests.** A unit test checks one class or one function alone. Its helpers, like a repository or an email sender, are replaced with fakes. It runs in milliseconds and needs no database or network.
2. **Integration tests.** An integration test checks that real parts work together. For example, your API, EF Core and a real SQL Server. It runs in seconds.
3. **End-to-end tests.** An E2E test drives the whole system like a user. It opens a real browser, loads the Angular app, calls the real API and reads the real database. It runs in seconds to minutes.

Here is what each layer costs and gives you:

| Layer | Speed | When it fails, you know… | Flaky? | How many |
| --- | --- | --- | --- | --- |
| Unit | milliseconds | the exact class and line | rarely | many (hundreds or thousands) |
| Integration | seconds | which part does not connect | sometimes | some (tens to hundreds) |
| End-to-end | seconds to minutes | something is broken, somewhere | often | few (the key user journeys) |

A **flaky test** passes and fails on different runs without any code change. Timing, network and shared data cause most flaky tests. E2E tests touch all three, so they are the most flaky.

Some teams use a rule of thumb like 70% unit, 20% integration and 10% E2E. This is a guide, not a law. The shape matters more than the exact numbers.

### The anti-pattern: the ice cream cone

The **ice cream cone** is the pyramid upside down. The team has a few unit tests and many manual or E2E tests. Feedback is slow, and the suite breaks often. The team in "Why this exists" had an ice cream cone.

### Other shapes you may hear about

- **Testing trophy.** Kent C. Dodds suggested it for frontend apps. It puts most weight on integration tests, with static checks (TypeScript, linting) at the base.
- **Testing honeycomb.** Spotify described it for microservices. Most tests are integration tests, because each service is small and the risk is in how services talk.

Both shapes agree with the pyramid on one thing. Keep slow, end-to-end tests few.

### Tests that sit outside the pyramid

- **Contract tests** check that an API and its caller agree on the request and response shape. Pact is a common tool.
- **Smoke tests** are a handful of quick checks after a deployment. For example, "the home page loads and `/health` returns 200".
- **Performance and load tests** check speed under many users. Azure Load Testing, JMeter and k6 are common tools.
- **User acceptance testing (UAT)** is when business users check the feature on a test environment.

## Code you would write at work

One feature, "apply a discount code", tested at all three levels.

**Unit test** (xUnit, any .NET version). No database, no web server:

```csharp
public class DiscountCalculatorTests
{
    [Fact]
    public void Apply_GivesTenPercentOff_ForCodeSave10()
    {
        var calculator = new DiscountCalculator();       // the class under test, alone

        var total = calculator.Apply(1000m, "SAVE10");

        Assert.Equal(900m, total);                       // one rule, checked in milliseconds
    }
}
```

**Integration test** (ASP.NET Core 6 and later). The real API runs in memory with a real SQL Server in Docker. `ApiFactory` is a `WebApplicationFactory` set up as shown in [Integration tests: WebApplicationFactory and Testcontainers](integration-tests-webapplicationfactory-and-testcontainers.md):

```csharp
public class CartApiTests : IClassFixture<ApiFactory>
{
    private readonly HttpClient _client;
    public CartApiTests(ApiFactory factory) => _client = factory.CreateClient();

    [Fact]
    public async Task ApplyDiscount_Returns400_ForUnknownCode()
    {
        // Real routing, validation, EF Core and SQL Server all run here.
        var response = await _client.PostAsJsonAsync("/api/cart/discount", new { code = "NOPE" });

        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
    }
}
```

**End-to-end test** (Playwright for TypeScript). A real browser uses the deployed Angular app:

```typescript
// e2e/discount.spec.ts
import { test, expect } from '@playwright/test';

test('customer applies a discount code at checkout', async ({ page }) => {
  await page.goto('/cart');
  await page.getByLabel('Discount code').fill('SAVE10');
  await page.getByRole('button', { name: 'Apply' }).click();
  // Playwright waits for the text, so no manual sleep is needed.
  await expect(page.getByText('You saved ₹100')).toBeVisible();
});
```

**Azure DevOps pipeline.** Fast tests run on every pull request. Slow tests run after a deploy to the test environment:

```yaml
# azure-pipelines.yml (shortened)
stages:
- stage: Build
  jobs:
  - job: UnitAndIntegration
    pool: { vmImage: ubuntu-latest }      # Linux agent: Docker for Testcontainers works here
    steps:
    - script: dotnet test --filter "Category!=E2E" --logger trx
    - task: PublishTestResults@2
      inputs: { testResultsFormat: VSTest, testResultsFiles: '**/*.trx' }
- stage: E2E
  dependsOn: Build                        # deploy to the test environment runs before this
  jobs:
  - job: Playwright
    pool: { vmImage: ubuntu-latest }
    steps:
    - script: npx playwright install --with-deps && npx playwright test
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x (MVC 5, Web API 2, WebForms) | Unit tests with MSTest, NUnit or xUnit. Web API 2 can run in memory with `HttpServer`. MVC 5 and WebForms have no in-memory host, so the middle layer is thin. Teams leaned on Selenium. | "In our .NET Framework app, unit tests covered services. Integration was harder, so we pushed logic out of controllers into testable classes." |
| ASP.NET Core 2.1 and later | `WebApplicationFactory` runs the whole app in memory. The integration layer becomes cheap and fast. | "Since Core, integration tests are cheap, so we test the real HTTP pipeline, not only classes." |
| Modern .NET with Docker (Testcontainers) | Integration tests run against a real SQL Server in a throwaway container. | "We test against real SQL Server in Docker, not the EF in-memory provider." |
| AngularJS | Jasmine with Karma for unit tests. Protractor for E2E. | "Old AngularJS code used Karma and Protractor." |
| Angular 2 and later | Jasmine and Karma by default for many years. Protractor is deprecated and no longer maintained. Karma is deprecated too. Newer Angular CLI versions support Vitest, and Playwright or Cypress replace Protractor. | "For new Angular projects I would use Vitest for unit tests and Playwright for E2E. Check the Angular docs for the default in your version." |

## Interview questions

### Q1. What is the testing pyramid?

**Say this first:** It is a guide for how many tests of each kind to write. Many fast unit tests at the bottom, fewer integration tests in the middle, and a few slow end-to-end tests at the top. The goal is fast, reliable feedback.

<details>
<summary>Deeper answer</summary>

Lower tests are fast, cheap and point to the exact broken line. Higher tests give more confidence that the whole system works, but they are slow and flaky. So you test business rules at the unit level. You test wiring, like routing, JSON and SQL, at the integration level. You test only the most important user journeys end to end, like login, checkout and payment.

On my project, unit and integration tests ran on every pull request in Azure DevOps in under ten minutes. E2E tests ran after each deploy to the QA environment.

</details>

**Follow-ups:**
- Why not test everything end to end, since that is closest to the user?
- What is the ice cream cone anti-pattern?

**Avoid saying:** "The pyramid means 70% unit, 20% integration, 10% E2E." The numbers are a rule of thumb. The point is the shape and the reasons.

### Q2. What is the difference between a unit test and an integration test?

**Say this first:** A unit test checks one class alone, with its dependencies faked. An integration test checks that real parts work together, like the API, EF Core and SQL Server. Unit tests find logic bugs fast. Integration tests find wiring and configuration bugs.

<details>
<summary>Deeper answer</summary>

A simple test: does it touch something outside the process, like a database, file, network or clock? If yes, it is usually an integration test.

Examples of bugs only integration tests catch:

- A wrong route or a missing `[FromBody]`.
- A missing DI registration, so the app fails at runtime.
- A LINQ query that EF Core cannot translate to SQL.
- A unique index in SQL Server that rejects a duplicate.

</details>

**Follow-ups:**
- Is a test that uses the EF Core in-memory provider a unit test or an integration test?
- Should unit tests ever touch the database?

**Avoid saying:** "A unit test tests one method." A unit can be one method or a small group of classes. What matters is that it runs alone and fast.

### Q3. What makes a good unit test?

**Say this first:** It is fast, independent and repeatable. It checks one behaviour, has a clear name, and gives the same result every time. People remember this as **FIRST**: Fast, Independent, Repeatable, Self-validating and Timely.

<details>
<summary>Deeper answer</summary>

- **Fast:** milliseconds, so you can run thousands often.
- **Independent:** no test depends on another test or on run order.
- **Repeatable:** no real clock, random number, network or shared database.
- **Self-validating:** it passes or fails on its own. Nobody reads a log to decide.
- **Timely:** you write it with the code, not months later.

Structure each test as **Arrange, Act, Assert (AAA)**. Set up the data, call the method once, then check the result.

</details>

**Follow-ups:**
- How do you name your tests?
- How do you test code that uses `DateTime.Now`?

**Avoid saying:** "A good test has many asserts so it checks everything." One behaviour per test makes failures easy to read.

### Q4. Why are end-to-end tests flaky, and how do you reduce it?

**Say this first:** They depend on many moving parts: the browser, the network, timing and shared test data. To reduce flakiness, use tools that wait for elements automatically, give each test its own data, and keep the number of E2E tests small.

<details>
<summary>Deeper answer</summary>

Common causes and fixes:

- **Fixed sleeps**, like waiting 2 seconds. Use auto-waiting tools such as Playwright, or wait for a condition.
- **Shared data**, like two tests editing the same user. Create fresh data per test.
- **Brittle selectors**, like `div:nth-child(3)`. Select by role, label or a `data-testid` attribute.
- **Slow test environment.** Run E2E against a stable environment, and use retries only as a last step.

Track flaky tests. Azure DevOps can detect and mark flaky tests in its test reports. Fix or quarantine them quickly, or people stop trusting the suite.

</details>

**Follow-ups:**
- Would you retry failing tests automatically?
- Playwright or Selenium, which would you choose and why?

**Avoid saying:** "We add `Thread.Sleep` so the page has time to load." It makes tests slow and still flaky.

### Q5. Is 100% code coverage a good goal?

**Say this first:** No. Coverage tells you which lines ran during tests, not whether the tests check the right thing. A test with no assert still adds coverage. I use coverage to find untested areas, and I aim for high coverage on business logic.

<details>
<summary>Deeper answer</summary>

**Code coverage** is the percentage of lines or branches that ran during tests. In .NET, Coverlet collects it and Azure DevOps shows the report:

```yaml
- script: dotnet test --collect "XPlat Code Coverage"
- task: PublishCodeCoverageResults@2
  inputs:
    summaryFileLocation: '$(Agent.TempDirectory)/**/coverage.cobertura.xml'
```

Many teams set a gate, like 80% on new code in SonarQube. To check test quality, not just coverage, some teams use **mutation testing** with Stryker.NET. It changes your code on purpose, for example `>` to `>=`, and checks that some test fails.

</details>

**Follow-ups:**
- What is the difference between line coverage and branch coverage?
- What would you not bother to unit test?

**Avoid saying:** "We had 100% coverage, so we had no bugs." Coverage does not prove correctness.

### Q6. Where do you put which test in a full stack .NET and Angular app?

**Say this first:** Business rules in C# services get unit tests. Angular components, services and pipes get unit tests too. The API gets integration tests with a real SQL Server. A few E2E tests cover login and the main user journeys.

<details>
<summary>Deeper answer</summary>

| What | Test level | Tool |
| --- | --- | --- |
| Price, tax, discount rules in C# | Unit | xUnit or NUnit, with Moq |
| API routes, validation, auth, SQL | Integration | WebApplicationFactory, Testcontainers |
| Angular service with `HttpClient` | Unit | `HttpTestingController` |
| Angular component template and events | Unit or component test | TestBed |
| Login, search, checkout | End-to-end | Playwright or Cypress |

Do not test the same rule at every level. If unit tests already check all discount codes, one E2E test for the happy path is enough.

</details>

**Follow-ups:**
- Who writes the E2E tests in your team, developers or QA?
- How do you test the Angular app without the real API?

**Avoid saying:** "Testing is QA's job." Interviewers want developers who own unit and integration tests.

### Q7. How do you test legacy code that has no tests?

**Say this first:** First I add a few high-level tests around the current behaviour, so I can change code safely. These are called **characterization tests**. Then I refactor small pieces, pull logic into classes, and add unit tests for them.

<details>
<summary>Deeper answer</summary>

Legacy code often has no interfaces and uses statics like `HttpContext.Current` or `DateTime.Now`. Steps that work:

1. Write tests at the edge you can reach, like an API call or a stored procedure output.
2. Find a **seam**, a place where you can swap a dependency. Add an interface there.
3. Move logic out of controllers or code-behind into plain classes.
4. Unit test those classes.

Michael Feathers' book *Working Effectively with Legacy Code* describes this approach.

</details>

**Follow-ups:**
- How did you unit test a WebForms page?
- What is a seam?

**Avoid saying:** "We cannot test legacy code without a rewrite." Small seams make it testable step by step.

## Mistakes in real projects

1. **All E2E, few unit tests.** The run is slow and flaky. Fix: move rule checks down to unit tests. Keep E2E for key journeys.
2. **Mocking everything, even the database.** Unit tests pass, but real SQL fails. Fix: add integration tests against real SQL Server in Docker.
3. **Using the EF Core in-memory provider as "the database".** It does not behave like SQL Server. It has no real SQL, transactions or constraints. Fix: use Testcontainers or SQLite with care.
4. **Ignoring flaky tests.** People rerun until green and stop trusting failures. Fix: track, fix or quarantine flaky tests within days.
5. **Chasing a coverage number.** Tests with no asserts pass the gate. Fix: review test quality in code review, and gate on new code only.

## Compare with

| | Testing pyramid | Testing trophy | Ice cream cone |
| --- | --- | --- | --- |
| Most tests are | unit | integration | manual and E2E |
| Who suggested it | Mike Cohn | Kent C. Dodds | name for the anti-pattern |
| Good for | most .NET back ends | frontend apps with good tooling | nobody |
| Feedback speed | fast | fast to medium | slow |

## Where I used this

- What was the rough mix of unit, integration and E2E tests on your last project?
- How long did the full test run take in Azure DevOps, and what did you do to speed it up?
- Tell one story where an integration or E2E test caught a bug that unit tests missed.
- Did you ever fix a flaky test? What was the cause?

## Remember this

- Many unit tests, some integration tests, few E2E tests.
- Lower tests are fast and precise. Higher tests are slow but closer to the user.
- Ice cream cone = the pyramid upside down. Avoid it.
- Test business rules low, wiring in the middle, and only key journeys at the top.
- Coverage shows what ran, not what was checked.
