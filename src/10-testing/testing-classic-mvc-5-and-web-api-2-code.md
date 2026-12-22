# Testing classic MVC 5 and Web API 2 code

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your project runs on .NET Framework 4.6.1. A `ProductsController` action has 200 lines. It reads `HttpContext.Current.Session`, opens a `SqlConnection` and checks `User.IsInRole`. Nobody dares to change it, because there are no tests.

Interviewers often ask how you unit test controllers in your current project. They want to hear that you can test old code, not only new .NET Core code. This page shows how to test MVC 5 and Web API 2 controllers, routes and filters. It also shows how to run those tests in Azure DevOps.

## The idea in plain words

Think of an electrician testing a new fan regulator. They do not fit it into a house first. They connect it to a **test board** that gives power and shows the output. If the regulator works on the board, it will work in the house.

- The regulator is your controller action.
- The test board is a fake `HttpContextBase`, fake services and a `ControllerContext`.
- The house is IIS, routing, model binding and the Razor view engine.

**Unit testing a controller** means you create the controller with `new`, call the action method like any C# method, and check the `ActionResult` it returns. No IIS, no browser, no view rendering.

## How it works

1. **Use constructor injection.** The controller asks for `IProductService` in its constructor. A DI container, like Unity or Autofac, fills it at runtime. In a test, you pass a mock instead.
2. **Create the controller in the test.** `new ProductsController(mockService.Object)`.
3. **Call the action.** `controller.Details(5)`. This is a normal method call.
4. **Check the result type and data.** For example, is it a `ViewResult` with the right model? Is it an `HttpNotFoundResult`?
5. **Give it a fake web context only when the action needs one.** If the action reads `User`, `Session` or `Request`, set `controller.ControllerContext` with a mocked `HttpContextBase`.

What runs in a controller unit test, and what does not:

```mermaid
flowchart LR
    subgraph S1 [Skipped in a unit test]
        IIS[IIS and the HTTP pipeline] --> R[Routing] --> MB[Model binding and validation] --> F[Filters]
    end
    subgraph S2 [Runs in a unit test]
        A[Your action method] --> AR[ActionResult object]
    end
    F -.-> A
    AR -.-> V[View rendering: skipped]
```

Because model binding is skipped, **validation does not run**. `ModelState` stays valid unless you add an error yourself.

### Why `HttpContextBase` matters

`HttpContext` is a sealed class, so mocking libraries cannot fake it. In .NET 3.5 SP1, Microsoft added `HttpContextBase`, an abstract class with virtual members. MVC controllers use `HttpContextBase` everywhere. So you can mock it with Moq. `HttpContextWrapper` turns the real `HttpContext` into an `HttpContextBase` at runtime.

`HttpContext.Current` is static. You cannot fake it. Code that calls it directly must be changed before you can unit test it.

## Code you would write at work

All code on this page is for .NET Framework 4.x, ASP.NET MVC 5 or Web API 2, with MSTest and Moq 4.

**An MVC 5 action that returns a view or 404:**

```csharp
[TestMethod]
public void Details_ReturnsViewWithProduct_WhenFound()
{
    var service = new Mock<IProductService>();
    service.Setup(s => s.Find(1)).Returns(new Product { Id = 1, Name = "Kurta" });
    var controller = new ProductsController(service.Object);

    var result = controller.Details(1) as ViewResult;

    Assert.IsNotNull(result);
    Assert.AreEqual("", result.ViewName);                   // empty means the default view, "Details"
    Assert.AreEqual("Kurta", ((Product)result.Model).Name);
}

[TestMethod]
public void Details_ReturnsNotFound_WhenMissing()
{
    var service = new Mock<IProductService>();               // Find returns null by default
    var controller = new ProductsController(service.Object);

    Assert.IsInstanceOfType(controller.Details(99), typeof(HttpNotFoundResult));
}
```

**A POST action: invalid model, then valid model.** Add the model error yourself, because validation does not run:

```csharp
[TestMethod]
public void Create_ReturnsSameView_WhenModelIsInvalid()
{
    var service = new Mock<IProductService>();
    var controller = new ProductsController(service.Object);
    controller.ModelState.AddModelError("Name", "Name is required");   // what binding would do

    var result = controller.Create(new ProductViewModel()) as ViewResult;

    Assert.IsNotNull(result);
    service.Verify(s => s.Add(It.IsAny<Product>()), Times.Never);       // nothing saved
}

[TestMethod]
public void Create_RedirectsToIndex_WhenModelIsValid()
{
    var controller = new ProductsController(new Mock<IProductService>().Object);

    var result = controller.Create(new ProductViewModel { Name = "Saree" }) as RedirectToRouteResult;

    Assert.AreEqual("Index", result.RouteValues["action"]);   // RedirectToAction("Index")
}
```

**An action that reads `User` and `Session`.** Mock `HttpContextBase` and attach it:

```csharp
var principal = new GenericPrincipal(new GenericIdentity("asha"), new[] { "Admin" });
var session = new Mock<HttpSessionStateBase>();
session.Setup(s => s["CartId"]).Returns(42);

var httpContext = new Mock<HttpContextBase>();
httpContext.Setup(c => c.User).Returns(principal);          // controller.User reads this
httpContext.Setup(c => c.Session).Returns(session.Object);  // controller.Session reads this

var controller = new CartController(service.Object);
controller.ControllerContext = new ControllerContext(httpContext.Object, new RouteData(), controller);
```

**A Web API 2 action that returns `IHttpActionResult`.** No request setup is needed:

```csharp
[TestMethod]
public void Get_ReturnsOkWithProduct()
{
    var service = new Mock<IProductService>();
    service.Setup(s => s.Find(1)).Returns(new Product { Id = 1, Name = "Kurta" });
    var controller = new ProductsApiController(service.Object);

    var ok = controller.Get(1) as OkNegotiatedContentResult<Product>;  // what Ok(product) returns

    Assert.IsNotNull(ok);
    Assert.AreEqual("Kurta", ok.Content.Name);
}
```

**A Web API 2 action that returns `HttpResponseMessage`.** `Request.CreateResponse` needs a request and a configuration:

```csharp
var controller = new LegacyProductsController(service.Object)
{
    Request = new HttpRequestMessage(),
    Configuration = new HttpConfiguration()       // without these, CreateResponse throws
};

HttpResponseMessage response = controller.Get(1);

Product product;
Assert.IsTrue(response.TryGetContentValue(out product));   // reads the object before serialization
Assert.AreEqual(HttpStatusCode.OK, response.StatusCode);
```

**Run old tests in Azure DevOps** on a Windows agent:

```yaml
pool: { vmImage: windows-latest }
steps:
- task: NuGetCommand@2
  inputs: { restoreSolution: '**/*.sln' }
- task: VSBuild@1
  inputs: { solution: '**/*.sln', configuration: Release }
- task: VSTest@2
  inputs:
    testAssemblyVer2: |
      **\*Tests.dll
      !**\obj\**
    configuration: Release
    codeCoverageEnabled: true           # coverage shows in the run summary
```

If the agent cannot find the 4.6.1 reference assemblies, add the `Microsoft.NETFramework.ReferenceAssemblies` NuGet package to the projects.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| WebForms (all versions) | Code-behind is tied to the page and its lifecycle. It is very hard to unit test. Teams used the **Model-View-Presenter (MVP)** pattern: logic goes in a presenter class that talks to the page through an interface. | "In WebForms, we moved logic into presenters and services, and unit tested those." |
| .NET 3.5 SP1 and MVC 1 to 2 | `HttpContextBase` and its friends arrive in `System.Web.Abstractions`. MVC is designed for testing from day one. | "MVC was built to be testable. Controllers are plain classes." |
| MVC 3 to 5 | `DependencyResolver` lets a container, like Unity or Autofac, create controllers. Constructor injection becomes normal, so mocks are easy to pass in. | "We used Autofac in MVC 5, so tests passed mocks into constructors." |
| Web API 1 | Actions often return `HttpResponseMessage`. Tests must set `Request` and `Configuration`. | "Old Web API code needs a fake request and configuration in tests." |
| Web API 2 | `IHttpActionResult` arrives, with result classes like `OkNegotiatedContentResult<T>` and `NotFoundResult`. These are easy to check in tests. `HttpServer` gives in-memory integration tests. | "IHttpActionResult made Web API 2 actions much easier to unit test." |
| ASP.NET Core (after migration) | No `HttpContextBase`. `DefaultHttpContext` can be created with `new`. `ActionResult<T>` replaces most result types. `WebApplicationFactory` gives full in-memory tests. | "Service-layer tests moved to Core unchanged. Controller tests needed small changes." |

## Interview questions

### Q1. How do you unit test an MVC 5 controller action?

**Say this first:** I create the controller with `new` and pass mocked services into its constructor. I call the action like a normal method. Then I check the result: its type, like `ViewResult` or `RedirectToRouteResult`, and its model or route values.

<details>
<summary>Deeper answer</summary>

Common result checks:

| Action returns | What to check |
| --- | --- |
| `View(model)` | `ViewResult`, its `Model`, and `ViewName` |
| `RedirectToAction("Index")` | `RedirectToRouteResult`, `RouteValues["action"]` |
| `HttpNotFound()` | `HttpNotFoundResult` |
| `Json(data)` | `JsonResult`, its `Data` |
| `new HttpStatusCodeResult(400)` | `StatusCode` |

`ViewName` is an empty string when the action calls `View()` without a name. MVC picks the view by the action name later. A unit test does not render the view, so a broken view is not caught here.

</details>

**Follow-ups:**
- How do you test that the right view is rendered? (you check `ViewName`; rendering needs an end-to-end test)
- How do you test `TempData` or `ViewBag`? (read `controller.TempData` or `result.ViewBag` after the call)

**Avoid saying:** "You need IIS Express running to test a controller." A unit test calls the action directly.

### Q2. How do you test code that uses HttpContext.Current, Session or User?

**Say this first:** I do not call `HttpContext.Current` inside logic, because it is static and cannot be faked. In controllers I use the `HttpContext`, `User` and `Session` properties. They come from `HttpContextBase`, which I can mock with Moq through `ControllerContext`.

<details>
<summary>Deeper answer</summary>

For classes outside the controller, inject `HttpContextBase` instead of calling `HttpContext.Current`. With Autofac, `AutofacWebTypesModule` registers `HttpContextBase` and related types per request. Without a container, pass `new HttpContextWrapper(HttpContext.Current)` from the controller.

Even better, hide the web detail behind a small interface:

```csharp
public interface ICurrentUser { string UserName { get; } bool IsAdmin { get; } }
```

Then services depend on `ICurrentUser`, not on `System.Web`. They are easy to test, and they move to ASP.NET Core without changes.

</details>

**Follow-ups:**
- What is the difference between `HttpContext` and `HttpContextBase`?
- How would you move such code to ASP.NET Core? (`IHttpContextAccessor` behind the same interface)

**Avoid saying:** "We set `HttpContext.Current` by hand in tests." It is possible with a fake `HttpRequest`, but it is fragile and still tied to `System.Web`.

### Q3. Why does validation not work in a controller unit test?

**Say this first:** Validation runs during model binding, and a unit test skips model binding. It calls the action directly with an object. So `ModelState.IsValid` is true unless I add an error myself with `ModelState.AddModelError`.

<details>
<summary>Deeper answer</summary>

Test two things separately:

1. **The controller's reaction** to invalid input. Add a model error, call the action, and check it returns the same view and saves nothing.
2. **The validation rules** on the model. Test them with the `Validator` class from `System.ComponentModel.DataAnnotations`:

```csharp
var model = new ProductViewModel { Name = "" };
var results = new List<ValidationResult>();
bool valid = Validator.TryValidateObject(model, new ValidationContext(model), results, true);
Assert.IsFalse(valid);   // [Required] on Name failed
```

The last argument `true` checks all attributes, not only `[Required]`.

</details>

**Follow-ups:**
- How do you test a custom validation attribute?
- What about `IValidatableObject`?

**Avoid saying:** "Validation is broken in tests." It works; it is not called.

### Q4. How do you unit test a Web API 2 controller?

**Say this first:** For actions returning `IHttpActionResult`, I call the action and cast the result to its type, like `OkNegotiatedContentResult<T>` or `NotFoundResult`. Then I check `Content`. For actions returning `HttpResponseMessage`, I first set `controller.Request` and `controller.Configuration`.

<details>
<summary>Deeper answer</summary>

Common result types: `OkResult`, `OkNegotiatedContentResult<T>`, `NotFoundResult`, `BadRequestResult`, `BadRequestErrorMessageResult`, `InvalidModelStateResult` and `CreatedAtRouteNegotiatedContentResult<T>`.

For `CreatedAtRoute`, check the route name and values:

```csharp
var created = controller.Post(product) as CreatedAtRouteNegotiatedContentResult<Product>;
Assert.AreEqual("DefaultApi", created.RouteName);
Assert.AreEqual(5, created.RouteValues["id"]);
```

If an action builds a link with `Url.Link`, mock `UrlHelper`. Its `Link` method is virtual, so Moq can set it up. Then assign the mock to `controller.Url`.

For a test of the whole pipeline, use the in-memory `HttpServer`, described in [Integration tests: WebApplicationFactory and Testcontainers](integration-tests-webapplicationfactory-and-testcontainers.md).

</details>

**Follow-ups:**
- What is the difference between `HttpResponseMessage` and `IHttpActionResult`? (see [HttpResponseMessage vs IHttpActionResult](../03-classic-dotnet-framework/httpresponsemessage-vs-ihttpactionresult.md))
- How do you test a message handler? (wrap it around a fake inner handler and call it with `HttpMessageInvoker`)

**Avoid saying:** "Web API 2 controllers cannot be unit tested because they need a request." Only `HttpResponseMessage` actions need a fake request.

### Q5. How do you test routes in MVC 5?

**Say this first:** I register the real routes in a new `RouteCollection` by calling `RouteConfig.RegisterRoutes`. I mock `HttpContextBase` so the request path is a test URL. Then I call `routes.GetRouteData` and check the controller, action and id values.

<details>
<summary>Deeper answer</summary>

```csharp
var routes = new RouteCollection();
RouteConfig.RegisterRoutes(routes);                         // the app's real routes

var httpContext = new Mock<HttpContextBase>();
httpContext.Setup(c => c.Request.AppRelativeCurrentExecutionFilePath).Returns("~/Products/Details/5");
httpContext.Setup(c => c.Request.PathInfo).Returns(string.Empty);

RouteData data = routes.GetRouteData(httpContext.Object);

Assert.AreEqual("Products", data.Values["controller"]);
Assert.AreEqual("Details", data.Values["action"]);
Assert.AreEqual("5", data.Values["id"]);                   // URL values are strings
```

Route tests matter when you have many custom routes, because route order changes which one wins. With attribute routing (`[Route]`), an in-memory integration test is easier.

</details>

**Follow-ups:**
- Why does route order matter in MVC 5?
- How do you test attribute routes?

**Avoid saying:** "Routes cannot be tested without running the site." `GetRouteData` works with a mocked context.

### Q6. How do you test a custom action filter?

**Say this first:** I create the filter with `new`, build the context object it expects, and call its method directly, like `OnActionExecuting`. Then I check whether it set `context.Result`. A set result means the filter stopped the request.

<details>
<summary>Deeper answer</summary>

An MVC 5 filter that blocks requests without an API key header:

```csharp
var httpContext = new Mock<HttpContextBase>();
httpContext.Setup(c => c.Request.Headers).Returns(new NameValueCollection()); // no header

var context = new ActionExecutingContext { HttpContext = httpContext.Object };
new RequireApiKeyAttribute().OnActionExecuting(context);

Assert.IsInstanceOfType(context.Result, typeof(HttpStatusCodeResult));      // request blocked
```

Keep filters thin. Put the real check in a service that the filter calls, and unit test the service. For a refresher on filter types and order, see [Filters in MVC 5](../03-classic-dotnet-framework/filters-in-mvc-5.md).

</details>

**Follow-ups:**
- How is an MVC filter different from a Web API filter? (different namespaces and context types)
- How do you inject services into a filter in MVC 5?

**Avoid saying:** "Filters are only tested by running the app." They are classes with public methods.

### Q7. How do you add tests to a legacy .NET Framework app that has none?

**Say this first:** I start with tests at the outside, like Web API calls through the in-memory `HttpServer`, to lock in current behaviour. Then I move logic out of controllers into services with interfaces, one piece at a time. I unit test each service as I move it.

<details>
<summary>Deeper answer</summary>

A practical order:

1. Add a test project and a pipeline step, so tests run on every pull request.
2. Write **characterization tests**. They record what the code does today, even if it looks wrong.
3. Find a **seam**, a place where you can swap a dependency. Typical seams: a constructor, a virtual method, an interface.
4. Wrap statics, like `DateTime.Now`, `ConfigurationManager.AppSettings` and `HttpContext.Current`, behind interfaces.
5. Add a DI container if there is none, so you can pass mocks in.

For code you truly cannot change, Microsoft Fakes **shims** can replace static methods at test time. They need Visual Studio Enterprise, so most teams prefer wrapping.

</details>

**Follow-ups:**
- What would you test first in a 10-year-old app?
- How do you convince the team to spend time on this?

**Avoid saying:** "We must rewrite it in .NET Core before we can test it." Tests should come first, so the rewrite is safe.

### Q8. How do tests help when you move from .NET Framework to .NET Core?

**Say this first:** Tests prove that behaviour stays the same after the move. Service-layer unit tests often move unchanged. HTTP-level tests from Web API 2 can be rewritten for `WebApplicationFactory` with the same URLs and expected responses.

<details>
<summary>Deeper answer</summary>

To make the move easier:

- Keep business logic in class libraries that do not reference `System.Web`. Target .NET Standard 2.0 where you can, so both old and new apps use the same library and the same tests.
- Keep controller tests small. Controller code changes most during migration.
- Run the same HTTP test cases against the old and the new API. Compare status codes and JSON. This catches differences in routing, JSON casing and date formats.

</details>

**Follow-ups:**
- What changes in JSON between Web API 2 and ASP.NET Core? (Newtonsoft.Json versus System.Text.Json, camelCase by default)
- Would you keep MSTest when moving to .NET Core?

**Avoid saying:** "Old tests are useless after migration." Most service tests move unchanged.

## Mistakes in real projects

1. **Business logic inside controllers.** Tests need a huge fake context. Fix: move logic into services and test those.
2. **Calling `HttpContext.Current` in services.** The class cannot be tested. Fix: inject `HttpContextBase` or a small interface like `ICurrentUser`.
3. **Expecting validation to run in a unit test.** The "invalid input" test passes for the wrong reason. Fix: add the model error yourself, and test the rules with `Validator`.
4. **Forgetting `Request` and `Configuration` for `HttpResponseMessage` actions.** The test throws inside `CreateResponse`. Fix: set both on the controller.
5. **Tests that run only in Visual Studio.** Nobody runs them in the pipeline, so they rot. Fix: add `VSTest@2` to the Azure DevOps build and block pull requests on failures.

## Compare with

| | MVC 5 controller test | Web API 2 controller test | ASP.NET Core controller test |
| --- | --- | --- | --- |
| Fake web context | mock `HttpContextBase` | set `Request` and `Configuration` only for `HttpResponseMessage` | `new DefaultHttpContext()` |
| Result to check | `ViewResult`, `RedirectToRouteResult`, `HttpNotFoundResult` | `OkNegotiatedContentResult<T>`, `NotFoundResult` | `OkObjectResult`, `NotFoundResult`, `ActionResult<T>.Result` |
| In-memory full pipeline | not available | `HttpServer` | `WebApplicationFactory` |
| CI task in Azure DevOps | `VSTest@2` on Windows | `VSTest@2` on Windows | `dotnet test` on Linux or Windows |

## Where I used this

- In your 4.6.1 project, which test framework and mocking library did you use?
- Which part of the app was hardest to test, and how did you make it testable?
- Did you ever move logic out of a controller or a WebForms page to test it? What happened?
- Do your tests run in the Azure DevOps pipeline? Do failures block the merge?

## Remember this

- MVC 5 and Web API 2 controllers are plain classes: `new` them, call the action, check the result.
- Mock `HttpContextBase`, never `HttpContext.Current`. Attach it with `ControllerContext`.
- Validation does not run in unit tests. Use `ModelState.AddModelError`.
- `HttpResponseMessage` actions need `Request` and `Configuration` set.
- Web API 2 has an in-memory `HttpServer`. MVC 5 does not. Run old tests with `VSTest@2` on Windows.
