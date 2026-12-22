# End-to-end tests: Playwright, Cypress, Selenium

> Type: A · Level: Mid · Asked in: frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

All unit tests are green. The API tests are green too. The team releases on Friday. Nobody can log in, because the new API address is missing from the production settings.

Every part worked alone. The whole system did not. An end-to-end test opens the real app in a real browser and logs in like a user. It would have caught this in one minute.

But these tests are slow and can be unstable. So you need the right tool, a small number of tests and good habits.

## The idea in plain words

Think of a trial run before a new metro line opens. Staff buy a ticket, pass the gate, ride the train and leave at the other end. They do not check each screw. They check that the full journey works for a passenger.

- The **passenger** is the test script.
- The **station and the train** are your Angular app, your API and your database.
- The **journey** is a user story, such as "log in and place an order".

An **end-to-end (E2E) test** drives the full app through a browser, as a user does, and checks the result on the screen.

The three common tools:

- **Selenium** is the oldest. It controls browsers through a standard called WebDriver. It supports many languages, C# included.
- **Cypress** runs inside the browser, next to your app. Tests are in JavaScript or TypeScript.
- **Playwright** is from Microsoft. It controls Chromium, Firefox and WebKit from outside. It supports TypeScript, C#, Python and Java.

## How it works

1. The pipeline puts the app on a test environment, or starts it on the build machine.
2. The tool starts a browser. On a build server it is **headless**, which means that no window shows.
3. The test opens a page.
4. It finds an element with a **locator**. A locator is a rule to find an element, such as "the button named Sign in".
5. It acts: types, clicks or selects.
6. It waits until the page shows the expected result, or fails after a time limit.
7. On failure, it saves a screenshot, a video or a trace.

```mermaid
flowchart LR
    subgraph Build agent
      T[Test script] -->|commands| B[Browser]
    end
    B -->|loads| A[Angular app]
    A -->|HTTP| P[.NET API]
    P --> D[(SQL Server test database)]
    T -->|on failure| R[Screenshot, video, trace]
```

### Why waiting is the hard part

A page changes over time. Data loads, a spinner goes away, a button becomes active. A script is faster than a user. So it may click before the button is ready.

- **Bad:** wait a fixed 5 seconds. It is slow, and sometimes 5 seconds is not enough.
- **Good:** wait for a condition, such as "the text Order placed is visible".

Playwright and Cypress wait on their own. Before a click, Playwright checks that the element is visible, not moving, enabled and not covered. This is called **auto-waiting**. In Selenium, you write the wait yourself.

### Good ways to find an element

Best first:

1. By role and name: `getByRole('button', { name: 'Sign in' })`. Users and screen readers see the same thing.
2. By label: `getByLabel('Email')`.
3. By a test attribute: `getByTestId('order-total')`.
4. By CSS class or XPath. Use this last, because small design changes break it.

## Code you would write at work

**Playwright with TypeScript:**

```typescript
// e2e/place-order.spec.ts
import { test, expect } from '@playwright/test';

test('customer places an order', async ({ page }) => {
  await page.goto('/products');
  await page.getByRole('button', { name: 'Add Pen to cart' }).click();
  await page.getByRole('link', { name: 'Cart' }).click();
  await page.getByRole('button', { name: 'Place order' }).click();

  // expect retries until the text shows or the time limit is reached
  await expect(page.getByRole('status')).toHaveText('Order placed');
});
```

**Playwright config.** These settings help you most on a build server:

```typescript
// playwright.config.ts
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './e2e',
  retries: process.env['CI'] ? 1 : 0,      // retry only on the build server
  use: {
    baseURL: process.env['BASE_URL'] ?? 'http://localhost:4200',
    trace: 'on-first-retry',               // a recording you can replay step by step
  },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  reporter: [['list'], ['junit', { outputFile: 'results/e2e.xml' }]],
});
```

**The same flow in Cypress:**

```typescript
// cypress/e2e/place-order.cy.ts
it('customer places an order', () => {
  cy.intercept('POST', '/api/orders').as('placeOrder'); // watch the real call
  cy.visit('/products');
  cy.contains('button', 'Add Pen to cart').click();
  cy.contains('a', 'Cart').click();
  cy.contains('button', 'Place order').click();

  cy.wait('@placeOrder').its('response.statusCode').should('eq', 201); // no fixed wait
  cy.contains('Order placed').should('be.visible');
});
```

**Selenium with C#.** This is common in older .NET Framework projects:

```csharp
// NUnit + Selenium.WebDriver 4
[Test]
public void Customer_can_log_in()
{
    using (var driver = new ChromeDriver())
    {
        driver.Navigate().GoToUrl("https://test.example.com/login");
        driver.FindElement(By.Id("email")).SendKeys("buyer@example.com");
        driver.FindElement(By.Id("password"))
              .SendKeys(Environment.GetEnvironmentVariable("E2E_PASSWORD")); // no secret in code
        driver.FindElement(By.CssSelector("button[type='submit']")).Click();

        // Explicit wait: tries again until the heading shows, up to 10 seconds.
        var wait = new WebDriverWait(driver, TimeSpan.FromSeconds(10));
        var heading = wait.Until(d =>
        {
            var element = d.FindElement(By.TagName("h1"));
            return element.Text == "My orders" ? element : null; // null means "not yet"
        });

        Assert.That(heading.Displayed, Is.True);
    }
}
```

**Run Playwright in Azure Pipelines:**

```yaml
steps:
- script: npm ci
- script: npx playwright install --with-deps chromium   # downloads the browser
- script: npx playwright test
  env:
    CI: 'true'
    BASE_URL: $(testSiteUrl)
- task: PublishTestResults@2
  condition: succeededOrFailed()        # publish results even when tests fail
  inputs:
    testResultsFormat: JUnit
    testResultsFiles: results/e2e.xml
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: WebForms, MVC 5 | Selenium with C# is the usual choice. WebForms makes long element ids, so set `ClientIDMode="Static"` on controls you test. Coded UI tests in Visual Studio are deprecated. | "We used Selenium with NUnit for smoke tests on the old site." |
| Selenium before 4.6 | You download the driver that matches your browser version. | "Driver and browser versions often did not match." |
| Selenium 4.6 and later | **Selenium Manager** finds the right driver for you. | "Selenium 4 now handles the driver." |
| AngularJS, Angular 2 to 11 | **Protractor** was the default E2E tool. | "We used Protractor, which is built on Selenium." |
| Angular 12 and later | New projects have no E2E tool by default. `ng e2e` lets you choose one. Protractor reached its end of life in 2023. | "Protractor is dead. I would choose Playwright or Cypress." |
| Modern .NET | `Microsoft.Playwright` gives the same Playwright tool in C#. | "A C# team can write Playwright tests in C#." |

## Interview questions

### Q1. What is an end-to-end test, and how many should you have?

**Say this first:** It tests the full app through a browser: the UI, the API and the database. I keep the number small. I cover the few journeys that the business cannot lose, such as login, search and payment.

<details>
<summary>Deeper answer</summary>

E2E tests find problems that other tests miss. Examples are wrong settings, CORS errors, broken routes and a UI that does not match the API.

They are slow, and a failure does not tell you the exact cause. So the many small cases, such as 20 validation rules, belong in unit tests. See [The testing pyramid](the-testing-pyramid.md).

A good split: run 5 to 10 **smoke tests** on each deployment. Run the larger set at night.

</details>

**Follow-ups:**
- Which three journeys would you automate first in your app?
- What is the difference between E2E and integration tests?

**Avoid saying:** "We should automate every manual test case as E2E." The run becomes slow and unstable.

### Q2. Playwright, Cypress or Selenium: which do you choose, and why?

**Say this first:** For a new Angular and .NET app, I choose Playwright. It waits on its own, runs tests in parallel and supports all main browser engines. I keep Selenium if the team already has a large, stable suite. Cypress is also good for a frontend team.

<details>
<summary>Deeper answer</summary>

Questions I ask before I choose:

1. Which browsers must we support? Playwright's WebKit is close to Safari.
2. Which language does the test team know? Cypress is only JavaScript and TypeScript.
3. Do we need many tabs or users in one test? Playwright does this well. Cypress has limits here.
4. Do we have a large suite already? Moving 500 tests costs a lot.
5. Do we need parallel runs? Playwright includes them. Cypress needs its cloud service or extra setup.

Then I try the tool on two real journeys before the team decides.

</details>

**Follow-ups:**
- Would you move an old Selenium suite to Playwright?
- When is Selenium still the better choice? (many languages, unusual browsers, an existing device grid)

**Avoid saying:** "Selenium is dead." It is still used and updated.

### Q3. How is Cypress different from Selenium inside?

**Say this first:** Selenium sits outside the browser and sends commands to it through a driver. Cypress runs inside the browser, in the same run loop as the app. So it can see the DOM and network directly, but it has some limits.

<details>
<summary>Deeper answer</summary>

- **Selenium:** the test talks to a driver, and the driver talks to the browser. It works with many browsers and languages.
- **Cypress:** the test code runs in the browser. A Node.js process helps with files and network. Going to another website in one test needs `cy.origin`. It does not support several tabs.
- **Playwright:** the test runs in Node.js or .NET. It keeps one open connection to the browser, so it is fast and gets events at once.

One more trap: Cypress commands are not promises. They go into a queue and run later. So `const x = cy.get('h1')` does not give you the element. Use `.then(...)`.

</details>

**Follow-ups:**
- Can you use `async` and `await` with Cypress commands? (no, not in the usual way)
- What is WebDriver?

**Avoid saying:** "Cypress is Selenium with a nicer UI." Its design is different.

### Q4. Your E2E tests are flaky. What do you do?

**Say this first:** I first find the cause with the trace or video. The usual causes are fixed waits, shared test data and weak locators. I fix the cause. A retry only hides the problem.

<details>
<summary>Deeper answer</summary>

| Cause | Fix |
| --- | --- |
| Fixed wait, such as `Thread.Sleep(3000)` | Wait for a condition |
| Two tests use the same user or order | Create fresh data for each test |
| A test needs another test to run first | Make each test independent |
| Locator based on CSS position | Use role, label or test id |
| Outside service is slow, such as a payment site | Fake that one service |
| Animation moves the button | Turn off animation in the test run |

If I cannot fix a flaky test today, I move it out of the blocking set and create a bug with an owner. A test that people ignore is worse than no test.

</details>

**Follow-ups:**
- Is it right to use automatic retries? (one retry on CI is fine, if you track the flaky ones)
- How do you find out which tests are flaky? (Azure DevOps test reports can mark them)

**Avoid saying:** "I increase the timeout." It makes the run slower and does not fix the cause.

### Q5. What are implicit, explicit and fluent waits in Selenium?

**Say this first:** An implicit wait is one global time for finding any element. An explicit wait waits for one condition, such as "the button is enabled". A fluent wait is an explicit wait where I also set how often to check and which errors to ignore.

<details>
<summary>Deeper answer</summary>

```csharp
// Implicit: applies to every FindElement call
driver.Manage().Timeouts().ImplicitWait = TimeSpan.FromSeconds(5);

// Explicit: one condition
var wait = new WebDriverWait(driver, TimeSpan.FromSeconds(10));
wait.Until(d => d.FindElement(By.Id("save")).Enabled);

// Fluent settings on the same class
wait.PollingInterval = TimeSpan.FromMilliseconds(250);
wait.IgnoreExceptionTypes(typeof(StaleElementReferenceException));
```

Do not mix implicit and explicit waits. The times can add up in ways you do not expect. I use explicit waits only.

A **stale element** error means that the page was drawn again after you found the element. Find it again and then use it. Angular and React pages do this often.

</details>

**Follow-ups:**
- Why is `Thread.Sleep` bad?
- How does Playwright avoid stale elements? (a locator finds the element again on each action)

**Avoid saying:** "Implicit wait is enough." It only waits for the element to exist, not to be ready.

### Q6. What is the Page Object Model?

**Say this first:** It is a pattern where each page or part of a page has its own class. The class holds the locators and actions. If the page changes, I fix one class, not 40 tests.

<details>
<summary>Deeper answer</summary>

```typescript
export class LoginPage {
  constructor(private readonly page: Page) {}

  async logIn(email: string, password: string) {
    await this.page.goto('/login');
    await this.page.getByLabel('Email').fill(email);
    await this.page.getByLabel('Password').fill(password);
    await this.page.getByRole('button', { name: 'Sign in' }).click();
  }
}
```

The test then reads like a story: `await new LoginPage(page).logIn(email, password)`.

Keep the checks in the tests, not in the page class. For a very small suite, plain helper functions are enough.

</details>

**Follow-ups:**
- Where do you put the assertions?
- What was PageFactory in Selenium? (an older helper that is no longer advised in .NET)

**Avoid saying:** "One class per page, with every element on it." Add only what the tests use.

### Q7. How do you handle login and test data?

**Say this first:** I log in once, save the browser state and use it again in the other tests. I create data through the API, not through screens. Each test makes its own data with unique names.

<details>
<summary>Deeper answer</summary>

- **Login:** Playwright saves cookies and local storage with `storageState`. Cypress has `cy.session`. Only one test checks the login screen itself.
- **Data:** call the API or run a seed script before the test. It is faster than ten screens.
- **Unique names:** add a random part, such as `order-8f3a`. Then parallel tests do not clash.
- **Secrets:** keep test passwords in Azure Key Vault or in secret pipeline variables. Do not commit the saved state file.
- **Two-step login:** use a test account that the security team approves for automation. Do not try to read a real person's codes.

</details>

**Follow-ups:**
- How do you clean up the data? (delete at the end, or reset the database each night)
- How do you test two users at once? (two browser contexts in Playwright)

**Avoid saying:** "Tests use the same admin user and the same order." Parallel runs will break.

### Q8. Should an E2E test use the real API or a fake one?

**Say this first:** I use the real API for the main journeys, because the aim is to check that all parts work together. I fake only outside services that I do not control, such as a payment provider. I also fake errors that are hard to create.

<details>
<summary>Deeper answer</summary>

```typescript
// Playwright: force an error that is hard to get from the real server
await page.route('**/api/orders', route =>
  route.fulfill({ status: 500, contentType: 'application/json', body: '{}' }));

await page.goto('/orders');
await expect(page.getByRole('alert')).toContainText('Could not load orders');
```

If every call is fake, it is really a UI test. That is useful and fast. But it cannot find a mismatch between the UI and the API.

</details>

**Follow-ups:**
- What is contract testing?
- How do you test a payment page? (use the provider's test mode)

**Avoid saying:** "We run E2E tests on production data." Use a test environment and made-up data.

### Q9. Where do E2E tests run in your pipeline?

**Say this first:** Unit tests run on every pull request. After the build is deployed to the test environment, a small E2E smoke set runs. If it fails, the release stops. The full set runs at night.

<details>
<summary>Deeper answer</summary>

A typical flow in Azure DevOps:

1. Pull request: build, unit tests, lint. It should take under 10 minutes.
2. Merge to main: build and deploy to the test environment.
3. Smoke E2E tests on that environment.
4. Approval, then production.
5. One or two safe checks on production, such as "the home page loads".

Publish the results, traces and screenshots as pipeline output. Then anyone can see why a test failed.

To save time, split the tests over several machines. Playwright has the `--shard=1/3` option for this.

</details>

**Follow-ups:**
- Who fixes a failed E2E test, QA or developers?
- What is visual regression testing? (compare screenshots with a saved one)

**Avoid saying:** "QA runs them by hand before a release." Then problems are found late.

## Mistakes in real projects

1. **Fixed waits.** `Thread.Sleep` or `cy.wait(5000)` is everywhere. Fix: wait for text, an element or a network call.
2. **Testing every rule through the browser.** The run takes three hours. Fix: move small rules down to unit and API tests.
3. **Tests that depend on order.** Test 5 needs the order from test 4. Fix: each test creates what it needs.
4. **Missing `await` in Playwright.** The test goes on before the action ends. Fix: turn on the lint rule `no-floating-promises`.
5. **Ignoring red runs.** People say "it is only the E2E tests". Fix: keep a small stable set that blocks the release.

## Compare with

| | Playwright | Cypress | Selenium |
| --- | --- | --- | --- |
| Where the test runs | Outside the browser | Inside the browser | Outside, through a driver |
| Languages | TypeScript, JavaScript, C#, Python, Java | JavaScript, TypeScript | C#, Java, Python, JavaScript, Ruby and more |
| Browsers | Chromium, Firefox, WebKit | Chrome family, Firefox; WebKit is experimental | Almost all browsers |
| Waiting | Automatic | Automatic | You write it |
| Several tabs | Yes | No | Yes |
| Parallel runs | Built in | Needs Cypress Cloud or extra setup | Selenium Grid or the test framework |
| Debugging | Trace viewer | Step-by-step view in the app | Logs and screenshots |

## Where I used this

- Which tool did your team use, and who wrote the tests?
- Name the most important journey in your app. Is there an E2E test for it?
- Describe one flaky test. What was the real cause?
- Did an E2E test ever stop a bad release? What did it find?

## Remember this

- E2E tests check the full journey. Keep them few.
- Wait for a condition, never for a fixed time.
- Find elements by role, label or test id.
- Each test makes its own data and can run alone.
- Playwright for new projects. Selenium is still common in old .NET apps. Protractor is dead.
